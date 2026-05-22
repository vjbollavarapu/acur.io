from django.db.models.signals import post_save, pre_delete, post_delete
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from admin_management.models import (
    SubscriptionPlan, TenantSubscription, UsageAnalytics, SystemLog,
    BillingTransaction, FeatureFlag, AdminAuditLog
)
from admin_management.usage_analytics_service import UsageAnalyticsService

User = get_user_model()

@receiver(post_save, sender=SubscriptionPlan)
def subscription_plan_saved(sender, instance, created, **kwargs):
    """Log subscription plan changes"""
    action = 'created' if created else 'updated'
    
    SystemLog.objects.create(
        level='info',
        category='admin',
        message=f'Subscription plan {instance.name} {action}',
        data={
            'plan_id': instance.id,
            'plan_name': instance.name,
            'plan_type': instance.plan_type,
            'monthly_price': str(instance.monthly_price),
            'yearly_price': str(instance.yearly_price),
            'action': action
        }
    )

@receiver(post_save, sender=TenantSubscription)
def tenant_subscription_saved(sender, instance, created, **kwargs):
    """Log tenant subscription changes"""
    action = 'created' if created else 'updated'
    
    SystemLog.objects.create(
        level='info',
        category='billing',
        message=f'Tenant subscription {action} for {instance.tenant.name}',
        tenant=instance.tenant,
        data={
            'subscription_id': instance.id,
            'tenant_name': instance.tenant.name,
            'plan_name': instance.plan.name,
            'status': instance.status,
            'billing_cycle': instance.billing_cycle,
            'amount': str(instance.amount),
            'action': action
        }
    )

@receiver(post_save, sender=UsageAnalytics)
def usage_analytics_saved(sender, instance, created, **kwargs):
    """Track usage analytics creation"""
    if created:
        # Log significant usage events
        if instance.count > 100:  # Log high usage events
            SystemLog.objects.create(
                level='info',
                category='system',
                message=f'High usage detected for {instance.tenant.name}',
                tenant=instance.tenant,
                data={
                    'resource_type': instance.resource_type,
                    'count': instance.count,
                    'usage_id': instance.id
                }
            )

@receiver(post_save, sender=BillingTransaction)
def billing_transaction_saved(sender, instance, created, **kwargs):
    """Log billing transaction changes"""
    if created:
        SystemLog.objects.create(
            level='info',
            category='billing',
            message=f'Billing transaction created for {instance.tenant_subscription.tenant.name}',
            tenant=instance.tenant_subscription.tenant,
            data={
                'transaction_id': instance.id,
                'transaction_type': instance.transaction_type,
                'status': instance.status,
                'amount': str(instance.total_amount),
                'currency': instance.currency,
                'stripe_charge_id': instance.stripe_charge_id
            }
        )

@receiver(post_save, sender=FeatureFlag)
def feature_flag_saved(sender, instance, created, **kwargs):
    """Log feature flag changes"""
    action = 'created' if created else 'updated'
    
    SystemLog.objects.create(
        level='info',
        category='admin',
        message=f'Feature flag {instance.feature_type} {action} for {instance.tenant.name}',
        tenant=instance.tenant,
        data={
            'feature_flag_id': instance.id,
            'tenant_name': instance.tenant.name,
            'feature_type': instance.feature_type,
            'is_enabled': instance.is_enabled,
            'action': action
        }
    )

@receiver(pre_delete, sender=TenantSubscription)
def tenant_subscription_deleted(sender, instance, **kwargs):
    """Log tenant subscription deletion"""
    SystemLog.objects.create(
        level='warning',
        category='billing',
        message=f'Tenant subscription deleted for {instance.tenant.name}',
        tenant=instance.tenant,
        data={
            'subscription_id': instance.id,
            'tenant_name': instance.tenant.name,
            'plan_name': instance.plan.name,
            'status': instance.status,
            'stripe_subscription_id': instance.stripe_subscription_id
        }
    )

@receiver(post_delete, sender=SubscriptionPlan)
def subscription_plan_deleted(sender, instance, **kwargs):
    """Log subscription plan deletion"""
    SystemLog.objects.create(
        level='warning',
        category='admin',
        message=f'Subscription plan {instance.name} deleted',
        data={
            'plan_id': instance.id,
            'plan_name': instance.name,
            'plan_type': instance.plan_type,
            'monthly_price': str(instance.monthly_price)
        }
    )

# User-related signals
@receiver(post_save, sender=User)
def user_saved(sender, instance, created, **kwargs):
    """Log user account changes"""
    if created:
        SystemLog.objects.create(
            level='info',
            category='auth',
            message=f'New user account created: {instance.email}',
            user=instance,
            data={
                'user_id': instance.id,
                'email': instance.email,
                'first_name': instance.first_name,
                'last_name': instance.last_name,
                'is_active': instance.is_active,
                'is_staff': instance.is_staff
            }
        )
    else:
        # Log significant user updates
        if not instance.is_active and instance.is_active != instance._state.adding:
            SystemLog.objects.create(
                level='warning',
                category='auth',
                message=f'User account deactivated: {instance.email}',
                user=instance,
                data={
                    'user_id': instance.id,
                    'email': instance.email,
                    'action': 'deactivated'
                }
            )

# Usage tracking helper
def track_usage_signal(tenant, resource_type, count=1, metadata=None):
    """Helper function to track usage via signals"""
    analytics_service = UsageAnalyticsService()
    analytics_service.track_usage(tenant, resource_type, count, metadata)
