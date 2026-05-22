"""
Test audit trail functionality.

Tests the automatic CRUD logging for all models.
"""

import pytest
from unittest.mock import Mock, patch
from decimal import Decimal
from datetime import date
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone

from audit_trail.models import AuditLog
from audit_trail.signals import set_audit_context, clear_audit_context
from accounts.models import Tenant, User, Membership
from reconciliation.models import Transaction
from compliance.models import TaxRule, TaxFiling

User = get_user_model()


@pytest.mark.django_db
class TestAuditTrail:
    """Test cases for audit trail functionality."""
    
    def test_audit_log_model_creation(self, tenant_a):
        """Test AuditLog model creation."""
        user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123"
        )
        
        # Create audit log entry
        audit_log = AuditLog.objects.create(
            tenant_id=tenant_a.id,
            action='CREATE',
            model_name='test.Model',
            record_id=tenant_a.id,
            changes={'name': {'old': None, 'new': 'Test'}},
            actor=user,
            ip_address='127.0.0.1',
            user_agent='Test Agent'
        )
        
        assert audit_log.tenant_id == tenant_a.id
        assert audit_log.action == 'CREATE'
        assert audit_log.model_name == 'test.Model'
        assert audit_log.actor == user
        assert audit_log.ip_address == '127.0.0.1'
        assert audit_log.user_agent == 'Test Agent'
        assert audit_log.timestamp is not None
    
    def test_audit_log_helper_methods(self, tenant_a):
        """Test AuditLog helper methods."""
        user = User.objects.create_user(
            username="testuser2",
            email="test2@example.com",
            password="testpass123"
        )
        
        # Test log_create
        audit_log = AuditLog.log_create(
            instance=tenant_a,
            actor=user,
            ip_address='127.0.0.1'
        )
        
        assert audit_log.action == 'CREATE'
        assert audit_log.model_name == 'accounts.tenant'
        assert audit_log.record_id == tenant_a.id
        assert audit_log.actor == user
        
        # Test log_update
        changes = {'name': {'old': 'Old Name', 'new': 'New Name'}}
        audit_log = AuditLog.log_update(
            instance=tenant_a,
            actor=user,
            changes=changes
        )
        
        assert audit_log.action == 'UPDATE'
        assert audit_log.changes == changes
        
        # Test log_delete
        audit_log = AuditLog.log_delete(
            instance=tenant_a,
            actor=user
        )
        
        assert audit_log.action == 'DELETE'
    
    def test_automatic_crud_logging_create(self, tenant_a):
        """Test automatic logging of CREATE operations."""
        # Set audit context
        user = User.objects.create_user(
            username="testuser3",
            email="test3@example.com",
            password="testpass123"
        )
        set_audit_context(user=user, ip_address='127.0.0.1', user_agent='Test Agent')
        
        # Create a transaction (should trigger audit log)
        transaction = Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-AUDIT-001",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        # Check that audit log was created
        audit_logs = AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='reconciliation.transaction',
            record_id=transaction.id
        )
        
        assert audit_logs.count() == 1
        audit_log = audit_logs.first()
        assert audit_log.action == 'CREATE'
        assert audit_log.actor == user
        assert audit_log.ip_address == '127.0.0.1'
        assert audit_log.user_agent == 'Test Agent'
        
        # Clean up
        clear_audit_context()
    
    def test_automatic_crud_logging_update(self, tenant_a):
        """Test automatic logging of UPDATE operations."""
        # Set audit context
        user = User.objects.create_user(
            username="testuser4",
            email="test4@example.com",
            password="testpass123"
        )
        set_audit_context(user=user, ip_address='127.0.0.1', user_agent='Test Agent')
        
        # Create a transaction
        transaction = Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-AUDIT-002",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        # Clear the CREATE audit log
        AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='reconciliation.transaction',
            record_id=transaction.id,
            action='CREATE'
        ).delete()
        
        # Update the transaction
        transaction.amount = Decimal("1500.00")
        transaction.status = "matched"
        transaction.save()
        
        # Check that audit log was created for UPDATE
        audit_logs = AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='reconciliation.transaction',
            record_id=transaction.id,
            action='UPDATE'
        )
        
        assert audit_logs.count() == 1
        audit_log = audit_logs.first()
        assert audit_log.action == 'UPDATE'
        assert audit_log.actor == user
        assert 'amount' in audit_log.changes
        assert 'status' in audit_log.changes
        
        # Clean up
        clear_audit_context()
    
    def test_automatic_crud_logging_delete(self, tenant_a):
        """Test automatic logging of DELETE operations."""
        # Set audit context
        user = User.objects.create_user(
            username="testuser5",
            email="test5@example.com",
            password="testpass123"
        )
        set_audit_context(user=user, ip_address='127.0.0.1', user_agent='Test Agent')
        
        # Create a transaction
        transaction = Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-AUDIT-003",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        # Clear previous audit logs
        AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='reconciliation.transaction',
            record_id=transaction.id
        ).delete()
        
        # Delete the transaction
        transaction.delete()
        
        # Check that audit log was created for DELETE
        audit_logs = AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='reconciliation.transaction',
            record_id=transaction.id,
            action='DELETE'
        )
        
        assert audit_logs.count() == 1
        audit_log = audit_logs.first()
        assert audit_log.action == 'DELETE'
        assert audit_log.actor == user
        
        # Clean up
        clear_audit_context()
    
    def test_audit_logging_without_context(self, tenant_a):
        """Test audit logging when no context is set."""
        # Create a transaction without setting audit context
        transaction = Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-AUDIT-004",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        # Check that audit log was still created (with no actor)
        audit_logs = AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='reconciliation.transaction',
            record_id=transaction.id
        )
        
        assert audit_logs.count() == 1
        audit_log = audit_logs.first()
        assert audit_log.action == 'CREATE'
        assert audit_log.actor is None
    
    def test_audit_logging_multiple_models(self, tenant_a):
        """Test audit logging for multiple model types."""
        # Set audit context
        user = User.objects.create_user(
            username="testuser6",
            email="test6@example.com",
            password="testpass123"
        )
        set_audit_context(user=user, ip_address='127.0.0.1', user_agent='Test Agent')
        
        # Create different types of models
        transaction = Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-AUDIT-005",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        tax_rule = TaxRule.objects.create(
            tenant_id=tenant_a.id,
            country_code="US",
            jurisdiction="California",
            rule_name="Sales Tax",
            rate=Decimal("0.0875"),
            effective_date=date.today()
        )
        
        tax_filing = TaxFiling.objects.create(
            tenant_id=tenant_a.id,
            period_start=date.today() - timezone.timedelta(days=30),
            period_end=date.today(),
            liability_amount=Decimal("1000.00"),
            filing_status="pending",
            tax_year=2024,
            jurisdiction="Federal",
            country_code="US",
            due_date=date.today() + timezone.timedelta(days=30)
        )
        
        # Check that audit logs were created for all models
        transaction_logs = AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='reconciliation.transaction',
            record_id=transaction.id
        )
        assert transaction_logs.count() == 1
        
        tax_rule_logs = AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='compliance.taxrule',
            record_id=tax_rule.id
        )
        assert tax_rule_logs.count() == 1
        
        tax_filing_logs = AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='compliance.taxfiling',
            record_id=tax_filing.id
        )
        assert tax_filing_logs.count() == 1
        
        # Clean up
        clear_audit_context()
    
    def test_audit_logging_field_changes(self, tenant_a):
        """Test audit logging with field change tracking."""
        # Set audit context
        user = User.objects.create_user(
            username="testuser7",
            email="test7@example.com",
            password="testpass123"
        )
        set_audit_context(user=user, ip_address='127.0.0.1', user_agent='Test Agent')
        
        # Create a transaction
        transaction = Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-AUDIT-006",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        # Clear CREATE audit log
        AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='reconciliation.transaction',
            record_id=transaction.id,
            action='CREATE'
        ).delete()
        
        # Update multiple fields
        transaction.amount = Decimal("2000.00")
        transaction.status = "matched"
        transaction.currency = "EUR"
        transaction.save()
        
        # Check that audit log contains field changes
        audit_log = AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='reconciliation.transaction',
            record_id=transaction.id,
            action='UPDATE'
        ).first()
        
        assert audit_log is not None
        assert 'amount' in audit_log.changes
        assert 'status' in audit_log.changes
        assert 'currency' in audit_log.changes
        
        # Verify change values
        assert audit_log.changes['amount']['old'] == 1000.0
        assert audit_log.changes['amount']['new'] == 2000.0
        assert audit_log.changes['status']['old'] == 'unmatched'
        assert audit_log.changes['status']['new'] == 'matched'
        assert audit_log.changes['currency']['old'] == 'USD'
        assert audit_log.changes['currency']['new'] == 'EUR'
        
        # Clean up
        clear_audit_context()
    
    def test_audit_logging_tenant_isolation(self, tenant_a, tenant_b):
        """Test that audit logs are properly isolated by tenant."""
        # Set audit context
        user = User.objects.create_user(
            username="testuser8",
            email="test8@example.com",
            password="testpass123"
        )
        set_audit_context(user=user, ip_address='127.0.0.1', user_agent='Test Agent')
        
        # Create transactions for different tenants
        transaction_a = Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-AUDIT-A-001",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        transaction_b = Transaction.objects.create(
            tenant_id=tenant_b.id,
            source="BANK",
            reference_no="TXN-AUDIT-B-001",
            amount=Decimal("2000.00"),
            currency="EUR",
            txn_date=date.today(),
            status="unmatched"
        )
        
        # Check that audit logs are tenant-isolated
        tenant_a_logs = AuditLog.objects.filter(tenant_id=tenant_a.id)
        tenant_b_logs = AuditLog.objects.filter(tenant_id=tenant_b.id)
        
        assert tenant_a_logs.count() == 1
        assert tenant_b_logs.count() == 1
        
        # Verify correct tenant association
        assert tenant_a_logs.first().record_id == transaction_a.id
        assert tenant_b_logs.first().record_id == transaction_b.id
        
        # Clean up
        clear_audit_context()
    
    def test_audit_logging_performance(self, tenant_a):
        """Test audit logging performance with multiple operations."""
        # Set audit context
        user = User.objects.create_user(
            username="testuser9",
            email="test9@example.com",
            password="testpass123"
        )
        set_audit_context(user=user, ip_address='127.0.0.1', user_agent='Test Agent')
        
        # Create multiple transactions
        transactions = []
        for i in range(10):
            transaction = Transaction.objects.create(
                tenant_id=tenant_a.id,
                source="BANK",
                reference_no=f"TXN-PERF-{i+1:03d}",
                amount=Decimal(f"{1000 + i*100}.00"),
                currency="USD",
                txn_date=date.today(),
                status="unmatched"
            )
            transactions.append(transaction)
        
        # Check that audit logs were created for all transactions
        audit_logs = AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='reconciliation.transaction',
            action='CREATE'
        )
        
        assert audit_logs.count() == 10
        
        # Update all transactions
        for transaction in transactions:
            transaction.amount = transaction.amount * 2
            transaction.status = "matched"
            transaction.save()
        
        # Check that UPDATE audit logs were created
        update_logs = AuditLog.objects.filter(
            tenant_id=tenant_a.id,
            model_name='reconciliation.transaction',
            action='UPDATE'
        )
        
        assert update_logs.count() == 10
        
        # Clean up
        clear_audit_context()
