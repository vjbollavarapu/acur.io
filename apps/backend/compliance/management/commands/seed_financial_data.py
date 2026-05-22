"""
Management command to seed financial data for compliance models.

Creates sample TrialBalance and FinancialReport data for testing.
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from decimal import Decimal
from datetime import date, timedelta
import json
import random

from compliance.models import TrialBalance, FinancialReport
from accounts.models import User, Tenant


class Command(BaseCommand):
    help = 'Seed financial data for compliance models'

    def add_arguments(self, parser):
        parser.add_argument(
            '--tenant-id',
            type=str,
            help='Tenant ID to seed data for (optional)',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    def handle(self, *args, **options):
        tenant_id = options.get('tenant_id')
        clear_existing = options.get('clear', False)

        # Get or create tenant
        if tenant_id:
            try:
                tenant = Tenant.objects.get(id=tenant_id)
            except Tenant.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f'Tenant with ID {tenant_id} not found')
                )
                return
        else:
            # Use the first tenant
            tenant = Tenant.objects.first()
            if not tenant:
                self.stdout.write(
                    self.style.ERROR('No tenants found. Please create a tenant first.')
                )
                return

        # Get a user for the tenant
        user = User.objects.filter(
            memberships__tenant=tenant,
            memberships__is_active=True
        ).first()

        if not user:
            self.stdout.write(
                self.style.ERROR(f'No active users found for tenant {tenant.name}')
            )
            return

        self.stdout.write(f'Seeding data for tenant: {tenant.name}')

        # Clear existing data if requested
        if clear_existing:
            TrialBalance.objects.filter(tenant=tenant).delete()
            FinancialReport.objects.filter(tenant=tenant).delete()
            self.stdout.write('Cleared existing financial data')

        # Create Trial Balance data
        self.create_trial_balance_data(tenant, user)
        
        # Create Financial Reports
        self.create_financial_reports(tenant, user)

        self.stdout.write(
            self.style.SUCCESS('Successfully seeded financial data')
        )

    def create_trial_balance_data(self, tenant, user):
        """Create sample trial balance data."""
        self.stdout.write('Creating trial balance data...')

        # Sample chart of accounts
        accounts = [
            ('1000', 'Cash and Cash Equivalents'),
            ('1100', 'Accounts Receivable'),
            ('1200', 'Inventory'),
            ('1300', 'Prepaid Expenses'),
            ('1400', 'Property, Plant & Equipment'),
            ('1500', 'Accumulated Depreciation'),
            ('2000', 'Accounts Payable'),
            ('2100', 'Accrued Expenses'),
            ('2200', 'Short-term Debt'),
            ('3000', 'Long-term Debt'),
            ('4000', 'Common Stock'),
            ('5000', 'Retained Earnings'),
            ('6000', 'Revenue'),
            ('7000', 'Cost of Goods Sold'),
            ('8000', 'Operating Expenses'),
            ('9000', 'Interest Expense'),
        ]

        # Create trial balance for current month
        as_of_date = date.today().replace(day=1)  # First day of current month

        for account_code, account_name in accounts:
            # Generate random debit/credit amounts
            debit_amount = Decimal(str(random.uniform(0, 10000))).quantize(Decimal('0.01'))
            credit_amount = Decimal(str(random.uniform(0, 10000))).quantize(Decimal('0.01'))
            
            # Some accounts should have zero amounts
            if random.random() < 0.3:  # 30% chance of zero amounts
                debit_amount = Decimal('0.00')
                credit_amount = Decimal('0.00')
            elif random.random() < 0.5:  # 50% chance of only debit
                credit_amount = Decimal('0.00')
            else:  # 50% chance of only credit
                debit_amount = Decimal('0.00')

            TrialBalance.objects.create(
                tenant_id=tenant.id,
                as_of=as_of_date,
                account_code=account_code,
                account_name=account_name,
                debit=debit_amount,
                credit=credit_amount,
                created_by=user
            )

        self.stdout.write(f'Created {len(accounts)} trial balance entries')

    def create_financial_reports(self, tenant, user):
        """Create sample financial reports."""
        self.stdout.write('Creating financial reports...')

        # Create Balance Sheet
        balance_sheet_data = {
            'assets': [
                {'name': 'Cash and Cash Equivalents', 'amount': 50000.00},
                {'name': 'Accounts Receivable', 'amount': 25000.00},
                {'name': 'Inventory', 'amount': 15000.00},
                {'name': 'Property, Plant & Equipment', 'amount': 100000.00},
            ],
            'liabilities': [
                {'name': 'Accounts Payable', 'amount': 20000.00},
                {'name': 'Accrued Expenses', 'amount': 5000.00},
                {'name': 'Short-term Debt', 'amount': 10000.00},
                {'name': 'Long-term Debt', 'amount': 50000.00},
            ],
            'equity': [
                {'name': 'Common Stock', 'amount': 100000.00},
                {'name': 'Retained Earnings', 'amount': 10000.00},
            ]
        }

        FinancialReport.objects.create(
            tenant_id=tenant.id,
            report_type='BalanceSheet',
            as_of=date.today(),
            title='Balance Sheet - Current Month',
            description='Monthly balance sheet report',
            currency='USD',
            data=balance_sheet_data,
            prepared_by=user,
            created_by=user
        )

        # Create Profit & Loss Statement
        pnl_data = {
            'revenue': [
                {'name': 'Product Sales', 'amount': 75000.00},
                {'name': 'Service Revenue', 'amount': 25000.00},
            ],
            'cost_of_sales': [
                {'name': 'Cost of Goods Sold', 'amount': 40000.00},
            ],
            'expenses': [
                {'name': 'Salaries and Wages', 'amount': 20000.00},
                {'name': 'Rent', 'amount': 5000.00},
                {'name': 'Utilities', 'amount': 2000.00},
                {'name': 'Marketing', 'amount': 3000.00},
                {'name': 'Interest Expense', 'amount': 1000.00},
            ],
            'net_income': 20000.00
        }

        FinancialReport.objects.create(
            tenant_id=tenant.id,
            report_type='ProfitLoss',
            as_of=date.today(),
            title='Profit & Loss Statement - Current Month',
            description='Monthly P&L report',
            currency='USD',
            data=pnl_data,
            prepared_by=user,
            created_by=user
        )

        # Create Trial Balance Report
        trial_balance_data = {
            'accounts': [
                {'code': '1000', 'name': 'Cash', 'debit': 50000.00, 'credit': 0.00},
                {'code': '1100', 'name': 'Accounts Receivable', 'debit': 25000.00, 'credit': 0.00},
                {'code': '2000', 'name': 'Accounts Payable', 'debit': 0.00, 'credit': 20000.00},
                {'code': '4000', 'name': 'Common Stock', 'debit': 0.00, 'credit': 100000.00},
            ],
            'total_debits': 75000.00,
            'total_credits': 120000.00,
            'is_balanced': False
        }

        FinancialReport.objects.create(
            tenant_id=tenant.id,
            report_type='TrialBalance',
            as_of=date.today(),
            title='Trial Balance - Current Month',
            description='Monthly trial balance report',
            currency='USD',
            data=trial_balance_data,
            prepared_by=user,
            created_by=user
        )

        self.stdout.write('Created 3 financial reports (Balance Sheet, P&L, Trial Balance)')
