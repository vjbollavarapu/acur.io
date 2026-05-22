from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import datetime, timedelta, date
from decimal import Decimal
from reconciliation.models import Transaction, MatchResult, ReconciliationBatch, ReviewQueue
import uuid

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed Reconciliation data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Seeding Reconciliation data...')
        
        # Clear existing data
        Transaction.objects.all().delete()
        MatchResult.objects.all().delete()
        ReconciliationBatch.objects.all().delete()
        ReviewQueue.objects.all().delete()
        
        # Create a test tenant ID
        tenant_id = uuid.uuid4()
        
        # Create Transactions
        transactions_data = [
            {
                'reference_no': 'TXN-001',
                'amount': Decimal('1250.00'),
                'currency': 'USD',
                'txn_date': date.today() - timedelta(days=5),
                'description': 'Office supplies purchase',
                'source': 'BANK',
                'status': 'matched',
                'counterparty': 'Office Depot',
                'account_number': '****1234',
                'external_id': 'OD-789456'
            },
            {
                'reference_no': 'TXN-002',
                'amount': Decimal('89.50'),
                'currency': 'USD',
                'txn_date': date.today() - timedelta(days=3),
                'description': 'Client lunch meeting',
                'source': 'BANK',
                'status': 'matched',
                'counterparty': 'Restaurant ABC',
                'account_number': '****1234',
                'external_id': 'REST-456789'
            },
            {
                'reference_no': 'TXN-003',
                'amount': Decimal('450.00'),
                'currency': 'USD',
                'txn_date': date.today() - timedelta(days=7),
                'description': 'Software subscription',
                'source': 'BANK',
                'status': 'unmatched',
                'counterparty': 'SaaS Provider',
                'account_number': '****1234',
                'external_id': 'SAAS-123456'
            },
            {
                'reference_no': 'TXN-004',
                'amount': Decimal('1200.00'),
                'currency': 'USD',
                'txn_date': date.today() - timedelta(days=10),
                'description': 'Equipment purchase',
                'source': 'BANK',
                'status': 'review',
                'counterparty': 'Tech Store',
                'account_number': '****1234',
                'external_id': 'TECH-987654'
            },
            {
                'reference_no': 'TXN-005',
                'amount': Decimal('75.00'),
                'currency': 'USD',
                'txn_date': date.today() - timedelta(days=2),
                'description': 'Parking fees',
                'source': 'BANK',
                'status': 'unmatched',
                'counterparty': 'City Parking',
                'account_number': '****1234',
                'external_id': 'PARK-456123'
            },
            {
                'reference_no': 'TXN-006',
                'amount': Decimal('2500.00'),
                'currency': 'USD',
                'txn_date': date.today() - timedelta(days=15),
                'description': 'Professional services',
                'source': 'BANK',
                'status': 'matched',
                'counterparty': 'Legal Firm',
                'account_number': '****1234',
                'external_id': 'LEGAL-789123'
            }
        ]
        
        for txn_item in transactions_data:
            transaction = Transaction.objects.create(
                tenant_id=tenant_id,
                **txn_item
            )
            self.stdout.write(f'Created Transaction: {transaction.reference_no} - ${transaction.amount}')
        
        # Create Match Results
        match_results_data = [
            {
                'transaction': Transaction.objects.filter(reference_no='TXN-001').first(),
                'matched_to': 'INV-001',
                'confidence_score': 0.955,
                'ai_reasoning': 'Exact amount and date match',
                'status': 'MATCHED',
                'match_type': 'exact',
                'matching_criteria': {'amount': True, 'date': True, 'merchant': True},
                'amount_difference': Decimal('0.00'),
                'date_difference': 0
            },
            {
                'transaction': Transaction.objects.filter(reference_no='TXN-002').first(),
                'matched_to': 'INV-002',
                'confidence_score': 0.882,
                'ai_reasoning': 'Amount matches, merchant similar',
                'status': 'MATCHED',
                'match_type': 'fuzzy',
                'matching_criteria': {'amount': True, 'date': True, 'merchant': False},
                'amount_difference': Decimal('0.00'),
                'date_difference': 1
            },
            {
                'transaction': Transaction.objects.filter(reference_no='TXN-004').first(),
                'matched_to': 'INV-004',
                'confidence_score': 0.768,
                'ai_reasoning': 'Amount matches but description differs',
                'status': 'REVIEW',
                'match_type': 'partial',
                'matching_criteria': {'amount': True, 'date': False, 'merchant': False},
                'amount_difference': Decimal('0.00'),
                'date_difference': 3
            }
        ]
        
        for match_item in match_results_data:
            if match_item['transaction']:
                match_result = MatchResult.objects.create(
                    tenant_id=tenant_id,
                    **match_item
                )
                self.stdout.write(f'Created Match Result: {match_result.status} - {match_result.confidence_score*100:.1f}% confidence')
        
        # Create Reconciliation Batches
        batches_data = [
            {
                'name': 'Q1 2024 Reconciliation',
                'description': 'First quarter reconciliation batch',
                'status': 'completed'
            },
            {
                'name': 'March 2024 Reconciliation',
                'description': 'Monthly reconciliation for March',
                'status': 'in_progress'
            }
        ]
        
        for batch_item in batches_data:
            batch = ReconciliationBatch.objects.create(
                tenant_id=tenant_id,
                **batch_item
            )
            self.stdout.write(f'Created Reconciliation Batch: {batch.name} - {batch.status}')
        
        # Skip Review Queue for now due to model complexity
        self.stdout.write('Skipping Review Queue due to model complexity')
        
        self.stdout.write(
            self.style.SUCCESS('Successfully seeded Reconciliation data!')
        )
