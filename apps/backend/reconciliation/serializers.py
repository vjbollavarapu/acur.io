"""
Reconciliation serializers for API endpoints.

Provides serializers for Transaction and MatchResult models.
"""

from rest_framework import serializers
from decimal import Decimal
from .models import Transaction, MatchResult, ReconciliationBatch, ReviewQueue, BankTransaction, Bill, Invoice, ReconciliationRun


class TransactionSerializer(serializers.ModelSerializer):
    """
    Serializer for Transaction model.
    """
    
    # Computed fields
    is_matched = serializers.BooleanField(read_only=True)
    is_ai_processed = serializers.BooleanField(read_only=True)
    match_count = serializers.SerializerMethodField()
    best_match = serializers.SerializerMethodField()
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'source', 'reference_no', 'amount', 'currency', 'txn_date',
            'status', 'description', 'counterparty', 'account_number',
            'external_id', 'ai_processed', 'ai_confidence', 'ai_reasoning',
            'metadata', 'is_matched', 'is_ai_processed', 'match_count',
            'best_match', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'ai_processed', 'ai_confidence', 'ai_reasoning',
            'created_at', 'updated_at'
        ]
    
    def get_match_count(self, obj):
        """Get number of match results for this transaction."""
        return obj.get_match_results().count()
    
    def get_best_match(self, obj):
        """Get the best match result for this transaction."""
        best_match = obj.get_best_match()
        if best_match:
            return MatchResultSerializer(best_match).data
        return None
    
    def validate_amount(self, value):
        """Validate transaction amount."""
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero")
        return value
    
    def validate_currency(self, value):
        """Validate currency code."""
        if len(value) != 3:
            raise serializers.ValidationError("Currency code must be 3 characters")
        return value.upper()
    
    def validate_reference_no(self, value):
        """Validate reference number uniqueness within tenant."""
        if self.instance and self.instance.reference_no == value:
            return value
        
        # Check uniqueness within tenant
        tenant_id = self.context.get('request').tenant_id if hasattr(self.context.get('request'), 'tenant_id') else None
        if tenant_id and Transaction.objects.filter(
            tenant_id=tenant_id,
            reference_no=value
        ).exists():
            raise serializers.ValidationError("Reference number must be unique within tenant")
        
        return value


class MatchResultSerializer(serializers.ModelSerializer):
    """
    Serializer for MatchResult model.
    """
    
    # Related fields
    transaction = TransactionSerializer(read_only=True)
    transaction_id = serializers.UUIDField(write_only=True)
    reviewed_by_name = serializers.SerializerMethodField()
    
    # Computed fields
    confidence_level = serializers.CharField(read_only=True)
    is_high_confidence = serializers.BooleanField(read_only=True)
    is_medium_confidence = serializers.BooleanField(read_only=True)
    is_low_confidence = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = MatchResult
        fields = [
            'id', 'transaction', 'transaction_id', 'matched_to', 'confidence_score',
            'ai_reasoning', 'status', 'match_type', 'matching_criteria',
            'amount_difference', 'date_difference', 'reviewed_by', 'reviewed_by_name',
            'reviewed_at', 'review_notes', 'metadata', 'confidence_level',
            'is_high_confidence', 'is_medium_confidence', 'is_low_confidence',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'reviewed_by', 'reviewed_at', 'created_at', 'updated_at'
        ]
    
    def get_reviewed_by_name(self, obj):
        """Get the name of the user who reviewed this match."""
        if obj.reviewed_by:
            return f"{obj.reviewed_by.first_name} {obj.reviewed_by.last_name}".strip() or obj.reviewed_by.username
        return None
    
    def validate_confidence_score(self, value):
        """Validate confidence score."""
        if not 0.0 <= value <= 1.0:
            raise serializers.ValidationError("Confidence score must be between 0.0 and 1.0")
        return value
    
    def validate_transaction_id(self, value):
        """Validate transaction exists and belongs to tenant."""
        tenant_id = self.context.get('request').tenant_id if hasattr(self.context.get('request'), 'tenant_id') else None
        if tenant_id:
            try:
                transaction = Transaction.objects.get(id=value, tenant_id=tenant_id)
                return value
            except Transaction.DoesNotExist:
                raise serializers.ValidationError("Transaction not found or does not belong to tenant")
        return value


class ReconciliationBatchSerializer(serializers.ModelSerializer):
    """
    Serializer for ReconciliationBatch model.
    """
    
    # Computed fields
    is_completed = serializers.BooleanField(read_only=True)
    is_processing = serializers.BooleanField(read_only=True)
    match_rate = serializers.SerializerMethodField()
    processing_duration = serializers.SerializerMethodField()
    
    class Meta:
        model = ReconciliationBatch
        fields = [
            'id', 'name', 'description', 'status', 'total_transactions',
            'matched_transactions', 'unmatched_transactions', 'ai_matches',
            'manual_matches', 'started_at', 'completed_at', 'processing_time',
            'processing_log', 'error_log', 'is_completed', 'is_processing',
            'match_rate', 'processing_duration', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'total_transactions', 'matched_transactions', 'unmatched_transactions',
            'ai_matches', 'manual_matches', 'started_at', 'completed_at',
            'processing_time', 'processing_log', 'error_log', 'created_at', 'updated_at'
        ]
    
    def get_match_rate(self, obj):
        """Calculate match rate percentage."""
        if obj.total_transactions > 0:
            return (obj.matched_transactions / obj.total_transactions) * 100
        return 0.0
    
    def get_processing_duration(self, obj):
        """Get processing duration in seconds."""
        if obj.processing_time:
            return obj.processing_time.total_seconds()
        return None


class TransactionCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating transactions.
    """
    
    class Meta:
        model = Transaction
        fields = [
            'source', 'reference_no', 'amount', 'currency', 'txn_date',
            'description', 'counterparty', 'account_number', 'external_id', 'metadata'
        ]
    
    def validate(self, attrs):
        """Validate transaction data."""
        # Validate amount based on source
        if attrs['source'] in ['INVOICE', 'RECEIPT'] and attrs['amount'] <= 0:
            raise serializers.ValidationError("Invoice and receipt amounts must be positive")
        
        # Validate currency
        if attrs['currency'] not in ['USD', 'EUR', 'GBP', 'CAD', 'AUD']:
            # Add more currencies as needed
            pass
        
        return attrs


class MatchResultCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating match results.
    """
    
    class Meta:
        model = MatchResult
        fields = [
            'transaction_id', 'matched_to', 'confidence_score', 'ai_reasoning',
            'match_type', 'matching_criteria', 'amount_difference', 'date_difference'
        ]
    
    def create(self, validated_data):
        """Create match result with tenant context."""
        # Get tenant_id from context
        tenant_id = self.context.get('request').tenant_id if hasattr(self.context.get('request'), 'tenant_id') else None
        
        # Set transaction
        transaction_id = validated_data.pop('transaction_id')
        transaction = Transaction.objects.get(id=transaction_id, tenant_id=tenant_id)
        
        # Create match result
        match_result = MatchResult.objects.create(
            transaction=transaction,
            tenant_id=tenant_id,
            **validated_data
        )
        
        return match_result


class TransactionBulkCreateSerializer(serializers.Serializer):
    """
    Serializer for bulk creating transactions.
    """
    
    transactions = TransactionCreateSerializer(many=True)
    batch_name = serializers.CharField(required=False, allow_blank=True)
    batch_description = serializers.CharField(required=False, allow_blank=True)
    
    def create(self, validated_data):
        """Create multiple transactions."""
        transactions_data = validated_data['transactions']
        batch_name = validated_data.get('batch_name', '')
        batch_description = validated_data.get('batch_description', '')
        
        # Get tenant context
        tenant_id = self.context.get('request').tenant_id if hasattr(self.context.get('request'), 'tenant_id') else None
        user = self.context.get('request').user if hasattr(self.context.get('request'), 'user') else None
        
        # Create batch if name provided
        batch = None
        if batch_name:
            batch = ReconciliationBatch.objects.create(
                name=batch_name,
                description=batch_description,
                tenant_id=tenant_id,
                created_by=user
            )
        
        # Create transactions
        created_transactions = []
        for transaction_data in transactions_data:
            # Add batch reference to metadata
            if batch:
                transaction_data['metadata'] = transaction_data.get('metadata', {})
                transaction_data['metadata']['batch_id'] = str(batch.id)
            
            transaction = Transaction.objects.create(
                tenant_id=tenant_id,
                created_by=user,
                **transaction_data
            )
            created_transactions.append(transaction)
        
        # Update batch statistics
        if batch:
            batch.calculate_statistics()
        
        return {
            'transactions': created_transactions,
            'batch': batch,
            'count': len(created_transactions)
        }


class MatchResultBulkUpdateSerializer(serializers.Serializer):
    """
    Serializer for bulk updating match results.
    """
    
    match_results = serializers.ListField(
        child=serializers.DictField()
    )
    action = serializers.ChoiceField(choices=['approve', 'reject', 'review'])
    notes = serializers.CharField(required=False, allow_blank=True)
    
    def validate_match_results(self, value):
        """Validate match results list."""
        if not value:
            raise serializers.ValidationError("Match results list cannot be empty")
        return value
    
    def update(self, instance, validated_data):
        """Update multiple match results."""
        match_results_data = validated_data['match_results']
        action = validated_data['action']
        notes = validated_data.get('notes', '')
        
        # Get user context
        user = self.context.get('request').user if hasattr(self.context.get('request'), 'user') else None
        
        updated_count = 0
        for match_data in match_results_data:
            try:
                match_result = MatchResult.objects.get(
                    id=match_data['id'],
                    tenant_id=instance.tenant_id
                )
                
                if action == 'approve':
                    match_result.approve(user=user, notes=notes)
                elif action == 'reject':
                    match_result.reject(user=user, notes=notes)
                elif action == 'review':
                    match_result.status = 'REVIEW'
                    match_result.review_notes = notes
                    match_result.save()
                
                updated_count += 1
            except MatchResult.DoesNotExist:
                continue
        
        return {
            'updated_count': updated_count,
            'action': action
        }


class ReviewQueueSerializer(serializers.ModelSerializer):
    """
    Serializer for ReviewQueue model.
    
    Handles low-confidence match results that need manual review.
    """
    
    # Related fields
    match = MatchResultSerializer(read_only=True)
    match_id = serializers.UUIDField(write_only=True)
    reviewer_name = serializers.CharField(source='reviewer.username', read_only=True)
    reviewer_email = serializers.CharField(source='reviewer.email', read_only=True)
    
    # Computed fields
    confidence_level = serializers.SerializerMethodField()
    days_in_queue = serializers.SerializerMethodField()
    is_high_priority = serializers.SerializerMethodField()
    
    class Meta:
        model = ReviewQueue
        fields = [
            'id', 'match', 'match_id', 'reviewer', 'reviewer_name', 'reviewer_email',
            'decision', 'confidence_level', 'days_in_queue', 'is_high_priority',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_confidence_level(self, obj):
        """Get confidence level as string."""
        if obj.match and obj.match.confidence_score is not None:
            if obj.match.confidence_score >= 0.8:
                return 'high'
            elif obj.match.confidence_score >= 0.6:
                return 'medium'
            else:
                return 'low'
        return 'unknown'
    
    def get_days_in_queue(self, obj):
        """Get number of days this item has been in the review queue."""
        from django.utils import timezone
        if obj.created_at:
            delta = timezone.now() - obj.created_at
            return delta.days
        return 0
    
    def get_is_high_priority(self, obj):
        """Check if this review item is high priority."""
        # High priority if low confidence or been in queue for more than 3 days
        return (
            (obj.match and obj.match.confidence_score and obj.match.confidence_score < 0.5) or
            self.get_days_in_queue(obj) > 3
        )
    
    def validate_decision(self, value):
        """Validate decision value."""
        if value not in ['APPROVE', 'REJECT', 'PENDING']:
            raise serializers.ValidationError("Decision must be APPROVE, REJECT, or PENDING")
        return value
    
    def validate_match_id(self, value):
        """Validate that the match exists and belongs to the tenant."""
        request = self.context.get('request')
        if not request:
            raise serializers.ValidationError("Request context is required")
        
        tenant_id = getattr(request, 'tenant_id', None)
        if not tenant_id:
            raise serializers.ValidationError("Tenant context is required")
        
        try:
            match = MatchResult.objects.get(id=value, tenant_id=tenant_id)
            # Check if match is already in review queue
            if ReviewQueue.objects.filter(match=match, decision='PENDING').exists():
                raise serializers.ValidationError("This match is already in the review queue")
            return value
        except MatchResult.DoesNotExist:
            raise serializers.ValidationError("Match result not found or access denied")


class ReviewQueueBulkActionSerializer(serializers.Serializer):
    """
    Serializer for bulk actions on review queue items.
    """
    
    review_items = serializers.ListField(
        child=serializers.UUIDField(),
        help_text="List of ReviewQueue item IDs"
    )
    action = serializers.ChoiceField(
        choices=['APPROVE', 'REJECT', 'ASSIGN', 'UNASSIGN'],
        help_text="Bulk action to perform"
    )
    reviewer_id = serializers.UUIDField(
        required=False,
        help_text="User ID to assign items to (for ASSIGN action)"
    )
    notes = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text="Notes for the action"
    )
    
    def validate_review_items(self, value):
        """Validate review items list."""
        if not value:
            raise serializers.ValidationError("Review items list cannot be empty")
        return value
    
    def validate(self, data):
        """Validate the bulk action data."""
        action = data.get('action')
        reviewer_id = data.get('reviewer_id')
        
        if action == 'ASSIGN' and not reviewer_id:
            raise serializers.ValidationError("reviewer_id is required for ASSIGN action")
        
        return data


class BankTransactionSerializer(serializers.ModelSerializer):
    """
    Serializer for BankTransaction model.
    """
    
    class Meta:
        model = BankTransaction
        fields = [
            'id', 'date', 'reference_no', 'description', 'amount', 
            'currency', 'source', 'account_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_amount(self, value):
        """Validate transaction amount."""
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero")
        return value
    
    def validate_currency(self, value):
        """Validate currency code."""
        if len(value) != 3:
            raise serializers.ValidationError("Currency code must be 3 characters")
        return value.upper()


class BillSerializer(serializers.ModelSerializer):
    """
    Serializer for Bill model.
    """
    
    class Meta:
        model = Bill
        fields = [
            'id', 'bill_no', 'vendor', 'amount', 'due_date', 
            'description', 'status', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_amount(self, value):
        """Validate bill amount."""
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero")
        return value
    
    def validate_status(self, value):
        """Validate bill status."""
        valid_statuses = ['unpaid', 'paid', 'overdue', 'cancelled']
        if value not in valid_statuses:
            raise serializers.ValidationError(f"Status must be one of: {', '.join(valid_statuses)}")
        return value


class InvoiceSerializer(serializers.ModelSerializer):
    """
    Serializer for Invoice model.
    """
    
    class Meta:
        model = Invoice
        fields = [
            'id', 'invoice_no', 'customer', 'amount', 'issue_date', 
            'description', 'status', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_amount(self, value):
        """Validate invoice amount."""
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero")
        return value
    
    def validate_status(self, value):
        """Validate invoice status."""
        valid_statuses = ['unpaid', 'paid', 'overdue', 'cancelled']
        if value not in valid_statuses:
            raise serializers.ValidationError(f"Status must be one of: {', '.join(valid_statuses)}")
        return value


class ReconciliationRunSerializer(serializers.ModelSerializer):
    """
    Serializer for ReconciliationRun model.
    """
    
    # Computed fields
    summary = serializers.SerializerMethodField()
    processing_duration_seconds = serializers.SerializerMethodField()
    
    class Meta:
        model = ReconciliationRun
        fields = [
            'id', 'source', 'payload', 'result', 'run_date',
            'total_bank_transactions', 'total_invoices', 'total_bills',
            'matches_found', 'match_rate', 'processing_time', 'ai_engine_url',
            'summary', 'processing_duration_seconds', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'run_date', 'total_bank_transactions', 'total_invoices',
            'total_bills', 'matches_found', 'match_rate', 'processing_time',
            'created_at', 'updated_at'
        ]
    
    def get_summary(self, obj):
        """Get reconciliation run summary."""
        return obj.get_summary()
    
    def get_processing_duration_seconds(self, obj):
        """Get processing duration in seconds."""
        if obj.processing_time:
            return obj.processing_time.total_seconds()
        return None