"""
Authentication tests for the Acurio backend.

Tests login, registration, token refresh, and authentication flows.
"""

import pytest
import json
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.models import User, Tenant, Membership
from accounts.serializers import LoginSerializer

User = get_user_model()


class AuthenticationTestCase(TestCase):
    """Test authentication functionality."""
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
        self.tenant = Tenant.objects.create(
            name='Test Company',
            slug='test-company',
            email='company@example.com'
        )
        self.membership = Membership.objects.create(
            user=self.user,
            tenant=self.tenant,
            role='admin',
            is_active=True,
            is_primary=True
        )
    
    def test_login_with_email(self):
        """Test login using email."""
        url = reverse('token_obtain_pair')
        data = {
            'email': 'test@example.com',
            'password': 'testpass123'
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertIn('user', response.data)
        self.assertEqual(response.data['user']['email'], 'test@example.com')
        self.assertEqual(response.data['user']['tenant_id'], str(self.tenant.id))
    
    def test_login_with_username(self):
        """Test login using username."""
        url = reverse('token_obtain_pair')
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertIn('user', response.data)
        self.assertEqual(response.data['user']['username'], 'testuser')
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials."""
        url = reverse('token_obtain_pair')
        data = {
            'email': 'test@example.com',
            'password': 'wrongpassword'
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)
    
    def test_login_missing_fields(self):
        """Test login with missing fields."""
        url = reverse('token_obtain_pair')
        data = {'password': 'testpass123'}
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_token_refresh(self):
        """Test token refresh."""
        refresh = RefreshToken.for_user(self.user)
        url = reverse('token_refresh')
        data = {'refresh': str(refresh)}
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
    
    def test_authenticated_request(self):
        """Test authenticated API request."""
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        url = reverse('user-me')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], 'test@example.com')
    
    def test_tenant_context_required(self):
        """Test that tenant context is required for protected endpoints."""
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        url = reverse('transaction-list')
        response = self.client.get(url)
        
        # Should require tenant context
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_tenant_filtered_request(self):
        """Test request with tenant context."""
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_TENANT_ID=str(self.tenant.id)
        )
        
        url = reverse('transaction-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class UserRegistrationTestCase(TestCase):
    """Test user registration functionality."""
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
    
    def test_user_registration(self):
        """Test user registration."""
        url = reverse('user-register')
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'newpass123',
            'password_confirm': 'newpass123',
            'first_name': 'New',
            'last_name': 'User'
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('user', response.data)
        self.assertIn('tokens', response.data)
        self.assertTrue(User.objects.filter(email='newuser@example.com').exists())
    
    def test_registration_password_mismatch(self):
        """Test registration with password mismatch."""
        url = reverse('user-register')
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'newpass123',
            'password_confirm': 'differentpass',
            'first_name': 'New',
            'last_name': 'User'
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)
    
    def test_registration_duplicate_email(self):
        """Test registration with duplicate email."""
        User.objects.create_user(
            username='existing',
            email='existing@example.com',
            password='pass123'
        )
        
        url = reverse('user-register')
        data = {
            'username': 'newuser',
            'email': 'existing@example.com',
            'password': 'newpass123',
            'password_confirm': 'newpass123',
            'first_name': 'New',
            'last_name': 'User'
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)


@pytest.mark.django_db
class LoginSerializerTestCase:
    """Test LoginSerializer functionality."""
    
    def test_validate_with_email(self):
        """Test serializer validation with email."""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        serializer = LoginSerializer(data={
            'email': 'test@example.com',
            'password': 'testpass123'
        })
        
        assert serializer.is_valid()
        assert serializer.validated_data['user'] == user
    
    def test_validate_with_username(self):
        """Test serializer validation with username."""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        serializer = LoginSerializer(data={
            'username': 'testuser',
            'password': 'testpass123'
        })
        
        assert serializer.is_valid()
        assert serializer.validated_data['user'] == user
    
    def test_validate_invalid_credentials(self):
        """Test serializer validation with invalid credentials."""
        User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        serializer = LoginSerializer(data={
            'email': 'test@example.com',
            'password': 'wrongpassword'
        })
        
        assert not serializer.is_valid()
        assert 'non_field_errors' in serializer.errors
    
    def test_validate_missing_fields(self):
        """Test serializer validation with missing fields."""
        serializer = LoginSerializer(data={'password': 'testpass123'})
        
        assert not serializer.is_valid()
        assert 'non_field_errors' in serializer.errors
