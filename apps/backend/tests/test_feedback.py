"""
Unit tests for feedback functionality.

Tests feedback creation, AI engine integration, and feature flags.
"""

from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from unittest.mock import patch, Mock
import json

from accounts.models import Tenant, Membership
from advisory.models import AdvisoryInsight, Feedback

User = get_user_model()


class FeedbackCreationTest(APITestCase):
    """Test feedback creation and AI engine integration."""
    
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
        
        # Create test insight
        self.insight = AdvisoryInsight.objects.create(
            tenant=self.tenant,
            category="Cashflow",
            title="Test Insight",
            recommendation="Test recommendation",
            confidence=0.8,
            impact="HIGH"
        )
        
        self.client.force_authenticate(user=self.user)
    
    @patch('requests.post')
    def test_feedback_creation_and_ai_integration(self, mock_post):
        """Test that feedback is created and sent to AI engine."""
        # Mock AI engine response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"ok": True}
        mock_post.return_value = mock_response
        
        url = reverse('advisory-feedback')
        data = {
            "insight": str(self.insight.id),
            "helpful": True,
            "notes": "This was very helpful!"
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check feedback was created
        feedback = Feedback.objects.get(insight=self.insight, acted_by=self.user)
        self.assertTrue(feedback.helpful)
        self.assertEqual(feedback.notes, "This was very helpful!")
        
        # Check AI engine was called
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        self.assertEqual(call_args[0][0], "http://localhost:8001/feedback/learn")
        
        # Check payload structure
        payload = call_args[1]['json']
        self.assertEqual(payload['tenant_id'], str(self.tenant.id))
        self.assertEqual(payload['insight_id'], str(self.insight.id))
        self.assertTrue(payload['helpful'])
        self.assertEqual(payload['notes'], "This was very helpful!")
        self.assertIn('signals', payload)
        self.assertIn('timestamp', payload)
    
    def test_feedback_update_existing(self):
        """Test that feedback updates existing record instead of creating duplicate."""
        # Create initial feedback
        feedback = Feedback.objects.create(
            insight=self.insight,
            acted_by=self.user,
            tenant=self.tenant,
            helpful=False,
            notes="Initial feedback"
        )
        
        url = reverse('advisory-feedback')
        data = {
            "insight": str(self.insight.id),
            "helpful": True,
            "notes": "Updated feedback"
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check only one feedback exists
        feedback_count = Feedback.objects.filter(insight=self.insight, acted_by=self.user).count()
        self.assertEqual(feedback_count, 1)
        
        # Check feedback was updated
        feedback.refresh_from_db()
        self.assertTrue(feedback.helpful)
        self.assertEqual(feedback.notes, "Updated feedback")
    
    def test_feedback_tenant_isolation(self):
        """Test that users can only provide feedback for their tenant's insights."""
        # Create another tenant and insight
        other_tenant = Tenant.objects.create(
            name="Other Tenant",
            slug="other-tenant",
            is_active=True
        )
        
        other_insight = AdvisoryInsight.objects.create(
            tenant=other_tenant,
            category="Compliance",
            title="Other Insight",
            recommendation="Other recommendation",
            confidence=0.7,
            impact="MEDIUM"
        )
        
        url = reverse('advisory-feedback')
        data = {
            "insight": str(other_insight.id),
            "helpful": True,
            "notes": "Trying to access other tenant"
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn("not found", response.data['error'].lower())
    
    @patch('django.conf.settings.ACURIO_FEATURES', {'LEARNING_LOOP': False})
    def test_feedback_disabled_returns_404(self):
        """Test that feedback endpoint returns 404 when feature is disabled."""
        url = reverse('advisory-feedback')
        data = {
            "insight": str(self.insight.id),
            "helpful": True,
            "notes": "Test feedback"
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('LEARNING_LOOP', response.data['error'])
    
    def test_feedback_rate_limiting(self):
        """Test that feedback submission is rate limited."""
        url = reverse('advisory-feedback')
        data = {
            "insight": str(self.insight.id),
            "helpful": True,
            "notes": "Test feedback"
        }
        
        # Send multiple requests quickly (should hit rate limit)
        responses = []
        for i in range(15):  # More than the 10/minute limit
            response = self.client.post(url, data, format='json')
            responses.append(response)
        
        # Check that some requests were rate limited
        rate_limited_responses = [r for r in responses if r.status_code == status.HTTP_429_TOO_MANY_REQUESTS]
        self.assertGreater(len(rate_limited_responses), 0)
    
    @patch('requests.post')
    def test_ai_engine_failure_handling(self, mock_post):
        """Test that feedback creation succeeds even if AI engine fails."""
        # Mock AI engine failure
        mock_post.side_effect = Exception("AI Engine unavailable")
        
        url = reverse('advisory-feedback')
        data = {
            "insight": str(self.insight.id),
            "helpful": True,
            "notes": "Test feedback"
        }
        
        response = self.client.post(url, data, format='json')
        
        # Should still succeed even if AI engine fails
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check feedback was still created
        feedback = Feedback.objects.get(insight=self.insight, acted_by=self.user)
        self.assertTrue(feedback.helpful)
