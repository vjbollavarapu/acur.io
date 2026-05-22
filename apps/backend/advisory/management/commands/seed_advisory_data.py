from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import datetime, timedelta, date
from decimal import Decimal
from advisory.models import AdvisoryInsight, AdvisoryReport
import uuid

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed Advisory data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Seeding Advisory data...')
        
        # Clear existing data
        AdvisoryInsight.objects.all().delete()
        AdvisoryReport.objects.all().delete()
        
        # Create a test tenant ID
        tenant_id = uuid.uuid4()
        
        # Create Advisory Insights
        insights_data = [
            {
                'title': 'Tax Optimization Opportunity',
                'description': 'Consider accelerating equipment purchases to maximize depreciation deductions for Q4.',
                'category': 'TAX_OPTIMIZATION',
                'priority': 'HIGH',
                'status': 'PENDING',
                'recommendation': 'Accelerate equipment purchases to maximize Q4 depreciation deductions. This could save approximately $12,500 in tax liability.',
                'ai_reasoning': 'Based on current cash flow and tax projections, accelerating equipment purchases before year-end would maximize depreciation benefits under current tax rules.',
                'ai_confidence': 0.925,
                'estimated_impact': Decimal('12500.00'),
                'impact_currency': 'USD',
                'implementation_effort': 'medium',
                'time_to_implement': 14,
                'expires_at': timezone.now() + timedelta(days=30)
            },
            {
                'title': 'VAT Filing Reminder',
                'description': 'Monthly VAT return is due in 5 days. Ensure all transactions are recorded.',
                'category': 'COMPLIANCE',
                'priority': 'CRITICAL',
                'status': 'PENDING',
                'recommendation': 'Complete monthly VAT return submission within 5 days to avoid penalties.',
                'ai_reasoning': 'System detected upcoming VAT filing deadline. Late filing could result in penalties and interest charges.',
                'ai_confidence': 0.98,
                'estimated_impact': Decimal('0.00'),
                'impact_currency': 'USD',
                'implementation_effort': 'low',
                'time_to_implement': 2,
                'expires_at': timezone.now() + timedelta(days=5)
            },
            {
                'title': 'Expense Classification Improvement',
                'description': 'AI detected 15 transactions that could be better classified for tax benefits.',
                'category': 'TAX_OPTIMIZATION',
                'priority': 'MEDIUM',
                'status': 'PENDING',
                'recommendation': 'Review and reclassify 15 transactions to optimize tax deductions. Potential savings of $3,200.',
                'ai_reasoning': 'Machine learning analysis identified transactions with suboptimal classification that could yield better tax treatment.',
                'ai_confidence': 0.873,
                'estimated_impact': Decimal('3200.00'),
                'impact_currency': 'USD',
                'implementation_effort': 'medium',
                'time_to_implement': 7,
                'expires_at': timezone.now() + timedelta(days=14)
            },
            {
                'title': 'Quarterly Tax Estimate',
                'description': 'Based on current income trends, estimated quarterly tax payment should be $18,500.',
                'category': 'FORECAST',
                'priority': 'MEDIUM',
                'status': 'PENDING',
                'recommendation': 'Prepare quarterly tax payment of $18,500 based on current income projections.',
                'ai_reasoning': 'Revenue forecasting indicates strong Q4 performance requiring higher quarterly tax payments to avoid underpayment penalties.',
                'ai_confidence': 0.891,
                'estimated_impact': Decimal('0.00'),
                'impact_currency': 'USD',
                'implementation_effort': 'low',
                'time_to_implement': 3,
                'expires_at': timezone.now() + timedelta(days=45)
            },
            {
                'title': 'Deduction Opportunity',
                'description': 'Home office expenses could provide additional $2,800 in deductions this year.',
                'category': 'TAX_OPTIMIZATION',
                'priority': 'MEDIUM',
                'status': 'PENDING',
                'recommendation': 'Document and claim home office expenses for additional $2,800 in deductions.',
                'ai_reasoning': 'Analysis of expense patterns suggests significant home office usage that qualifies for business deductions.',
                'ai_confidence': 0.857,
                'estimated_impact': Decimal('2800.00'),
                'impact_currency': 'USD',
                'implementation_effort': 'medium',
                'time_to_implement': 5,
                'expires_at': timezone.now() + timedelta(days=21)
            }
        ]
        
        for insight_item in insights_data:
            insight = AdvisoryInsight.objects.create(
                tenant_id=tenant_id,
                **insight_item
            )
            self.stdout.write(f'Created Advisory Insight: {insight.title}')
        
        # Skip Advisory Reports for now due to model complexity
        self.stdout.write('Skipping Advisory Reports due to model complexity')
        
        self.stdout.write(
            self.style.SUCCESS('Successfully seeded Advisory data!')
        )
