from rest_framework import serializers
from .models import OverdueInvoice, CreditAction


class CreditActionSerializer(serializers.ModelSerializer):
    action_type_display = serializers.CharField(source='get_action_type_display', read_only=True)
    executed_at_formatted = serializers.DateTimeField(source='executed_at', read_only=True)

    class Meta:
        model = CreditAction
        fields = [
            'id', 'action_type', 'action_type_display', 'invoice', 
            'executed_at', 'executed_at_formatted', 'notes'
        ]
        read_only_fields = ['id', 'executed_at']


class OverdueInvoiceSerializer(serializers.ModelSerializer):
    amount_display = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    actions = CreditActionSerializer(many=True, read_only=True)
    actions_count = serializers.SerializerMethodField()
    latest_action = serializers.SerializerMethodField()

    class Meta:
        model = OverdueInvoice
        fields = [
            'id', 'invoice_no', 'customer', 'amount', 'amount_display',
            'due_date', 'days_overdue', 'status', 'status_display',
            'actions', 'actions_count', 'latest_action', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'days_overdue', 'created_at', 'updated_at']

    def get_amount_display(self, obj):
        return f"${obj.amount:,.2f}"

    def get_actions_count(self, obj):
        return obj.actions.count()

    def get_latest_action(self, obj):
        latest = obj.actions.first()
        if latest:
            return CreditActionSerializer(latest).data
        return None

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def validate_due_date(self, value):
        from django.utils import timezone
        if value > timezone.now().date():
            raise serializers.ValidationError("Due date cannot be in the future for overdue invoices.")
        return value


class OverdueInvoiceCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating overdue invoices"""
    
    class Meta:
        model = OverdueInvoice
        fields = ['invoice_no', 'customer', 'amount', 'due_date', 'status']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def validate_due_date(self, value):
        from django.utils import timezone
        if value > timezone.now().date():
            raise serializers.ValidationError("Due date cannot be in the future for overdue invoices.")
        return value


class CreditActionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating credit actions"""
    
    class Meta:
        model = CreditAction
        fields = ['action_type', 'invoice', 'notes']

    def validate_action_type(self, value):
        valid_types = [choice[0] for choice in CreditAction.ACTION_TYPE_CHOICES]
        if value not in valid_types:
            raise serializers.ValidationError(f"Invalid action type. Must be one of: {', '.join(valid_types)}")
        return value
