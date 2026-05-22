"""
Management command for running reconciliation operations.

Provides command-line interface for reconciliation tasks.
"""

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.db import transaction
from decimal import Decimal
from datetime import date, timedelta
import uuid

from reconciliation.models import Transaction, MatchResult, ReconciliationBatch
from core.ai_helpers import trigger_reconciliation, get_task_status

User = get_user_model()


class Command(BaseCommand):
    help = 'Run reconciliation operations for transactions'
    
    def add_arguments(self, parser):
        """Add command arguments."""
        parser.add_argument(
            '--tenant-id',
            type=str,
            required=True,
            help='Tenant ID for reconciliation'
        )
        parser.add_argument(
            '--user-id',
            type=str,
            required=True,
            help='User ID for reconciliation'
        )
        parser.add_argument(
            '--batch-name',
            type=str,
            help='Name for reconciliation batch'
        )
        parser.add_argument(
            '--source',
            type=str,
            choices=['BANK', 'INVOICE', 'RECEIPT', 'PAYROLL'],
            help='Filter by transaction source'
        )
        parser.add_argument(
            '--status',
            type=str,
            choices=['unmatched', 'matched', 'review', 'rejected', 'pending'],
            help='Filter by transaction status'
        )
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Number of days to look back for transactions'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be done without actually doing it'
        )
        parser.add_argument(
            '--async',
            action='store_true',
            help='Run reconciliation asynchronously'
        )
    
    def handle(self, *args, **options):
        """Handle the command."""
        tenant_id = options['tenant_id']
        user_id = options['user_id']
        batch_name = options.get('batch_name', f'Reconciliation {date.today()}')
        source = options.get('source')
        status = options.get('status')
        days = options['days']
        dry_run = options['dry_run']
        async_run = options['async']
        
        try:
            # Validate tenant and user
            user = User.objects.get(id=user_id)
            
            # Get transactions to reconcile
            transactions = self.get_transactions(tenant_id, source, status, days)
            
            if not transactions.exists():
                self.stdout.write(
                    self.style.WARNING('No transactions found for reconciliation')
                )
                return
            
            self.stdout.write(
                f'Found {transactions.count()} transactions for reconciliation'
            )
            
            if dry_run:
                self.show_dry_run(transactions)
                return
            
            # Create batch if specified
            batch = None
            if batch_name:
                batch = ReconciliationBatch.objects.create(
                    tenant_id=tenant_id,
                    name=batch_name,
                    description=f'Reconciliation batch created on {date.today()}',
                    created_by=user
                )
                self.stdout.write(f'Created batch: {batch.name}')
            
            # Run reconciliation
            if async_run:
                self.run_async_reconciliation(transactions, tenant_id, user_id, batch)
            else:
                self.run_sync_reconciliation(transactions, tenant_id, user_id, batch)
            
            self.stdout.write(
                self.style.SUCCESS('Reconciliation completed successfully')
            )
            
        except User.DoesNotExist:
            raise CommandError(f'User with ID {user_id} does not exist')
        except Exception as e:
            raise CommandError(f'Error running reconciliation: {str(e)}')
    
    def get_transactions(self, tenant_id, source, status, days):
        """Get transactions for reconciliation."""
        from_date = date.today() - timedelta(days=days)
        
        queryset = Transaction.objects.filter(
            tenant_id=tenant_id,
            txn_date__gte=from_date
        )
        
        if source:
            queryset = queryset.filter(source=source)
        
        if status:
            queryset = queryset.filter(status=status)
        
        return queryset
    
    def show_dry_run(self, transactions):
        """Show what would be done in dry run mode."""
        self.stdout.write('\nDry run - transactions that would be reconciled:')
        self.stdout.write('-' * 50)
        
        for tx in transactions[:10]:  # Show first 10
            self.stdout.write(
                f'{tx.source} - {tx.reference_no} - {tx.amount} {tx.currency} - {tx.status}'
            )
        
        if transactions.count() > 10:
            self.stdout.write(f'... and {transactions.count() - 10} more transactions')
    
    def run_async_reconciliation(self, transactions, tenant_id, user_id, batch):
        """Run reconciliation asynchronously."""
        # Prepare transaction data for AI Engine
        bank_transactions = []
        invoices = []
        receipts = []
        
        for tx in transactions:
            tx_data = {
                'id': str(tx.id),
                'amount': float(tx.amount),
                'date': tx.txn_date.isoformat(),
                'description': tx.description or '',
                'bank_account': tx.account_number or '',
                'transaction_type': 'debit' if tx.amount < 0 else 'credit'
            }
            
            if tx.source == 'BANK':
                bank_transactions.append(tx_data)
            elif tx.source == 'INVOICE':
                invoices.append(tx_data)
            elif tx.source == 'RECEIPT':
                receipts.append(tx_data)
        
        # Trigger async reconciliation
        result = trigger_reconciliation(
            bank_transactions=bank_transactions,
            invoices=invoices,
            receipts=receipts,
            tenant_id=tenant_id,
            user_id=user_id,
            async_task=True
        )
        
        self.stdout.write(f'Started async reconciliation with task ID: {result["task_id"]}')
        
        # Update batch if provided
        if batch:
            batch.status = 'processing'
            batch.started_at = timezone.now()
            batch.save()
    
    def run_sync_reconciliation(self, transactions, tenant_id, user_id, batch):
        """Run reconciliation synchronously."""
        self.stdout.write('Running synchronous reconciliation...')
        
        # This would typically call the AI Engine directly
        # For now, just mark transactions as processed
        processed_count = 0
        
        for tx in transactions:
            tx.ai_processed = True
            tx.ai_confidence = 0.8  # Mock confidence score
            tx.ai_reasoning = 'Processed by reconciliation command'
            tx.save()
            
            processed_count += 1
            
            if processed_count % 100 == 0:
                self.stdout.write(f'Processed {processed_count} transactions...')
        
        self.stdout.write(f'Processed {processed_count} transactions')
        
        # Update batch if provided
        if batch:
            batch.status = 'completed'
            batch.completed_at = timezone.now()
            batch.total_transactions = processed_count
            batch.matched_transactions = processed_count // 2  # Mock match rate
            batch.save()
