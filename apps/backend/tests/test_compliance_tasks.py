"""
Test compliance tasks functionality.

Tests the async compliance tasks for tax classification and processing.
"""

import pytest
from unittest.mock import Mock, patch
from decimal import Decimal
from datetime import date, datetime, timedelta
from django.utils import timezone

from compliance.tasks import (
    run_classification_task, run_bulk_classification_task,
    cleanup_old_classifications, update_tax_rules_from_classifications
)
from compliance.models import TaxFiling, TaxRule, TaxCategory
from reconciliation.models import Transaction


@pytest.mark.django_db
class TestComplianceTasks:
    """Test cases for compliance tasks."""
    
    def test_run_classification_task_success(self, tenant_a):
        """Test successful tax classification task."""
        # Create tax filing
        tax_filing = TaxFiling.objects.create(
            tenant_id=tenant_a.id,
            period_start=date.today() - timedelta(days=30),
            period_end=date.today(),
            liability_amount=Decimal("1000.00"),
            filing_status="pending",
            tax_year=2024,
            jurisdiction="Federal",
            country_code="US",
            due_date=date.today() + timedelta(days=30)
        )
        
        # Create test transactions
        Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-CLASS-001",
            amount=Decimal("500.00"),
            currency="USD",
            txn_date=date.today() - timedelta(days=15),
            status="matched"
        )
        
        # Mock AI classification response
        mock_response = {
            'classifications': [
                {
                    'transaction_id': str(Transaction.objects.first().id),
                    'category': 'OFFICE_SUPPLIES',
                    'confidence_score': 0.95,
                    'reasoning': 'Based on transaction description and amount'
                }
            ]
        }
        
        with patch('compliance.tasks.classify_tax_sync') as mock_classify:
            mock_classify.return_value = mock_response
            
            result = run_classification_task(str(tenant_a.id), str(tax_filing.id))
            
            assert result['status'] == 'success'
            assert result['processed_count'] == 1
            assert result['total_transactions'] == 1
            
            # Verify tax filing was updated
            tax_filing.refresh_from_db()
            assert tax_filing.ai_processed is True
            assert tax_filing.ai_processed_at is not None
    
    def test_run_classification_task_no_transactions(self, tenant_a):
        """Test classification task with no transactions."""
        # Create tax filing
        tax_filing = TaxFiling.objects.create(
            tenant_id=tenant_a.id,
            period_start=date.today() - timedelta(days=30),
            period_end=date.today(),
            liability_amount=Decimal("1000.00"),
            filing_status="pending",
            tax_year=2024,
            jurisdiction="Federal",
            country_code="US",
            due_date=date.today() + timedelta(days=30)
        )
        
        result = run_classification_task(str(tenant_a.id), str(tax_filing.id))
        
        assert result['status'] == 'success'
        assert result['processed_count'] == 0
        assert 'No transactions to classify' in result['message']
    
    def test_run_classification_task_tax_filing_not_found(self, tenant_a):
        """Test classification task with non-existent tax filing."""
        result = run_classification_task(str(tenant_a.id), "non-existent-id")
        
        assert result['status'] == 'error'
        assert 'not found' in result['message']
        assert result['processed_count'] == 0
    
    def test_run_classification_task_ai_error(self, tenant_a):
        """Test classification task with AI service error."""
        # Create tax filing
        tax_filing = TaxFiling.objects.create(
            tenant_id=tenant_a.id,
            period_start=date.today() - timedelta(days=30),
            period_end=date.today(),
            liability_amount=Decimal("1000.00"),
            filing_status="pending",
            tax_year=2024,
            jurisdiction="Federal",
            country_code="US",
            due_date=date.today() + timedelta(days=30)
        )
        
        # Create test transaction
        Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-CLASS-002",
            amount=Decimal("500.00"),
            currency="USD",
            txn_date=date.today() - timedelta(days=15),
            status="matched"
        )
        
        # Mock AI service error
        with patch('compliance.tasks.classify_tax_sync') as mock_classify:
            mock_classify.side_effect = Exception("AI service unavailable")
            
            result = run_classification_task(str(tenant_a.id), str(tax_filing.id))
            
            assert result['status'] == 'error'
            assert 'AI classification failed' in result['message']
            assert result['processed_count'] == 0
    
    def test_run_bulk_classification_task(self, tenant_a):
        """Test bulk classification task."""
        # Create multiple tax filings
        tax_filings = []
        for i in range(3):
            tax_filing = TaxFiling.objects.create(
                tenant_id=tenant_a.id,
                period_start=date.today() - timedelta(days=30 + i*10),
                period_end=date.today() - timedelta(days=i*10),
                liability_amount=Decimal(f"{1000 + i*100}.00"),
                filing_status="pending",
                tax_year=2024,
                jurisdiction="Federal",
                country_code="US",
                due_date=date.today() + timedelta(days=30)
            )
            tax_filings.append(tax_filing)
        
        # Mock successful classification
        with patch('compliance.tasks.run_classification_task') as mock_classify:
            mock_classify.return_value = {
                'status': 'success',
                'processed_count': 1,
                'message': 'Classification completed'
            }
            
            tax_filing_ids = [str(tf.id) for tf in tax_filings]
            result = run_bulk_classification_task(str(tenant_a.id), tax_filing_ids)
            
            assert result['status'] == 'success'
            assert result['total_processed'] == 3
            assert len(result['results']) == 3
    
    def test_cleanup_old_classifications(self, tenant_a):
        """Test cleanup of old classification data."""
        # Create old tax filing
        old_filing = TaxFiling.objects.create(
            tenant_id=tenant_a.id,
            period_start=date.today() - timedelta(days=100),
            period_end=date.today() - timedelta(days=70),
            liability_amount=Decimal("1000.00"),
            filing_status="submitted",
            tax_year=2023,
            jurisdiction="Federal",
            country_code="US",
            due_date=date.today() - timedelta(days=70),
            ai_processed=True,
            ai_processed_at=timezone.now() - timedelta(days=100)
        )
        
        # Create old transaction
        old_transaction = Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-OLD-001",
            amount=Decimal("500.00"),
            currency="USD",
            txn_date=date.today() - timedelta(days=100),
            status="matched",
            ai_classified=True,
            ai_confidence=0.95,
            ai_reasoning="Old classification"
        )
        
        # Mock the datetime to make them old
        with patch('compliance.tasks.timezone.now') as mock_now:
            mock_now.return_value = timezone.now()
            
            result = cleanup_old_classifications(str(tenant_a.id), days_old=90)
            
            assert result['status'] == 'success'
            assert result['filings_reset'] == 1
            assert result['transactions_reset'] == 1
            
            # Verify data was reset
            old_filing.refresh_from_db()
            old_transaction.refresh_from_db()
            assert old_filing.ai_processed is False
            assert old_transaction.ai_classified is False
    
    def test_update_tax_rules_from_classifications(self, tenant_a):
        """Test updating tax rules from classification results."""
        # Create tax category
        category = TaxCategory.objects.create(
            tenant_id=tenant_a.id,
            name="OFFICE_SUPPLIES",
            description="Office supplies and equipment",
            is_active=True
        )
        
        # Create classified transactions
        for i in range(10):
            Transaction.objects.create(
                tenant_id=tenant_a.id,
                source="BANK",
                reference_no=f"TXN-RULE-{i+1:03d}",
                amount=Decimal(f"{100 + i*10}.00"),
                currency="USD",
                txn_date=date.today() - timedelta(days=i),
                status="matched",
                tax_category=category,
                ai_classified=True,
                ai_confidence=0.9
            )
        
        result = update_tax_rules_from_classifications(str(tenant_a.id))
        
        assert result['status'] == 'success'
        assert result['rules_updated'] == 1
        assert result['categories_analyzed'] == 1
        
        # Verify tax rule was created
        tax_rule = TaxRule.objects.filter(
            tenant_id=tenant_a.id,
            rule_name__contains="AI-Generated Rule for OFFICE_SUPPLIES"
        ).first()
        assert tax_rule is not None
        assert tax_rule.ai_generated is True
    
    def test_classification_task_with_real_data(self, tenant_a):
        """Test classification task with realistic data."""
        # Create tax filing
        tax_filing = TaxFiling.objects.create(
            tenant_id=tenant_a.id,
            period_start=date.today() - timedelta(days=30),
            period_end=date.today(),
            liability_amount=Decimal("5000.00"),
            filing_status="pending",
            tax_year=2024,
            jurisdiction="Federal",
            country_code="US",
            due_date=date.today() + timedelta(days=30)
        )
        
        # Create various transactions
        transactions_data = [
            {"amount": 100.00, "description": "Office supplies", "source": "BANK"},
            {"amount": 500.00, "description": "Software license", "source": "BANK"},
            {"amount": 200.00, "description": "Business meals", "source": "BANK"},
            {"amount": 1000.00, "description": "Equipment purchase", "source": "BANK"},
        ]
        
        for i, data in enumerate(transactions_data):
            Transaction.objects.create(
                tenant_id=tenant_a.id,
                source=data["source"],
                reference_no=f"TXN-REAL-{i+1:03d}",
                amount=Decimal(str(data["amount"])),
                currency="USD",
                txn_date=date.today() - timedelta(days=15 + i*5),
                status="matched",
                description=data["description"]
            )
        
        # Mock AI classification response
        mock_response = {
            'classifications': [
                {
                    'transaction_id': str(Transaction.objects.filter(description="Office supplies").first().id),
                    'category': 'OFFICE_SUPPLIES',
                    'confidence_score': 0.95,
                    'reasoning': 'Transaction description matches office supplies pattern'
                },
                {
                    'transaction_id': str(Transaction.objects.filter(description="Software license").first().id),
                    'category': 'SOFTWARE_EXPENSE',
                    'confidence_score': 0.88,
                    'reasoning': 'Software-related expense identified'
                }
            ]
        }
        
        with patch('compliance.tasks.classify_tax_sync') as mock_classify:
            mock_classify.return_value = mock_response
            
            result = run_classification_task(str(tenant_a.id), str(tax_filing.id))
            
            assert result['status'] == 'success'
            assert result['processed_count'] == 2
            assert result['total_transactions'] == 4
            
            # Verify tax categories were created
            office_supplies_category = TaxCategory.objects.filter(
                tenant_id=tenant_a.id,
                name="OFFICE_SUPPLIES"
            ).first()
            assert office_supplies_category is not None
            
            software_category = TaxCategory.objects.filter(
                tenant_id=tenant_a.id,
                name="SOFTWARE_EXPENSE"
            ).first()
            assert software_category is not None
    
    def test_classification_task_performance(self, tenant_a):
        """Test classification task performance with multiple transactions."""
        # Create tax filing
        tax_filing = TaxFiling.objects.create(
            tenant_id=tenant_a.id,
            period_start=date.today() - timedelta(days=30),
            period_end=date.today(),
            liability_amount=Decimal("10000.00"),
            filing_status="pending",
            tax_year=2024,
            jurisdiction="Federal",
            country_code="US",
            due_date=date.today() + timedelta(days=30)
        )
        
        # Create multiple transactions
        for i in range(50):
            Transaction.objects.create(
                tenant_id=tenant_a.id,
                source="BANK",
                reference_no=f"TXN-PERF-{i+1:03d}",
                amount=Decimal(f"{100 + i*10}.00"),
                currency="USD",
                txn_date=date.today() - timedelta(days=15 + i),
                status="matched"
            )
        
        # Mock AI classification response
        mock_response = {
            'classifications': [
                {
                    'transaction_id': str(Transaction.objects.first().id),
                    'category': 'GENERAL_EXPENSE',
                    'confidence_score': 0.9,
                    'reasoning': 'General business expense'
                }
            ]
        }
        
        with patch('compliance.tasks.classify_tax_sync') as mock_classify:
            mock_classify.return_value = mock_response
            
            result = run_classification_task(str(tenant_a.id), str(tax_filing.id))
            
            assert result['status'] == 'success'
            assert result['total_transactions'] == 50
            assert result['processed_count'] == 1
