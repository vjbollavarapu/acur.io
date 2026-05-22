from rest_framework import serializers
from .models import Revenue, Invoice, Receipt, FinancialMetric


class RevenueSerializer(serializers.ModelSerializer):
    """Serializer for Revenue"""
    revenue_type_display = serializers.CharField(source='get_revenue_type_display', read_only=True)
    
    class Meta:
        model = Revenue
        fields = [
            'id', 'month', 'amount', 'currency', 'revenue_type', 'revenue_type_display',
            'client_count', 'average_deal_size', 'growth_rate', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class RevenueCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Revenue"""
    
    class Meta:
        model = Revenue
        fields = [
            'month', 'amount', 'currency', 'revenue_type', 'client_count',
            'average_deal_size', 'growth_rate', 'notes'
        ]


class InvoiceSerializer(serializers.ModelSerializer):
    """Serializer for Invoice"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Invoice
        fields = [
            'id', 'invoice_number', 'client_name', 'client_email', 'amount',
            'currency', 'status', 'status_display', 'due_date', 'description',
            'line_items', 'tax_rate', 'tax_amount', 'total_amount', 'paid_date',
            'payment_method', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class InvoiceCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Invoice"""
    
    class Meta:
        model = Invoice
        fields = [
            'invoice_number', 'client_name', 'client_email', 'amount', 'currency',
            'status', 'due_date', 'description', 'line_items', 'tax_rate',
            'tax_amount', 'payment_method', 'notes'
        ]


class ReceiptSerializer(serializers.ModelSerializer):
    """Serializer for Receipt"""
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    
    class Meta:
        model = Receipt
        fields = [
            'id', 'receipt_number', 'vendor_name', 'amount', 'currency',
            'category', 'category_display', 'date', 'description',
            'is_business_expense', 'is_tax_deductible', 'attachment_url',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ReceiptCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Receipt"""
    
    class Meta:
        model = Receipt
        fields = [
            'receipt_number', 'vendor_name', 'amount', 'currency', 'category',
            'date', 'description', 'is_business_expense', 'is_tax_deductible',
            'attachment_url'
        ]


class FinancialMetricSerializer(serializers.ModelSerializer):
    """Serializer for Financial Metric"""
    metric_type_display = serializers.CharField(source='get_metric_type_display', read_only=True)
    
    class Meta:
        model = FinancialMetric
        fields = [
            'id', 'metric_name', 'metric_value', 'metric_type', 'metric_type_display',
            'period_start', 'period_end', 'currency', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class FinancialMetricCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Financial Metric"""
    
    class Meta:
        model = FinancialMetric
        fields = [
            'metric_name', 'metric_value', 'metric_type', 'period_start',
            'period_end', 'currency'
        ]


class RevenueStatsSerializer(serializers.Serializer):
    """Serializer for Revenue statistics"""
    total_revenue = serializers.DecimalField(max_digits=15, decimal_places=2)
    monthly_revenue = serializers.DecimalField(max_digits=15, decimal_places=2)
    growth_rate = serializers.FloatField()
    average_deal_size = serializers.DecimalField(max_digits=10, decimal_places=2)
    client_count = serializers.IntegerField()


class InvoiceStatsSerializer(serializers.Serializer):
    """Serializer for Invoice statistics"""
    total_invoices = serializers.IntegerField()
    paid_invoices = serializers.IntegerField()
    pending_invoices = serializers.IntegerField()
    overdue_invoices = serializers.IntegerField()
    total_amount = serializers.DecimalField(max_digits=15, decimal_places=2)
    paid_amount = serializers.DecimalField(max_digits=15, decimal_places=2)
    pending_amount = serializers.DecimalField(max_digits=15, decimal_places=2)
    overdue_amount = serializers.DecimalField(max_digits=15, decimal_places=2)


class FinancialDashboardSerializer(serializers.Serializer):
    """Serializer for Financial Dashboard data"""
    revenue_stats = RevenueStatsSerializer()
    invoice_stats = InvoiceStatsSerializer()
    recent_revenue = RevenueSerializer(many=True)
    recent_invoices = InvoiceSerializer(many=True)
