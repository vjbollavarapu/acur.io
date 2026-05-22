import stripe
import logging
from django.conf import settings
from typing import Dict, Any, Optional
from decimal import Decimal

logger = logging.getLogger(__name__)

# Configure Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


class StripeService:
    """Service for handling Stripe operations"""
    
    def __init__(self):
        self.webhook_secret = settings.STRIPE_WEBHOOK_SECRET
    
    def create_customer(self, tenant, user_email: str) -> Dict[str, Any]:
        """Create a Stripe customer"""
        try:
            customer = stripe.Customer.create(
                email=user_email,
                name=tenant.name,
                metadata={
                    'tenant_id': str(tenant.id),
                    'tenant_name': tenant.name,
                }
            )
            
            logger.info(f"Created Stripe customer {customer.id} for tenant {tenant.name}")
            return {
                'success': True,
                'customer_id': customer.id,
                'customer': customer
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating customer: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error creating Stripe customer: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_subscription(self, customer_id: str, price_id: str, tenant_id: str) -> Dict[str, Any]:
        """Create a Stripe subscription"""
        try:
            subscription = stripe.Subscription.create(
                customer=customer_id,
                items=[{'price': price_id}],
                metadata={
                    'tenant_id': tenant_id,
                },
                expand=['latest_invoice.payment_intent']
            )
            
            logger.info(f"Created Stripe subscription {subscription.id} for customer {customer_id}")
            return {
                'success': True,
                'subscription_id': subscription.id,
                'subscription': subscription
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating subscription: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error creating Stripe subscription: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_subscription(self, subscription_id: str, new_price_id: str) -> Dict[str, Any]:
        """Update a Stripe subscription"""
        try:
            subscription = stripe.Subscription.retrieve(subscription_id)
            
            # Update the subscription
            updated_subscription = stripe.Subscription.modify(
                subscription_id,
                items=[{
                    'id': subscription['items']['data'][0]['id'],
                    'price': new_price_id,
                }],
                proration_behavior='create_prorations'
            )
            
            logger.info(f"Updated Stripe subscription {subscription_id}")
            return {
                'success': True,
                'subscription_id': updated_subscription.id,
                'subscription': updated_subscription
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error updating subscription: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error updating Stripe subscription: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def cancel_subscription(self, subscription_id: str, immediately: bool = False) -> Dict[str, Any]:
        """Cancel a Stripe subscription"""
        try:
            if immediately:
                subscription = stripe.Subscription.delete(subscription_id)
            else:
                subscription = stripe.Subscription.modify(
                    subscription_id,
                    cancel_at_period_end=True
                )
            
            logger.info(f"Cancelled Stripe subscription {subscription_id}")
            return {
                'success': True,
                'subscription_id': subscription.id,
                'subscription': subscription
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error cancelling subscription: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error cancelling Stripe subscription: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_payment_intent(self, amount: Decimal, currency: str = 'usd', customer_id: str = None) -> Dict[str, Any]:
        """Create a payment intent for one-time payments"""
        try:
            intent_data = {
                'amount': int(amount * 100),  # Convert to cents
                'currency': currency,
                'automatic_payment_methods': {
                    'enabled': True,
                },
            }
            
            if customer_id:
                intent_data['customer'] = customer_id
            
            payment_intent = stripe.PaymentIntent.create(**intent_data)
            
            logger.info(f"Created payment intent {payment_intent.id} for ${amount}")
            return {
                'success': True,
                'payment_intent_id': payment_intent.id,
                'client_secret': payment_intent.client_secret,
                'payment_intent': payment_intent
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating payment intent: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error creating payment intent: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_invoice(self, customer_id: str, amount: Decimal, description: str) -> Dict[str, Any]:
        """Create a Stripe invoice"""
        try:
            # Create invoice item
            invoice_item = stripe.InvoiceItem.create(
                customer=customer_id,
                amount=int(amount * 100),  # Convert to cents
                currency='usd',
                description=description
            )
            
            # Create invoice
            invoice = stripe.Invoice.create(
                customer=customer_id,
                auto_advance=True,
                collection_method='charge_automatically'
            )
            
            # Finalize invoice
            finalized_invoice = stripe.Invoice.finalize_invoice(invoice.id)
            
            logger.info(f"Created invoice {finalized_invoice.id} for customer {customer_id}")
            return {
                'success': True,
                'invoice_id': finalized_invoice.id,
                'invoice': finalized_invoice
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating invoice: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error creating invoice: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_customer(self, customer_id: str) -> Dict[str, Any]:
        """Get a Stripe customer"""
        try:
            customer = stripe.Customer.retrieve(customer_id)
            
            return {
                'success': True,
                'customer': customer
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error retrieving customer: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error retrieving Stripe customer: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_subscription(self, subscription_id: str) -> Dict[str, Any]:
        """Get a Stripe subscription"""
        try:
            subscription = stripe.Subscription.retrieve(subscription_id)
            
            return {
                'success': True,
                'subscription': subscription
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error retrieving subscription: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error retrieving Stripe subscription: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_payment_methods(self, customer_id: str) -> Dict[str, Any]:
        """Get customer payment methods"""
        try:
            payment_methods = stripe.PaymentMethod.list(
                customer=customer_id,
                type='card'
            )
            
            return {
                'success': True,
                'payment_methods': payment_methods.data
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error retrieving payment methods: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error retrieving payment methods: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_setup_intent(self, customer_id: str) -> Dict[str, Any]:
        """Create a setup intent for saving payment methods"""
        try:
            setup_intent = stripe.SetupIntent.create(
                customer=customer_id,
                payment_method_types=['card'],
                usage='off_session'
            )
            
            return {
                'success': True,
                'setup_intent_id': setup_intent.id,
                'client_secret': setup_intent.client_secret,
                'setup_intent': setup_intent
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating setup intent: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error creating setup intent: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def process_webhook(self, payload: str, signature: str) -> Dict[str, Any]:
        """Process Stripe webhook"""
        try:
            event = stripe.Webhook.construct_event(
                payload, signature, self.webhook_secret
            )
            
            logger.info(f"Received Stripe webhook: {event['type']}")
            
            return {
                'success': True,
                'event': event
            }
            
        except ValueError as e:
            logger.error(f"Invalid payload in Stripe webhook: {str(e)}")
            return {
                'success': False,
                'error': 'Invalid payload'
            }
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Invalid signature in Stripe webhook: {str(e)}")
            return {
                'success': False,
                'error': 'Invalid signature'
            }
        except Exception as e:
            logger.error(f"Error processing Stripe webhook: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_price(self, product_id: str, amount: Decimal, currency: str = 'usd', 
                    interval: str = 'month', interval_count: int = 1) -> Dict[str, Any]:
        """Create a Stripe price"""
        try:
            price = stripe.Price.create(
                product=product_id,
                unit_amount=int(amount * 100),  # Convert to cents
                currency=currency,
                recurring={
                    'interval': interval,
                    'interval_count': interval_count
                }
            )
            
            logger.info(f"Created Stripe price {price.id}")
            return {
                'success': True,
                'price_id': price.id,
                'price': price
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating price: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error creating Stripe price: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_product(self, name: str, description: str = None) -> Dict[str, Any]:
        """Create a Stripe product"""
        try:
            product_data = {
                'name': name,
                'type': 'service'
            }
            
            if description:
                product_data['description'] = description
            
            product = stripe.Product.create(**product_data)
            
            logger.info(f"Created Stripe product {product.id}")
            return {
                'success': True,
                'product_id': product.id,
                'product': product
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating product: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error creating Stripe product: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
