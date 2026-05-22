"""
Model tests for the prjdjango project.
"""

import pytest
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

from accounts.models import Tenant, Membership, UserProfile
from core.models import SystemConfiguration

User = get_user_model()


class TestUserModel(TestCase):
    """Test User model."""
    
    def test_create_user(self):
        """Test user creation."""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.assertEqual(user.username, 'testuser')
        self.assertEqual(user.email, 'test@example.com')
        self.assertTrue(user.check_password('testpass123'))
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
    
    def test_create_superuser(self):
        """Test superuser creation."""
        user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
    
    def test_user_str(self):
        """Test user string representation."""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        expected = f"{user.username} ({user.email})"
        self.assertEqual(str(user), expected)


class TestTenantModel(TestCase):
    """Test Tenant model."""
    
    def test_create_tenant(self):
        """Test tenant creation."""
        tenant = Tenant.objects.create(
            name='Test Tenant',
            slug='test-tenant',
            email='tenant@example.com'
        )
        self.assertEqual(tenant.name, 'Test Tenant')
        self.assertEqual(tenant.slug, 'test-tenant')
        self.assertEqual(tenant.email, 'tenant@example.com')
        self.assertTrue(tenant.is_active)
        self.assertTrue(tenant.is_trial)
    
    def test_tenant_str(self):
        """Test tenant string representation."""
        tenant = Tenant.objects.create(
            name='Test Tenant',
            slug='test-tenant',
            email='tenant@example.com'
        )
        self.assertEqual(str(tenant), 'Test Tenant')
    
    def test_get_members(self):
        """Test getting tenant members."""
        tenant = Tenant.objects.create(
            name='Test Tenant',
            slug='test-tenant',
            email='tenant@example.com'
        )
        
        user1 = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='pass123'
        )
        user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='pass123'
        )
        
        Membership.objects.create(
            user=user1,
            tenant=tenant,
            role='admin',
            is_active=True
        )
        Membership.objects.create(
            user=user2,
            tenant=tenant,
            role='user',
            is_active=True
        )
        
        members = tenant.get_members()
        self.assertEqual(members.count(), 2)
        self.assertIn(user1, members)
        self.assertIn(user2, members)


class TestMembershipModel(TestCase):
    """Test Membership model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.tenant = Tenant.objects.create(
            name='Test Tenant',
            slug='test-tenant',
            email='tenant@example.com'
        )
    
    def test_create_membership(self):
        """Test membership creation."""
        membership = Membership.objects.create(
            user=self.user,
            tenant=self.tenant,
            role='admin',
            is_active=True
        )
        self.assertEqual(membership.user, self.user)
        self.assertEqual(membership.tenant, self.tenant)
        self.assertEqual(membership.role, 'admin')
        self.assertTrue(membership.is_active)
    
    def test_membership_str(self):
        """Test membership string representation."""
        membership = Membership.objects.create(
            user=self.user,
            tenant=self.tenant,
            role='admin',
            is_active=True
        )
        expected = f"{self.user.username} in {self.tenant.name} (admin)"
        self.assertEqual(str(membership), expected)
    
    def test_has_permission(self):
        """Test permission checking."""
        membership = Membership.objects.create(
            user=self.user,
            tenant=self.tenant,
            role='admin',
            is_active=True
        )
        
        # Admin should have all permissions
        self.assertTrue(membership.has_permission('any_permission'))
        
        # Create a user membership
        user_membership = Membership.objects.create(
            user=self.user,
            tenant=self.tenant,
            role='user',
            is_active=True
        )
        
        # Grant a specific permission
        user_membership.grant_permission('read_data')
        self.assertTrue(user_membership.has_permission('read_data'))
        self.assertFalse(user_membership.has_permission('write_data'))
    
    def test_grant_revoke_permission(self):
        """Test permission granting and revoking."""
        membership = Membership.objects.create(
            user=self.user,
            tenant=self.tenant,
            role='user',
            is_active=True
        )
        
        # Grant permission
        membership.grant_permission('read_data')
        self.assertTrue(membership.has_permission('read_data'))
        
        # Revoke permission
        membership.revoke_permission('read_data')
        self.assertFalse(membership.has_permission('read_data'))


class TestUserProfileModel(TestCase):
    """Test UserProfile model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_create_profile(self):
        """Test profile creation."""
        profile = UserProfile.objects.create(
            user=self.user,
            first_name='John',
            last_name='Doe'
        )
        self.assertEqual(profile.user, self.user)
        self.assertEqual(profile.first_name, 'John')
        self.assertEqual(profile.last_name, 'Doe')
    
    def test_full_name_property(self):
        """Test full name property."""
        profile = UserProfile.objects.create(
            user=self.user,
            first_name='John',
            last_name='Doe'
        )
        self.assertEqual(profile.full_name, 'John Doe')
        
        # Test with no names
        profile.first_name = ''
        profile.last_name = ''
        profile.save()
        self.assertEqual(profile.full_name, self.user.username)


class TestSystemConfigurationModel(TestCase):
    """Test SystemConfiguration model."""
    
    def test_create_configuration(self):
        """Test configuration creation."""
        config = SystemConfiguration.objects.create(
            key='test_key',
            value={'setting': 'value'},
            description='Test configuration'
        )
        self.assertEqual(config.key, 'test_key')
        self.assertEqual(config.value, {'setting': 'value'})
        self.assertEqual(config.description, 'Test configuration')
        self.assertTrue(config.is_active)
    
    def test_configuration_str(self):
        """Test configuration string representation."""
        config = SystemConfiguration.objects.create(
            key='test_key',
            value={'setting': 'value'}
        )
        expected = "test_key: {'setting': 'value'}"
        self.assertEqual(str(config), expected)
