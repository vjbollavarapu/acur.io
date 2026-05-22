"""
Reconciliation views for transaction and match result management.

Provides ViewSets with automatic tenant filtering and AI integration.
"""

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Avg
from django.utils import timezone
from datetime import timedelta
import pandas as pd
import io
import uuid
from decimal import Decimal

from core.views import TenantFilteredViewSet
from .models import Transaction, MatchResult, ReconciliationBatch, ReviewQueue, BankTransaction, Bill, Invoice, ReconciliationRun
from .serializers import (
    TransactionSerializer, MatchResultSerializer, ReconciliationBatchSerializer,
    TransactionCreateSerializer, MatchResultCreateSerializer,
    TransactionBulkCreateSerializer, MatchResultBulkUpdateSerializer,
    ReviewQueueSerializer, ReviewQueueBulkActionSerializer,
    BankTransactionSerializer, BillSerializer, InvoiceSerializer, ReconciliationRunSerializer
)
from core.ai_helpers import (
    trigger_reconciliation, trigger_anomaly_detection,
    get_task_status
)
from core.services.ai_client import reconcile_sync


class TransactionViewSet(TenantFilteredViewSet):
    """
    ViewSet for transaction management with tenant filtering.
    
    Automatically filters by tenant_id and provides AI integration.
    """
    
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['reference_no', 'description', 'counterparty', 'external_id']
    filterset_fields = ['source', 'status', 'currency', 'ai_processed']
    ordering_fields = ['txn_date', 'amount', 'created_at', 'confidence_score']
    ordering = ['-txn_date']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'create':
            return TransactionCreateSerializer
        elif self.action == 'bulk_create':
            return TransactionBulkCreateSerializer
        return TransactionSerializer
    
    def perform_create(self, serializer):
        """Create transaction with tenant context."""
        serializer.save(
            tenant_id=self.request.tenant_id,
            created_by=self.request.user
        )
    
    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """Bulk create transactions."""
        serializer = TransactionBulkCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            result = serializer.save()
            return Response({
                'message': f'Created {result["count"]} transactions',
                'batch_id': result['batch'].id if result['batch'] else None,
                'transactions': TransactionSerializer(result['transactions'], many=True).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def unmatched(self, request):
        """Get unmatched transactions."""
        queryset = self.get_queryset().filter(status='unmatched')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def ai_processed(self, request):
        """Get AI-processed transactions."""
        queryset = self.get_queryset().filter(ai_processed=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def high_confidence(self, request):
        """Get high confidence AI matches."""
        queryset = self.get_queryset().filter(
            ai_processed=True,
            ai_confidence__gte=0.8
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def run_ai_reconciliation(self, request, pk=None):
        """Run AI reconciliation for a specific transaction."""
        transaction = self.get_object()
        
        # Get related transactions for matching
        related_transactions = Transaction.objects.filter(
            tenant_id=request.tenant_id,
            source__in=['INVOICE', 'RECEIPT'],
            status='unmatched'
        )[:100]  # Limit for performance
        
        # Prepare payload for AI Engine
        bank_transactions = [{
            'id': str(transaction.id),
            'amount': float(transaction.amount),
            'date': transaction.txn_date.isoformat(),
            'description': transaction.description or '',
            'bank_account': transaction.account_number or '',
            'transaction_type': 'debit' if transaction.amount < 0 else 'credit'
        }]
        
        invoices = []
        receipts = []
        
        for tx in related_transactions:
            if tx.source == 'INVOICE':
                invoices.append({
                    'id': str(tx.id),
                    'amount': float(tx.amount),
                    'date': tx.txn_date.isoformat(),
                    'description': tx.description or '',
                    'invoice_number': tx.reference_no,
                    'vendor': tx.counterparty or ''
                })
            elif tx.source == 'RECEIPT':
                receipts.append({
                    'id': str(tx.id),
                    'amount': float(tx.amount),
                    'date': tx.txn_date.isoformat(),
                    'description': tx.description or '',
                    'receipt_number': tx.reference_no,
                    'merchant': tx.counterparty or ''
                })
        
        # Trigger AI reconciliation
        result = trigger_reconciliation(
            bank_transactions=bank_transactions,
            invoices=invoices,
            receipts=receipts,
            tenant_id=request.tenant_id,
            user_id=str(request.user.id),
            async_task=True
        )
        
        return Response({
            'message': 'AI reconciliation started',
            'task_id': result['task_id'],
            'transaction_id': str(transaction.id)
        }, status=status.HTTP_202_ACCEPTED)
    
    @action(detail=False, methods=['post'])
    def run_bulk_ai_reconciliation(self, request):
        """Run AI reconciliation for multiple transactions."""
        transaction_ids = request.data.get('transaction_ids', [])
        
        if not transaction_ids:
            return Response(
                {'error': 'transaction_ids is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get transactions
        transactions = self.get_queryset().filter(id__in=transaction_ids)
        
        # Prepare payload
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
        
        # Trigger AI reconciliation
        result = trigger_reconciliation(
            bank_transactions=bank_transactions,
            invoices=invoices,
            receipts=receipts,
            tenant_id=request.tenant_id,
            user_id=str(request.user.id),
            async_task=True
        )
        
        return Response({
            'message': 'Bulk AI reconciliation started',
            'task_id': result['task_id'],
            'transaction_count': len(transactions)
        }, status=status.HTTP_202_ACCEPTED)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get transaction statistics."""
        queryset = self.get_queryset()
        
        stats = {
            'total_transactions': queryset.count(),
            'unmatched_transactions': queryset.filter(status='unmatched').count(),
            'matched_transactions': queryset.filter(status='matched').count(),
            'ai_processed': queryset.filter(ai_processed=True).count(),
            'by_source': {},
            'by_status': {},
            'by_currency': {},
            'average_confidence': queryset.filter(ai_processed=True).aggregate(
                avg_confidence=Avg('ai_confidence')
            )['avg_confidence'] or 0.0
        }
        
        # Source breakdown
        for source, _ in Transaction.SOURCE_CHOICES:
            stats['by_source'][source] = queryset.filter(source=source).count()
        
        # Status breakdown
        for status, _ in Transaction.STATUS_CHOICES:
            stats['by_status'][status] = queryset.filter(status=status).count()
        
        # Currency breakdown
        currencies = queryset.values_list('currency', flat=True).distinct()
        for currency in currencies:
            stats['by_currency'][currency] = queryset.filter(currency=currency).count()
        
        return Response(stats)
    
    @action(detail=True, methods=['post'])
    def mark_matched(self, request, pk=None):
        """Mark transaction as matched."""
        transaction = self.get_object()
        transaction.status = 'matched'
        transaction.save(update_fields=['status'])
        
        serializer = self.get_serializer(transaction)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_unmatched(self, request, pk=None):
        """Mark transaction as unmatched."""
        transaction = self.get_object()
        transaction.status = 'unmatched'
        transaction.save(update_fields=['status'])
        
        serializer = self.get_serializer(transaction)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def run_reconciliation(self, request):
        """Run synchronous reconciliation for transactions."""
        transaction_ids = request.data.get('transaction_ids', [])
        
        if not transaction_ids:
            return Response(
                {'error': 'transaction_ids is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get transactions for the current tenant
        transactions = self.get_queryset().filter(id__in=transaction_ids)
        
        if not transactions.exists():
            return Response(
                {'error': 'No transactions found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Prepare payload for AI Engine
        txns = []
        for tx in transactions:
            txns.append({
                'id': str(tx.id),
                'amount': float(tx.amount),
                'date': tx.txn_date.isoformat(),
                'description': tx.description or '',
                'source': tx.source,
                'reference_no': tx.reference_no,
                'currency': tx.currency
            })
        
        try:
            # Call AI Engine synchronously
            result = reconcile_sync({"transactions": txns})
            
            # Process results
            processed_count = 0
            if result and 'matches' in result:
                for match in result['matches']:
                    try:
                        # Update transaction status
                        transaction = Transaction.objects.get(
                            id=match.get('transaction_id'),
                            tenant_id=request.tenant_id
                        )
                        transaction.status = 'matched'
                        transaction.save(update_fields=['status'])
                        processed_count += 1
                        
                        # Create match result record
                        MatchResult.objects.create(
                            tenant_id=request.tenant_id,
                            transaction=transaction,
                            matched_to=match.get('matched_transaction_id'),
                            confidence_score=match.get('confidence_score', 0.0),
                            ai_reasoning=match.get('reasoning', ''),
                            status='MATCHED'
                        )
                        
                    except Transaction.DoesNotExist:
                        continue
            
            return Response({
                'message': 'Reconciliation completed',
                'processed_count': processed_count,
                'total_transactions': len(txns),
                'result': result
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': f'Reconciliation failed: {str(e)}',
                'processed_count': 0
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MatchResultViewSet(TenantFilteredViewSet):
    """
    ViewSet for match result management with tenant filtering.
    
    Automatically filters by tenant_id and provides match management.
    """
    
    queryset = MatchResult.objects.all()
    serializer_class = MatchResultSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['matched_to', 'ai_reasoning', 'match_type']
    filterset_fields = ['status', 'match_type', 'transaction__source']
    ordering_fields = ['confidence_score', 'created_at', 'reviewed_at']
    ordering = ['-confidence_score']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'create':
            return MatchResultCreateSerializer
        elif self.action == 'bulk_update':
            return MatchResultBulkUpdateSerializer
        return MatchResultSerializer
    
    def perform_create(self, serializer):
        """Create match result with tenant context."""
        serializer.save(
            tenant_id=self.request.tenant_id,
            created_by=self.request.user
        )
    
    @action(detail=False, methods=['get'])
    def high_confidence(self, request):
        """Get high confidence matches."""
        queryset = self.get_queryset().filter(confidence_score__gte=0.8)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def pending_review(self, request):
        """Get matches pending review."""
        queryset = self.get_queryset().filter(status='REVIEW')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def approved(self, request):
        """Get approved matches."""
        queryset = self.get_queryset().filter(status='MATCHED')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def rejected(self, request):
        """Get rejected matches."""
        queryset = self.get_queryset().filter(status='REJECTED')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a match result."""
        match_result = self.get_object()
        notes = request.data.get('notes', '')
        
        match_result.approve(user=request.user, notes=notes)
        
        serializer = self.get_serializer(match_result)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject a match result."""
        match_result = self.get_object()
        notes = request.data.get('notes', '')
        
        match_result.reject(user=request.user, notes=notes)
        
        serializer = self.get_serializer(match_result)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def bulk_update(self, request):
        """Bulk update match results."""
        serializer = MatchResultBulkUpdateSerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            result = serializer.update(None, serializer.validated_data)
            return Response({
                'message': f'Updated {result["updated_count"]} match results',
                'action': result['action']
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get match result statistics."""
        queryset = self.get_queryset()
        
        stats = {
            'total_matches': queryset.count(),
            'approved_matches': queryset.filter(status='MATCHED').count(),
            'pending_review': queryset.filter(status='REVIEW').count(),
            'rejected_matches': queryset.filter(status='REJECTED').count(),
            'high_confidence': queryset.filter(confidence_score__gte=0.8).count(),
            'medium_confidence': queryset.filter(
                confidence_score__gte=0.5, 
                confidence_score__lt=0.8
            ).count(),
            'low_confidence': queryset.filter(confidence_score__lt=0.5).count(),
            'average_confidence': queryset.aggregate(
                avg_confidence=Avg('confidence_score')
            )['avg_confidence'] or 0.0,
            'by_match_type': {},
            'by_status': {}
        }
        
        # Match type breakdown
        match_types = queryset.values_list('match_type', flat=True).distinct()
        for match_type in match_types:
            if match_type:
                stats['by_match_type'][match_type] = queryset.filter(match_type=match_type).count()
        
        # Status breakdown
        for status, _ in MatchResult.STATUS_CHOICES:
            stats['by_status'][status] = queryset.filter(status=status).count()
        
        return Response(stats)
    
    @action(detail=False, methods=['get'])
    def confidence_distribution(self, request):
        """Get confidence score distribution."""
        queryset = self.get_queryset()
        
        distribution = {
            '0.0-0.2': queryset.filter(confidence_score__gte=0.0, confidence_score__lt=0.2).count(),
            '0.2-0.4': queryset.filter(confidence_score__gte=0.2, confidence_score__lt=0.4).count(),
            '0.4-0.6': queryset.filter(confidence_score__gte=0.4, confidence_score__lt=0.6).count(),
            '0.6-0.8': queryset.filter(confidence_score__gte=0.6, confidence_score__lt=0.8).count(),
            '0.8-1.0': queryset.filter(confidence_score__gte=0.8, confidence_score__lte=1.0).count(),
        }
        
        return Response(distribution)


class ReconciliationBatchViewSet(TenantFilteredViewSet):
    """
    ViewSet for reconciliation batch management.
    
    Manages batches of reconciliation operations.
    """
    
    queryset = ReconciliationBatch.objects.all()
    serializer_class = ReconciliationBatchSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    filterset_fields = ['status']
    ordering_fields = ['created_at', 'started_at', 'completed_at']
    ordering = ['-created_at']
    
    @action(detail=True, methods=['post'])
    def start_processing(self, request, pk=None):
        """Start processing a reconciliation batch."""
        batch = self.get_object()
        
        if batch.status != 'pending':
            return Response(
                {'error': 'Batch is not in pending status'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        batch.status = 'processing'
        batch.started_at = timezone.now()
        batch.save(update_fields=['status', 'started_at'])
        
        # Here you would typically trigger the actual processing
        # For now, just update the status
        
        serializer = self.get_serializer(batch)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def complete_processing(self, request, pk=None):
        """Mark batch processing as completed."""
        batch = self.get_object()
        
        if batch.status != 'processing':
            return Response(
                {'error': 'Batch is not in processing status'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        batch.status = 'completed'
        batch.completed_at = timezone.now()
        batch.processing_time = batch.completed_at - batch.started_at
        batch.save(update_fields=['status', 'completed_at', 'processing_time'])
        
        # Recalculate statistics
        batch.calculate_statistics()
        
        serializer = self.get_serializer(batch)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def transactions(self, request, pk=None):
        """Get transactions in this batch."""
        batch = self.get_object()
        transactions = batch.get_transactions()
        serializer = TransactionSerializer(transactions, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def match_results(self, request, pk=None):
        """Get match results for this batch."""
        batch = self.get_object()
        match_results = batch.get_match_results()
        serializer = MatchResultSerializer(match_results, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get batch statistics."""
        queryset = self.get_queryset()
        
        stats = {
            'total_batches': queryset.count(),
            'pending_batches': queryset.filter(status='pending').count(),
            'processing_batches': queryset.filter(status='processing').count(),
            'completed_batches': queryset.filter(status='completed').count(),
            'failed_batches': queryset.filter(status='failed').count(),
            'average_processing_time': queryset.filter(
                processing_time__isnull=False
            ).aggregate(
                avg_time=Avg('processing_time')
            )['avg_time'],
            'total_transactions_processed': queryset.aggregate(
                total=Count('total_transactions')
            )['total'] or 0,
            'total_matches_generated': queryset.aggregate(
                total=Count('ai_matches')
            )['total'] or 0
        }
        
        return Response(stats)


class ReviewQueueViewSet(TenantFilteredViewSet):
    """
    ViewSet for managing low-confidence match results in the review queue.
    
    Handles manual review of AI-generated matches that need human validation.
    """
    
    queryset = ReviewQueue.objects.all()
    serializer_class = ReviewQueueSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['match__transaction__reference_no', 'match__matched_to', 'reviewer__username']
    filterset_fields = ['decision', 'reviewer']
    ordering_fields = ['created_at', 'match__confidence_score']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter queryset by tenant and add related data."""
        queryset = super().get_queryset()
        return queryset.select_related('match', 'match__transaction', 'reviewer')
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get all pending review items."""
        queryset = self.get_queryset().filter(decision='PENDING')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def high_priority(self, request):
        """Get high priority review items."""
        queryset = self.get_queryset().filter(decision='PENDING')
        
        # Filter for high priority items (low confidence or old items)
        high_priority = []
        for item in queryset:
            if item.is_high_priority():
                high_priority.append(item)
        
        serializer = self.get_serializer(high_priority, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def assigned_to_me(self, request):
        """Get review items assigned to the current user."""
        queryset = self.get_queryset().filter(
            reviewer=request.user,
            decision='PENDING'
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get review queue statistics."""
        queryset = self.get_queryset()
        
        stats = {
            'total_items': queryset.count(),
            'pending_items': queryset.filter(decision='PENDING').count(),
            'approved_items': queryset.filter(decision='APPROVE').count(),
            'rejected_items': queryset.filter(decision='REJECT').count(),
            'assigned_items': queryset.filter(reviewer__isnull=False).count(),
            'unassigned_items': queryset.filter(reviewer__isnull=True).count(),
            'high_priority_items': len([item for item in queryset.filter(decision='PENDING') if item.is_high_priority()]),
            'average_days_in_queue': queryset.filter(decision='PENDING').aggregate(
                avg_days=Avg('created_at')
            )['avg_days'] or 0
        }
        
        return Response(stats)
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a review item."""
        review_item = self.get_object()
        
        if review_item.decision != 'PENDING':
            return Response(
                {'error': 'Item is not pending review'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        review_item.decision = 'APPROVE'
        review_item.reviewer = request.user
        review_item.save()
        
        # Update the associated match result
        if review_item.match:
            review_item.match.approve(user=request.user)
        
        serializer = self.get_serializer(review_item)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject a review item."""
        review_item = self.get_object()
        
        if review_item.decision != 'PENDING':
            return Response(
                {'error': 'Item is not pending review'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        review_item.decision = 'REJECT'
        review_item.reviewer = request.user
        review_item.save()
        
        # Update the associated match result
        if review_item.match:
            review_item.match.reject(user=request.user)
        
        serializer = self.get_serializer(review_item)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def bulk_action(self, request):
        """Perform bulk actions on review items."""
        serializer = ReviewQueueBulkActionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        review_items = data['review_items']
        action = data['action']
        reviewer_id = data.get('reviewer_id')
        notes = data.get('notes', '')
        
        # Get the review items
        queryset = self.get_queryset().filter(id__in=review_items)
        
        updated_count = 0
        for item in queryset:
            if action == 'APPROVE':
                item.decision = 'APPROVE'
                item.reviewer = request.user
                if item.match:
                    item.match.approve(user=request.user, notes=notes)
            elif action == 'REJECT':
                item.decision = 'REJECT'
                item.reviewer = request.user
                if item.match:
                    item.match.reject(user=request.user, notes=notes)
            elif action == 'ASSIGN':
                from accounts.models import User
                try:
                    reviewer = User.objects.get(id=reviewer_id)
                    item.reviewer = reviewer
                except User.DoesNotExist:
                    continue
            elif action == 'UNASSIGN':
                item.reviewer = None
            
            item.save()
            updated_count += 1
        
        return Response({
            'updated_count': updated_count,
            'action': action,
            'message': f'Successfully {action.lower()}ed {updated_count} items'
        })
    
    @action(detail=False, methods=['post'])
    def auto_assign(self, request):
        """Automatically assign pending items to available reviewers."""
        from accounts.models import User
        
        # Get available reviewers (users with review permissions)
        reviewers = User.objects.filter(
            memberships__tenant_id=request.tenant_id,
            memberships__is_active=True
        ).distinct()
        
        # Get unassigned pending items
        unassigned_items = self.get_queryset().filter(
            decision='PENDING',
            reviewer__isnull=True
        )
        
        assigned_count = 0
        reviewer_list = list(reviewers)
        
        if not reviewer_list:
            return Response(
                {'error': 'No reviewers available'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Round-robin assignment
        for i, item in enumerate(unassigned_items):
            reviewer = reviewer_list[i % len(reviewer_list)]
            item.reviewer = reviewer
            item.save()
            assigned_count += 1
        
        return Response({
            'assigned_count': assigned_count,
            'message': f'Assigned {assigned_count} items to reviewers'
        })


class BankTransactionViewSet(TenantFilteredViewSet):
    """
    ViewSet for bank transaction management with tenant filtering.
    """
    
    queryset = BankTransaction.objects.all()
    serializer_class = BankTransactionSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['reference_no', 'description', 'account_name']
    filterset_fields = ['source', 'currency']
    ordering_fields = ['date', 'amount', 'created_at']
    ordering = ['-date']


class BillViewSet(TenantFilteredViewSet):
    """
    ViewSet for bill management with tenant filtering.
    """
    
    queryset = Bill.objects.all()
    serializer_class = BillSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['bill_no', 'vendor', 'description']
    filterset_fields = ['status']
    ordering_fields = ['due_date', 'amount', 'created_at']
    ordering = ['-due_date']


class InvoiceViewSet(TenantFilteredViewSet):
    """
    ViewSet for invoice management with tenant filtering.
    """
    
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['invoice_no', 'customer', 'description']
    filterset_fields = ['status']
    ordering_fields = ['issue_date', 'amount', 'created_at']
    ordering = ['-issue_date']


class FileUploadView(APIView):
    """
    File upload view for reconciliation data.
    
    Accepts CSV/Excel files and maps them to appropriate models.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request, source):
        """
        Upload and process file for the specified source.
        
        Args:
            source: 'bank', 'bills', or 'invoices'
        """
        if source not in ['bank', 'bills', 'invoices']:
            return Response(
                {'error': 'Invalid source. Must be bank, bills, or invoices'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if 'file' not in request.FILES:
            return Response(
                {'error': 'No file provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        file = request.FILES['file']
        
        # Validate file type
        if not file.name.endswith(('.csv', '.xlsx', '.xls')):
            return Response(
                {'error': 'File must be CSV or Excel format'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Parse file based on extension
            if file.name.endswith('.csv'):
                df = pd.read_csv(io.StringIO(file.read().decode('utf-8')))
            else:  # Excel file
                df = pd.read_excel(io.BytesIO(file.read()))
            
            # Process based on source
            if source == 'bank':
                result = self._process_bank_data(df, request)
            elif source == 'bills':
                result = self._process_bills_data(df, request)
            elif source == 'invoices':
                result = self._process_invoices_data(df, request)
            
            return Response(result, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response(
                {'error': f'Error processing file: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def _process_bank_data(self, df, request):
        """Process bank transaction data."""
        # Expected columns: Date, Reference, Description, Amount, Currency, Account
        required_columns = ['Date', 'Reference', 'Amount']
        optional_columns = ['Description', 'Currency', 'Account']
        
        # Check for required columns
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return {
                'error': f'Missing required columns: {", ".join(missing_columns)}',
                'expected_columns': required_columns + optional_columns
            }
        
        created_count = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # Parse date
                date = pd.to_datetime(row['Date']).date()
                
                # Parse amount
                amount = Decimal(str(row['Amount']))
                
                # Get tenant_id from user's active membership
                from accounts.models import Membership
                membership = Membership.objects.filter(
                    user=request.user,
                    is_active=True
                ).first()
                
                if not membership:
                    raise Exception("No active tenant membership found")
                
                # Create bank transaction
                BankTransaction.objects.create(
                    tenant_id=membership.tenant_id,
                    date=date,
                    reference_no=str(row['Reference']),
                    description=str(row.get('Description', '')),
                    amount=amount,
                    currency=str(row.get('Currency', 'USD')),
                    source='BANK',
                    account_name=str(row.get('Account', '')),
                    created_by=request.user
                )
                created_count += 1
                
            except Exception as e:
                errors.append(f'Row {index + 2}: {str(e)}')
        
        return {
            'message': f'Successfully created {created_count} bank transactions',
            'created_count': created_count,
            'errors': errors[:10] if errors else []  # Limit errors to first 10
        }
    
    def _process_bills_data(self, df, request):
        """Process bills data."""
        # Expected columns: BillNo, Vendor, Amount, DueDate, Description
        required_columns = ['BillNo', 'Vendor', 'Amount', 'DueDate']
        optional_columns = ['Description']
        
        # Check for required columns
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return {
                'error': f'Missing required columns: {", ".join(missing_columns)}',
                'expected_columns': required_columns + optional_columns
            }
        
        created_count = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # Parse date
                due_date = pd.to_datetime(row['DueDate']).date()
                
                # Parse amount
                amount = Decimal(str(row['Amount']))
                
                # Get tenant_id from user's active membership
                from accounts.models import Membership
                membership = Membership.objects.filter(
                    user=request.user,
                    is_active=True
                ).first()
                
                if not membership:
                    raise Exception("No active tenant membership found")
                
                # Create bill
                Bill.objects.create(
                    tenant_id=membership.tenant_id,
                    bill_no=str(row['BillNo']),
                    vendor=str(row['Vendor']),
                    amount=amount,
                    due_date=due_date,
                    description=str(row.get('Description', '')),
                    status='unpaid',
                    created_by=request.user
                )
                created_count += 1
                
            except Exception as e:
                errors.append(f'Row {index + 2}: {str(e)}')
        
        return {
            'message': f'Successfully created {created_count} bills',
            'created_count': created_count,
            'errors': errors[:10] if errors else []
        }
    
    def _process_invoices_data(self, df, request):
        """Process invoices data."""
        # Expected columns: InvoiceNo, Customer, Amount, IssueDate, Description
        required_columns = ['InvoiceNo', 'Customer', 'Amount', 'IssueDate']
        optional_columns = ['Description']
        
        # Check for required columns
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return {
                'error': f'Missing required columns: {", ".join(missing_columns)}',
                'expected_columns': required_columns + optional_columns
            }
        
        created_count = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # Parse date
                issue_date = pd.to_datetime(row['IssueDate']).date()
                
                # Parse amount
                amount = Decimal(str(row['Amount']))
                
                # Get tenant_id from user's active membership
                from accounts.models import Membership
                membership = Membership.objects.filter(
                    user=request.user,
                    is_active=True
                ).first()
                
                if not membership:
                    raise Exception("No active tenant membership found")
                
                # Create invoice
                Invoice.objects.create(
                    tenant_id=membership.tenant_id,
                    invoice_no=str(row['InvoiceNo']),
                    customer=str(row['Customer']),
                    amount=amount,
                    issue_date=issue_date,
                    description=str(row.get('Description', '')),
                    status='unpaid',
                    created_by=request.user
                )
                created_count += 1
                
            except Exception as e:
                errors.append(f'Row {index + 2}: {str(e)}')
        
        return {
            'message': f'Successfully created {created_count} invoices',
            'created_count': created_count,
            'errors': errors[:10] if errors else []
        }


class ReconciliationRunViewSet(TenantFilteredViewSet):
    """
    ViewSet for reconciliation run management with tenant filtering.
    """
    
    queryset = ReconciliationRun.objects.all()
    serializer_class = ReconciliationRunSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['ai_engine_url']
    filterset_fields = ['source', 'match_rate']
    ordering_fields = ['run_date', 'match_rate', 'matches_found']
    ordering = ['-run_date']
    
    @action(detail=False, methods=['post'])
    def run_reconciliation(self, request):
        """
        Run reconciliation process using AI Engine.
        
        Fetches all bank transactions, invoices, and bills for the tenant,
        sends them to the AI Engine, and stores the results.
        """
        import requests
        from django.conf import settings
        from datetime import datetime, timedelta
        
        try:
            # Get tenant_id from user's active membership
            from accounts.models import Membership
            membership = Membership.objects.filter(
                user=request.user,
                is_active=True
            ).first()
            
            if not membership:
                return Response(
                    {'error': 'No active tenant membership found'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            tenant_id = membership.tenant_id
            
            # Fetch all data for the tenant
            bank_transactions = BankTransaction.objects.filter(tenant_id=tenant_id)
            invoices = Invoice.objects.filter(tenant_id=tenant_id)
            bills = Bill.objects.filter(tenant_id=tenant_id)
            
            # Convert to list of dictionaries for AI Engine
            bank_data = []
            for txn in bank_transactions:
                bank_data.append({
                    'reference_no': txn.reference_no,
                    'amount': float(txn.amount),
                    'description': txn.description,
                    'date': txn.date.isoformat(),
                    'currency': txn.currency,
                    'account_name': txn.account_name
                })
            
            invoice_data = []
            for inv in invoices:
                invoice_data.append({
                    'invoice_no': inv.invoice_no,
                    'customer': inv.customer,
                    'amount': float(inv.amount),
                    'issue_date': inv.issue_date.isoformat(),
                    'description': inv.description,
                    'status': inv.status
                })
            
            bill_data = []
            for bill in bills:
                bill_data.append({
                    'bill_no': bill.bill_no,
                    'vendor': bill.vendor,
                    'amount': float(bill.amount),
                    'due_date': bill.due_date.isoformat(),
                    'description': bill.description,
                    'status': bill.status
                })
            
            # Prepare payload for AI Engine
            payload = {
                'bank': bank_data,
                'invoices': invoice_data,
                'bills': bill_data,
                'threshold': request.data.get('threshold', 0.8)
            }
            
            # Record start time
            start_time = timezone.now()
            
            # Call AI Engine
            ai_engine_url = getattr(settings, 'AI_ENGINE_URL', 'http://localhost:8001')
            response = requests.post(
                f'{ai_engine_url}/reconcile-simple',
                json=payload,
                timeout=30
            )
            
            if response.status_code != 200:
                return Response(
                    {'error': f'AI Engine error: {response.text}'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
            
            # Record end time
            end_time = timezone.now()
            processing_time = end_time - start_time
            
            # Parse AI Engine response
            ai_result = response.json()
            
            # Calculate statistics
            total_bank = len(bank_data)
            total_invoices = len(invoice_data)
            total_bills = len(bill_data)
            matches_found = len(ai_result.get('matches', []))
            match_rate = ai_result.get('summary', {}).get('match_rate', 0.0) * 100
            
            # Create reconciliation run record
            reconciliation_run = ReconciliationRun.objects.create(
                tenant_id=tenant_id,
                source='AI_ENGINE',
                payload=payload,
                result=ai_result,
                total_bank_transactions=total_bank,
                total_invoices=total_invoices,
                total_bills=total_bills,
                matches_found=matches_found,
                match_rate=match_rate,
                processing_time=processing_time,
                ai_engine_url=f'{ai_engine_url}/reconcile-simple',
                created_by=request.user
            )
            
            # Return summary
            return Response({
                'run_id': str(reconciliation_run.id),
                'summary': {
                    'total_bank_transactions': total_bank,
                    'total_invoices': total_invoices,
                    'total_bills': total_bills,
                    'matches_found': matches_found,
                    'match_rate': match_rate,
                    'processing_time_seconds': processing_time.total_seconds(),
                    'unmatched_bank_count': len(ai_result.get('unmatched_bank', []))
                },
                'matches': ai_result.get('matches', []),
                'unmatched_bank': ai_result.get('unmatched_bank', [])
            }, status=status.HTTP_201_CREATED)
            
        except requests.exceptions.RequestException as e:
            return Response(
                {'error': f'Failed to connect to AI Engine: {str(e)}'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except Exception as e:
            return Response(
                {'error': f'Reconciliation failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )