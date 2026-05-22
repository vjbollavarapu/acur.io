from django.core.management.base import BaseCommand
from admin_management.models import SubscriptionPlan


class Command(BaseCommand):
    help = 'Create default subscription plans'

    def handle(self, *args, **options):
        """Create default subscription plans"""
        
        plans_data = [
            {
                'name': 'Basic Plan',
                'plan_type': 'basic',
                'description': 'Perfect for small businesses and individual users',
                'monthly_price': 29.99,
                'yearly_price': 299.99,
                'setup_fee': 0,
                'max_clients': 1,
                'max_users_per_client': 5,
                'max_ai_runs_per_month': 100,
                'max_reports_per_month': 50,
                'max_transactions_per_month': 1000,
                'features': [
                    'Basic reconciliation',
                    'Standard reporting',
                    'Email support',
                    'Basic AI features'
                ],
                'is_active': True,
                'is_featured': False
            },
            {
                'name': 'Pro Plan',
                'plan_type': 'pro',
                'description': 'Advanced features for growing businesses',
                'monthly_price': 99.99,
                'yearly_price': 999.99,
                'setup_fee': 0,
                'max_clients': 10,
                'max_users_per_client': 25,
                'max_ai_runs_per_month': 1000,
                'max_reports_per_month': 500,
                'max_transactions_per_month': 10000,
                'features': [
                    'Advanced reconciliation',
                    'Advanced reporting',
                    'Priority support',
                    'Advanced AI features',
                    'API access',
                    'Custom integrations'
                ],
                'is_active': True,
                'is_featured': True
            },
            {
                'name': 'Enterprise Plan',
                'plan_type': 'enterprise',
                'description': 'Custom solution for large organizations',
                'monthly_price': 299.99,
                'yearly_price': 2999.99,
                'setup_fee': 500,
                'max_clients': 999999,  # Unlimited
                'max_users_per_client': 999999,  # Unlimited
                'max_ai_runs_per_month': 999999,  # Unlimited
                'max_reports_per_month': 999999,  # Unlimited
                'max_transactions_per_month': 999999,  # Unlimited
                'features': [
                    'Unlimited reconciliation',
                    'Unlimited reporting',
                    'Dedicated support',
                    'Advanced AI features',
                    'Full API access',
                    'Custom integrations',
                    'White labeling',
                    'Custom development',
                    'SLA guarantee'
                ],
                'is_active': True,
                'is_featured': False
            }
        ]
        
        created_count = 0
        updated_count = 0
        
        for plan_data in plans_data:
            plan, created = SubscriptionPlan.objects.get_or_create(
                name=plan_data['name'],
                defaults=plan_data
            )
            
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created plan: {plan.name}')
                )
            else:
                # Update existing plan
                for key, value in plan_data.items():
                    setattr(plan, key, value)
                plan.save()
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f'Updated plan: {plan.name}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully processed {len(plans_data)} plans. '
                f'Created: {created_count}, Updated: {updated_count}'
            )
        )
