"""
Test advisory tasks functionality.

Tests the async advisory tasks for AI-driven insights and forecasting.
"""

import pytest
from unittest.mock import Mock, patch
from decimal import Decimal
from datetime import date, datetime, timedelta
from django.utils import timezone

from advisory.tasks import (
    run_weekly_forecast_task, run_tenant_forecast_task,
    cleanup_old_insights, generate_insight_report
)
from advisory.models import AdvisoryInsight, AdvisoryReport
from accounts.models import Tenant
from reconciliation.models import Transaction
from compliance.models import TaxFiling


@pytest.mark.django_db
class TestAdvisoryTasks:
    """Test cases for advisory tasks."""
    
    def test_run_weekly_forecast_task_success(self, tenant_a):
        """Test successful weekly forecast task."""
        # Create additional tenant for testing
        tenant_b = Tenant.objects.create(
            name="Company B",
            slug="company-b",
            is_active=True
        )
        
        # Create test transactions for tenant_a
        Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-WEEKLY-A-001",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today() - timedelta(days=30),
            status="matched"
        )
        
        # Create test transactions for tenant_b
        Transaction.objects.create(
            tenant_id=tenant_b.id,
            source="BANK",
            reference_no="TXN-WEEKLY-B-001",
            amount=Decimal("2000.00"),
            currency="USD",
            txn_date=date.today() - timedelta(days=15),
            status="matched"
        )
        
        # Mock AI forecast response
        mock_response = {
            'forecasts': [
                {
                    'recommendation': 'Tax liability expected to increase by 15% next quarter',
                    'reasoning': 'Based on historical transaction patterns and seasonal trends',
                    'confidence_score': 0.85,
                    'priority': 'HIGH',
                    'type': 'tax_forecast',
                    'period': 'quarterly',
                    'predicted_amount': 15000.0,
                    'model': 'time_series_analysis'
                },
                {
                    'recommendation': 'Consider tax optimization strategies for Q4',
                    'reasoning': 'Current tax rate is above industry average',
                    'confidence_score': 0.78,
                    'priority': 'MEDIUM',
                    'type': 'tax_optimization',
                    'period': 'quarterly',
                    'predicted_amount': 0.0,
                    'model': 'optimization_analysis'
                }
            ],
            'overall_confidence': 0.82,
            'summary': 'Weekly forecast analysis completed successfully'
        }
        
        with patch('advisory.tasks.forecast_tax_sync') as mock_forecast:
            mock_forecast.return_value = mock_response
            
            result = run_weekly_forecast_task()
            
            assert result['status'] == 'success'
            assert result['tenant_count'] == 2
            assert result['total_processed'] == 4  # 2 insights per tenant
            
            # Verify insights were created
            insights = AdvisoryInsight.objects.filter(tenant_id=tenant_a.id)
            assert insights.count() == 2
            assert all(insight.category == 'FORECAST' for insight in insights)
            assert all(insight.metadata['source'] == 'weekly_forecast_task' for insight in insights)
    
    def test_run_weekly_forecast_task_no_tenants(self):
        """Test weekly forecast task with no active tenants."""
        # Ensure no active tenants exist
        Tenant.objects.all().update(is_active=False)
        
        result = run_weekly_forecast_task()
        
        assert result['status'] == 'success'
        assert result['processed_count'] == 0
        assert 'No active tenants' in result['message']
    
    def test_run_weekly_forecast_task_ai_error(self, tenant_a):
        """Test weekly forecast task with AI service error."""
        # Create test transaction
        Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-ERROR-001",
            amount=Decimal("500.00"),
            currency="USD",
            txn_date=date.today() - timedelta(days=15),
            status="matched"
        )
        
        # Mock AI service error
        with patch('advisory.tasks.forecast_tax_sync') as mock_forecast:
            mock_forecast.side_effect = Exception("AI service unavailable")
            
            result = run_weekly_forecast_task()
            
            assert result['status'] == 'success'  # Task completes even with AI errors
            assert result['total_processed'] == 0
            
            # Check that error was logged in results
            assert any('error' in str(r) for r in result['results'])
    
    def test_run_tenant_forecast_task_success(self, tenant_a):
        """Test successful tenant-specific forecast task."""
        # Create test transactions
        for i in range(5):
            Transaction.objects.create(
                tenant_id=tenant_a.id,
                source="BANK",
                reference_no=f"TXN-TENANT-{i+1:03d}",
                amount=Decimal(f"{500 + i*100}.00"),
                currency="USD",
                txn_date=date.today() - timedelta(days=30 + i*5),
                status="matched"
            )
        
        # Mock AI forecast response
        mock_response = {
            'forecasts': [
                {
                    'recommendation': 'Cash flow forecast shows positive trend',
                    'reasoning': 'Based on recent transaction patterns',
                    'confidence_score': 0.92,
                    'priority': 'HIGH',
                    'type': 'cashflow_forecast',
                    'period': 'monthly',
                    'predicted_amount': 5000.0,
                    'model': 'cashflow_analysis'
                }
            ]
        }
        
        with patch('advisory.tasks.forecast_tax_sync') as mock_forecast:
            mock_forecast.return_value = mock_response
            
            result = run_tenant_forecast_task(str(tenant_a.id))
            
            assert result['status'] == 'success'
            assert result['processed_count'] == 1
            assert result['tenant_id'] == str(tenant_a.id)
            
            # Verify insight was created
            insight = AdvisoryInsight.objects.filter(tenant_id=tenant_a.id).first()
            assert insight is not None
            assert insight.category == 'FORECAST'
            assert insight.metadata['source'] == 'manual_forecast_task'
    
    def test_run_tenant_forecast_task_tenant_not_found(self):
        """Test tenant forecast task with non-existent tenant."""
        result = run_tenant_forecast_task("non-existent-id")
        
        assert result['status'] == 'error'
        assert 'not found' in result['message']
        assert result['processed_count'] == 0
    
    def test_cleanup_old_insights(self, tenant_a):
        """Test cleanup of old advisory insights."""
        # Create old insights
        old_insight = AdvisoryInsight.objects.create(
            tenant_id=tenant_a.id,
            category='FORECAST',
            recommendation='Old forecast insight',
            ai_reasoning='Old reasoning',
            generated_at=timezone.now() - timedelta(days=100)
        )
        
        # Create recent insight
        recent_insight = AdvisoryInsight.objects.create(
            tenant_id=tenant_a.id,
            category='FORECAST',
            recommendation='Recent forecast insight',
            ai_reasoning='Recent reasoning',
            generated_at=timezone.now() - timedelta(days=30)
        )
        
        # Mock the datetime to make old insight eligible for cleanup
        with patch('advisory.tasks.timezone.now') as mock_now:
            mock_now.return_value = timezone.now()
            
            result = cleanup_old_insights(str(tenant_a.id), days_old=90)
            
            assert result['status'] == 'success'
            assert result['insights_removed'] == 1
            
            # Verify old insight was removed
            assert not AdvisoryInsight.objects.filter(id=old_insight.id).exists()
            # Verify recent insight still exists
            assert AdvisoryInsight.objects.filter(id=recent_insight.id).exists()
    
    def test_cleanup_old_insights_all_tenants(self, tenant_a):
        """Test cleanup of old insights for all tenants."""
        # Create old insights for multiple tenants
        tenant_b = Tenant.objects.create(
            name="Company B",
            slug="company-b",
            is_active=True
        )
        
        old_insight_a = AdvisoryInsight.objects.create(
            tenant_id=tenant_a.id,
            category='FORECAST',
            recommendation='Old insight A',
            ai_reasoning='Old reasoning A',
            generated_at=timezone.now() - timedelta(days=100)
        )
        
        old_insight_b = AdvisoryInsight.objects.create(
            tenant_id=tenant_b.id,
            category='FORECAST',
            recommendation='Old insight B',
            ai_reasoning='Old reasoning B',
            generated_at=timezone.now() - timedelta(days=100)
        )
        
        result = cleanup_old_insights(days_old=90)
        
        assert result['status'] == 'success'
        assert result['insights_removed'] == 2
        
        # Verify both insights were removed
        assert not AdvisoryInsight.objects.filter(id=old_insight_a.id).exists()
        assert not AdvisoryInsight.objects.filter(id=old_insight_b.id).exists()
    
    def test_generate_insight_report(self, tenant_a):
        """Test insight report generation."""
        # Create test insights
        for i in range(3):
            AdvisoryInsight.objects.create(
                tenant_id=tenant_a.id,
                category='FORECAST',
                recommendation=f'Forecast insight {i+1}',
                ai_reasoning=f'Reasoning {i+1}',
                generated_at=timezone.now() - timedelta(days=i*5)
            )
        
        result = generate_insight_report(str(tenant_a.id))
        
        assert result['status'] == 'success'
        assert result['report_id'] is not None
        assert result['insight_count'] == 3
        
        # Verify report was created
        report = AdvisoryReport.objects.filter(tenant_id=tenant_a.id).first()
        assert report is not None
        assert report.title.startswith('Weekly Insight Report')
        assert report.status == 'GENERATED'
        
        # Verify insights were associated with report
        insights = AdvisoryInsight.objects.filter(advisory_report=report)
        assert insights.count() == 3
    
    def test_generate_insight_report_tenant_not_found(self):
        """Test insight report generation with non-existent tenant."""
        result = generate_insight_report("non-existent-id")
        
        assert result['status'] == 'error'
        assert 'not found' in result['message']
        assert result['report_id'] is None
    
    def test_weekly_forecast_task_with_real_data(self, tenant_a):
        """Test weekly forecast task with realistic data."""
        # Create comprehensive test data
        transactions_data = [
            {"amount": 1000.00, "date": 30, "description": "Office rent"},
            {"amount": 500.00, "date": 25, "description": "Software subscription"},
            {"amount": 200.00, "date": 20, "description": "Office supplies"},
            {"amount": 1500.00, "date": 15, "description": "Equipment purchase"},
            {"amount": 300.00, "date": 10, "description": "Marketing expenses"},
        ]
        
        for i, data in enumerate(transactions_data):
            Transaction.objects.create(
                tenant_id=tenant_a.id,
                source="BANK",
                reference_no=f"TXN-REAL-{i+1:03d}",
                amount=Decimal(str(data["amount"])),
                currency="USD",
                txn_date=date.today() - timedelta(days=data["date"]),
                status="matched",
                description=data["description"]
            )
        
        # Create tax filings
        TaxFiling.objects.create(
            tenant_id=tenant_a.id,
            period_start=date.today() - timedelta(days=90),
            period_end=date.today() - timedelta(days=60),
            liability_amount=Decimal("2000.00"),
            filing_status="submitted",
            tax_year=2024,
            jurisdiction="Federal",
            country_code="US",
            due_date=date.today() + timedelta(days=30)
        )
        
        # Mock comprehensive AI forecast response
        mock_response = {
            'forecasts': [
                {
                    'recommendation': 'Tax liability forecast: $2,500 for next quarter',
                    'reasoning': 'Based on historical spending patterns and seasonal trends',
                    'confidence_score': 0.88,
                    'priority': 'HIGH',
                    'type': 'tax_forecast',
                    'period': 'quarterly',
                    'predicted_amount': 2500.0,
                    'model': 'time_series_analysis'
                },
                {
                    'recommendation': 'Cash flow optimization: Consider delaying equipment purchases',
                    'reasoning': 'Equipment purchases show high variance and could be optimized',
                    'confidence_score': 0.75,
                    'priority': 'MEDIUM',
                    'type': 'cashflow_optimization',
                    'period': 'monthly',
                    'predicted_amount': 0.0,
                    'model': 'optimization_analysis'
                },
                {
                    'recommendation': 'Expense categorization: Review office supplies classification',
                    'reasoning': 'Office supplies expenses show unusual patterns',
                    'confidence_score': 0.82,
                    'priority': 'LOW',
                    'type': 'expense_analysis',
                    'period': 'monthly',
                    'predicted_amount': 0.0,
                    'model': 'pattern_analysis'
                }
            ],
            'overall_confidence': 0.82,
            'summary': 'Comprehensive forecast analysis completed with high confidence'
        }
        
        with patch('advisory.tasks.forecast_tax_sync') as mock_forecast:
            mock_forecast.return_value = mock_response
            
            result = run_weekly_forecast_task()
            
            assert result['status'] == 'success'
            assert result['total_processed'] == 3
            assert result['tenant_count'] == 1
            
            # Verify insights were created with correct metadata
            insights = AdvisoryInsight.objects.filter(tenant_id=tenant_a.id)
            assert insights.count() == 3
            
            # Check that insights have proper metadata
            for insight in insights:
                assert insight.category == 'FORECAST'
                assert insight.metadata['source'] == 'weekly_forecast_task'
                assert 'forecast_type' in insight.metadata
                assert 'ai_model' in insight.metadata
    
    def test_weekly_forecast_task_performance(self, tenant_a):
        """Test weekly forecast task performance with multiple tenants."""
        # Create multiple tenants
        tenants = []
        for i in range(5):
            tenant = Tenant.objects.create(
                name=f"Company {i+1}",
                slug=f"company-{i+1}",
                is_active=True
            )
            tenants.append(tenant)
            
            # Create test transactions for each tenant
            for j in range(10):
                Transaction.objects.create(
                    tenant_id=tenant.id,
                    source="BANK",
                    reference_no=f"TXN-PERF-{i+1}-{j+1:03d}",
                    amount=Decimal(f"{100 + j*50}.00"),
                    currency="USD",
                    txn_date=date.today() - timedelta(days=30 + j),
                    status="matched"
                )
        
        # Mock AI forecast response
        mock_response = {
            'forecasts': [
                {
                    'recommendation': 'Performance test forecast',
                    'reasoning': 'Generated for performance testing',
                    'confidence_score': 0.9,
                    'priority': 'LOW',
                    'type': 'test_forecast',
                    'period': 'quarterly',
                    'predicted_amount': 1000.0,
                    'model': 'test_model'
                }
            ]
        }
        
        with patch('advisory.tasks.forecast_tax_sync') as mock_forecast:
            mock_forecast.return_value = mock_response
            
            result = run_weekly_forecast_task()
            
            assert result['status'] == 'success'
            assert result['tenant_count'] == 6  # 5 new + tenant_a
            assert result['total_processed'] == 6  # 1 insight per tenant
            
            # Verify insights were created for all tenants
            total_insights = AdvisoryInsight.objects.filter(
                tenant_id__in=[t.id for t in tenants] + [tenant_a.id]
            ).count()
            assert total_insights == 6
