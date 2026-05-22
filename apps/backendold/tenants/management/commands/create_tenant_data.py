from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from tenants.models import Tenant, TenantUser

User = get_user_model()


class Command(BaseCommand):
    help = 'Create initial tenant data for the application'

    def handle(self, *args, **options):
        self.stdout.write('Creating initial tenant data...')
        
        # Create SuperAdmin user if it doesn't exist
        superadmin, created = User.objects.get_or_create(
            email='superadmin@acurio.com',
            defaults={
                'username': 'superadmin',
                'first_name': 'Super',
                'last_name': 'Admin',
                'role': 'superadmin',
                'is_staff': True,
                'is_superuser': True,
                'is_active': True
            }
        )
        
        if created:
            superadmin.set_password('admin123')
            superadmin.save()
            self.stdout.write('Created SuperAdmin user: superadmin@acurio.com / admin123')
        else:
            self.stdout.write('SuperAdmin user already exists')
        
        # Create Partner tenant
        partner_tenant, created = Tenant.objects.get_or_create(
            name='Demo Partner',
            defaults={
                'type': 'partner',
                'email': 'partner@acurio.com',
                'subscription_plan': 'enterprise',
                'status': 'active',
                'max_users': 100,
                'max_data_volume': 100000000000,  # 100GB
            }
        )
        
        if created:
            self.stdout.write(f'Created Partner tenant: {partner_tenant.name}')
        else:
            self.stdout.write(f'Partner tenant already exists: {partner_tenant.name}')
        
        # Create PartnerAdmin user
        partner_admin, created = User.objects.get_or_create(
            email='partneradmin@acurio.com',
            defaults={
                'username': 'partneradmin',
                'first_name': 'Partner',
                'last_name': 'Admin',
                'role': 'partneradmin',
                'tenant': partner_tenant,
                'is_active': True
            }
        )
        
        if created:
            partner_admin.set_password('admin123')
            partner_admin.save()
            self.stdout.write('Created PartnerAdmin user: partneradmin@acurio.com / admin123')
        else:
            self.stdout.write('PartnerAdmin user already exists')
        
        # Create TenantUser relationship for PartnerAdmin
        TenantUser.objects.get_or_create(
            tenant=partner_tenant,
            user=partner_admin,
            defaults={'role': 'partneradmin'}
        )
        
        # Create Firm tenant under Partner
        firm_tenant, created = Tenant.objects.get_or_create(
            name='Demo Firm',
            defaults={
                'type': 'firm',
                'parent_tenant': partner_tenant,
                'email': 'firm@acurio.com',
                'subscription_plan': 'professional',
                'status': 'active',
                'max_users': 50,
                'max_data_volume': 50000000000,  # 50GB
            }
        )
        
        if created:
            self.stdout.write(f'Created Firm tenant: {firm_tenant.name}')
        else:
            self.stdout.write(f'Firm tenant already exists: {firm_tenant.name}')
        
        # Create FirmAdmin user
        firm_admin, created = User.objects.get_or_create(
            email='firmadmin@acurio.com',
            defaults={
                'username': 'firmadmin',
                'first_name': 'Firm',
                'last_name': 'Admin',
                'role': 'firmadmin',
                'tenant': firm_tenant,
                'is_active': True
            }
        )
        
        if created:
            firm_admin.set_password('admin123')
            firm_admin.save()
            self.stdout.write('Created FirmAdmin user: firmadmin@acurio.com / admin123')
        else:
            self.stdout.write('FirmAdmin user already exists')
        
        # Create TenantUser relationship for FirmAdmin
        TenantUser.objects.get_or_create(
            tenant=firm_tenant,
            user=firm_admin,
            defaults={'role': 'firmadmin'}
        )
        
        # Create Client tenant under Firm
        client_tenant, created = Tenant.objects.get_or_create(
            name='Demo Client',
            defaults={
                'type': 'client',
                'parent_tenant': firm_tenant,
                'email': 'client@acurio.com',
                'subscription_plan': 'basic',
                'status': 'active',
                'max_users': 10,
                'max_data_volume': 10000000000,  # 10GB
            }
        )
        
        if created:
            self.stdout.write(f'Created Client tenant: {client_tenant.name}')
        else:
            self.stdout.write(f'Client tenant already exists: {client_tenant.name}')
        
        # Create ClientUser
        client_user, created = User.objects.get_or_create(
            email='clientuser@acurio.com',
            defaults={
                'username': 'clientuser',
                'first_name': 'Client',
                'last_name': 'User',
                'role': 'clientuser',
                'tenant': client_tenant,
                'is_active': True
            }
        )
        
        if created:
            client_user.set_password('admin123')
            client_user.save()
            self.stdout.write('Created ClientUser: clientuser@acurio.com / admin123')
        else:
            self.stdout.write('ClientUser already exists')
        
        # Create TenantUser relationship for ClientUser
        TenantUser.objects.get_or_create(
            tenant=client_tenant,
            user=client_user,
            defaults={'role': 'clientuser'}
        )
        
        self.stdout.write(
            self.style.SUCCESS('Initial tenant data created successfully!')
        )
        
        # Display tenant hierarchy
        self.stdout.write('\nTenant Hierarchy:')
        self.stdout.write(f'├── {partner_tenant.name} (Partner)')
        self.stdout.write(f'    └── {firm_tenant.name} (Firm)')
        self.stdout.write(f'        └── {client_tenant.name} (Client)')
        
        self.stdout.write('\nTest Users:')
        self.stdout.write('SuperAdmin: superadmin@acurio.com / admin123')
        self.stdout.write('PartnerAdmin: partneradmin@acurio.com / admin123')
        self.stdout.write('FirmAdmin: firmadmin@acurio.com / admin123')
        self.stdout.write('ClientUser: clientuser@acurio.com / admin123')
