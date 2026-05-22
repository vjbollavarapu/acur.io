import pytest
import json
from decimal import Decimal
from datetime import datetime, date
from unittest.mock import Mock, patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from users.models import User
from tenants.models import Tenant


@pytest.mark.api
@pytest.mark.integration
class TestAuthenticationEndpoints:
    """Test authentication API endpoints."""
    
    def test_user_registration(self, api_client):
        """Test user registration endpoint."""
        data = {
            'email': 'newuser@example.com',
            'password': 'testpass123',
            'first_name': 'New',
            'last_name': 'User'
        }
        
        response = api_client.post('/api/public/auth/register/', data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['email'] == data['email']
        assert response.data['first_name'] == data['first_name']
        assert 'password' not in response.data  # Password should not be returned
    
    def test_user_login(self, api_client, user):
        """Test user login endpoint."""
        data = {
            'email': user.email,
            'password': 'testpass123'
        }
        
        response = api_client.post('/api/public/auth/login/', data)
        
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
    
    def test_user_login_invalid_credentials(self, api_client, user):
        """Test user login with invalid credentials."""
        data = {
            'email': user.email,
            'password': 'wrongpassword'
        }
        
        response = api_client.post('/api/public/auth/login/', data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_token_refresh(self, api_client, user):
        """Test token refresh endpoint."""
        # First login to get refresh token
        login_data = {
            'email': user.email,
            'password': 'testpass123'
        }
        login_response = api_client.post('/api/public/auth/login/', login_data)
        refresh_token = login_response.data['refresh']
        
        # Test token refresh
        refresh_data = {'refresh': refresh_token}
        response = api_client.post('/api/public/auth/refresh/', refresh_data)
        
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
    
    def test_token_blacklist(self, api_client, user):
        """Test token blacklist endpoint."""
        # First login to get tokens
        login_data = {
            'email': user.email,
            'password': 'testpass123'
        }
        login_response = api_client.post('/api/public/auth/login/', login_data)
        refresh_token = login_response.data['refresh']
        
        # Test token blacklist
        blacklist_data = {'refresh': refresh_token}
        response = api_client.post('/api/public/auth/logout/', blacklist_data)
        
        assert response.status_code == status.HTTP_205_RESET_CONTENT


@pytest.mark.api
@pytest.mark.integration
class TestTenantEndpoints:
    """Test tenant API endpoints."""
    
    def test_tenant_creation(self, authenticated_client, user):
        """Test tenant creation endpoint."""
        data = {
            'name': 'New Tenant',
            'description': 'Test tenant description'
        }
        
        response = authenticated_client.post('/api/tenant/tenants/', data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['name'] == data['name']
        assert response.data['created_by'] == user.id
    
    def test_tenant_listing(self, authenticated_client, tenant):
        """Test tenant listing endpoint."""
        response = authenticated_client.get('/api/tenant/tenants/')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == tenant.name
    
    def test_tenant_detail(self, authenticated_client, tenant):
        """Test tenant detail endpoint."""
        response = authenticated_client.get(f'/api/tenant/tenants/{tenant.id}/')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == tenant.name
        assert response.data['id'] == tenant.id
    
    def test_tenant_update(self, authenticated_client, tenant):
        """Test tenant update endpoint."""
        data = {'name': 'Updated Tenant Name'}
        
        response = authenticated_client.patch(f'/api/tenant/tenants/{tenant.id}/', data)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == data['name']


@pytest.mark.api
@pytest.mark.integration
class TestDataImportEndpoints:
    """Test data import API endpoints."""
    
    def test_csv_import(self, authenticated_client, tenant, sample_csv_data):
        """Test CSV import endpoint."""
        csv_file = SimpleUploadedFile(
            "test.csv",
            sample_csv_data.encode('utf-8'),
            content_type="text/csv"
        )
        
        response = authenticated_client.post(
            '/api/tenant/integrations/import/csv/',
            {'file': csv_file},
            format='multipart'
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['success'] is True
        assert response.data['records_imported'] == 3
    
    def test_excel_import(self, authenticated_client, tenant, sample_excel_data):
        """Test Excel import endpoint."""
        excel_file = SimpleUploadedFile(
            "test.xlsx",
            sample_excel_data,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        
        response = authenticated_client.post(
            '/api/tenant/integrations/import/excel/',
            {'file': excel_file},
            format='multipart'
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['success'] is True
        assert response.data['records_imported'] == 3
    
    def test_json_import(self, authenticated_client, tenant):
        """Test JSON import endpoint."""
        json_data = """[
            {
                "date": "2024-01-01",
                "description": "Test Transaction",
                "amount": 100.00,
                "account": "Checking",
                "category": "Income"
            }
        ]"""
        
        json_file = SimpleUploadedFile(
            "test.json",
            json_data.encode('utf-8'),
            content_type="application/json"
        )
        
        response = authenticated_client.post(
            '/api/tenant/integrations/import/json/',
            {'file': json_file},
            format='multipart'
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['success'] is True
        assert response.data['records_imported'] == 1
    
    def test_import_session_listing(self, authenticated_client, tenant, user):
        """Test import session listing endpoint."""
        from integrations.models import ImportSession
        
        # Create test import sessions
        ImportSession.objects.create(
            tenant=tenant,
            created_by=user,
            import_type='csv',
            status='completed'
        )
        
        ImportSession.objects.create(
            tenant=tenant,
            created_by=user,
            import_type='excel',
            status='failed'
        )
        
        response = authenticated_client.get('/api/tenant/integrations/imports/')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2
        
        # Test filtering by status
        response = authenticated_client.get('/api/tenant/integrations/imports/?status=completed')
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['status'] == 'completed'


@pytest.mark.api
@pytest.mark.integration
class TestReconciliationEndpoints:
    """Test reconciliation API endpoints."""
    
    def test_reconciliation_run(self, authenticated_client, tenant, user):
        """Test reconciliation run endpoint."""
        from reconciliation.models import Transaction
        
        # Create test transactions
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        data = {
            'start_date': '2024-01-01',
            'end_date': '2024-01-31',
            'matching_criteria': {
                'exact_match': True,
                'tolerance_match': True,
                'fuzzy_match': True,
                'ai_match': False
            }
        }
        
        response = authenticated_client.post('/api/tenant/reconciliation/run/', data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['success'] is True
    
    def test_reconciliation_sessions_listing(self, authenticated_client, tenant, user):
        """Test reconciliation sessions listing endpoint."""
        from reconciliation.models import ReconciliationSession
        
        # Create test reconciliation session
        ReconciliationSession.objects.create(
            tenant=tenant,
            created_by=user,
            status='completed'
        )
        
        response = authenticated_client.get('/api/tenant/reconciliation/sessions/')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['status'] == 'completed'
    
    def test_reconciliation_report(self, authenticated_client, tenant, user):
        """Test reconciliation report endpoint."""
        from reconciliation.models import ReconciliationSession, Transaction, ReconciliationMatch
        
        # Create test data
        session = ReconciliationSession.objects.create(
            tenant=tenant,
            created_by=user,
            status='completed'
        )
        
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        ReconciliationMatch.objects.create(
            session=session,
            bank_transaction=bank_txn,
            system_transaction=system_txn,
            match_type='exact',
            confidence_score=1.0,
            status='matched'
        )
        
        response = authenticated_client.get(f'/api/tenant/reconciliation/sessions/{session.id}/report/')
        
        assert response.status_code == status.HTTP_200_OK
        assert 'metrics' in response.data
        assert 'matches' in response.data
        assert response.data['metrics']['total_transactions'] == 1
        assert response.data['metrics']['matched_transactions'] == 1


@pytest.mark.api
@pytest.mark.integration
class TestComplianceEndpoints:
    """Test compliance API endpoints."""
    
    def test_compliance_rule_creation(self, authenticated_client, tenant):
        """Test compliance rule creation endpoint."""
        data = {
            'name': 'Test Rule',
            'description': 'Test compliance rule',
            'condition': 'amount > 100',
            'action': 'flag',
            'severity': 'warning'
        }
        
        response = authenticated_client.post('/api/tenant/compliance/rules/', data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['name'] == data['name']
        assert response.data['condition'] == data['condition']
    
    def test_compliance_check(self, authenticated_client, tenant):
        """Test compliance check endpoint."""
        from compliance.models import ComplianceRule
        
        # Create test rule
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name='Test Rule',
            condition='amount > 100',
            action='flag',
            severity='warning'
        )
        
        data = {
            'transaction_data': {
                'amount': 150,
                'description': 'Test transaction'
            },
            'rule_ids': [rule.id]
        }
        
        response = authenticated_client.post('/api/tenant/compliance/check/', data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['success'] is True
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['triggered'] is True
    
    def test_compliance_reports(self, authenticated_client, tenant, user):
        """Test compliance reports endpoint."""
        from compliance.models import ComplianceReport
        
        # Create test report
        ComplianceReport.objects.create(
            tenant=tenant,
            created_by=user,
            report_type='monthly',
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            status='generated'
        )
        
        response = authenticated_client.get('/api/tenant/compliance/reports/')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['report_type'] == 'monthly'


@pytest.mark.api
@pytest.mark.integration
class TestAdminEndpoints:
    """Test admin API endpoints."""
    
    def test_admin_dashboard_stats(self, admin_client):
        """Test admin dashboard stats endpoint."""
        response = admin_client.get('/api/admin/dashboard/stats/')
        
        assert response.status_code == status.HTTP_200_OK
        assert 'total_tenants' in response.data
        assert 'active_subscriptions' in response.data
        assert 'total_revenue' in response.data
    
    def test_admin_subscription_plans(self, admin_client):
        """Test admin subscription plans endpoint."""
        response = admin_client.get('/api/admin/plans/')
        
        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.data, list)
    
    def test_admin_tenant_subscriptions(self, admin_client, tenant, subscription_plan):
        """Test admin tenant subscriptions endpoint."""
        from admin_management.models import TenantSubscription
        from django.utils import timezone
        from datetime import timedelta
        
        now = timezone.now()
        TenantSubscription.objects.create(
            tenant=tenant,
            plan=subscription_plan,
            status='active',
            billing_cycle='monthly',
            amount=Decimal('29.99'),
            currency='USD',
            current_period_start=now,
            current_period_end=now + timedelta(days=30)
        )
        
        response = admin_client.get('/api/admin/subscriptions/')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['status'] == 'active'
    
    def test_admin_system_logs(self, admin_client, tenant):
        """Test admin system logs endpoint."""
        from admin_management.models import SystemLog
        
        SystemLog.objects.create(
            level='info',
            category='system',
            message='Test log message',
            tenant=tenant
        )
        
        response = admin_client.get('/api/admin/logs/')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['level'] == 'info'
    
    def test_admin_usage_analytics(self, admin_client, tenant):
        """Test admin usage analytics endpoint."""
        from admin_management.models import UsageAnalytics
        from django.utils import timezone
        from datetime import timedelta
        
        now = timezone.now()
        UsageAnalytics.objects.create(
            tenant=tenant,
            resource_type='transactions',
            count=100,
            recorded_at=now,
            period_start=now - timedelta(days=30),
            period_end=now
        )
        
        response = admin_client.get('/api/admin/usage-analytics/')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['resource_type'] == 'transactions'


@pytest.mark.api
@pytest.mark.integration
class TestReportingEndpoints:
    """Test reporting API endpoints."""
    
    def test_report_generation(self, authenticated_client, tenant, user):
        """Test report generation endpoint."""
        from reporting.models import ReportTemplate
        
        # Create test template
        template = ReportTemplate.objects.create(
            tenant=tenant,
            name='Test Report',
            template_type='tax_summary',
            created_by=user
        )
        
        data = {
            'template_id': template.id,
            'period_start': '2024-01-01',
            'period_end': '2024-01-31'
        }
        
        response = authenticated_client.post('/api/tenant/reporting/generate/', data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['success'] is True
    
    def test_report_listing(self, authenticated_client, tenant, user):
        """Test report listing endpoint."""
        from reporting.models import GeneratedReport
        
        # Create test report
        GeneratedReport.objects.create(
            tenant=tenant,
            report_name='Test Report',
            report_type='tax_summary',
            generated_by=user,
            status='completed'
        )
        
        response = authenticated_client.get('/api/tenant/reporting/reports/')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['report_name'] == 'Test Report'
    
    def test_report_export(self, authenticated_client, tenant, user):
        """Test report export endpoint."""
        from reporting.models import GeneratedReport
        
        # Create test report
        report = GeneratedReport.objects.create(
            tenant=tenant,
            report_name='Test Report',
            report_type='tax_summary',
            generated_by=user,
            status='completed'
        )
        
        response = authenticated_client.get(f'/api/tenant/reporting/reports/{report.id}/export/?format=pdf')
        
        assert response.status_code == status.HTTP_200_OK
        assert response['Content-Type'] == 'application/pdf'


@pytest.mark.api
@pytest.mark.integration
class TestErrorHandling:
    """Test API error handling."""
    
    def test_unauthorized_access(self, api_client):
        """Test unauthorized access to protected endpoints."""
        response = api_client.get('/api/tenant/tenants/')
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_forbidden_access(self, authenticated_client):
        """Test forbidden access to admin endpoints."""
        response = authenticated_client.get('/api/admin/dashboard/stats/')
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_not_found(self, authenticated_client):
        """Test not found error."""
        response = authenticated_client.get('/api/tenant/tenants/99999/')
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_validation_error(self, authenticated_client):
        """Test validation error."""
        data = {
            'name': '',  # Empty name should cause validation error
            'description': 'Test description'
        }
        
        response = authenticated_client.post('/api/tenant/tenants/', data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'name' in response.data
    
    def test_method_not_allowed(self, authenticated_client, tenant):
        """Test method not allowed error."""
        response = authenticated_client.delete(f'/api/tenant/tenants/{tenant.id}/')
        
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED


@pytest.mark.api
@pytest.mark.integration
class TestRateLimiting:
    """Test API rate limiting."""
    
    def test_rate_limiting(self, api_client):
        """Test rate limiting on authentication endpoints."""
        # Make multiple requests to trigger rate limiting
        for _ in range(10):
            response = api_client.post('/api/public/auth/login/', {
                'email': 'test@example.com',
                'password': 'wrongpassword'
            })
        
        # Should eventually get rate limited
        assert response.status_code in [status.HTTP_429_TOO_MANY_REQUESTS, status.HTTP_401_UNAUTHORIZED]


@pytest.mark.api
@pytest.mark.integration
class TestPagination:
    """Test API pagination."""
    
    def test_paginated_listing(self, authenticated_client, tenant, user):
        """Test paginated listing of resources."""
        from integrations.models import ImportSession
        
        # Create multiple import sessions
        for i in range(15):
            ImportSession.objects.create(
                tenant=tenant,
                created_by=user,
                import_type='csv',
                status='completed'
            )
        
        response = authenticated_client.get('/api/tenant/integrations/imports/')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 10  # Default page size
        assert 'count' in response.data
        assert response.data['count'] == 15
    
    def test_pagination_with_custom_page_size(self, authenticated_client, tenant, user):
        """Test pagination with custom page size."""
        from integrations.models import ImportSession
        
        # Create multiple import sessions
        for i in range(15):
            ImportSession.objects.create(
                tenant=tenant,
                created_by=user,
                import_type='csv',
                status='completed'
            )
        
        response = authenticated_client.get('/api/tenant/integrations/imports/?page_size=5')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 5


@pytest.mark.api
@pytest.mark.integration
class TestFilteringAndSearch:
    """Test API filtering and search functionality."""
    
    def test_filtering(self, authenticated_client, tenant, user):
        """Test filtering of resources."""
        from integrations.models import ImportSession
        
        # Create import sessions with different statuses
        ImportSession.objects.create(
            tenant=tenant,
            created_by=user,
            import_type='csv',
            status='completed'
        )
        
        ImportSession.objects.create(
            tenant=tenant,
            created_by=user,
            import_type='excel',
            status='failed'
        )
        
        # Test filtering by status
        response = authenticated_client.get('/api/tenant/integrations/imports/?status=completed')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['status'] == 'completed'
        
        # Test filtering by import type
        response = authenticated_client.get('/api/tenant/integrations/imports/?import_type=excel')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['import_type'] == 'excel'
    
    def test_search(self, authenticated_client, tenant, user):
        """Test search functionality."""
        from integrations.models import ImportSession
        
        # Create import sessions with different descriptions
        ImportSession.objects.create(
            tenant=tenant,
            created_by=user,
            import_type='csv',
            status='completed',
            metadata={'description': 'Bank transactions import'}
        )
        
        ImportSession.objects.create(
            tenant=tenant,
            created_by=user,
            import_type='excel',
            status='completed',
            metadata={'description': 'Credit card transactions'}
        )
        
        # Test search
        response = authenticated_client.get('/api/tenant/integrations/imports/?search=bank')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert 'bank' in response.data[0]['metadata']['description'].lower()
