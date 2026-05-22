"""
Pytest configuration and fixtures for the Acurio backend tests.
"""
import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.db import transaction
from django.core.management import call_command
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from tenants.models import Tenant
from users.models import UserRole

User = get_user_model()


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    """Set up the database for the entire test session."""
    with django_db_blocker.unblock():
        call_command('migrate', verbosity=0, interactive=False)


@pytest.fixture
def api_client():
    """Provide an API client for testing."""
    return APIClient()


@pytest.fixture
def super_admin_user():
    """Create a super admin user for testing."""
    user = User.objects.create_user(
        email='superadmin@test.com',
        password='testpass123',
        first_name='Super',
        last_name='Admin',
        is_staff=True,
        is_superuser=True
    )
    return user


@pytest.fixture
def partner_admin_user():
    """Create a partner admin user for testing."""
    user = User.objects.create_user(
        email='partner@test.com',
        password='testpass123',
        first_name='Partner',
        last_name='Admin',
        role=UserRole.PARTNER_ADMIN
    )
    return user


@pytest.fixture
def firm_admin_user():
    """Create a firm admin user for testing."""
    user = User.objects.create_user(
        email='firm@test.com',
        password='testpass123',
        first_name='Firm',
        last_name='Admin',
        role=UserRole.FIRM_ADMIN
    )
    return user


@pytest.fixture
def client_user():
    """Create a client user for testing."""
    user = User.objects.create_user(
        email='client@test.com',
        password='testpass123',
        first_name='Client',
        last_name='User',
        role=UserRole.CLIENT_USER
    )
    return user


@pytest.fixture
def test_tenant():
    """Create a test tenant."""
    tenant = Tenant.objects.create(
        name='Test Tenant',
        slug='test-tenant',
        domain='test.example.com',
        is_active=True
    )
    return tenant


@pytest.fixture
def authenticated_client(api_client, super_admin_user):
    """Provide an authenticated API client."""
    refresh = RefreshToken.for_user(super_admin_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def partner_authenticated_client(api_client, partner_admin_user):
    """Provide a partner admin authenticated API client."""
    refresh = RefreshToken.for_user(partner_admin_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def firm_authenticated_client(api_client, firm_admin_user):
    """Provide a firm admin authenticated API client."""
    refresh = RefreshToken.for_user(firm_admin_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def client_authenticated_client(api_client, client_user):
    """Provide a client user authenticated API client."""
    refresh = RefreshToken.for_user(client_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def db_transaction(request):
    """Provide database transaction rollback for each test."""
    transaction.set_autocommit(False)
    yield
    transaction.rollback()
    transaction.set_autocommit(True)


# Markers for different test types
pytestmark = [
    pytest.mark.django_db,
]
