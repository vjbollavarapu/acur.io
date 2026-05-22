"""
Unit tests for notifications functionality.

Tests tenant isolation, mark-read functionality, and feature flags.
"""

from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from unittest.mock import patch
import json

from accounts.models import Tenant, Membership
from notifications.models import Notification

User = get_user_model()


class NotificationTenantIsolationTest(APITestCase):
    """Test that notifications respect tenant isolation."""
    
    def setUp(self):
        """Set up test data."""
        # Create two tenants
        self.tenant1 = Tenant.objects.create(
            name="Test Tenant 1",
            slug="test-tenant-1",
            is_active=True
        )
        self.tenant2 = Tenant.objects.create(
            name="Test Tenant 2", 
            slug="test-tenant-2",
            is_active=True
        )
        
        # Create users for each tenant
        self.user1 = User.objects.create_user(
            email="user1@test.com",
            password="testpass123",
            first_name="User",
            last_name="One"
        )
        self.user2 = User.objects.create_user(
            email="user2@test.com",
            password="testpass123",
            first_name="User",
            last_name="Two"
        )
        
        # Create memberships
        self.membership1 = Membership.objects.create(
            user=self.user1,
            tenant=self.tenant1,
            role='admin',
            is_active=True
        )
        self.membership2 = Membership.objects.create(
            user=self.user2,
            tenant=self.tenant2,
            role='admin',
            is_active=True
        )
        
        # Create notifications for each tenant
        self.notification1 = Notification.objects.create(
            tenant=self.tenant1,
            recipient=self.user1,
            title="Tenant 1 Notification",
            body="This is for tenant 1",
            level="INFO"
        )
        self.notification2 = Notification.objects.create(
            tenant=self.tenant2,
            recipient=self.user2,
            title="Tenant 2 Notification", 
            body="This is for tenant 2",
            level="INFO"
        )
        
        # Authenticate as user1
        self.client.force_authenticate(user=self.user1)
    
    def test_user_can_only_see_own_tenant_notifications(self):
        """Test that users only see notifications from their tenant."""
        url = reverse('notification-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['title'], "Tenant 1 Notification")
    
    def test_mark_read_only_affects_own_tenant_notifications(self):
        """Test that mark-read only affects notifications from user's tenant."""
        # Try to mark tenant2's notification as read (should fail silently)
        url = reverse('notification-mark-read')
        data = {"ids": [str(self.notification2.id)]}
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['updated_count'], 0)
        
        # Verify tenant2's notification is still unread
        self.notification2.refresh_from_db()
        self.assertFalse(self.notification2.is_read)
    
    def test_mark_read_works_for_own_tenant_notifications(self):
        """Test that mark-read works for user's own tenant notifications."""
        url = reverse('notification-mark-read')
        data = {"ids": [str(self.notification1.id)]}
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['updated_count'], 1)
        
        # Verify notification is marked as read
        self.notification1.refresh_from_db()
        self.assertTrue(self.notification1.is_read)


class NotificationFeatureFlagTest(APITestCase):
    """Test notification feature flag functionality."""
    
    def setUp(self):
        """Set up test data."""
        self.tenant = Tenant.objects.create(
            name="Test Tenant",
            slug="test-tenant",
            is_active=True
        )
        
        self.user = User.objects.create_user(
            email="user@test.com",
            password="testpass123",
            first_name="Test",
            last_name="User"
        )
        
        self.membership = Membership.objects.create(
            user=self.user,
            tenant=self.tenant,
            role='admin',
            is_active=True
        )
        
        self.client.force_authenticate(user=self.user)
    
    @patch('django.conf.settings.ACURIO_FEATURES', {'NOTIFICATIONS': False})
    def test_notifications_disabled_returns_404(self):
        """Test that notifications endpoint returns 404 when feature is disabled."""
        url = reverse('notification-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('NOTIFICATIONS', response.data['error'])
    
    @patch('django.conf.settings.ACURIO_FEATURES', {'NOTIFICATIONS': True})
    def test_notifications_enabled_works_normal(self):
        """Test that notifications work normally when feature is enabled."""
        # Create a notification
        notification = Notification.objects.create(
            tenant=self.tenant,
            recipient=self.user,
            title="Test Notification",
            body="Test body",
            level="INFO"
        )
        
        url = reverse('notification-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)


class NotificationRateLimitTest(APITestCase):
    """Test notification rate limiting."""
    
    def setUp(self):
        """Set up test data."""
        self.tenant = Tenant.objects.create(
            name="Test Tenant",
            slug="test-tenant",
            is_active=True
        )
        
        self.user = User.objects.create_user(
            email="user@test.com",
            password="testpass123",
            first_name="Test",
            last_name="User",
            is_staff=True  # Admin user for send action
        )
        
        self.membership = Membership.objects.create(
            user=self.user,
            tenant=self.tenant,
            role='admin',
            is_active=True
        )
        
        self.client.force_authenticate(user=self.user)
    
    def test_send_notification_rate_limit(self):
        """Test that sending notifications is rate limited."""
        url = reverse('notification-send')
        data = {
            "title": "Test Notification",
            "body": "Test body",
            "level": "INFO"
        }
        
        # Send multiple requests quickly (should hit rate limit)
        responses = []
        for i in range(10):  # More than the 5/minute limit
            response = self.client.post(url, data, format='json')
            responses.append(response)
        
        # Check that some requests were rate limited
        rate_limited_responses = [r for r in responses if r.status_code == status.HTTP_429_TOO_MANY_REQUESTS]
        self.assertGreater(len(rate_limited_responses), 0)
