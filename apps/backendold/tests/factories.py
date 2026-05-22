"""
Factory classes for creating test data using factory_boy.
"""
import factory
from django.contrib.auth import get_user_model
from faker import Faker
from tenants.models import Tenant
from users.models import UserRole
from waitlist.models import WaitlistEntry
from reconciliation.models import Transaction, TransactionImport
from compliance.models import TaxJurisdiction, TaxRule, TaxReport
from integrations.models import Connector, ConnectorConfig
from reporting.models import Report, ReportTemplate

User = get_user_model()
fake = Faker()


class TenantFactory(factory.django.DjangoModelFactory):
    """Factory for creating Tenant instances."""
    
    class Meta:
        model = Tenant
    
    name = factory.Sequence(lambda n: f"Test Tenant {n}")
    slug = factory.LazyAttribute(lambda obj: obj.name.lower().replace(' ', '-'))
    domain = factory.LazyAttribute(lambda obj: f"{obj.slug}.example.com")
    is_active = True
    settings = factory.Dict({
        'theme': 'default',
        'logo': None,
        'features': ['reconciliation', 'compliance', 'reporting']
    })


class UserFactory(factory.django.DjangoModelFactory):
    """Factory for creating User instances."""
    
    class Meta:
        model = User
    
    email = factory.Sequence(lambda n: f"user{n}@test.com")
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    password = factory.PostGenerationMethodCall('set_password', 'testpass123')
    is_active = True
    role = UserRole.CLIENT_USER
    tenant = factory.SubFactory(TenantFactory)


class SuperAdminUserFactory(UserFactory):
    """Factory for creating super admin users."""
    is_staff = True
    is_superuser = True
    role = None


class PartnerAdminUserFactory(UserFactory):
    """Factory for creating partner admin users."""
    role = UserRole.PARTNER_ADMIN


class FirmAdminUserFactory(UserFactory):
    """Factory for creating firm admin users."""
    role = UserRole.FIRM_ADMIN


class ClientUserFactory(UserFactory):
    """Factory for creating client users."""
    role = UserRole.CLIENT_USER


class WaitlistEntryFactory(factory.django.DjangoModelFactory):
    """Factory for creating WaitlistEntry instances."""
    
    class Meta:
        model = WaitlistEntry
    
    email = factory.Faker('email')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    company = factory.Faker('company')
    status = 'pending'
    source = 'website'


class TransactionFactory(factory.django.DjangoModelFactory):
    """Factory for creating Transaction instances."""
    
    class Meta:
        model = Transaction
    
    tenant = factory.SubFactory(TenantFactory)
    transaction_id = factory.Faker('uuid4')
    amount = factory.Faker('pydecimal', left_digits=8, right_digits=2, positive=True)
    currency = 'USD'
    description = factory.Faker('sentence', nb_words=6)
    transaction_date = factory.Faker('date_this_year')
    account_number = factory.Faker('numerify', text='####-####-####-####')
    status = 'pending'


class TransactionImportFactory(factory.django.DjangoModelFactory):
    """Factory for creating TransactionImport instances."""
    
    class Meta:
        model = TransactionImport
    
    tenant = factory.SubFactory(TenantFactory)
    filename = factory.Faker('file_name', extension='csv')
    file_type = 'csv'
    status = 'pending'
    total_records = factory.Faker('random_int', min=10, max=1000)
    processed_records = 0


class TaxJurisdictionFactory(factory.django.DjangoModelFactory):
    """Factory for creating TaxJurisdiction instances."""
    
    class Meta:
        model = TaxJurisdiction
    
    name = factory.Faker('country')
    code = factory.Faker('country_code')
    is_active = True


class TaxRuleFactory(factory.django.DjangoModelFactory):
    """Factory for creating TaxRule instances."""
    
    class Meta:
        model = TaxRule
    
    tenant = factory.SubFactory(TenantFactory)
    jurisdiction = factory.SubFactory(TaxJurisdictionFactory)
    name = factory.Faker('sentence', nb_words=3)
    rate = factory.Faker('pydecimal', left_digits=1, right_digits=4, positive=True, max_value=1)
    is_active = True


class TaxReportFactory(factory.django.DjangoModelFactory):
    """Factory for creating TaxReport instances."""
    
    class Meta:
        model = TaxReport
    
    tenant = factory.SubFactory(TenantFactory)
    jurisdiction = factory.SubFactory(TaxJurisdictionFactory)
    report_type = 'monthly'
    period_start = factory.Faker('date_this_year')
    period_end = factory.Faker('date_this_year')
    status = 'draft'


class ConnectorFactory(factory.django.DjangoModelFactory):
    """Factory for creating Connector instances."""
    
    class Meta:
        model = Connector
    
    name = factory.Faker('company')
    connector_type = factory.Iterator(['erp', 'bank', 'api'])
    is_active = True
    description = factory.Faker('sentence', nb_words=10)


class ConnectorConfigFactory(factory.django.DjangoModelFactory):
    """Factory for creating ConnectorConfig instances."""
    
    class Meta:
        model = ConnectorConfig
    
    tenant = factory.SubFactory(TenantFactory)
    connector = factory.SubFactory(ConnectorFactory)
    name = factory.Faker('company')
    is_active = True
    config = factory.Dict({
        'api_key': 'test_api_key',
        'base_url': 'https://api.example.com',
        'version': 'v1'
    })


class ReportTemplateFactory(factory.django.DjangoModelFactory):
    """Factory for creating ReportTemplate instances."""
    
    class Meta:
        model = ReportTemplate
    
    tenant = factory.SubFactory(TenantFactory)
    name = factory.Faker('sentence', nb_words=3)
    description = factory.Faker('sentence', nb_words=10)
    template_type = factory.Iterator(['compliance', 'reconciliation', 'financial'])
    is_active = True
    config = factory.Dict({
        'format': 'pdf',
        'sections': ['summary', 'details', 'charts']
    })


class ReportFactory(factory.django.DjangoModelFactory):
    """Factory for creating Report instances."""
    
    class Meta:
        model = Report
    
    tenant = factory.SubFactory(TenantFactory)
    template = factory.SubFactory(ReportTemplateFactory)
    name = factory.Faker('sentence', nb_words=4)
    status = 'pending'
    generated_by = factory.SubFactory(UserFactory)
