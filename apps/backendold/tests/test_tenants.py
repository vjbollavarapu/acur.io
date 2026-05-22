"""
Multi-tenant functionality tests for the Acurio backend.
"""
import pytest
from django.urls import reverse
from django.test import RequestFactory
from rest_framework import status
from tenants.models import Tenant
from tenants.middleware import TenantMiddleware
from tests.factories import TenantFactory, UserFactory, SuperAdminUserFactory


@pytest.mark.django_db
class TestTenantModel:
    """Test Tenant model functionality."""
    
    def test_tenant_creation(self):
        """Test tenant creation."""
        tenant = TenantFactory()
        assert tenant.name is not None
        assert tenant.slug is not None
        assert tenant.domain is not None
        assert tenant.is_active is True
    
    def test_tenant_slug_generation(self):
        """Test tenant slug is properly generated."""
        tenant = TenantFactory(name="Test Company Inc.")
        assert tenant.slug == "test-company-inc."
    
    def test_tenant_str_representation(self):
        """Test tenant string representation."""
        tenant = TenantFactory(name="Test Tenant")
        assert str(tenant) == "Test Tenant"


@pytest.mark.django_db
class TestTenantAPI:
    """Test tenant API endpoints."""
    
    def test_tenant_list(self, authenticated_client):
        """Test tenant list endpoint."""
        # Create test tenants
        TenantFactory.create_batch(3)
        
        url = reverse('tenants:tenant_list')
        response = authenticated_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) >= 3
    
    def test_tenant_detail(self, authenticated_client):
        """Test tenant detail endpoint."""
        tenant = TenantFactory()
        url = reverse('tenants:tenant_detail', kwargs={'pk': tenant.pk})
        response = authenticated_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == tenant.name
    
    def test_tenant_creation(self, authenticated_client):
        """Test tenant creation endpoint."""
        url = reverse('tenants:tenant_list')
        data = {
            'name': 'New Test Tenant',
            'domain': 'newtest.example.com',
            'is_active': True,
            'settings': {
                'theme': 'default',
                'features': ['reconciliation', 'compliance']
            }
        }
        
        response = authenticated_client.post(url, data)
        assert response.status_code == status.HTTP_201_CREATED
        assert Tenant.objects.filter(name='New Test Tenant').exists()
    
    def test_tenant_update(self, authenticated_client):
        """Test tenant update endpoint."""
        tenant = TenantFactory()
        url = reverse('tenants:tenant_detail', kwargs={'pk': tenant.pk})
        data = {
            'name': 'Updated Tenant Name',
            'is_active': False
        }
        
        response = authenticated_client.patch(url, data)
        assert response.status_code == status.HTTP_200_OK
        tenant.refresh_from_db()
        assert tenant.name == 'Updated Tenant Name'
        assert tenant.is_active is False
    
    def test_tenant_deletion(self, authenticated_client):
        """Test tenant deletion endpoint."""
        tenant = TenantFactory()
        url = reverse('tenants:tenant_detail', kwargs={'pk': tenant.pk})
        
        response = authenticated_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Tenant.objects.filter(pk=tenant.pk).exists()


@pytest.mark.django_db
class TestTenantMiddleware:
    """Test tenant middleware functionality."""
    
    def test_tenant_middleware_identification(self):
        """Test tenant identification by domain."""
        tenant = TenantFactory(domain='test.example.com')
        factory = RequestFactory()
        
        # Create a request with the tenant domain
        request = factory.get('/', HTTP_HOST='test.example.com')
        
        # Initialize middleware
        middleware = TenantMiddleware(lambda req: None)
        
        # Process request
        middleware(request)
        
        # Check if tenant is set
        assert hasattr(request, 'tenant')
        assert request.tenant == tenant
    
    def test_tenant_middleware_default_tenant(self):
        """Test middleware with unknown domain."""
        factory = RequestFactory()
        request = factory.get('/', HTTP_HOST='unknown.example.com')
        
        middleware = TenantMiddleware(lambda req: None)
        middleware(request)
        
        # Should not have a tenant for unknown domain
        assert not hasattr(request, 'tenant') or request.tenant is None
    
    def test_tenant_middleware_subdomain(self):
        """Test tenant identification with subdomain."""
        tenant = TenantFactory(domain='tenant.example.com')
        factory = RequestFactory()
        
        request = factory.get('/', HTTP_HOST='tenant.example.com')
        middleware = TenantMiddleware(lambda req: None)
        middleware(request)
        
        assert hasattr(request, 'tenant')
        assert request.tenant == tenant


@pytest.mark.django_db
class TestTenantIsolation:
    """Test tenant data isolation."""
    
    def test_tenant_user_isolation(self, authenticated_client):
        """Test that users are properly isolated by tenant."""
        # Create two tenants
        tenant1 = TenantFactory(name="Tenant 1")
        tenant2 = TenantFactory(name="Tenant 2")
        
        # Create users for each tenant
        user1 = UserFactory(tenant=tenant1)
        user2 = UserFactory(tenant=tenant2)
        
        # Test that users are properly associated with their tenants
        assert user1.tenant == tenant1
        assert user2.tenant == tenant2
        assert user1.tenant != user2.tenant
    
    def test_tenant_data_filtering(self):
        """Test that tenant data is properly filtered."""
        # Create tenants and associated data
        tenant1 = TenantFactory()
        tenant2 = TenantFactory()
        
        # This would test that when querying data, only tenant-specific data is returned
        # The actual implementation would depend on your base models and filtering logic
        pass


@pytest.mark.django_db
class TestTenantSettings:
    """Test tenant settings functionality."""
    
    def test_tenant_default_settings(self):
        """Test tenant default settings."""
        tenant = TenantFactory()
        assert tenant.settings is not None
        assert 'theme' in tenant.settings
        assert 'features' in tenant.settings
    
    def test_tenant_custom_settings(self):
        """Test tenant custom settings."""
        custom_settings = {
            'theme': 'dark',
            'logo': 'custom-logo.png',
            'features': ['reconciliation', 'compliance', 'reporting'],
            'custom_field': 'custom_value'
        }
        
        tenant = TenantFactory(settings=custom_settings)
        assert tenant.settings['theme'] == 'dark'
        assert tenant.settings['custom_field'] == 'custom_value'
    
    def test_tenant_settings_update(self, authenticated_client):
        """Test tenant settings update."""
        tenant = TenantFactory()
        url = reverse('tenants:tenant_detail', kwargs={'pk': tenant.pk})
        
        new_settings = {
            'theme': 'dark',
            'features': ['reconciliation', 'compliance']
        }
        
        data = {'settings': new_settings}
        response = authenticated_client.patch(url, data)
        
        assert response.status_code == status.HTTP_200_OK
        tenant.refresh_from_db()
        assert tenant.settings['theme'] == 'dark'
        assert tenant.settings['features'] == ['reconciliation', 'compliance']


@pytest.mark.django_db
class TestTenantPermissions:
    """Test tenant-specific permissions."""
    
    def test_tenant_admin_permissions(self, authenticated_client):
        """Test tenant admin permissions."""
        # This would test that tenant admins can only access their tenant's data
        pass
    
    def test_cross_tenant_access_denied(self, authenticated_client):
        """Test that cross-tenant access is denied."""
        # Create two tenants
        tenant1 = TenantFactory()
        tenant2 = TenantFactory()
        
        # Create user for tenant1
        user = UserFactory(tenant=tenant1)
        
        # Try to access tenant2 data with tenant1 user
        # This should be denied based on your permission implementation
        pass
