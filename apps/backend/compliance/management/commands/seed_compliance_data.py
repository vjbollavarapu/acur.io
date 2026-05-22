from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import datetime, timedelta, date
from decimal import Decimal
from compliance.models import TaxRule, TaxFiling, TaxCategory
import uuid

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed Compliance data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Seeding Compliance data...')
        
        # Clear existing data
        TaxRule.objects.all().delete()
        TaxFiling.objects.all().delete()
        TaxCategory.objects.all().delete()
        
        # Create a test tenant ID
        tenant_id = uuid.uuid4()
        
        # Create Tax Categories
        categories_data = [
            {
                'name': 'Business Expenses',
                'description': 'Deductible business expenses',
                'category_code': 'BUS_EXP',
                'keywords': ['office', 'supplies', 'utilities', 'rent'],
                'is_deductible': True,
                'tax_rate': Decimal('0.0000')
            },
            {
                'name': 'Equipment & Assets',
                'description': 'Business equipment and capital assets',
                'category_code': 'EQUIP',
                'keywords': ['computer', 'software', 'equipment', 'furniture'],
                'is_deductible': True,
                'tax_rate': Decimal('0.0000')
            },
            {
                'name': 'Professional Services',
                'description': 'Legal, accounting, and consulting services',
                'category_code': 'PROF_SVC',
                'keywords': ['legal', 'accounting', 'consulting', 'professional'],
                'is_deductible': True,
                'tax_rate': Decimal('0.0000')
            },
            {
                'name': 'Travel & Entertainment',
                'description': 'Business travel and entertainment expenses',
                'category_code': 'TRAVEL',
                'keywords': ['travel', 'meals', 'entertainment', 'hotel'],
                'is_deductible': True,
                'tax_rate': Decimal('0.5000')
            }
        ]
        
        for cat_item in categories_data:
            category = TaxCategory.objects.create(
                tenant_id=tenant_id,
                **cat_item
            )
            self.stdout.write(f'Created Tax Category: {category.name}')
        
        # Create Tax Rules
        rules_data = [
            {
                'country_code': 'US',
                'jurisdiction': 'Federal',
                'rule_name': 'Home Office Deduction',
                'rate': Decimal('0.0000'),
                'effective_date': date(2024, 1, 1),
                'expiry_date': date(2024, 12, 31),
                'rule_type': 'deduction',
                'description': 'Deduction for home office expenses',
                'minimum_threshold': Decimal('0.00'),
                'maximum_threshold': Decimal('1500.00'),
                'ai_category': 'business_expense',
                'ai_confidence': 0.95,
                'ai_reasoning': 'Standard home office deduction rule',
                'is_active': True
            },
            {
                'country_code': 'US',
                'jurisdiction': 'Federal',
                'rule_name': 'Meal Expense Deduction',
                'rate': Decimal('0.5000'),
                'effective_date': date(2024, 1, 1),
                'expiry_date': date(2024, 12, 31),
                'rule_type': 'deduction',
                'description': 'Deduction for business meal expenses',
                'minimum_threshold': Decimal('0.00'),
                'maximum_threshold': None,
                'ai_category': 'business_meal',
                'ai_confidence': 0.90,
                'ai_reasoning': '50% deduction for business meals',
                'is_active': True
            },
            {
                'country_code': 'US',
                'jurisdiction': 'Federal',
                'rule_name': 'Equipment Depreciation',
                'rate': Decimal('0.0000'),
                'effective_date': date(2024, 1, 1),
                'expiry_date': date(2024, 12, 31),
                'rule_type': 'depreciation',
                'description': 'Depreciation rules for business equipment',
                'minimum_threshold': Decimal('0.00'),
                'maximum_threshold': None,
                'ai_category': 'equipment',
                'ai_confidence': 0.88,
                'ai_reasoning': 'Standard equipment depreciation rules',
                'is_active': True
            }
        ]
        
        for rule_item in rules_data:
            rule = TaxRule.objects.create(
                tenant_id=tenant_id,
                **rule_item
            )
            self.stdout.write(f'Created Tax Rule: {rule.rule_name}')
        
        # Create Tax Filings
        filings_data = [
            {
                'period_start': date(2024, 1, 1),
                'period_end': date(2024, 3, 31),
                'liability_amount': Decimal('18500.00'),
                'filing_status': 'submitted',
                'submitted_at': timezone.now() - timedelta(days=5),
                'filing_type': 'quarterly',
                'tax_year': 2024,
                'jurisdiction': 'Federal',
                'country_code': 'US',
                'payment_amount': Decimal('18500.00'),
                'payment_date': date(2024, 4, 10),
                'payment_method': 'electronic',
                'filing_reference': 'Q1-2024-001',
                'due_date': date(2024, 4, 15)
            },
            {
                'period_start': date(2024, 4, 1),
                'period_end': date(2024, 6, 30),
                'liability_amount': Decimal('0.00'),
                'filing_status': 'pending',
                'submitted_at': None,
                'filing_type': 'quarterly',
                'tax_year': 2024,
                'jurisdiction': 'Federal',
                'country_code': 'US',
                'payment_amount': Decimal('0.00'),
                'payment_date': None,
                'payment_method': None,
                'filing_reference': None,
                'due_date': date(2024, 7, 15)
            },
            {
                'period_start': date(2023, 1, 1),
                'period_end': date(2023, 12, 31),
                'liability_amount': Decimal('74500.00'),
                'filing_status': 'submitted',
                'submitted_at': timezone.now() - timedelta(days=30),
                'filing_type': 'annual',
                'tax_year': 2023,
                'jurisdiction': 'Federal',
                'country_code': 'US',
                'payment_amount': Decimal('72000.00'),
                'payment_date': date(2024, 3, 28),
                'payment_method': 'electronic',
                'filing_reference': '2023-ANNUAL-001',
                'due_date': date(2024, 4, 15)
            }
        ]
        
        for filing_item in filings_data:
            filing = TaxFiling.objects.create(
                tenant_id=tenant_id,
                **filing_item
            )
            self.stdout.write(f'Created Tax Filing: {filing.filing_type} {filing.tax_year} - {filing.filing_status}')
        
        
        self.stdout.write(
            self.style.SUCCESS('Successfully seeded Compliance data!')
        )
