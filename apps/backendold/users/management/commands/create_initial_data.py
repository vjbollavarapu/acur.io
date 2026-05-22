from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from users.models import Role
from tenants.models import Tenant

User = get_user_model()


class Command(BaseCommand):
    help = 'Create initial data for the application'

    def handle(self, *args, **options):
        self.stdout.write('Creating initial data...')
        
        # Create roles
        roles_data = [
            {
                'name': 'admin',
                'description': 'System Administrator with full access',
                'permissions': ['*']
            },
            {
                'name': 'manager',
                'description': 'Manager with administrative privileges',
                'permissions': ['users.view', 'users.edit', 'tenants.view', 'tenants.edit']
            },
            {
                'name': 'analyst',
                'description': 'Data Analyst with read and analysis permissions',
                'permissions': ['data.view', 'reports.view', 'reports.create']
            },
            {
                'name': 'viewer',
                'description': 'Viewer with read-only access',
                'permissions': ['data.view']
            },
            {
                'name': 'auditor',
                'description': 'Auditor with compliance and audit permissions',
                'permissions': ['compliance.view', 'audit.view', 'reports.view']
            }
        ]
        
        for role_data in roles_data:
            role, created = Role.objects.get_or_create(
                name=role_data['name'],
                defaults=role_data
            )
            if created:
                self.stdout.write(f'Created role: {role.name}')
            else:
                self.stdout.write(f'Role already exists: {role.name}')
        
        # Create superuser if it doesn't exist
        if not User.objects.filter(is_superuser=True).exists():
            self.stdout.write('Creating superuser...')
            User.objects.create_superuser(
                username='admin',
                email='admin@acurio.com',
                password='admin123',
                first_name='Admin',
                last_name='User'
            )
            self.stdout.write('Superuser created: admin@acurio.com / admin123')
        
        # Create demo tenant
        demo_tenant, created = Tenant.objects.get_or_create(
            name='Demo Company',
            defaults={
                'slug': 'demo-company',
                'description': 'Demo tenant for testing',
                'email': 'demo@acurio.com',
                'subscription_plan': 'premium',
                'max_users': 50,
                'max_data_volume': 10000000000,  # 10GB
                'status': 'active'
            }
        )
        
        if created:
            self.stdout.write(f'Created demo tenant: {demo_tenant.name}')
        else:
            self.stdout.write(f'Demo tenant already exists: {demo_tenant.name}')
        
        self.stdout.write(
            self.style.SUCCESS('Initial data created successfully!')
        )
