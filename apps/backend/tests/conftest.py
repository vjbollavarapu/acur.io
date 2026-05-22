"""
Pytest configuration and fixtures for acurio_backend tests.

Provides fixtures for tenant isolation, membership validation, and auto-stamping tests.
"""

import os
import pytest
import uuid
from decimal import Decimal
from datetime import date, datetime, timedelta
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

# Configure Django settings before importing other modules
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')

import django
django.setup()

from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from factory import Faker, SubFactory, LazyAttribute, Sequence
from factory.django import DjangoModelFactory
from faker import Faker as FakerLib

from accounts.models import Tenant, User, Membership
from reconciliation.models import Transaction, MatchResult, ReconciliationBatch
from compliance.models import TaxRule, TaxFiling, TaxCategory
from advisory.models import AdvisoryInsight, AdvisoryReport, AdvisoryTemplate
from audit_trail.models import AuditLog

User = get_user_model()
fake = FakerLib()


class TenantFactory(DjangoModelFactory):
    """Factory for creating Tenant instances."""
    
    class Meta:
        model = Tenant
    
    name = Faker('company')
    slug = Faker('slug')
    is_active = True
    created_at = Faker('date_time_this_year')
    updated_at = Faker('date_time_this_month')


class UserFactory(DjangoModelFactory):
    """Factory for creating User instances."""
    
    class Meta:
        model = User
    
    username = Faker('user_name')
    email = Faker('email')
    first_name = Faker('first_name')
    last_name = Faker('last_name')
    is_active = True
    is_staff = False
    is_superuser = False


class MembershipFactory(DjangoModelFactory):
    """Factory for creating Membership instances."""
    
    class Meta:
        model = Membership
    
    user = SubFactory(UserFactory)
    tenant = SubFactory(TenantFactory)
    role = Faker('random_element', elements=['admin', 'user', 'viewer'])
    is_active = True
    joined_at = Faker('date_time_this_year')


class TransactionFactory(DjangoModelFactory):
    """Factory for creating Transaction instances."""
    
    class Meta:
        model = Transaction
    
    source = Faker('random_element', elements=['BANK', 'INVOICE', 'RECEIPT', 'PAYROLL'])
    reference_no = Faker('bothify', text='TXN-####-????')
    amount = Faker('pydecimal', left_digits=6, right_digits=2, positive=True)
    currency = Faker('random_element', elements=['USD', 'EUR', 'GBP', 'CAD'])
    txn_date = Faker('date_this_year')
    status = Faker('random_element', elements=['unmatched', 'matched', 'review'])
    description = Faker('sentence', nb_words=6)


class TaxRuleFactory(DjangoModelFactory):
    """Factory for creating TaxRule instances."""
    
    class Meta:
        model = TaxRule
    
    country_code = Faker('country_code')
    jurisdiction = Faker('city')
    rule_name = Faker('sentence', nb_words=3)
    rate = Faker('pydecimal', left_digits=2, right_digits=4, positive=True, max_value=1)
    effective_date = Faker('date_this_year')
    expiry_date = Faker('date_this_year', before_today=False)


class TaxFilingFactory(DjangoModelFactory):
    """Factory for creating TaxFiling instances."""
    
    class Meta:
        model = TaxFiling
    
    period_start = Faker('date_this_year')
    period_end = Faker('date_this_year', before_today=False)
    liability_amount = Faker('pydecimal', left_digits=6, right_digits=2, positive=True)
    filing_status = Faker('random_element', elements=['pending', 'submitted', 'approved', 'rejected'])


class AdvisoryInsightFactory(DjangoModelFactory):
    """Factory for creating AdvisoryInsight instances."""
    
    class Meta:
        model = AdvisoryInsight
    
    category = Faker('random_element', elements=['CASHFLOW', 'TAX_OPTIMIZATION', 'FORECAST'])
    recommendation = Faker('sentence', nb_words=10)
    ai_reasoning = Faker('paragraph', nb_sentences=3)
    generated_at = Faker('date_time_this_year')


class AuditLogFactory(DjangoModelFactory):
    """Factory for creating AuditLog instances."""
    
    class Meta:
        model = AuditLog
    
    action = Faker('random_element', elements=['CREATE', 'UPDATE', 'DELETE', 'VIEW'])
    resource_type = Faker('random_element', elements=['Transaction', 'TaxRule', 'AdvisoryInsight'])
    description = Faker('sentence', nb_words=5)
    status = Faker('random_element', elements=['success', 'error', 'warning'])


@pytest.fixture
def tenant_a():
    """Create tenant A for testing."""
    return TenantFactory(
        name="Company A",
        slug="company-a",
        is_active=True
    )


@pytest.fixture
def tenant_b():
    """Create tenant B for testing."""
    return TenantFactory(
        name="Company B", 
        slug="company-b",
        is_active=True
    )


@pytest.fixture
def user_a():
    """Create user A for testing."""
    return UserFactory(
        username="user_a",
        email="user_a@example.com",
        first_name="User",
        last_name="A"
    )


@pytest.fixture
def user_b():
    """Create user B for testing."""
    return UserFactory(
        username="user_b",
        email="user_b@example.com", 
        first_name="User",
        last_name="B"
    )


@pytest.fixture
def membership_a(tenant_a, user_a):
    """Create membership for user A in tenant A."""
    return MembershipFactory(
        user=user_a,
        tenant=tenant_a,
        role="admin",
        is_active=True
    )


@pytest.fixture
def membership_b(tenant_b, user_b):
    """Create membership for user B in tenant B."""
    return MembershipFactory(
        user=user_b,
        tenant=tenant_b,
        role="admin", 
        is_active=True
    )


@pytest.fixture
def transaction_a(tenant_a):
    """Create transaction for tenant A."""
    return TransactionFactory(
        tenant_id=tenant_a.id,
        source="BANK",
        reference_no="TXN-A-001",
        amount=Decimal("1000.00"),
        currency="USD",
        txn_date=date.today(),
        status="unmatched"
    )


@pytest.fixture
def transaction_b(tenant_b):
    """Create transaction for tenant B."""
    return TransactionFactory(
        tenant_id=tenant_b.id,
        source="INVOICE",
        reference_no="TXN-B-001", 
        amount=Decimal("2000.00"),
        currency="EUR",
        txn_date=date.today(),
        status="matched"
    )


@pytest.fixture
def tax_rule_a(tenant_a):
    """Create tax rule for tenant A."""
    return TaxRuleFactory(
        tenant_id=tenant_a.id,
        country_code="US",
        jurisdiction="California",
        rule_name="Sales Tax",
        rate=Decimal("0.0875"),
        effective_date=date.today()
    )


@pytest.fixture
def tax_rule_b(tenant_b):
    """Create tax rule for tenant B."""
    return TaxRuleFactory(
        tenant_id=tenant_b.id,
        country_code="CA",
        jurisdiction="Ontario", 
        rule_name="GST",
        rate=Decimal("0.13"),
        effective_date=date.today()
    )


@pytest.fixture
def advisory_insight_a(tenant_a):
    """Create advisory insight for tenant A."""
    return AdvisoryInsightFactory(
        tenant_id=tenant_a.id,
        category="CASHFLOW",
        recommendation="Consider optimizing cash flow by reducing payment terms",
        ai_reasoning="Based on analysis of your payment patterns, reducing terms from 30 to 15 days could improve cash flow by 15%"
    )


@pytest.fixture
def advisory_insight_b(tenant_b):
    """Create advisory insight for tenant B."""
    return AdvisoryInsightFactory(
        tenant_id=tenant_b.id,
        category="TAX_OPTIMIZATION",
        recommendation="Consider tax-loss harvesting for Q4",
        ai_reasoning="Market analysis suggests potential tax benefits from strategic loss realization"
    )


@pytest.fixture
def api_client():
    """Create API client for testing."""
    return APIClient()


@pytest.fixture
def authenticated_client_a(api_client, user_a, tenant_a):
    """Create authenticated API client for user A."""
    refresh = RefreshToken.for_user(user_a)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    api_client.credentials(HTTP_X_TENANT_ID=str(tenant_a.id))
    return api_client


@pytest.fixture
def authenticated_client_b(api_client, user_b, tenant_b):
    """Create authenticated API client for user B."""
    refresh = RefreshToken.for_user(user_b)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    api_client.credentials(HTTP_X_TENANT_ID=str(tenant_b.id))
    return api_client


@pytest.fixture
def multiple_tenants():
    """Create multiple tenants for testing."""
    tenants = []
    for i in range(5):
        tenant = TenantFactory(
            name=f"Company {i+1}",
            slug=f"company-{i+1}"
        )
        tenants.append(tenant)
    return tenants


@pytest.fixture
def multiple_users():
    """Create multiple users for testing."""
    users = []
    for i in range(5):
        user = UserFactory(
            username=f"user_{i+1}",
            email=f"user_{i+1}@example.com"
        )
        users.append(user)
    return users


@pytest.fixture
def sample_transactions(tenant_a, tenant_b):
    """Create sample transactions for both tenants."""
    transactions = []
    
    # Create transactions for tenant A
    for i in range(3):
        transaction = TransactionFactory(
            tenant_id=tenant_a.id,
            reference_no=f"TXN-A-{i+1:03d}",
            amount=Decimal(f"{1000 + i * 100}.00")
        )
        transactions.append(transaction)
    
    # Create transactions for tenant B  
    for i in range(3):
        transaction = TransactionFactory(
            tenant_id=tenant_b.id,
            reference_no=f"TXN-B-{i+1:03d}",
            amount=Decimal(f"{2000 + i * 200}.00")
        )
        transactions.append(transaction)
    
    return transactions


@pytest.fixture
def mock_ai_client():
    """Mock AI client for testing."""
    from unittest.mock import Mock
    mock_client = Mock()
    mock_client.reconcile_transactions.return_value = {
        'result': 'success',
        'confidence_score': 0.95,
        'reasoning': 'High confidence match found'
    }
    mock_client.classify_tax.return_value = {
        'result': 'success', 
        'confidence_score': 0.88,
        'reasoning': 'Tax classification completed'
    }
    return mock_client


@pytest.fixture
def mock_celery_task():
    """Mock Celery task for testing."""
    from unittest.mock import Mock
    mock_task = Mock()
    mock_task.delay.return_value = Mock(id='test-task-id')
    return mock_task


@pytest.fixture
def tenant_context(tenant_a, user_a, membership_a):
    """Create complete tenant context for testing."""
    return {
        'tenant': tenant_a,
        'user': user_a, 
        'membership': membership_a
    }


@pytest.fixture
def tenant_data():
    """Create comprehensive tenant data for testing."""
    tenant = TenantFactory()
    users = [UserFactory() for _ in range(3)]
    memberships = [
        MembershipFactory(tenant=tenant, user=user, role=role)
        for user, role in zip(users, ['admin', 'user', 'viewer'])
    ]
    
    transactions = [
        TransactionFactory(tenant_id=tenant.id) for _ in range(5)
    ]
    
    tax_rules = [
        TaxRuleFactory(tenant_id=tenant.id) for _ in range(3)
    ]
    
    insights = [
        AdvisoryInsightFactory(tenant_id=tenant.id) for _ in range(2)
    ]
    
    return {
        'tenant': tenant,
        'users': users,
        'memberships': memberships,
        'transactions': transactions,
        'tax_rules': tax_rules,
        'insights': insights
    }