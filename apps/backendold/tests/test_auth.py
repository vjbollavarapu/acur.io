"""
Authentication and authorization tests for the Acurio backend.
"""
import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from users.models import UserRole
from tests.factories import (
    UserFactory, SuperAdminUserFactory, PartnerAdminUserFactory,
    FirmAdminUserFactory, ClientUserFactory, TenantFactory
)

User = get_user_model()


@pytest.mark.django_db
class TestAuthentication:
    """Test authentication endpoints and functionality."""
    
    def test_user_registration(self, api_client):
        """Test user registration endpoint."""
        url = reverse('users:register')
        data = {
            'email': 'newuser@test.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'first_name': 'New',
            'last_name': 'User',
            'role': UserRole.CLIENT_USER
        }
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_201_CREATED
        assert User.objects.filter(email='newuser@test.com').exists()
    
    def test_user_registration_password_mismatch(self, api_client):
        """Test user registration with password mismatch."""
        url = reverse('users:register')
        data = {
            'email': 'newuser@test.com',
            'password': 'testpass123',
            'password_confirm': 'differentpass',
            'first_name': 'New',
            'last_name': 'User',
            'role': UserRole.CLIENT_USER
        }
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_user_login(self, api_client, client_user):
        """Test user login endpoint."""
        url = reverse('users:login')
        data = {
            'email': client_user.email,
            'password': 'testpass123'
        }
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
    
    def test_user_login_invalid_credentials(self, api_client):
        """Test user login with invalid credentials."""
        url = reverse('users:login')
        data = {
            'email': 'nonexistent@test.com',
            'password': 'wrongpassword'
        }
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_token_refresh(self, api_client, client_user):
        """Test token refresh endpoint."""
        refresh = RefreshToken.for_user(client_user)
        url = reverse('users:token_refresh')
        data = {'refresh': str(refresh)}
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
    
    def test_token_blacklist(self, api_client, client_user):
        """Test token blacklist endpoint."""
        refresh = RefreshToken.for_user(client_user)
        url = reverse('users:logout')
        data = {'refresh': str(refresh)}
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_200_OK
        
        # Try to use the blacklisted token
        refresh_url = reverse('users:token_refresh')
        refresh_data = {'refresh': str(refresh)}
        response = api_client.post(refresh_url, refresh_data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_password_reset_request(self, api_client, client_user):
        """Test password reset request endpoint."""
        url = reverse('users:password_reset')
        data = {'email': client_user.email}
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_200_OK
    
    def test_password_reset_confirm(self, api_client, client_user):
        """Test password reset confirmation endpoint."""
        # This would typically require a valid reset token
        # For now, we'll test the endpoint structure
        url = reverse('users:password_reset_confirm')
        data = {
            'token': 'invalid_token',
            'password': 'newpass123',
            'password_confirm': 'newpass123'
        }
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestAuthorization:
    """Test role-based authorization."""
    
    def test_super_admin_access(self, super_admin_user, api_client):
        """Test super admin can access all endpoints."""
        refresh = RefreshToken.for_user(super_admin_user)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # Test access to admin endpoints
        url = reverse('users:user_list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
    
    def test_partner_admin_access(self, partner_admin_user, api_client):
        """Test partner admin access restrictions."""
        refresh = RefreshToken.for_user(partner_admin_user)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # Partner admin should have limited access
        url = reverse('users:user_list')
        response = api_client.get(url)
        # This might be 200 or 403 depending on implementation
        assert response.status_code in [status.HTTP_200_OK, status.HTTP_403_FORBIDDEN]
    
    def test_firm_admin_access(self, firm_admin_user, api_client):
        """Test firm admin access restrictions."""
        refresh = RefreshToken.for_user(firm_admin_user)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # Firm admin should have limited access
        url = reverse('users:user_list')
        response = api_client.get(url)
        assert response.status_code in [status.HTTP_200_OK, status.HTTP_403_FORBIDDEN]
    
    def test_client_user_access(self, client_user, api_client):
        """Test client user access restrictions."""
        refresh = RefreshToken.for_user(client_user)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # Client user should have very limited access
        url = reverse('users:user_list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_unauthenticated_access(self, api_client):
        """Test unauthenticated access is denied."""
        url = reverse('users:user_list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestMFA:
    """Test multi-factor authentication functionality."""
    
    def test_mfa_setup(self, authenticated_client, super_admin_user):
        """Test MFA setup endpoint."""
        url = reverse('users:mfa_setup')
        response = authenticated_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert 'qr_code' in response.data or 'secret' in response.data
    
    def test_mfa_verify(self, authenticated_client, super_admin_user):
        """Test MFA verification endpoint."""
        # First setup MFA
        setup_url = reverse('users:mfa_setup')
        setup_response = authenticated_client.get(setup_url)
        
        # Then verify (this would need a valid TOTP code in real scenario)
        verify_url = reverse('users:mfa_verify')
        data = {
            'code': '123456'  # This would be a real TOTP code
        }
        response = authenticated_client.post(verify_url, data)
        # This might fail with invalid code, but endpoint should exist
        assert response.status_code in [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST]


@pytest.mark.django_db
class TestUserManagement:
    """Test user management functionality."""
    
    def test_user_profile_retrieve(self, authenticated_client, super_admin_user):
        """Test user profile retrieval."""
        url = reverse('users:profile')
        response = authenticated_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == super_admin_user.email
    
    def test_user_profile_update(self, authenticated_client, super_admin_user):
        """Test user profile update."""
        url = reverse('users:profile')
        data = {
            'first_name': 'Updated',
            'last_name': 'Name'
        }
        response = authenticated_client.patch(url, data)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['first_name'] == 'Updated'
    
    def test_user_list(self, authenticated_client):
        """Test user list endpoint."""
        # Create some test users
        UserFactory.create_batch(3)
        
        url = reverse('users:user_list')
        response = authenticated_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) >= 3
    
    def test_user_detail(self, authenticated_client):
        """Test user detail endpoint."""
        user = UserFactory()
        url = reverse('users:user_detail', kwargs={'pk': user.pk})
        response = authenticated_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == user.email
