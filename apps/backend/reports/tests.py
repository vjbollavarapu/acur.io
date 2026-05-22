from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
import json
import io
import csv

from accounts.models import Tenant, Membership
from advisory.models import AdvisoryInsight
from decisionlog.models import DecisionLog

User = get_user_model()


class ReportsExportTestCase(TestCase):
    def setUp(self):
        """Set up test data for export tests."""
        # Create test tenant
        self.tenant = Tenant.objects.create(
            name="Test Company",
            slug="test-company",
            is_active=True
        )
        
        # Create test user
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpass123",
            first_name="Test",
            last_name="User"
        )
        
        # Create membership
        self.membership = Membership.objects.create(
            user=self.user,
            tenant=self.tenant,
            role="admin",
            is_active=True
        )
        
        # Create test advisory insights
        self.insight1 = AdvisoryInsight.objects.create(
            tenant=self.tenant,
            category="Cashflow",
            title="Test Insight 1",
            recommendation="Test recommendation 1",
            confidence=0.8,
            impact="HIGH",
            meta={"test": "data1"}
        )
        
        self.insight2 = AdvisoryInsight.objects.create(
            tenant=self.tenant,
            category="Compliance",
            title="Test Insight 2",
            recommendation="Test recommendation 2",
            confidence=0.6,
            impact="MEDIUM",
            meta={"test": "data2"}
        )
        
        # Create test decision logs
        self.decision1 = DecisionLog.objects.create(
            tenant=self.tenant,
            insight_id=self.insight1.id,
            category="Cashflow",
            action_taken="Test Action 1",
            result="Test Result 1",
            acted_by=self.user
        )
        
        self.decision2 = DecisionLog.objects.create(
            tenant=self.tenant,
            insight_id=self.insight2.id,
            category="Compliance",
            action_taken="Test Action 2",
            result="Test Result 2",
            acted_by=self.user
        )
        
        # Create client and login
        self.client = Client()
        self.client.force_login(self.user)
        
        # Set tenant header
        self.client.defaults['HTTP_X_TENANT_ID'] = str(self.tenant.id)

    def test_advisory_csv_export(self):
        """Test CSV export for advisory insights."""
        response = self.client.get('/api/v1/advisory/export.csv')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv; charset=utf-8')
        
        # Check CSV content
        content = response.content.decode('utf-8')
        lines = content.strip().split('\n')
        
        # Should have header + 2 data rows
        self.assertEqual(len(lines), 3)
        
        # Check header
        header = lines[0]
        expected_headers = ['created_at', 'category', 'title', 'recommendation', 'confidence', 'impact']
        for header_field in expected_headers:
            self.assertIn(header_field, header)
        
        # Check data rows contain our test data
        self.assertIn('Test Insight 1', content)
        self.assertIn('Test Insight 2', content)

    def test_advisory_pdf_export(self):
        """Test PDF export for advisory insights."""
        response = self.client.get('/api/v1/advisory/export.pdf')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        
        # Check PDF content length (should be substantial)
        self.assertGreater(len(response.content), 1000)

    def test_decision_log_csv_export(self):
        """Test CSV export for decision logs."""
        response = self.client.get('/api/v1/decisionlog/export.csv')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv; charset=utf-8')
        
        # Check CSV content
        content = response.content.decode('utf-8')
        lines = content.strip().split('\n')
        
        # Should have header + 2 data rows
        self.assertEqual(len(lines), 3)
        
        # Check header
        header = lines[0]
        expected_headers = ['created_at', 'category', 'action_taken', 'result', 'acted_by_name']
        for header_field in expected_headers:
            self.assertIn(header_field, header)
        
        # Check data rows contain our test data
        self.assertIn('Test Action 1', content)
        self.assertIn('Test Action 2', content)

    def test_decision_log_pdf_export(self):
        """Test PDF export for decision logs."""
        response = self.client.get('/api/v1/decisionlog/export.pdf')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        
        # Check PDF content length (should be substantial)
        self.assertGreater(len(response.content), 1000)

    def test_export_with_days_parameter(self):
        """Test export with days parameter."""
        # Create an old insight that should be excluded
        old_insight = AdvisoryInsight.objects.create(
            tenant=self.tenant,
            category="Ops",
            title="Old Insight",
            recommendation="Old recommendation",
            confidence=0.5,
            impact="LOW",
            meta={}
        )
        
        # Manually set created_at to 100 days ago
        old_insight.created_at = timezone.now() - timedelta(days=100)
        old_insight.save()
        
        # Export with days=30 (should exclude old insight)
        response = self.client.get('/api/v1/advisory/export.csv?days=30')
        
        self.assertEqual(response.status_code, 200)
        content = response.content.decode('utf-8')
        
        # Should not contain the old insight
        self.assertNotIn('Old Insight', content)
        # Should still contain the recent insights
        self.assertIn('Test Insight 1', content)
        self.assertIn('Test Insight 2', content)

    def test_export_requires_authentication(self):
        """Test that export endpoints require authentication."""
        # Logout
        self.client.logout()
        
        # Try to access export endpoints
        csv_response = self.client.get('/api/v1/advisory/export.csv')
        pdf_response = self.client.get('/api/v1/advisory/export.pdf')
        
        # Should redirect to login or return 401
        self.assertIn(csv_response.status_code, [302, 401])
        self.assertIn(pdf_response.status_code, [302, 401])

    def test_export_tenant_isolation(self):
        """Test that exports only include data from the correct tenant."""
        # Create another tenant and user
        other_tenant = Tenant.objects.create(
            name="Other Company",
            slug="other-company",
            is_active=True
        )
        
        other_user = User.objects.create_user(
            email="other@example.com",
            password="testpass123",
            first_name="Other",
            last_name="User"
        )
        
        Membership.objects.create(
            user=other_user,
            tenant=other_tenant,
            role="admin",
            is_active=True
        )
        
        # Create insight for other tenant
        AdvisoryInsight.objects.create(
            tenant=other_tenant,
            category="Cashflow",
            title="Other Tenant Insight",
            recommendation="Other recommendation",
            confidence=0.7,
            impact="HIGH",
            meta={}
        )
        
        # Export from our tenant
        response = self.client.get('/api/v1/advisory/export.csv')
        
        self.assertEqual(response.status_code, 200)
        content = response.content.decode('utf-8')
        
        # Should not contain other tenant's data
        self.assertNotIn('Other Tenant Insight', content)
        # Should still contain our tenant's data
        self.assertIn('Test Insight 1', content)
        self.assertIn('Test Insight 2', content)
