import logging
import stripe
from typing import Dict, Any, Optional, List
from django.conf import settings
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal

from .models import (
    SubscriptionPlan, TenantSubscription, BillingTransaction,
    UsageAnalytics, SystemLog
)
from tenants.models import Tenant

logger = logging.getLogger(__name__)

class StripeService:
    """Stripe integration service for subscription management"""
    
    def __init__(self):
        self.stripe_api_key = settings.STRIPE_SECRET_KEY
        stripe.api_key = self.stripe_api_key
        self.webhook_secret = settings.STRIPE_WEBHOOK_SECRET
    
    def create_or_update_customer(self, tenant: Tenant, user_email: str) -> str:
        """Create or update Stripe customer for tenant"""
        try:
            # Check if customer already exists
            if tenant.subscription.stripe_customer_id:
                customer = stripe.Customer.retrieve(tenant.subscription.stripe_customer_id)
                # Update customer details
                customer.email = user_email
                customer.name = tenant.name
                customer.save()
                return customer.id
            
            # Create new customer
            customer = stripe.Customer.create(
                email=user_email,
                name=tenant.name,
                metadata={
                    'tenant_id': str(tenant.id),
                    'tenant_name': tenant.name
                }
            )
            
            # Update tenant subscription with customer ID
            if hasattr(tenant, 'subscription'):
                tenant.subscription.stripe_customer_id = customer.id
                tenant.subscription.save()
            
            return customer.id
            
        except Exception as e:
            logger.error(f"Error creating/updating Stripe customer: {str(e)}")
            raise
    
    def create_subscription(self, tenant: Tenant, plan: SubscriptionPlan, 
                          payment_method_id: str, billing_cycle: str = 'monthly') -> Dict[str, Any]:
        """Create a new subscription for tenant"""
        try:
            # Get or create customer
            customer_id = self.create_or_update_customer(tenant, tenant.created_by.email)
            
            # Get price ID based on billing cycle
            price_id = (plan.stripe_price_id_monthly if billing_cycle == 'monthly' 
                       else plan.stripe_price_id_yearly)
            
            if not price_id:
                raise ValueError(f"No Stripe price ID configured for {plan.name} - {billing_cycle}")
            
            # Attach payment method to customer
            stripe.PaymentMethod.attach(
                payment_method_id,
                customer=customer_id,
            )
            
            # Set as default payment method
            stripe.Customer.modify(
                customer_id,
                invoice_settings={
                    'default_payment_method': payment_method_id,
                },
            )
            
            # Create subscription
            subscription = stripe.Subscription.create(
                customer=customer_id,
                items=[{
                    'price': price_id,
                }],
                payment_behavior='default_incomplete',
                payment_settings={'save_default_payment_method': 'on_subscription'},
                expand=['latest_invoice.payment_intent'],
                metadata={
                    'tenant_id': str(tenant.id),
                    'plan_id': str(plan.id),
                    'billing_cycle': billing_cycle
                }
            )
            
            # Create or update tenant subscription
            tenant_subscription, created = TenantSubscription.objects.get_or_create(
                tenant=tenant,
                defaults={
                    'plan': plan,
                    'stripe_customer_id': customer_id,
                    'stripe_subscription_id': subscription.id,
                    'stripe_payment_method_id': payment_method_id,
                    'status': subscription.status,
                    'billing_cycle': billing_cycle,
                    'current_period_start': datetime.fromtimestamp(
                        subscription.current_period_start, tz=timezone.utc
                    ),
                    'current_period_end': datetime.fromtimestamp(
                        subscription.current_period_end, tz=timezone.utc
                    ),
                    'amount': Decimal(str(subscription.items.data[0].price.unit_amount / 100)),
                    'currency': subscription.currency.upper(),
                    'trial_start': datetime.fromtimestamp(subscription.trial_start, tz=timezone.utc) 
                                 if subscription.trial_start else None,
                    'trial_end': datetime.fromtimestamp(subscription.trial_end, tz=timezone.utc) 
                               if subscription.trial_end else None,
                }
            )
            
            if not created:
                # Update existing subscription
                tenant_subscription.plan = plan
                tenant_subscription.stripe_customer_id = customer_id
                tenant_subscription.stripe_subscription_id = subscription.id
                tenant_subscription.stripe_payment_method_id = payment_method_id
                tenant_subscription.status = subscription.status
                tenant_subscription.billing_cycle = billing_cycle
                tenant_subscription.current_period_start = datetime.fromtimestamp(
                    subscription.current_period_start, tz=timezone.utc
                )
                tenant_subscription.current_period_end = datetime.fromtimestamp(
                    subscription.current_period_end, tz=timezone.utc
                )
                tenant_subscription.amount = Decimal(str(subscription.items.data[0].price.unit_amount / 100))
                tenant_subscription.currency = subscription.currency.upper()
                tenant_subscription.save()
            
            # Log the subscription creation
            SystemLog.objects.create(
                level='info',
                category='billing',
                message=f'Subscription created for tenant {tenant.name}',
                tenant=tenant,
                data={
                    'subscription_id': subscription.id,
                    'plan_name': plan.name,
                    'billing_cycle': billing_cycle,
                    'amount': str(tenant_subscription.amount)
                }
            )
            
            return {
                'subscription_id': subscription.id,
                'client_secret': subscription.latest_invoice.payment_intent.client_secret,
                'status': subscription.status,
                'tenant_subscription_id': tenant_subscription.id
            }
            
        except Exception as e:
            logger.error(f"Error creating subscription: {str(e)}")
            raise
    
    def update_subscription(self, tenant_subscription: TenantSubscription, 
                          new_plan: SubscriptionPlan) -> Dict[str, Any]:
        """Update existing subscription to new plan"""
        try:
            stripe_subscription = stripe.Subscription.retrieve(
                tenant_subscription.stripe_subscription_id
            )
            
            # Get new price ID
            price_id = (new_plan.stripe_price_id_monthly 
                       if tenant_subscription.billing_cycle == 'monthly' 
                       else new_plan.stripe_price_id_yearly)
            
            # Update subscription
            updated_subscription = stripe.Subscription.modify(
                stripe_subscription.id,
                items=[{
                    'id': stripe_subscription['items']['data'][0]['id'],
                    'price': price_id,
                }],
                proration_behavior='create_prorations',
                metadata={
                    'tenant_id': str(tenant_subscription.tenant.id),
                    'plan_id': str(new_plan.id),
                    'billing_cycle': tenant_subscription.billing_cycle
                }
            )
            
            # Update tenant subscription
            tenant_subscription.plan = new_plan
            tenant_subscription.amount = Decimal(str(updated_subscription.items.data[0].price.unit_amount / 100))
            tenant_subscription.save()
            
            # Log the subscription update
            SystemLog.objects.create(
                level='info',
                category='billing',
                message=f'Subscription updated for tenant {tenant_subscription.tenant.name}',
                tenant=tenant_subscription.tenant,
                data={
                    'subscription_id': updated_subscription.id,
                    'old_plan': tenant_subscription.plan.name,
                    'new_plan': new_plan.name,
                    'new_amount': str(tenant_subscription.amount)
                }
            )
            
            return {
                'subscription_id': updated_subscription.id,
                'status': updated_subscription.status,
                'amount': str(tenant_subscription.amount)
            }
            
        except Exception as e:
            logger.error(f"Error updating subscription: {str(e)}")
            raise
    
    def cancel_subscription(self, tenant_subscription: TenantSubscription, 
                          cancel_at_period_end: bool = True) -> Dict[str, Any]:
        """Cancel subscription"""
        try:
            stripe_subscription = stripe.Subscription.retrieve(
                tenant_subscription.stripe_subscription_id
            )
            
            if cancel_at_period_end:
                updated_subscription = stripe.Subscription.modify(
                    stripe_subscription.id,
                    cancel_at_period_end=True
                )
                tenant_subscription.cancel_at_period_end = True
            else:
                stripe.Subscription.delete(stripe_subscription.id)
                tenant_subscription.status = 'canceled'
                tenant_subscription.canceled_at = timezone.now()
            
            tenant_subscription.save()
            
            # Log the cancellation
            SystemLog.objects.create(
                level='info',
                category='billing',
                message=f'Subscription canceled for tenant {tenant_subscription.tenant.name}',
                tenant=tenant_subscription.tenant,
                data={
                    'subscription_id': stripe_subscription.id,
                    'cancel_at_period_end': cancel_at_period_end
                }
            )
            
            return {
                'subscription_id': stripe_subscription.id,
                'canceled_at': tenant_subscription.canceled_at.isoformat() if tenant_subscription.canceled_at else None,
                'cancel_at_period_end': tenant_subscription.cancel_at_period_end
            }
            
        except Exception as e:
            logger.error(f"Error canceling subscription: {str(e)}")
            raise
    
    def create_payment_intent(self, amount: Decimal, currency: str = 'USD', 
                            tenant: Optional[Tenant] = None) -> Dict[str, Any]:
        """Create payment intent for one-time payments"""
        try:
            customer_id = None
            if tenant and hasattr(tenant, 'subscription'):
                customer_id = tenant.subscription.stripe_customer_id
            
            payment_intent = stripe.PaymentIntent.create(
                amount=int(amount * 100),  # Convert to cents
                currency=currency.lower(),
                customer=customer_id,
                metadata={
                    'tenant_id': str(tenant.id) if tenant else None,
                }
            )
            
            return {
                'payment_intent_id': payment_intent.id,
                'client_secret': payment_intent.client_secret,
                'amount': amount,
                'currency': currency
            }
            
        except Exception as e:
            logger.error(f"Error creating payment intent: {str(e)}")
            raise
    
    def handle_webhook(self, payload: str, signature: str) -> Dict[str, Any]:
        """Handle Stripe webhook events"""
        try:
            event = stripe.Webhook.construct_event(
                payload, signature, self.webhook_secret
            )
            
            event_type = event['type']
            event_data = event['data']['object']
            
            if event_type == 'invoice.payment_succeeded':
                self._handle_payment_succeeded(event_data)
            elif event_type == 'invoice.payment_failed':
                self._handle_payment_failed(event_data)
            elif event_type == 'customer.subscription.updated':
                self._handle_subscription_updated(event_data)
            elif event_type == 'customer.subscription.deleted':
                self._handle_subscription_deleted(event_data)
            elif event_type == 'payment_method.attached':
                self._handle_payment_method_attached(event_data)
            
            return {'status': 'success', 'event_type': event_type}
            
        except ValueError as e:
            logger.error(f"Invalid payload: {str(e)}")
            raise
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Invalid signature: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Webhook error: {str(e)}")
            raise
    
    def _handle_payment_succeeded(self, invoice_data: Dict[str, Any]):
        """Handle successful payment"""
        try:
            subscription_id = invoice_data.get('subscription')
            if not subscription_id:
                return
            
            tenant_subscription = TenantSubscription.objects.get(
                stripe_subscription_id=subscription_id
            )
            
            # Create billing transaction
            BillingTransaction.objects.create(
                tenant_subscription=tenant_subscription,
                transaction_type='subscription',
                status='succeeded',
                stripe_invoice_id=invoice_data['id'],
                amount=Decimal(str(invoice_data['amount_paid'] / 100)),
                currency=invoice_data['currency'].upper(),
                description=f"Subscription payment for {tenant_subscription.plan.name}",
                processed_at=timezone.now()
            )
            
            # Update subscription status
            tenant_subscription.status = 'active'
            tenant_subscription.save()
            
            # Reset usage counters for new period
            tenant_subscription.current_period_transactions = 0
            tenant_subscription.current_period_ai_runs = 0
            tenant_subscription.current_period_reports = 0
            tenant_subscription.save()
            
            logger.info(f"Payment succeeded for tenant {tenant_subscription.tenant.name}")
            
        except TenantSubscription.DoesNotExist:
            logger.error(f"Tenant subscription not found for Stripe subscription {subscription_id}")
        except Exception as e:
            logger.error(f"Error handling payment succeeded: {str(e)}")
    
    def _handle_payment_failed(self, invoice_data: Dict[str, Any]):
        """Handle failed payment"""
        try:
            subscription_id = invoice_data.get('subscription')
            if not subscription_id:
                return
            
            tenant_subscription = TenantSubscription.objects.get(
                stripe_subscription_id=subscription_id
            )
            
            # Update subscription status
            tenant_subscription.status = 'past_due'
            tenant_subscription.save()
            
            # Log the failed payment
            SystemLog.objects.create(
                level='error',
                category='billing',
                message=f'Payment failed for tenant {tenant_subscription.tenant.name}',
                tenant=tenant_subscription.tenant,
                data={
                    'subscription_id': subscription_id,
                    'invoice_id': invoice_data['id'],
                    'amount': invoice_data.get('amount_due', 0) / 100
                }
            )
            
            logger.error(f"Payment failed for tenant {tenant_subscription.tenant.name}")
            
        except TenantSubscription.DoesNotExist:
            logger.error(f"Tenant subscription not found for Stripe subscription {subscription_id}")
        except Exception as e:
            logger.error(f"Error handling payment failed: {str(e)}")
    
    def _handle_subscription_updated(self, subscription_data: Dict[str, Any]):
        """Handle subscription updates"""
        try:
            subscription_id = subscription_data['id']
            tenant_subscription = TenantSubscription.objects.get(
                stripe_subscription_id=subscription_id
            )
            
            # Update subscription details
            tenant_subscription.status = subscription_data['status']
            tenant_subscription.current_period_start = datetime.fromtimestamp(
                subscription_data['current_period_start'], tz=timezone.utc
            )
            tenant_subscription.current_period_end = datetime.fromtimestamp(
                subscription_data['current_period_end'], tz=timezone.utc
            )
            tenant_subscription.save()
            
            logger.info(f"Subscription updated for tenant {tenant_subscription.tenant.name}")
            
        except TenantSubscription.DoesNotExist:
            logger.error(f"Tenant subscription not found for Stripe subscription {subscription_id}")
        except Exception as e:
            logger.error(f"Error handling subscription update: {str(e)}")
    
    def _handle_subscription_deleted(self, subscription_data: Dict[str, Any]):
        """Handle subscription deletion"""
        try:
            subscription_id = subscription_data['id']
            tenant_subscription = TenantSubscription.objects.get(
                stripe_subscription_id=subscription_id
            )
            
            # Update subscription status
            tenant_subscription.status = 'canceled'
            tenant_subscription.canceled_at = timezone.now()
            tenant_subscription.save()
            
            logger.info(f"Subscription deleted for tenant {tenant_subscription.tenant.name}")
            
        except TenantSubscription.DoesNotExist:
            logger.error(f"Tenant subscription not found for Stripe subscription {subscription_id}")
        except Exception as e:
            logger.error(f"Error handling subscription deletion: {str(e)}")
    
    def _handle_payment_method_attached(self, payment_method_data: Dict[str, Any]):
        """Handle payment method attachment"""
        try:
            customer_id = payment_method_data['customer']
            tenant_subscription = TenantSubscription.objects.get(
                stripe_customer_id=customer_id
            )
            
            tenant_subscription.stripe_payment_method_id = payment_method_data['id']
            tenant_subscription.save()
            
            logger.info(f"Payment method attached for tenant {tenant_subscription.tenant.name}")
            
        except TenantSubscription.DoesNotExist:
            logger.error(f"Tenant subscription not found for Stripe customer {customer_id}")
        except Exception as e:
            logger.error(f"Error handling payment method attachment: {str(e)}")
    
    def get_customer_payment_methods(self, customer_id: str) -> List[Dict[str, Any]]:
        """Get customer's payment methods"""
        try:
            payment_methods = stripe.PaymentMethod.list(
                customer=customer_id,
                type='card'
            )
            
            return [
                {
                    'id': pm.id,
                    'type': pm.type,
                    'card': {
                        'brand': pm.card.brand,
                        'last4': pm.card.last4,
                        'exp_month': pm.card.exp_month,
                        'exp_year': pm.card.exp_year
                    }
                }
                for pm in payment_methods.data
            ]
            
        except Exception as e:
            logger.error(f"Error getting payment methods: {str(e)}")
            return []
    
    def delete_payment_method(self, payment_method_id: str) -> bool:
        """Delete payment method"""
        try:
            stripe.PaymentMethod.detach(payment_method_id)
            return True
        except Exception as e:
            logger.error(f"Error deleting payment method: {str(e)}")
            return False
