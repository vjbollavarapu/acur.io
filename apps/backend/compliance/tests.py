"""
Compliance app tests.

Tests for tax rules and filings models and views.
"""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from decimal import Decimal
from datetime import date, datetime, timedelta
import uuid

from .models import TaxRule, TaxFiling, TaxCategory
from core.models import BaseTenantModel

User = get_user_model()


class TaxRuleModelTest(TestCase):
    """Test TaxRule model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.tenant_id = uuid.uuid4()
    
    def test_create_tax_rule(self):
        """Test creating a tax rule."""
        tax_rule = TaxRule.objects.create(
            tenant_id=self.tenant_id,
            country_code='US',
            jurisdiction='California',
            rule_name='State Income Tax',
            rate=Decimal('0.0933'),
            effective_date=date.today(),
            created_by=self.user
        )
        
        self.assertEqual(tax_rule.country_code, 'US')
        self.assertEqual(tax_rule.jurisdiction, 'California')
        self.assertEqual(tax_rule.rule_name, 'State Income Tax')
        self.assertEqual(tax_rule.rate, Decimal('0.0933'))
        self.assertEqual(tax_rule.effective_date, date.today())
        self.assertTrue(tax_rule.is_active)
    
    def test_tax_rule_str(self):
        """Test tax rule string representation."""
        tax_rule = TaxRule.objects.create(
            tenant_id=self.tenant_id,
            country_code='US',
            jurisdiction='California',
            rule_name='State Income Tax',
            rate=Decimal('0.0933'),
            effective_date=date.today(),
            created_by=self.user
        )
        
        expected = "US - California - State Income Tax (9.33%)"
        self.assertEqual(str(tax_rule), expected)
    
    def test_tax_rule_is_current(self):
        """Test tax rule current status."""
        # Current rule
        current_rule = TaxRule.objects.create(
            tenant_id=self.tenant_id,
            country_code='US',
            jurisdiction='California',
            rule_name='Current Rule',
            rate=Decimal('0.0933'),
            effective_date=date.today() - timedelta(days=30),
            created_by=self.user
        )
        self.assertTrue(current_rule.is_current())
        
        # Future rule
        future_rule = TaxRule.objects.create(
            tenant_id=self.tenant_id,
            country_code='US',
            jurisdiction='California',
            rule_name='Future Rule',
            rate=Decimal('0.0933'),
            effective_date=date.today() + timedelta(days=30),
            created_by=self.user
        )
        self.assertFalse(future_rule.is_current())
        
        # Expired rule
        expired_rule = TaxRule.objects.create(
            tenant_id=self.tenant_id,
            country_code='US',
            jurisdiction='California',
            rule_name='Expired Rule',
            rate=Decimal('0.0933'),
            effective_date=date.today() - timedelta(days=60),
            expiry_date=date.today() - timedelta(days=30),
            created_by=self.user
        )
        self.assertFalse(expired_rule.is_current())
    
    def test_tax_rule_get_rate_percentage(self):
        """Test tax rule rate percentage."""
        tax_rule = TaxRule.objects.create(
            tenant_id=self.tenant_id,
            country_code='US',
            jurisdiction='California',
            rule_name='State Income Tax',
            rate=Decimal('0.0933'),
            effective_date=date.today(),
            created_by=self.user
        )
        
        self.assertEqual(tax_rule.get_rate_percentage(), 9.33)
    
    def test_tax_rule_applies_to_amount(self):
        """Test tax rule amount applicability."""
        tax_rule = TaxRule.objects.create(
            tenant_id=self.tenant_id,
            country_code='US',
            jurisdiction='California',
            rule_name='State Income Tax',
            rate=Decimal('0.0933'),
            effective_date=date.today(),
            minimum_threshold=Decimal('1000.00'),
            maximum_threshold=Decimal('100000.00'),
            created_by=self.user
        )
        
        # Amount within range
        self.assertTrue(tax_rule.applies_to_amount(Decimal('50000.00')))
        
        # Amount below minimum
        self.assertFalse(tax_rule.applies_to_amount(Decimal('500.00')))
        
        # Amount above maximum
        self.assertFalse(tax_rule.applies_to_amount(Decimal('150000.00')))
    
    def test_tax_rule_calculate_tax(self):
        """Test tax calculation."""
        tax_rule = TaxRule.objects.create(
            tenant_id=self.tenant_id,
            country_code='US',
            jurisdiction='California',
            rule_name='State Income Tax',
            rate=Decimal('0.0933'),
            effective_date=date.today(),
            created_by=self.user
        )
        
        # Calculate tax for amount within range
        tax_amount = tax_rule.calculate_tax(Decimal('10000.00'))
        expected = Decimal('10000.00') * Decimal('0.0933')
        self.assertEqual(tax_amount, expected)
        
        # Calculate tax for amount outside range
        tax_rule.minimum_threshold = Decimal('20000.00')
        tax_rule.save()
        tax_amount = tax_rule.calculate_tax(Decimal('10000.00'))
        self.assertEqual(tax_amount, Decimal('0.00'))


class TaxFilingModelTest(TestCase):
    """Test TaxFiling model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.tenant_id = uuid.uuid4()
    
    def test_create_tax_filing(self):
        """Test creating a tax filing."""
        tax_filing = TaxFiling.objects.create(
            tenant_id=self.tenant_id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 12, 31),
            liability_amount=Decimal('10000.00'),
            tax_year=2024,
            jurisdiction='California',
            country_code='US',
            due_date=date(2025, 4, 15),
            created_by=self.user
        )
        
        self.assertEqual(tax_filing.period_start, date(2024, 1, 1))
        self.assertEqual(tax_filing.period_end, date(2024, 12, 31))
        self.assertEqual(tax_filing.liability_amount, Decimal('10000.00'))
        self.assertEqual(tax_filing.filing_status, 'pending')
        self.assertEqual(tax_filing.tax_year, 2024)
    
    def test_tax_filing_str(self):
        """Test tax filing string representation."""
        tax_filing = TaxFiling.objects.create(
            tenant_id=self.tenant_id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 12, 31),
            liability_amount=Decimal('10000.00'),
            tax_year=2024,
            jurisdiction='California',
            country_code='US',
            due_date=date(2025, 4, 15),
            created_by=self.user
        )
        
        expected = "US - California - 2024 (pending)"
        self.assertEqual(str(tax_filing), expected)
    
    def test_tax_filing_is_overdue(self):
        """Test tax filing overdue status."""
        # Overdue filing
        overdue_filing = TaxFiling.objects.create(
            tenant_id=self.tenant_id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 12, 31),
            liability_amount=Decimal('10000.00'),
            tax_year=2024,
            jurisdiction='California',
            country_code='US',
            due_date=date.today() - timedelta(days=30),
            created_by=self.user
        )
        self.assertTrue(overdue_filing.is_overdue())
        
        # Not overdue filing
        current_filing = TaxFiling.objects.create(
            tenant_id=self.tenant_id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 12, 31),
            liability_amount=Decimal('10000.00'),
            tax_year=2024,
            jurisdiction='California',
            country_code='US',
            due_date=date.today() + timedelta(days=30),
            created_by=self.user
        )
        self.assertFalse(current_filing.is_overdue())
        
        # Submitted filing (not overdue)
        submitted_filing = TaxFiling.objects.create(
            tenant_id=self.tenant_id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 12, 31),
            liability_amount=Decimal('10000.00'),
            tax_year=2024,
            jurisdiction='California',
            country_code='US',
            due_date=date.today() - timedelta(days=30),
            filing_status='submitted',
            created_by=self.user
        )
        self.assertFalse(submitted_filing.is_overdue())
    
    def test_tax_filing_is_due_soon(self):
        """Test tax filing due soon status."""
        # Due soon filing
        due_soon_filing = TaxFiling.objects.create(
            tenant_id=self.tenant_id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 12, 31),
            liability_amount=Decimal('10000.00'),
            tax_year=2024,
            jurisdiction='California',
            country_code='US',
            due_date=date.today() + timedelta(days=15),
            created_by=self.user
        )
        self.assertTrue(due_soon_filing.is_due_soon())
        
        # Not due soon filing
        not_due_soon_filing = TaxFiling.objects.create(
            tenant_id=self.tenant_id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 12, 31),
            liability_amount=Decimal('10000.00'),
            tax_year=2024,
            jurisdiction='California',
            country_code='US',
            due_date=date.today() + timedelta(days=60),
            created_by=self.user
        )
        self.assertFalse(not_due_soon_filing.is_due_soon())
    
    def test_tax_filing_get_balance_due(self):
        """Test tax filing balance due calculation."""
        tax_filing = TaxFiling.objects.create(
            tenant_id=self.tenant_id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 12, 31),
            liability_amount=Decimal('10000.00'),
            tax_year=2024,
            jurisdiction='California',
            country_code='US',
            due_date=date(2025, 4, 15),
            created_by=self.user
        )
        
        # No payments made
        self.assertEqual(tax_filing.get_balance_due(), Decimal('10000.00'))
        
        # Partial payment made
        tax_filing.payment_amount = Decimal('3000.00')
        tax_filing.save()
        self.assertEqual(tax_filing.get_balance_due(), Decimal('7000.00'))
        
        # Full payment made
        tax_filing.payment_amount = Decimal('10000.00')
        tax_filing.save()
        self.assertEqual(tax_filing.get_balance_due(), Decimal('0.00'))
    
    def test_tax_filing_is_fully_paid(self):
        """Test tax filing payment status."""
        tax_filing = TaxFiling.objects.create(
            tenant_id=self.tenant_id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 12, 31),
            liability_amount=Decimal('10000.00'),
            tax_year=2024,
            jurisdiction='California',
            country_code='US',
            due_date=date(2025, 4, 15),
            created_by=self.user
        )
        
        # Not fully paid
        self.assertFalse(tax_filing.is_fully_paid())
        
        # Fully paid
        tax_filing.payment_amount = Decimal('10000.00')
        tax_filing.save()
        self.assertTrue(tax_filing.is_fully_paid())
    
    def test_tax_filing_submit(self):
        """Test tax filing submission."""
        tax_filing = TaxFiling.objects.create(
            tenant_id=self.tenant_id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 12, 31),
            liability_amount=Decimal('10000.00'),
            tax_year=2024,
            jurisdiction='California',
            country_code='US',
            due_date=date(2025, 4, 15),
            created_by=self.user
        )
        
        tax_filing.submit(user=self.user)
        
        self.assertEqual(tax_filing.filing_status, 'submitted')
        self.assertIsNotNone(tax_filing.submitted_at)
        self.assertEqual(tax_filing.updated_by, self.user)
    
    def test_tax_filing_approve(self):
        """Test tax filing approval."""
        tax_filing = TaxFiling.objects.create(
            tenant_id=self.tenant_id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 12, 31),
            liability_amount=Decimal('10000.00'),
            tax_year=2024,
            jurisdiction='California',
            country_code='US',
            due_date=date(2025, 4, 15),
            filing_status='submitted',
            created_by=self.user
        )
        
        tax_filing.approve(user=self.user, notes='Approved by user')
        
        self.assertEqual(tax_filing.filing_status, 'approved')
        self.assertEqual(tax_filing.reviewed_by, self.user)
        self.assertEqual(tax_filing.review_notes, 'Approved by user')
        self.assertIsNotNone(tax_filing.reviewed_at)
    
    def test_tax_filing_reject(self):
        """Test tax filing rejection."""
        tax_filing = TaxFiling.objects.create(
            tenant_id=self.tenant_id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 12, 31),
            liability_amount=Decimal('10000.00'),
            tax_year=2024,
            jurisdiction='California',
            country_code='US',
            due_date=date(2025, 4, 15),
            filing_status='submitted',
            created_by=self.user
        )
        
        tax_filing.reject(user=self.user, notes='Rejected by user')
        
        self.assertEqual(tax_filing.filing_status, 'rejected')
        self.assertEqual(tax_filing.reviewed_by, self.user)
        self.assertEqual(tax_filing.review_notes, 'Rejected by user')
        self.assertIsNotNone(tax_filing.reviewed_at)


class TaxCategoryModelTest(TestCase):
    """Test TaxCategory model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.tenant_id = uuid.uuid4()
    
    def test_create_tax_category(self):
        """Test creating a tax category."""
        tax_category = TaxCategory.objects.create(
            tenant_id=self.tenant_id,
            name='Office Supplies',
            category_code='OFFICE',
            description='Office supplies and equipment',
            is_deductible=True,
            created_by=self.user
        )
        
        self.assertEqual(tax_category.name, 'Office Supplies')
        self.assertEqual(tax_category.category_code, 'OFFICE')
        self.assertEqual(tax_category.description, 'Office supplies and equipment')
        self.assertTrue(tax_category.is_deductible)
        self.assertTrue(tax_category.is_active)
    
    def test_tax_category_str(self):
        """Test tax category string representation."""
        tax_category = TaxCategory.objects.create(
            tenant_id=self.tenant_id,
            name='Office Supplies',
            category_code='OFFICE',
            created_by=self.user
        )
        
        expected = "Office Supplies (OFFICE)"
        self.assertEqual(str(tax_category), expected)
    
    def test_tax_category_get_all_keywords(self):
        """Test tax category keywords including parent categories."""
        # Create parent category
        parent_category = TaxCategory.objects.create(
            tenant_id=self.tenant_id,
            name='Business Expenses',
            category_code='BUSINESS',
            keywords=['business', 'expense'],
            created_by=self.user
        )
        
        # Create child category
        child_category = TaxCategory.objects.create(
            tenant_id=self.tenant_id,
            name='Office Supplies',
            category_code='OFFICE',
            parent_category=parent_category,
            keywords=['office', 'supplies'],
            created_by=self.user
        )
        
        # Test child category keywords
        all_keywords = child_category.get_all_keywords()
        expected_keywords = ['business', 'expense', 'office', 'supplies']
        self.assertEqual(set(all_keywords), set(expected_keywords))
    
    def test_tax_category_is_parent(self):
        """Test tax category parent status."""
        # Create parent category
        parent_category = TaxCategory.objects.create(
            tenant_id=self.tenant_id,
            name='Business Expenses',
            category_code='BUSINESS',
            created_by=self.user
        )
        
        # Create child category
        child_category = TaxCategory.objects.create(
            tenant_id=self.tenant_id,
            name='Office Supplies',
            category_code='OFFICE',
            parent_category=parent_category,
            created_by=self.user
        )
        
        self.assertTrue(parent_category.is_parent())
        self.assertFalse(child_category.is_parent())
    
    def test_tax_category_is_child(self):
        """Test tax category child status."""
        # Create parent category
        parent_category = TaxCategory.objects.create(
            tenant_id=self.tenant_id,
            name='Business Expenses',
            category_code='BUSINESS',
            created_by=self.user
        )
        
        # Create child category
        child_category = TaxCategory.objects.create(
            tenant_id=self.tenant_id,
            name='Office Supplies',
            category_code='OFFICE',
            parent_category=parent_category,
            created_by=self.user
        )
        
        self.assertFalse(parent_category.is_child())
        self.assertTrue(child_category.is_child())