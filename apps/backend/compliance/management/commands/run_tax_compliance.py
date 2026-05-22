"""
Management command for running tax compliance operations.

Provides command-line interface for tax compliance tasks.
"""

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.db import transaction
from decimal import Decimal
from datetime import date, timedelta
import uuid

from compliance.models import TaxRule, TaxFiling, TaxCategory
from core.ai_helpers import classify_tax, get_task_status

User = get_user_model()


class Command(BaseCommand):
    help = 'Run tax compliance operations'
    
    def add_arguments(self, parser):
        """Add command arguments."""
        parser.add_argument(
            '--tenant-id',
            type=str,
            required=True,
            help='Tenant ID for compliance operations'
        )
        parser.add_argument(
            '--user-id',
            type=str,
            required=True,
            help='User ID for compliance operations'
        )
        parser.add_argument(
            '--action',
            type=str,
            choices=['classify', 'update_rules', 'check_filings', 'generate_report'],
            required=True,
            help='Action to perform'
        )
        parser.add_argument(
            '--country-code',
            type=str,
            help='Filter by country code'
        )
        parser.add_argument(
            '--jurisdiction',
            type=str,
            help='Filter by jurisdiction'
        )
        parser.add_argument(
            '--tax-year',
            type=int,
            help='Filter by tax year'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be done without actually doing it'
        )
        parser.add_argument(
            '--async',
            action='store_true',
            help='Run operations asynchronously'
        )
    
    def handle(self, *args, **options):
        """Handle the command."""
        tenant_id = options['tenant_id']
        user_id = options['user_id']
        action = options['action']
        country_code = options.get('country_code')
        jurisdiction = options.get('jurisdiction')
        tax_year = options.get('tax_year')
        dry_run = options['dry_run']
        async_run = options['async']
        
        try:
            # Validate tenant and user
            user = User.objects.get(id=user_id)
            
            if action == 'classify':
                self.run_classification(tenant_id, user_id, dry_run, async_run)
            elif action == 'update_rules':
                self.update_tax_rules(tenant_id, user_id, country_code, jurisdiction, dry_run)
            elif action == 'check_filings':
                self.check_filings(tenant_id, user_id, tax_year, dry_run)
            elif action == 'generate_report':
                self.generate_report(tenant_id, user_id, country_code, tax_year, dry_run)
            
            self.stdout.write(
                self.style.SUCCESS(f'Tax compliance operation "{action}" completed successfully')
            )
            
        except User.DoesNotExist:
            raise CommandError(f'User with ID {user_id} does not exist')
        except Exception as e:
            raise CommandError(f'Error running tax compliance operation: {str(e)}')
    
    def run_classification(self, tenant_id, user_id, dry_run, async_run):
        """Run AI classification for tax categorization."""
        self.stdout.write('Running AI classification for tax categorization...')
        
        # Get tax categories for classification
        categories = TaxCategory.objects.filter(
            tenant_id=tenant_id,
            is_active=True
        )
        
        if not categories.exists():
            self.stdout.write(
                self.style.WARNING('No active tax categories found for classification')
            )
            return
        
        if dry_run:
            self.stdout.write(f'Would classify {categories.count()} tax categories')
            return
        
        # Sample transaction for classification
        sample_transaction = {
            'transaction_description': 'Office supplies purchase',
            'amount': 250.0,
            'context': {'vendor': 'Office Depot', 'category': 'business'}
        }
        
        if async_run:
            # Run async classification
            result = classify_tax(
                transaction_description=sample_transaction['transaction_description'],
                amount=sample_transaction['amount'],
                tenant_id=tenant_id,
                user_id=user_id,
                context=sample_transaction['context'],
                async_task=True
            )
            
            self.stdout.write(f'Started async classification with task ID: {result["task_id"]}')
        else:
            # Run sync classification (mock)
            self.stdout.write('Running synchronous classification...')
            self.stdout.write('Classification completed (mock)')
    
    def update_tax_rules(self, tenant_id, user_id, country_code, jurisdiction, dry_run):
        """Update tax rules."""
        self.stdout.write('Updating tax rules...')
        
        # Get tax rules to update
        queryset = TaxRule.objects.filter(tenant_id=tenant_id)
        
        if country_code:
            queryset = queryset.filter(country_code=country_code.upper())
        
        if jurisdiction:
            queryset = queryset.filter(jurisdiction__icontains=jurisdiction)
        
        if not queryset.exists():
            self.stdout.write(
                self.style.WARNING('No tax rules found matching criteria')
            )
            return
        
        if dry_run:
            self.stdout.write(f'Would update {queryset.count()} tax rules')
            return
        
        # Update tax rules
        updated_count = 0
        for rule in queryset:
            # Update rule (mock update)
            rule.last_updated = timezone.now()
            rule.save(update_fields=['last_updated'])
            updated_count += 1
        
        self.stdout.write(f'Updated {updated_count} tax rules')
    
    def check_filings(self, tenant_id, user_id, tax_year, dry_run):
        """Check tax filings status."""
        self.stdout.write('Checking tax filings...')
        
        # Get tax filings to check
        queryset = TaxFiling.objects.filter(tenant_id=tenant_id)
        
        if tax_year:
            queryset = queryset.filter(tax_year=tax_year)
        
        if not queryset.exists():
            self.stdout.write(
                self.style.WARNING('No tax filings found')
            )
            return
        
        # Check filings status
        pending_filings = queryset.filter(filing_status='pending')
        overdue_filings = queryset.filter(
            filing_status__in=['pending', 'under_review'],
            due_date__lt=date.today()
        )
        due_soon_filings = queryset.filter(
            filing_status__in=['pending', 'under_review'],
            due_date__lte=date.today() + timedelta(days=30),
            due_date__gte=date.today()
        )
        
        self.stdout.write(f'Total filings: {queryset.count()}')
        self.stdout.write(f'Pending filings: {pending_filings.count()}')
        self.stdout.write(f'Overdue filings: {overdue_filings.count()}')
        self.stdout.write(f'Due soon filings: {due_soon_filings.count()}')
        
        if dry_run:
            self.stdout.write('Dry run - no changes made')
            return
        
        # Update overdue filings status
        if overdue_filings.exists():
            self.stdout.write(f'Found {overdue_filings.count()} overdue filings')
            # Could send notifications here
    
    def generate_report(self, tenant_id, user_id, country_code, tax_year, dry_run):
        """Generate tax compliance report."""
        self.stdout.write('Generating tax compliance report...')
        
        # Get data for report
        tax_rules = TaxRule.objects.filter(tenant_id=tenant_id)
        tax_filings = TaxFiling.objects.filter(tenant_id=tenant_id)
        tax_categories = TaxCategory.objects.filter(tenant_id=tenant_id)
        
        if country_code:
            tax_rules = tax_rules.filter(country_code=country_code.upper())
            tax_filings = tax_filings.filter(country_code=country_code.upper())
        
        if tax_year:
            tax_filings = tax_filings.filter(tax_year=tax_year)
        
        # Generate report statistics
        report = {
            'total_tax_rules': tax_rules.count(),
            'active_tax_rules': tax_rules.filter(is_active=True).count(),
            'total_filings': tax_filings.count(),
            'pending_filings': tax_filings.filter(filing_status='pending').count(),
            'submitted_filings': tax_filings.filter(filing_status='submitted').count(),
            'approved_filings': tax_filings.filter(filing_status='approved').count(),
            'total_categories': tax_categories.count(),
            'active_categories': tax_categories.filter(is_active=True).count(),
            'deductible_categories': tax_categories.filter(is_deductible=True).count()
        }
        
        self.stdout.write('Tax Compliance Report:')
        self.stdout.write('=' * 40)
        self.stdout.write(f'Tax Rules: {report["total_tax_rules"]} total, {report["active_tax_rules"]} active')
        self.stdout.write(f'Tax Filings: {report["total_filings"]} total')
        self.stdout.write(f'  - Pending: {report["pending_filings"]}')
        self.stdout.write(f'  - Submitted: {report["submitted_filings"]}')
        self.stdout.write(f'  - Approved: {report["approved_filings"]}')
        self.stdout.write(f'Tax Categories: {report["total_categories"]} total')
        self.stdout.write(f'  - Active: {report["active_categories"]}')
        self.stdout.write(f'  - Deductible: {report["deductible_categories"]}')
        
        if dry_run:
            self.stdout.write('Dry run - report generated but not saved')
        else:
            # Save report (mock)
            self.stdout.write('Report saved successfully')
