from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Avg, Count, Q
from django.utils import timezone
from .models import AIModel, AIFeedback, AIModelPerformance
from .serializers import (
    AIModelSerializer, AIModelCreateSerializer,
    AIFeedbackSerializer, AIFeedbackCreateSerializer,
    AIModelPerformanceSerializer, AIModelPerformanceCreateSerializer,
    AIFeedbackStatsSerializer, AIModelStatsSerializer
)


class AIModelViewSet(viewsets.ModelViewSet):
    """ViewSet for AI Model management"""
    queryset = AIModel.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AIModelCreateSerializer
        return AIModelSerializer
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get AI Model statistics"""
        queryset = self.get_queryset()
        
        stats = {
            'total_models': queryset.count(),
            'active_models': queryset.filter(status='active').count(),
            'training_models': queryset.filter(status='training').count(),
            'inactive_models': queryset.filter(status='inactive').count(),
            'average_accuracy': queryset.aggregate(avg=Avg('accuracy'))['avg'] or 0,
            'total_predictions': queryset.aggregate(total=Count('predictions_count'))['total'] or 0
        }
        
        serializer = AIModelStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def retrain(self, request, pk=None):
        """Retrain an AI model"""
        model = self.get_object()
        model.status = 'training'
        model.last_trained = timezone.now()
        model.save()
        
        return Response({
            'message': f'Model {model.name} is being retrained',
            'status': 'training'
        })
    
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate an AI model"""
        model = self.get_object()
        model.status = 'active'
        model.save()
        
        return Response({
            'message': f'Model {model.name} has been activated',
            'status': 'active'
        })
    
    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate an AI model"""
        model = self.get_object()
        model.status = 'inactive'
        model.save()
        
        return Response({
            'message': f'Model {model.name} has been deactivated',
            'status': 'inactive'
        })


class AIFeedbackViewSet(viewsets.ModelViewSet):
    """ViewSet for AI Feedback management"""
    queryset = AIFeedback.objects.select_related('model', 'user').all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AIFeedbackCreateSerializer
        return AIFeedbackSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get AI Feedback statistics"""
        queryset = self.get_queryset()
        
        # Calculate feedback statistics
        total_feedback = queryset.count()
        positive_feedback = queryset.filter(category='positive').count()
        negative_feedback = queryset.filter(category='negative').count()
        neutral_feedback = queryset.filter(category='neutral').count()
        average_rating = queryset.aggregate(avg=Avg('rating'))['avg'] or 0
        
        # Feedback by model
        feedback_by_model = {}
        for model in AIModel.objects.all():
            model_feedback = queryset.filter(model=model)
            feedback_by_model[model.name] = {
                'total': model_feedback.count(),
                'positive': model_feedback.filter(category='positive').count(),
                'negative': model_feedback.filter(category='negative').count(),
                'neutral': model_feedback.filter(category='neutral').count(),
                'average_rating': model_feedback.aggregate(avg=Avg('rating'))['avg'] or 0
            }
        
        stats = {
            'total_feedback': total_feedback,
            'positive_feedback': positive_feedback,
            'negative_feedback': negative_feedback,
            'neutral_feedback': neutral_feedback,
            'average_rating': round(average_rating, 2),
            'feedback_by_model': feedback_by_model
        }
        
        serializer = AIFeedbackStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        """Mark feedback as resolved"""
        feedback = self.get_object()
        feedback.is_resolved = True
        feedback.resolution_notes = request.data.get('resolution_notes', '')
        feedback.save()
        
        return Response({
            'message': 'Feedback has been marked as resolved',
            'is_resolved': True
        })
    
    @action(detail=False, methods=['get'])
    def unresolved(self, request):
        """Get unresolved feedback"""
        queryset = self.get_queryset().filter(is_resolved=False)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class AIModelPerformanceViewSet(viewsets.ModelViewSet):
    """ViewSet for AI Model Performance metrics"""
    queryset = AIModelPerformance.objects.select_related('model').all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AIModelPerformanceCreateSerializer
        return AIModelPerformanceSerializer
    
    @action(detail=False, methods=['get'])
    def by_model(self, request):
        """Get performance metrics by model"""
        model_id = request.query_params.get('model_id')
        if not model_id:
            return Response({'error': 'model_id parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        queryset = self.get_queryset().filter(model_id=model_id)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def latest(self, request):
        """Get latest performance metrics for all models"""
        # Get the latest performance metric for each model
        latest_metrics = []
        for model in AIModel.objects.all():
            latest_metric = self.get_queryset().filter(model=model).order_by('-measured_at').first()
            if latest_metric:
                latest_metrics.append(latest_metric)
        
        serializer = self.get_serializer(latest_metrics, many=True)
        return Response(serializer.data)