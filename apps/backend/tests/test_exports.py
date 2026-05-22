"""
Unit tests for export functionality.

Tests CSV and PDF export endpoints return files correctly.
"""

from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from unittest.mock import patch
import json
import tempfile
import os

from accounts.models import Tenant, Membership
from advisory.models import AdvisoryInsight
from decisionlog.models import DecisionLog

User = get_user_model()


class AdvisoryExportTest(APITestCase):
    """Test advisory export functionality."""
    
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
        
        # Create test insights
        self.insight1 = AdvisoryInsight.objects.create(
            tenant=self.tenant,
            category="Cashflow",
            title="Test Insight 1",
            recommendation="Test recommendation 1",
            confidence=0.8,
            impact="HIGH"
        )
        self.insight2 = AdvisoryInsight.objects.create(
            tenant=self.tenant,
            category="Compliance",
            title="Test Insight 2", 
            recommendation="Test recommendation 2",
            confidence=0.6,
            impact="MEDIUM"
        )
        
        self.client.force_authenticate(user=self.user)
    
    def test_csv_export_returns_file(self):
        """Test that CSV export returns a file with correct content type."""
        url = reverse('advisory-export-csv')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'text/csv')
        self.assertIn('attachment', response['Content-Disposition'])
        
        # Check CSV content
        content = response.content.decode('utf-8')
        self.assertIn('Test Insight 1', content)
        self.assertIn('Test Insight 2', content)
        self.assertIn('Cashflow', content)
        self.assertIn('Compliance', content)
    
    def test_pdf_export_returns_file(self):
        """Test that PDF export returns a file with correct content type."""
        url = reverse('advisory-export-pdf')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertIn('attachment', response['Content-Disposition'])
        
        # Check PDF header
        self.assertTrue(response.content.startswith(b'%PDF'))
    
    @patch('django.conf.settings.ACURIO_FEATURES', {'EXPORTS': False})
    def test_export_disabled_returns_404(self):
        """Test that export endpoints return 404 when feature is disabled."""
        csv_url = reverse('advisory-export-csv')
        pdf_url = reverse('advisory-export-pdf')
        
        csv_response = self.client.get(csv_url)
        pdf_response = self.client.get(pdf_url)
        
        self.assertEqual(csv_response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(pdf_response.status_code, status.HTTP_404_NOT_FOUND)


class DecisionLogExportTest(APITestCase):
    """Test decision log export functionality."""
    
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
        
        # Create test decision logs
        self.decision1 = DecisionLog.objects.create(
            tenant=self.tenant,
            acted_by=self.user,
            category="Cashflow",
            action_taken="Test Action 1",
            result="Test Result 1"
        )
        self.decision2 = DecisionLog.objects.create(
            tenant=self.tenant,
            acted_by=self.user,
            category="Compliance",
            action_taken="Test Action 2",
            result="Test Result 2"
        )
        
        self.client.force_authenticate(user=self.user)
    
    def test_csv_export_returns_file(self):
        """Test that CSV export returns a file with correct content type."""
        url = reverse('decisionlog-export-csv')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'text/csv')
        self.assertIn('attachment', response['Content-Disposition'])
        
        # Check CSV content
        content = response.content.decode('utf-8')
        self.assertIn('Test Action 1', content)
        self.assertIn('Test Action 2', content)
        self.assertIn('Cashflow', content)
        self.assertIn('Compliance', content)
    
    def test_pdf_export_returns_file(self):
        """Test that PDF export returns a file with correct content type."""
        url = reverse('decisionlog-export-pdf')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertIn('attachment', response['Content-Disposition'])
        
        # Check PDF header
        self.assertTrue(response.content.startswith(b'%PDF'))
    
    @patch('django.conf.settings.ACURIO_FEATURES', {'EXPORTS': False})
    def test_export_disabled_returns_404(self):
        """Test that export endpoints return 404 when feature is disabled."""
        csv_url = reverse('decisionlog-export-csv')
        pdf_url = reverse('decisionlog-export-pdf')
        
        csv_response = self.client.get(csv_url)
        pdf_response = self.client.get(pdf_url)
        
        self.assertEqual(csv_response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(pdf_response.status_code, status.HTTP_404_NOT_FOUND)
