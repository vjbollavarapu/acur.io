from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import datetime, timedelta
from ai_ops.models import AIModel, AIFeedback, AIModelPerformance
import uuid

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed AI-Ops data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Seeding AI-Ops data...')
        
        # Create a test tenant ID
        tenant_id = uuid.uuid4()
        
        # Create AI Models
        models_data = [
            {
                'name': 'Tax Advisor v2.1',
                'version': '2.1',
                'description': 'Advanced tax optimization and compliance model',
                'status': 'active',
                'accuracy': 94.2,
                'predictions_count': 1250,
                'model_type': 'tax_advisor',
                'configuration': {
                    'learning_rate': 0.001,
                    'batch_size': 32,
                    'epochs': 100
                }
            },
            {
                'name': 'Compliance Checker v1.5',
                'version': '1.5',
                'description': 'Automated compliance verification and risk assessment',
                'status': 'training',
                'accuracy': 89.7,
                'predictions_count': 890,
                'model_type': 'compliance_checker',
                'configuration': {
                    'learning_rate': 0.0005,
                    'batch_size': 16,
                    'epochs': 150
                }
            },
            {
                'name': 'Expense Classifier v3.0',
                'version': '3.0',
                'description': 'Intelligent expense categorization and validation',
                'status': 'inactive',
                'accuracy': 91.8,
                'predictions_count': 2100,
                'model_type': 'expense_classifier',
                'configuration': {
                    'learning_rate': 0.002,
                    'batch_size': 64,
                    'epochs': 80
                }
            },
            {
                'name': 'Risk Analyzer v1.2',
                'version': '1.2',
                'description': 'Financial risk assessment and mitigation recommendations',
                'status': 'active',
                'accuracy': 87.3,
                'predictions_count': 750,
                'model_type': 'risk_analyzer',
                'configuration': {
                    'learning_rate': 0.0008,
                    'batch_size': 24,
                    'epochs': 120
                }
            }
        ]
        
        ai_models = []
        for model_data in models_data:
            model = AIModel.objects.create(
                tenant_id=tenant_id,
                **model_data,
                last_trained=timezone.now() - timedelta(days=7)
            )
            ai_models.append(model)
            self.stdout.write(f'Created AI Model: {model.name}')
        
        # Create AI Feedback
        feedback_data = [
            {
                'model': ai_models[0],
                'rating': 5,
                'comment': 'The AI recommendations were very helpful for tax optimization.',
                'category': 'positive',
                'prediction_id': 'pred_001',
                'context': {'user_type': 'business_owner', 'complexity': 'high'}
            },
            {
                'model': ai_models[0],
                'rating': 3,
                'comment': 'Some suggestions were unclear, but overall useful.',
                'category': 'neutral',
                'prediction_id': 'pred_002',
                'context': {'user_type': 'accountant', 'complexity': 'medium'}
            },
            {
                'model': ai_models[1],
                'rating': 1,
                'comment': 'The AI made incorrect assumptions about my business structure.',
                'category': 'negative',
                'prediction_id': 'pred_003',
                'context': {'user_type': 'business_owner', 'complexity': 'low'}
            },
            {
                'model': ai_models[0],
                'rating': 5,
                'comment': 'Excellent insights! Saved me hours of research.',
                'category': 'positive',
                'prediction_id': 'pred_004',
                'context': {'user_type': 'tax_advisor', 'complexity': 'high'}
            },
            {
                'model': ai_models[1],
                'rating': 2,
                'comment': 'Too many false positives in compliance checking.',
                'category': 'negative',
                'prediction_id': 'pred_005',
                'context': {'user_type': 'compliance_officer', 'complexity': 'medium'}
            }
        ]
        
        # Get or create a test user
        test_user, created = User.objects.get_or_create(
            email='test@example.com',
            defaults={'username': 'testuser'}
        )
        
        for feedback_item in feedback_data:
            feedback = AIFeedback.objects.create(
                tenant_id=tenant_id,
                user=test_user,
                **feedback_item
            )
            self.stdout.write(f'Created AI Feedback: {feedback.comment[:50]}...')
        
        # Create AI Model Performance metrics
        performance_data = [
            {
                'model': ai_models[0],
                'metric_name': 'Accuracy',
                'metric_value': 94.2,
                'metric_type': 'accuracy'
            },
            {
                'model': ai_models[0],
                'metric_name': 'Precision',
                'metric_value': 92.8,
                'metric_type': 'precision'
            },
            {
                'model': ai_models[0],
                'metric_name': 'Recall',
                'metric_value': 95.1,
                'metric_type': 'recall'
            },
            {
                'model': ai_models[1],
                'metric_name': 'Accuracy',
                'metric_value': 89.7,
                'metric_type': 'accuracy'
            },
            {
                'model': ai_models[1],
                'metric_name': 'Latency',
                'metric_value': 0.5,
                'metric_type': 'latency'
            },
            {
                'model': ai_models[2],
                'metric_name': 'Accuracy',
                'metric_value': 91.8,
                'metric_type': 'accuracy'
            },
            {
                'model': ai_models[3],
                'metric_name': 'Accuracy',
                'metric_value': 87.3,
                'metric_type': 'accuracy'
            }
        ]
        
        for perf_item in performance_data:
            performance = AIModelPerformance.objects.create(
                tenant_id=tenant_id,
                **perf_item
            )
            self.stdout.write(f'Created Performance Metric: {performance.metric_name} = {performance.metric_value}')
        
        self.stdout.write(
            self.style.SUCCESS('Successfully seeded AI-Ops data!')
        )
