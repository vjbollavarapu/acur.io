from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from accounts.models import Tenant, Membership
import uuid

User = get_user_model()


class Command(BaseCommand):
    help = 'Create test users for each role with proper tenant associations'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Reset existing test users before creating new ones',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Resetting existing test users...')
            self.reset_test_users()

        self.stdout.write('Creating test users for each role...')
        
        # Create test tenants
        tenants = self.create_test_tenants()
        
        # Create test users for each role
        users = self.create_test_users()
        
        # Create memberships linking users to tenants
        self.create_memberships(users, tenants)
        
        self.stdout.write(
            self.style.SUCCESS('Successfully created test users!')
        )
        self.print_credentials(users)

    def reset_test_users(self):
        """Reset existing test users and related data."""
        # Delete test users
        User.objects.filter(
            email__in=[
                'admin@acurio.com',
                'user@acurio.com', 
                'viewer@acurio.com',
                'guest@acurio.com',
                'platform@acurio.com',
                'aiops@acurio.com',
                'finance@acurio.com'
            ]
        ).delete()
        
        # Delete test tenants
        Tenant.objects.filter(
            name__in=[
                'AcurIO Demo Company',
                'AcurIO Platform',
                'AI-Ops Department',
                'Finance Department'
            ]
        ).delete()

    def create_test_tenants(self):
        """Create test tenants for different scenarios."""
        tenants_data = [
            {
                'name': 'AcurIO Demo Company',
                'slug': 'acurio-demo',
                'description': 'Demo company for testing tenant functionality',
                'email': 'demo@acurio.com',
                'is_active': True,
                'is_trial': False,
                'subscription_plan': 'standard',
                'max_users': 50,
                'max_storage_gb': 100,
                'settings': {
                    'timezone': 'UTC',
                    'currency': 'USD',
                    'features': ['dashboard', 'reconciliation', 'compliance', 'advisory']
                }
            },
            {
                'name': 'AcurIO Platform',
                'slug': 'acurio-platform',
                'description': 'Platform administration tenant',
                'email': 'platform@acurio.com',
                'is_active': True,
                'is_trial': False,
                'subscription_plan': 'enterprise',
                'max_users': 100,
                'max_storage_gb': 500,
                'settings': {
                    'timezone': 'UTC',
                    'currency': 'USD',
                    'features': ['admin', 'ai_monitoring', 'finance', 'support']
                }
            },
            {
                'name': 'AI-Ops Department',
                'slug': 'aiops-department',
                'description': 'AI Operations department tenant',
                'email': 'aiops@acurio.com',
                'is_active': True,
                'is_trial': False,
                'subscription_plan': 'standard',
                'max_users': 25,
                'max_storage_gb': 50,
                'settings': {
                    'timezone': 'UTC',
                    'currency': 'USD',
                    'features': ['ai_models', 'feedback', 'performance']
                }
            },
            {
                'name': 'Finance Department',
                'slug': 'finance-department',
                'description': 'Finance department tenant',
                'email': 'finance@acurio.com',
                'is_active': True,
                'is_trial': False,
                'subscription_plan': 'standard',
                'max_users': 25,
                'max_storage_gb': 50,
                'settings': {
                    'timezone': 'UTC',
                    'currency': 'USD',
                    'features': ['revenue', 'invoices', 'receipts', 'metrics']
                }
            }
        ]
        
        tenants = []
        for tenant_data in tenants_data:
            tenant, created = Tenant.objects.get_or_create(
                name=tenant_data['name'],
                defaults=tenant_data
            )
            tenants.append(tenant)
            if created:
                self.stdout.write(f'Created tenant: {tenant.name}')
            else:
                self.stdout.write(f'Using existing tenant: {tenant.name}')
        
        return tenants

    def create_test_users(self):
        """Create test users for different roles."""
        users_data = [
            {
                'username': 'admin',
                'email': 'admin@acurio.com',
                'password': 'admin123',
                'first_name': 'Admin',
                'last_name': 'User',
                'is_staff': True,
                'is_superuser': False,
                'is_verified': True,
                'description': 'Tenant Administrator - Full access to all tenant features'
            },
            {
                'username': 'user',
                'email': 'user@acurio.com',
                'password': 'user123',
                'first_name': 'Regular',
                'last_name': 'User',
                'is_staff': False,
                'is_superuser': False,
                'is_verified': True,
                'description': 'Regular User - Standard access to tenant features'
            },
            {
                'username': 'viewer',
                'email': 'viewer@acurio.com',
                'password': 'viewer123',
                'first_name': 'Viewer',
                'last_name': 'User',
                'is_staff': False,
                'is_superuser': False,
                'is_verified': True,
                'description': 'Viewer User - Read-only access to tenant features'
            },
            {
                'username': 'guest',
                'email': 'guest@acurio.com',
                'password': 'guest123',
                'first_name': 'Guest',
                'last_name': 'User',
                'is_staff': False,
                'is_superuser': False,
                'is_verified': False,
                'description': 'Guest User - Limited access to tenant features'
            },
            {
                'username': 'platform',
                'email': 'platform@acurio.com',
                'password': 'platform123',
                'first_name': 'Platform',
                'last_name': 'Admin',
                'is_staff': True,
                'is_superuser': True,
                'is_verified': True,
                'description': 'Platform Administrator - Full system access'
            },
            {
                'username': 'aiops',
                'email': 'aiops@acurio.com',
                'password': 'aiops123',
                'first_name': 'AI-Ops',
                'last_name': 'Specialist',
                'is_staff': False,
                'is_superuser': False,
                'is_verified': True,
                'description': 'AI-Ops Specialist - Access to AI models and feedback'
            },
            {
                'username': 'finance',
                'email': 'finance@acurio.com',
                'password': 'finance123',
                'first_name': 'Finance',
                'last_name': 'Manager',
                'is_staff': False,
                'is_superuser': False,
                'is_verified': True,
                'description': 'Finance Manager - Access to revenue and invoice data'
            }
        ]
        
        users = []
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                email=user_data['email'],
                defaults={
                    'username': user_data['username'],
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                    'is_staff': user_data['is_staff'],
                    'is_superuser': user_data['is_superuser'],
                    'is_verified': user_data['is_verified'],
                }
            )
            
            # Set password
            user.set_password(user_data['password'])
            user.save()
            
            users.append(user)
            if created:
                self.stdout.write(f'Created user: {user.email}')
            else:
                self.stdout.write(f'Updated user: {user.email}')
        
        return users

    def create_memberships(self, users, tenants):
        """Create memberships linking users to appropriate tenants."""
        # Admin user - member of demo company (primary)
        Membership.objects.get_or_create(
            user=users[0],  # admin
            tenant=tenants[0],  # Demo Company
            defaults={
                'role': 'admin',
                'is_active': True,
                'is_primary': True,
                'permissions': {
                    'allowed': ['dashboard', 'reconciliation', 'compliance', 'advisory', 'settings']
                }
            }
        )
        
        # Regular user - member of demo company (primary)
        Membership.objects.get_or_create(
            user=users[1],  # user
            tenant=tenants[0],  # Demo Company
            defaults={
                'role': 'user',
                'is_active': True,
                'is_primary': True,
                'permissions': {
                    'allowed': ['dashboard', 'reconciliation', 'compliance', 'advisory']
                }
            }
        )
        
        # Viewer user - member of demo company (primary)
        Membership.objects.get_or_create(
            user=users[2],  # viewer
            tenant=tenants[0],  # Demo Company
            defaults={
                'role': 'viewer',
                'is_active': True,
                'is_primary': True,
                'permissions': {
                    'allowed': ['dashboard']
                }
            }
        )
        
        # Guest user - member of demo company (primary)
        Membership.objects.get_or_create(
            user=users[3],  # guest
            tenant=tenants[0],  # Demo Company
            defaults={
                'role': 'guest',
                'is_active': True,
                'is_primary': True,
                'permissions': {
                    'allowed': []
                }
            }
        )
        
        # Platform admin - member of platform tenant (primary)
        Membership.objects.get_or_create(
            user=users[4],  # platform
            tenant=tenants[1],  # Platform
            defaults={
                'role': 'admin',
                'is_active': True,
                'is_primary': True,
                'permissions': {
                    'allowed': ['admin', 'ai_monitoring', 'finance', 'support']
                }
            }
        )
        
        # AI-Ops specialist - member of AI-Ops tenant (primary)
        Membership.objects.get_or_create(
            user=users[5],  # aiops
            tenant=tenants[2],  # AI-Ops Department
            defaults={
                'role': 'admin',
                'is_active': True,
                'is_primary': True,
                'permissions': {
                    'allowed': ['ai_models', 'feedback', 'performance']
                }
            }
        )
        
        # Finance manager - member of Finance tenant (primary)
        Membership.objects.get_or_create(
            user=users[6],  # finance
            tenant=tenants[3],  # Finance Department
            defaults={
                'role': 'admin',
                'is_active': True,
                'is_primary': True,
                'permissions': {
                    'allowed': ['revenue', 'invoices', 'receipts', 'metrics']
                }
            }
        )
        
        # Also add platform admin to other tenants for cross-tenant access
        for tenant in tenants[2:]:  # AI-Ops and Finance
            Membership.objects.get_or_create(
                user=users[4],  # platform
                tenant=tenant,
                defaults={
                    'role': 'admin',
                    'is_active': True,
                    'is_primary': False,
                    'permissions': {
                        'allowed': ['admin', 'ai_monitoring', 'finance', 'support']
                    }
                }
            )

    def print_credentials(self, users):
        """Print test user credentials for easy reference."""
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS('TEST USER CREDENTIALS'))
        self.stdout.write('='*60)
        
        credentials = [
            ('admin@acurio.com', 'admin123', 'Tenant Administrator'),
            ('user@acurio.com', 'user123', 'Regular User'),
            ('viewer@acurio.com', 'viewer123', 'Viewer User'),
            ('guest@acurio.com', 'guest123', 'Guest User'),
            ('platform@acurio.com', 'platform123', 'Platform Administrator'),
            ('aiops@acurio.com', 'aiops123', 'AI-Ops Specialist'),
            ('finance@acurio.com', 'finance123', 'Finance Manager'),
        ]
        
        for email, password, role in credentials:
            self.stdout.write(f'\n{role}:')
            self.stdout.write(f'  Email: {email}')
            self.stdout.write(f'  Password: {password}')
        
        self.stdout.write('\n' + '='*60)
        self.stdout.write('ROLE ACCESS SUMMARY:')
        self.stdout.write('='*60)
        self.stdout.write('• Tenant Admin: Full access to all tenant features')
        self.stdout.write('• Regular User: Standard access to tenant features')
        self.stdout.write('• Viewer User: Read-only access to tenant features')
        self.stdout.write('• Guest User: Limited access to tenant features')
        self.stdout.write('• Platform Admin: Full system access across all tenants')
        self.stdout.write('• AI-Ops Specialist: Access to AI models and feedback')
        self.stdout.write('• Finance Manager: Access to revenue and invoice data')
        self.stdout.write('='*60)
