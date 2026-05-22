"""
Advisory app tests.

Tests for advisory insights and reports models and views.
"""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from decimal import Decimal
from datetime import datetime, timedelta
import uuid

from .models import AdvisoryInsight, AdvisoryReport, AdvisoryTemplate
from core.models import BaseTenantModel

User = get_user_model()


class AdvisoryInsightModelTest(TestCase):
    """Test AdvisoryInsight model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.tenant_id = uuid.uuid4()
    
    def test_create_advisory_insight(self):
        """Test creating an advisory insight."""
        insight = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Cash Flow Optimization',
            recommendation='Consider implementing automated invoicing to improve cash flow',
            ai_reasoning='Based on analysis of payment patterns, automated invoicing could reduce payment delays by 30%',
            priority='HIGH',
            estimated_impact=Decimal('5000.00'),
            impact_currency='USD',
            created_by=self.user
        )
        
        self.assertEqual(insight.category, 'CASHFLOW')
        self.assertEqual(insight.title, 'Cash Flow Optimization')
        self.assertEqual(insight.priority, 'HIGH')
        self.assertEqual(insight.status, 'PENDING')
        self.assertEqual(insight.estimated_impact, Decimal('5000.00'))
        self.assertIsNotNone(insight.generated_at)
    
    def test_advisory_insight_str(self):
        """Test advisory insight string representation."""
        insight = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Cash Flow Optimization',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='HIGH',
            created_by=self.user
        )
        
        expected = "CASHFLOW - Cash Flow Optimization (HIGH)"
        self.assertEqual(str(insight), expected)
    
    def test_advisory_insight_is_high_priority(self):
        """Test high priority status."""
        # High priority insight
        high_priority = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='High Priority Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='HIGH',
            created_by=self.user
        )
        self.assertTrue(high_priority.is_high_priority())
        
        # Critical priority insight
        critical_priority = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Critical Priority Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='CRITICAL',
            created_by=self.user
        )
        self.assertTrue(critical_priority.is_high_priority())
        
        # Low priority insight
        low_priority = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Low Priority Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='LOW',
            created_by=self.user
        )
        self.assertFalse(low_priority.is_high_priority())
    
    def test_advisory_insight_is_expired(self):
        """Test expiry status."""
        # Expired insight
        expired_insight = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Expired Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='MEDIUM',
            expires_at=datetime.now() - timedelta(days=1),
            created_by=self.user
        )
        self.assertTrue(expired_insight.is_expired())
        
        # Active insight
        active_insight = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Active Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='MEDIUM',
            expires_at=datetime.now() + timedelta(days=30),
            created_by=self.user
        )
        self.assertFalse(active_insight.is_expired())
        
        # No expiry date
        no_expiry_insight = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='No Expiry Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='MEDIUM',
            created_by=self.user
        )
        self.assertFalse(no_expiry_insight.is_expired())
    
    def test_advisory_insight_is_due_for_follow_up(self):
        """Test follow-up due status."""
        # Due for follow-up
        due_insight = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Due Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='MEDIUM',
            follow_up_date=datetime.now() - timedelta(days=1),
            created_by=self.user
        )
        self.assertTrue(due_insight.is_due_for_follow_up())
        
        # Not due for follow-up
        not_due_insight = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Not Due Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='MEDIUM',
            follow_up_date=datetime.now() + timedelta(days=7),
            created_by=self.user
        )
        self.assertFalse(not_due_insight.is_due_for_follow_up())
    
    def test_advisory_insight_get_confidence_level(self):
        """Test confidence level calculation."""
        # High confidence
        high_confidence = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='High Confidence Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='MEDIUM',
            ai_confidence=0.9,
            created_by=self.user
        )
        self.assertEqual(high_confidence.get_confidence_level(), 'high')
        
        # Medium confidence
        medium_confidence = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Medium Confidence Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='MEDIUM',
            ai_confidence=0.7,
            created_by=self.user
        )
        self.assertEqual(medium_confidence.get_confidence_level(), 'medium')
        
        # Low confidence
        low_confidence = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Low Confidence Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='MEDIUM',
            ai_confidence=0.4,
            created_by=self.user
        )
        self.assertEqual(low_confidence.get_confidence_level(), 'low')
        
        # No confidence
        no_confidence = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='No Confidence Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='MEDIUM',
            created_by=self.user
        )
        self.assertEqual(no_confidence.get_confidence_level(), 'unknown')
    
    def test_advisory_insight_approve(self):
        """Test approving an insight."""
        insight = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Test Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='MEDIUM',
            created_by=self.user
        )
        
        insight.approve(user=self.user, notes='Approved by user')
        
        self.assertEqual(insight.status, 'REVIEWED')
        self.assertEqual(insight.reviewed_by, self.user)
        self.assertEqual(insight.review_notes, 'Approved by user')
        self.assertIsNotNone(insight.reviewed_at)
    
    def test_advisory_insight_implement(self):
        """Test implementing an insight."""
        insight = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Test Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='MEDIUM',
            created_by=self.user
        )
        
        insight.implement(user=self.user, notes='Implemented by user')
        
        self.assertEqual(insight.status, 'IMPLEMENTED')
        self.assertEqual(insight.implemented_by, self.user)
        self.assertEqual(insight.implementation_notes, 'Implemented by user')
        self.assertIsNotNone(insight.implemented_at)
    
    def test_advisory_insight_reject(self):
        """Test rejecting an insight."""
        insight = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Test Insight',
            recommendation='Test recommendation',
            ai_reasoning='Test reasoning',
            priority='MEDIUM',
            created_by=self.user
        )
        
        insight.reject(user=self.user, notes='Rejected by user')
        
        self.assertEqual(insight.status, 'REJECTED')
        self.assertEqual(insight.reviewed_by, self.user)
        self.assertEqual(insight.review_notes, 'Rejected by user')
        self.assertIsNotNone(insight.reviewed_at)


class AdvisoryReportModelTest(TestCase):
    """Test AdvisoryReport model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.tenant_id = uuid.uuid4()
    
    def test_create_advisory_report(self):
        """Test creating an advisory report."""
        report = AdvisoryReport.objects.create(
            tenant_id=self.tenant_id,
            title='Monthly Advisory Report',
            description='Monthly financial advisory report',
            report_type='MONTHLY',
            period_start=datetime.now().date() - timedelta(days=30),
            period_end=datetime.now().date(),
            created_by=self.user
        )
        
        self.assertEqual(report.title, 'Monthly Advisory Report')
        self.assertEqual(report.report_type, 'MONTHLY')
        self.assertEqual(report.status, 'DRAFT')
        self.assertEqual(report.total_insights, 0)
    
    def test_advisory_report_str(self):
        """Test advisory report string representation."""
        report = AdvisoryReport.objects.create(
            tenant_id=self.tenant_id,
            title='Monthly Advisory Report',
            report_type='MONTHLY',
            period_start=datetime.now().date() - timedelta(days=30),
            period_end=datetime.now().date(),
            created_by=self.user
        )
        
        expected = "Monthly Advisory Report (MONTHLY)"
        self.assertEqual(str(report), expected)
    
    def test_advisory_report_get_insights(self):
        """Test getting insights for a report."""
        report = AdvisoryReport.objects.create(
            tenant_id=self.tenant_id,
            title='Monthly Advisory Report',
            report_type='MONTHLY',
            period_start=datetime.now().date() - timedelta(days=30),
            period_end=datetime.now().date(),
            created_by=self.user
        )
        
        # Create insights for this report
        insight1 = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Insight 1',
            recommendation='Test recommendation 1',
            ai_reasoning='Test reasoning 1',
            priority='MEDIUM',
            metadata={'report_id': str(report.id)},
            created_by=self.user
        )
        
        insight2 = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='TAX_OPTIMIZATION',
            title='Insight 2',
            recommendation='Test recommendation 2',
            ai_reasoning='Test reasoning 2',
            priority='HIGH',
            metadata={'report_id': str(report.id)},
            created_by=self.user
        )
        
        insights = report.get_insights()
        self.assertEqual(insights.count(), 2)
        self.assertIn(insight1, insights)
        self.assertIn(insight2, insights)
    
    def test_advisory_report_calculate_statistics(self):
        """Test report statistics calculation."""
        report = AdvisoryReport.objects.create(
            tenant_id=self.tenant_id,
            title='Monthly Advisory Report',
            report_type='MONTHLY',
            period_start=datetime.now().date() - timedelta(days=30),
            period_end=datetime.now().date(),
            created_by=self.user
        )
        
        # Create insights for this report
        AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='CASHFLOW',
            title='Insight 1',
            recommendation='Test recommendation 1',
            ai_reasoning='Test reasoning 1',
            priority='HIGH',
            estimated_impact=Decimal('1000.00'),
            metadata={'report_id': str(report.id)},
            created_by=self.user
        )
        
        AdvisoryInsight.objects.create(
            tenant_id=self.tenant_id,
            category='TAX_OPTIMIZATION',
            title='Insight 2',
            recommendation='Test recommendation 2',
            ai_reasoning='Test reasoning 2',
            priority='MEDIUM',
            estimated_impact=Decimal('2000.00'),
            status='IMPLEMENTED',
            metadata={'report_id': str(report.id)},
            created_by=self.user
        )
        
        # Calculate statistics
        report.calculate_statistics()
        
        self.assertEqual(report.total_insights, 2)
        self.assertEqual(report.high_priority_insights, 1)
        self.assertEqual(report.implemented_insights, 1)
        self.assertEqual(report.total_estimated_impact, Decimal('3000.00'))
    
    def test_advisory_report_is_completed(self):
        """Test report completion status."""
        report = AdvisoryReport.objects.create(
            tenant_id=self.tenant_id,
            title='Monthly Advisory Report',
            report_type='MONTHLY',
            period_start=datetime.now().date() - timedelta(days=30),
            period_end=datetime.now().date(),
            status='COMPLETED',
            created_by=self.user
        )
        
        self.assertTrue(report.is_completed())
        
        report.status = 'DRAFT'
        report.save()
        self.assertFalse(report.is_completed())
    
    def test_advisory_report_is_published(self):
        """Test report publication status."""
        report = AdvisoryReport.objects.create(
            tenant_id=self.tenant_id,
            title='Monthly Advisory Report',
            report_type='MONTHLY',
            period_start=datetime.now().date() - timedelta(days=30),
            period_end=datetime.now().date(),
            status='PUBLISHED',
            created_by=self.user
        )
        
        self.assertTrue(report.is_published())
        
        report.status = 'DRAFT'
        report.save()
        self.assertFalse(report.is_published())


class AdvisoryTemplateModelTest(TestCase):
    """Test AdvisoryTemplate model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.tenant_id = uuid.uuid4()
    
    def test_create_advisory_template(self):
        """Test creating an advisory template."""
        template = AdvisoryTemplate.objects.create(
            tenant_id=self.tenant_id,
            name='Cash Flow Template',
            description='Template for cash flow insights',
            template_type='CASHFLOW',
            title_template='Cash Flow Insight: {title}',
            recommendation_template='Based on analysis, {recommendation}',
            reasoning_template='This recommendation is based on {reasoning}',
            variables={'title': 'Insight title', 'recommendation': 'Recommendation text'},
            created_by=self.user
        )
        
        self.assertEqual(template.name, 'Cash Flow Template')
        self.assertEqual(template.template_type, 'CASHFLOW')
        self.assertEqual(template.usage_count, 0)
        self.assertTrue(template.is_active)
    
    def test_advisory_template_str(self):
        """Test advisory template string representation."""
        template = AdvisoryTemplate.objects.create(
            tenant_id=self.tenant_id,
            name='Cash Flow Template',
            template_type='CASHFLOW',
            title_template='Test title',
            recommendation_template='Test recommendation',
            reasoning_template='Test reasoning',
            created_by=self.user
        )
        
        expected = "Cash Flow Template (CASHFLOW)"
        self.assertEqual(str(template), expected)
    
    def test_advisory_template_increment_usage(self):
        """Test usage count increment."""
        template = AdvisoryTemplate.objects.create(
            tenant_id=self.tenant_id,
            name='Cash Flow Template',
            template_type='CASHFLOW',
            title_template='Test title',
            recommendation_template='Test recommendation',
            reasoning_template='Test reasoning',
            created_by=self.user
        )
        
        self.assertEqual(template.usage_count, 0)
        
        template.increment_usage()
        self.assertEqual(template.usage_count, 1)
        
        template.increment_usage()
        self.assertEqual(template.usage_count, 2)
    
    def test_advisory_template_is_available(self):
        """Test template availability."""
        # Active template
        active_template = AdvisoryTemplate.objects.create(
            tenant_id=self.tenant_id,
            name='Active Template',
            template_type='CASHFLOW',
            title_template='Test title',
            recommendation_template='Test recommendation',
            reasoning_template='Test reasoning',
            is_active=True,
            created_by=self.user
        )
        self.assertTrue(active_template.is_available())
        
        # Inactive template
        inactive_template = AdvisoryTemplate.objects.create(
            tenant_id=self.tenant_id,
            name='Inactive Template',
            template_type='CASHFLOW',
            title_template='Test title',
            recommendation_template='Test recommendation',
            reasoning_template='Test reasoning',
            is_active=False,
            created_by=self.user
        )
        self.assertFalse(inactive_template.is_available())