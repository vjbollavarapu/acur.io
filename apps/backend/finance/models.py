from django.db import models
from django.contrib.auth import get_user_model
from core.models import BaseTenantModel
from decimal import Decimal

User = get_user_model()


class Revenue(BaseTenantModel):
    """Revenue tracking for financial management"""
    month = models.DateField(help_text="Revenue month")
    amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        help_text="Revenue amount"
    )
    currency = models.CharField(
        max_length=3, 
        default='USD', 
        help_text="Currency code"
    )
    revenue_type = models.CharField(
        max_length=50,
        choices=[
            ('subscription', 'Subscription'),
            ('one_time', 'One-time Payment'),
            ('consulting', 'Consulting'),
            ('training', 'Training'),
            ('support', 'Support'),
        ],
        help_text="Type of revenue"
    )
    client_count = models.PositiveIntegerField(
        default=0, 
        help_text="Number of clients contributing to this revenue"
    )
    average_deal_size = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True, 
        help_text="Average deal size for this period"
    )
    growth_rate = models.FloatField(
        null=True, 
        blank=True, 
        help_text="Growth rate compared to previous period"
    )
    notes = models.TextField(
        blank=True, 
        help_text="Additional notes about the revenue"
    )
    
    class Meta:
        db_table = 'finance_revenue'
        verbose_name = 'Revenue'
        verbose_name_plural = 'Revenue'
        ordering = ['-month']
        unique_together = ['month', 'revenue_type']
    
    def __str__(self):
        return f"Revenue {self.month.strftime('%Y-%m')}: ${self.amount}"


class Invoice(BaseTenantModel):
    """Invoice management for financial tracking"""
    invoice_number = models.CharField(
        max_length=50, 
        unique=True, 
        help_text="Unique invoice number"
    )
    client_name = models.CharField(
        max_length=200, 
        help_text="Client name"
    )
    client_email = models.EmailField(
        help_text="Client email address"
    )
    amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        help_text="Invoice amount"
    )
    currency = models.CharField(
        max_length=3, 
        default='USD', 
        help_text="Currency code"
    )
    status = models.CharField(
        max_length=20,
        choices=[
            ('draft', 'Draft'),
            ('sent', 'Sent'),
            ('paid', 'Paid'),
            ('overdue', 'Overdue'),
            ('cancelled', 'Cancelled'),
        ],
        default='draft',
        help_text="Invoice status"
    )
    due_date = models.DateField(
        help_text="Invoice due date"
    )
    description = models.TextField(
        help_text="Invoice description"
    )
    line_items = models.JSONField(
        default=list, 
        blank=True, 
        help_text="Invoice line items"
    )
    tax_rate = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=Decimal('0.00'), 
        help_text="Tax rate percentage"
    )
    tax_amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=Decimal('0.00'), 
        help_text="Tax amount"
    )
    total_amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        help_text="Total amount including tax"
    )
    paid_date = models.DateField(
        null=True, 
        blank=True, 
        help_text="Date when invoice was paid"
    )
    payment_method = models.CharField(
        max_length=50, 
        blank=True, 
        help_text="Payment method used"
    )
    notes = models.TextField(
        blank=True, 
        help_text="Additional notes"
    )
    
    class Meta:
        db_table = 'finance_invoices'
        verbose_name = 'Invoice'
        verbose_name_plural = 'Invoices'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.client_name}"
    
    def save(self, *args, **kwargs):
        # Calculate total amount including tax
        self.total_amount = self.amount + self.tax_amount
        super().save(*args, **kwargs)


class Receipt(BaseTenantModel):
    """Receipt tracking for expense management"""
    receipt_number = models.CharField(
        max_length=50, 
        unique=True, 
        help_text="Unique receipt number"
    )
    vendor_name = models.CharField(
        max_length=200, 
        help_text="Vendor name"
    )
    amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        help_text="Receipt amount"
    )
    currency = models.CharField(
        max_length=3, 
        default='USD', 
        help_text="Currency code"
    )
    category = models.CharField(
        max_length=50,
        choices=[
            ('office_supplies', 'Office Supplies'),
            ('software', 'Software'),
            ('travel', 'Travel'),
            ('meals', 'Meals'),
            ('utilities', 'Utilities'),
            ('other', 'Other'),
        ],
        help_text="Receipt category"
    )
    date = models.DateField(
        help_text="Receipt date"
    )
    description = models.TextField(
        help_text="Receipt description"
    )
    is_business_expense = models.BooleanField(
        default=True, 
        help_text="Whether this is a business expense"
    )
    is_tax_deductible = models.BooleanField(
        default=False, 
        help_text="Whether this expense is tax deductible"
    )
    attachment_url = models.URLField(
        blank=True, 
        help_text="URL to receipt attachment"
    )
    
    class Meta:
        db_table = 'finance_receipts'
        verbose_name = 'Receipt'
        verbose_name_plural = 'Receipts'
        ordering = ['-date']
    
    def __str__(self):
        return f"Receipt {self.receipt_number} - {self.vendor_name}"


class FinancialMetric(BaseTenantModel):
    """Financial metrics for analytics and reporting"""
    metric_name = models.CharField(
        max_length=100, 
        help_text="Name of the financial metric"
    )
    metric_value = models.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        help_text="Value of the financial metric"
    )
    metric_type = models.CharField(
        max_length=50,
        choices=[
            ('revenue', 'Revenue'),
            ('expense', 'Expense'),
            ('profit', 'Profit'),
            ('cash_flow', 'Cash Flow'),
            ('mrr', 'Monthly Recurring Revenue'),
            ('arr', 'Annual Recurring Revenue'),
        ],
        help_text="Type of financial metric"
    )
    period_start = models.DateField(
        help_text="Start of the measurement period"
    )
    period_end = models.DateField(
        help_text="End of the measurement period"
    )
    currency = models.CharField(
        max_length=3, 
        default='USD', 
        help_text="Currency code"
    )
    
    class Meta:
        db_table = 'finance_metrics'
        verbose_name = 'Financial Metric'
        verbose_name_plural = 'Financial Metrics'
        ordering = ['-period_end']
    
    def __str__(self):
        return f"{self.metric_name}: {self.metric_value} ({self.period_start} - {self.period_end})"