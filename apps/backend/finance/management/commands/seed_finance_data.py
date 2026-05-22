from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime, timedelta, date
from decimal import Decimal
from finance.models import Revenue, Invoice, Receipt, FinancialMetric
import uuid

class Command(BaseCommand):
    help = 'Seed Finance data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Seeding Finance data...')
        
        # Clear existing data
        Revenue.objects.all().delete()
        Invoice.objects.all().delete()
        Receipt.objects.all().delete()
        FinancialMetric.objects.all().delete()
        
        # Create a test tenant ID
        tenant_id = uuid.uuid4()
        
        # Create Revenue data
        revenue_data = [
            {
                'month': date(2024, 1, 1),
                'amount': Decimal('125000.00'),
                'currency': 'USD',
                'revenue_type': 'subscription',
                'client_count': 45,
                'average_deal_size': Decimal('2778.00'),
                'growth_rate': 12.5,
                'notes': 'Strong growth in subscription revenue'
            },
            {
                'month': date(2023, 12, 1),
                'amount': Decimal('111000.00'),
                'currency': 'USD',
                'revenue_type': 'subscription',
                'client_count': 42,
                'average_deal_size': Decimal('2643.00'),
                'growth_rate': 8.3,
                'notes': 'Steady subscription growth'
            },
            {
                'month': date(2023, 11, 1),
                'amount': Decimal('102500.00'),
                'currency': 'USD',
                'revenue_type': 'subscription',
                'client_count': 38,
                'average_deal_size': Decimal('2697.00'),
                'growth_rate': -2.1,
                'notes': 'Slight decline due to seasonal factors'
            },
            {
                'month': date(2023, 10, 1),
                'amount': Decimal('104700.00'),
                'currency': 'USD',
                'revenue_type': 'subscription',
                'client_count': 41,
                'average_deal_size': Decimal('2554.00'),
                'growth_rate': 15.2,
                'notes': 'Excellent growth in Q4'
            }
        ]
        
        for revenue_item in revenue_data:
            revenue = Revenue.objects.create(
                tenant_id=tenant_id,
                **revenue_item
            )
            self.stdout.write(f'Created Revenue: {revenue.month} - ${revenue.amount}')
        
        # Create Invoice data
        invoice_data = [
            {
                'invoice_number': 'INV-001',
                'client_name': 'Acme Corporation',
                'client_email': 'billing@acme.com',
                'amount': Decimal('2500.00'),
                'currency': 'USD',
                'status': 'paid',
                'due_date': date(2024, 1, 15),
                'description': 'Tax Advisory Services',
                'line_items': [
                    {'description': 'Tax Advisory Services', 'amount': 2500.00, 'quantity': 1}
                ],
                'tax_rate': Decimal('8.25'),
                'tax_amount': Decimal('206.25'),
                'total_amount': Decimal('2706.25'),
                'paid_date': date(2024, 1, 10),
                'payment_method': 'ACH Transfer',
                'notes': 'Payment received on time'
            },
            {
                'invoice_number': 'INV-002',
                'client_name': 'TechStart Inc',
                'client_email': 'finance@techstart.com',
                'amount': Decimal('1800.00'),
                'currency': 'USD',
                'status': 'sent',
                'due_date': date(2024, 1, 20),
                'description': 'Compliance Review',
                'line_items': [
                    {'description': 'Compliance Review', 'amount': 1800.00, 'quantity': 1}
                ],
                'tax_rate': Decimal('8.25'),
                'tax_amount': Decimal('148.50'),
                'total_amount': Decimal('1948.50'),
                'payment_method': '',
                'notes': 'Awaiting payment'
            },
            {
                'invoice_number': 'INV-003',
                'client_name': 'Global Enterprises',
                'client_email': 'ap@global.com',
                'amount': Decimal('4200.00'),
                'currency': 'USD',
                'status': 'overdue',
                'due_date': date(2023, 12, 30),
                'description': 'Annual Tax Planning',
                'line_items': [
                    {'description': 'Annual Tax Planning', 'amount': 4200.00, 'quantity': 1}
                ],
                'tax_rate': Decimal('8.25'),
                'tax_amount': Decimal('346.50'),
                'total_amount': Decimal('4546.50'),
                'payment_method': '',
                'notes': 'Follow up required'
            },
            {
                'invoice_number': 'INV-004',
                'client_name': 'Small Business Co',
                'client_email': 'owner@smallbiz.com',
                'amount': Decimal('950.00'),
                'currency': 'USD',
                'status': 'paid',
                'due_date': date(2024, 1, 10),
                'description': 'Monthly Bookkeeping',
                'line_items': [
                    {'description': 'Monthly Bookkeeping', 'amount': 950.00, 'quantity': 1}
                ],
                'tax_rate': Decimal('8.25'),
                'tax_amount': Decimal('78.38'),
                'total_amount': Decimal('1028.38'),
                'paid_date': date(2024, 1, 5),
                'payment_method': 'Credit Card',
                'notes': 'Payment processed successfully'
            },
            {
                'invoice_number': 'INV-005',
                'client_name': 'Innovation Labs',
                'client_email': 'billing@innovation.com',
                'amount': Decimal('3200.00'),
                'currency': 'USD',
                'status': 'sent',
                'due_date': date(2024, 1, 25),
                'description': 'Financial Analysis',
                'line_items': [
                    {'description': 'Financial Analysis', 'amount': 3200.00, 'quantity': 1}
                ],
                'tax_rate': Decimal('8.25'),
                'tax_amount': Decimal('264.00'),
                'total_amount': Decimal('3464.00'),
                'payment_method': '',
                'notes': 'Recently sent to client'
            }
        ]
        
        for invoice_item in invoice_data:
            invoice = Invoice.objects.create(
                tenant_id=tenant_id,
                **invoice_item
            )
            self.stdout.write(f'Created Invoice: {invoice.invoice_number} - {invoice.client_name}')
        
        # Create Receipt data
        receipt_data = [
            {
                'receipt_number': 'RCP-001',
                'vendor_name': 'Office Depot',
                'amount': Decimal('125.50'),
                'currency': 'USD',
                'category': 'office_supplies',
                'date': date(2024, 1, 10),
                'description': 'Office supplies and stationery',
                'is_business_expense': True,
                'is_tax_deductible': True,
                'attachment_url': 'https://example.com/receipts/rcp-001.pdf'
            },
            {
                'receipt_number': 'RCP-002',
                'vendor_name': 'AWS',
                'amount': Decimal('89.99'),
                'currency': 'USD',
                'category': 'software',
                'date': date(2024, 1, 5),
                'description': 'Cloud hosting services',
                'is_business_expense': True,
                'is_tax_deductible': True,
                'attachment_url': 'https://example.com/receipts/rcp-002.pdf'
            },
            {
                'receipt_number': 'RCP-003',
                'vendor_name': 'Delta Airlines',
                'amount': Decimal('450.00'),
                'currency': 'USD',
                'category': 'travel',
                'date': date(2024, 1, 8),
                'description': 'Business travel to client meeting',
                'is_business_expense': True,
                'is_tax_deductible': True,
                'attachment_url': 'https://example.com/receipts/rcp-003.pdf'
            },
            {
                'receipt_number': 'RCP-004',
                'vendor_name': 'Starbucks',
                'amount': Decimal('12.75'),
                'currency': 'USD',
                'category': 'meals',
                'date': date(2024, 1, 12),
                'description': 'Client meeting coffee',
                'is_business_expense': True,
                'is_tax_deductible': True,
                'attachment_url': 'https://example.com/receipts/rcp-004.pdf'
            }
        ]
        
        for receipt_item in receipt_data:
            receipt = Receipt.objects.create(
                tenant_id=tenant_id,
                **receipt_item
            )
            self.stdout.write(f'Created Receipt: {receipt.receipt_number} - {receipt.vendor_name}')
        
        # Create Financial Metrics
        metrics_data = [
            {
                'metric_name': 'Monthly Recurring Revenue',
                'metric_value': Decimal('125000.00'),
                'metric_type': 'mrr',
                'period_start': date(2024, 1, 1),
                'period_end': date(2024, 1, 31),
                'currency': 'USD'
            },
            {
                'metric_name': 'Annual Recurring Revenue',
                'metric_value': Decimal('1500000.00'),
                'metric_type': 'arr',
                'period_start': date(2024, 1, 1),
                'period_end': date(2024, 12, 31),
                'currency': 'USD'
            },
            {
                'metric_name': 'Total Revenue',
                'metric_value': Decimal('443200.00'),
                'metric_type': 'revenue',
                'period_start': date(2023, 10, 1),
                'period_end': date(2024, 1, 31),
                'currency': 'USD'
            },
            {
                'metric_name': 'Total Expenses',
                'metric_value': Decimal('67800.00'),
                'metric_type': 'expense',
                'period_start': date(2023, 10, 1),
                'period_end': date(2024, 1, 31),
                'currency': 'USD'
            },
            {
                'metric_name': 'Net Profit',
                'metric_value': Decimal('375400.00'),
                'metric_type': 'profit',
                'period_start': date(2023, 10, 1),
                'period_end': date(2024, 1, 31),
                'currency': 'USD'
            }
        ]
        
        for metric_item in metrics_data:
            metric = FinancialMetric.objects.create(
                tenant_id=tenant_id,
                **metric_item
            )
            self.stdout.write(f'Created Financial Metric: {metric.metric_name} = ${metric.metric_value}')
        
        self.stdout.write(
            self.style.SUCCESS('Successfully seeded Finance data!')
        )
