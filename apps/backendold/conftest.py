import pytest
import os
import django
from django.conf import settings
from django.test.utils import get_runner
from django.core.management import call_command
from django.contrib.auth import get_user_model
from decimal import Decimal
import tempfile
import shutil

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

User = get_user_model()


@pytest.fixture(scope='session')
def django_db_setup(django_db_setup, django_db_blocker):
    """Setup database for testing."""
    with django_db_blocker.unblock():
        call_command('migrate', verbosity=0, interactive=False)


@pytest.fixture
def user():
    """Create a test user."""
    return User.objects.create_user(
        email='test@example.com',
        password='testpass123',
        first_name='Test',
        last_name='User'
    )


@pytest.fixture
def admin_user():
    """Create an admin user."""
    return User.objects.create_superuser(
        email='admin@example.com',
        password='adminpass123',
        first_name='Admin',
        last_name='User'
    )


@pytest.fixture
def tenant(user):
    """Create a test tenant."""
    from tenants.models import Tenant
    return Tenant.objects.create(
        name='Test Tenant',
        created_by=user,
        is_active=True
    )


@pytest.fixture
def subscription_plan():
    """Create a test subscription plan."""
    from admin_management.models import SubscriptionPlan
    return SubscriptionPlan.objects.create(
        name='Test Plan',
        plan_type='basic',
        description='Test subscription plan',
        monthly_price=Decimal('29.99'),
        yearly_price=Decimal('299.99'),
        max_clients=1,
        max_users_per_client=5,
        max_ai_runs_per_month=100,
        max_reports_per_month=50,
        max_transactions_per_month=1000,
        features=['Basic reconciliation', 'Standard reporting'],
        is_active=True
    )


@pytest.fixture
def tenant_subscription(tenant, subscription_plan):
    """Create a test tenant subscription."""
    from admin_management.models import TenantSubscription
    from django.utils import timezone
    from datetime import timedelta
    
    now = timezone.now()
    return TenantSubscription.objects.create(
        tenant=tenant,
        plan=subscription_plan,
        status='active',
        billing_cycle='monthly',
        amount=Decimal('29.99'),
        currency='USD',
        current_period_start=now,
        current_period_end=now + timedelta(days=30)
    )


@pytest.fixture
def temp_file():
    """Create a temporary file for testing."""
    temp_file = tempfile.NamedTemporaryFile(delete=False)
    temp_file.close()
    yield temp_file.name
    os.unlink(temp_file.name)


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


@pytest.fixture
def sample_csv_data():
    """Sample CSV data for testing."""
    return """Date,Description,Amount,Account,Category
2024-01-01,Test Transaction 1,100.00,Checking,Income
2024-01-02,Test Transaction 2,-50.00,Checking,Expense
2024-01-03,Test Transaction 3,25.50,Savings,Income"""


@pytest.fixture
def sample_excel_data():
    """Sample Excel data for testing."""
    import pandas as pd
    from io import BytesIO
    
    data = {
        'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
        'Description': ['Test Transaction 1', 'Test Transaction 2', 'Test Transaction 3'],
        'Amount': [100.00, -50.00, 25.50],
        'Account': ['Checking', 'Checking', 'Savings'],
        'Category': ['Income', 'Expense', 'Income']
    }
    
    df = pd.DataFrame(data)
    buffer = BytesIO()
    df.to_excel(buffer, index=False)
    buffer.seek(0)
    return buffer.getvalue()


@pytest.fixture
def sample_reconciliation_data():
    """Sample reconciliation data for testing."""
    return {
        'bank_transactions': [
            {'date': '2024-01-01', 'description': 'Test Payment', 'amount': 100.00, 'reference': 'TXN001'},
            {'date': '2024-01-02', 'description': 'Test Expense', 'amount': -50.00, 'reference': 'TXN002'},
            {'date': '2024-01-03', 'description': 'Test Income', 'amount': 25.50, 'reference': 'TXN003'},
        ],
        'system_transactions': [
            {'date': '2024-01-01', 'description': 'Test Payment', 'amount': 100.00, 'reference': 'SYS001'},
            {'date': '2024-01-02', 'description': 'Test Expense', 'amount': -50.00, 'reference': 'SYS002'},
            {'date': '2024-01-04', 'description': 'Test New', 'amount': 75.00, 'reference': 'SYS003'},
        ]
    }


@pytest.fixture
def sample_compliance_data():
    """Sample compliance data for testing."""
    return {
        'transactions': [
            {
                'date': '2024-01-01',
                'amount': 1000.00,
                'tax_amount': 100.00,
                'tax_code': 'VAT',
                'supplier': 'Test Supplier',
                'invoice_number': 'INV001'
            },
            {
                'date': '2024-01-02',
                'amount': 500.00,
                'tax_amount': 0.00,
                'tax_code': 'EXEMPT',
                'supplier': 'Test Supplier 2',
                'invoice_number': 'INV002'
            }
        ],
        'rules': [
            {
                'name': 'VAT Threshold',
                'condition': 'amount > 100',
                'action': 'require_tax',
                'severity': 'error'
            },
            {
                'name': 'Missing Invoice',
                'condition': 'invoice_number is None',
                'action': 'flag_missing',
                'severity': 'warning'
            }
        ]
    }


@pytest.fixture
def mock_stripe():
    """Mock Stripe API responses."""
    import responses
    
    with responses.RequestsMock() as rsps:
        # Mock Stripe customer creation
        rsps.add(
            responses.POST,
            'https://api.stripe.com/v1/customers',
            json={
                'id': 'cus_test123',
                'email': 'test@example.com',
                'name': 'Test Customer'
            },
            status=200
        )
        
        # Mock Stripe subscription creation
        rsps.add(
            responses.POST,
            'https://api.stripe.com/v1/subscriptions',
            json={
                'id': 'sub_test123',
                'status': 'active',
                'current_period_start': 1640995200,
                'current_period_end': 1643673600,
                'items': {
                    'data': [{
                        'price': {
                            'unit_amount': 2999
                        }
                    }]
                }
            },
            status=200
        )
        
        yield rsps


@pytest.fixture
def mock_openai():
    """Mock OpenAI API responses."""
    import responses
    
    with responses.RequestsMock() as rsps:
        rsps.add(
            responses.POST,
            'https://api.openai.com/v1/chat/completions',
            json={
                'choices': [{
                    'message': {
                        'content': 'Test AI response'
                    }
                }]
            },
            status=200
        )
        
        yield rsps


@pytest.fixture(autouse=True)
def enable_db_access_for_all_tests(db):
    """Enable database access for all tests."""
    pass


@pytest.fixture
def api_client():
    """Create an API client for testing."""
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def authenticated_client(api_client, user):
    """Create an authenticated API client."""
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def admin_client(api_client, admin_user):
    """Create an authenticated admin API client."""
    api_client.force_authenticate(user=admin_user)
    return api_client
