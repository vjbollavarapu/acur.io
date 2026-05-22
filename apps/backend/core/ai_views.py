"""
Example Django views demonstrating AI Engine integration.

Shows how to use the AI services in Django REST Framework views.
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.http import JsonResponse
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
import logging

from .ai_helpers import (
    trigger_reconciliation, trigger_tax_classification, 
    trigger_forecast, trigger_anomaly_detection,
    check_ai_engine_health, get_task_status, cancel_task
)
from .serializers import (
    ReconciliationRequestSerializer, TaxClassificationRequestSerializer,
    ForecastRequestSerializer, AnomalyDetectionRequestSerializer,
    AIResponseSerializer
)
from .rate_limiting import ai_endpoint_rate_limit

logger = logging.getLogger(__name__)


@extend_schema(
    request=ReconciliationRequestSerializer,
    responses={200: AIResponseSerializer, 400: 'Bad Request', 500: 'Internal Server Error'},
    summary="Start AI Reconciliation",
    description="Start AI-powered transaction reconciliation using machine learning algorithms"
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
@ai_endpoint_rate_limit
def start_reconciliation(request):
    """
    Start AI-powered transaction reconciliation.
    
    Expected payload:
    {
        "bank_transactions": [...],
        "invoices": [...],
        "receipts": [...],
        "matching_rules": [...] (optional)
    }
    """
    try:
        # Get tenant and user context
        tenant_id = getattr(request, 'tenant_id', None)
        user_id = str(request.user.id)
        
        # Extract data from request
        bank_transactions = request.data.get('bank_transactions', [])
        invoices = request.data.get('invoices', [])
        receipts = request.data.get('receipts', [])
        matching_rules = request.data.get('matching_rules', [])
        
        # Validate required data
        if not bank_transactions:
            return Response(
                {'error': 'bank_transactions is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Trigger reconciliation task
        result = trigger_reconciliation(
            bank_transactions=bank_transactions,
            invoices=invoices,
            receipts=receipts,
            tenant_id=tenant_id,
            user_id=user_id,
            matching_rules=matching_rules,
            async_task=True
        )
        
        return Response(result, status=status.HTTP_202_ACCEPTED)
        
    except Exception as e:
        logger.error(f"Error starting reconciliation: {str(e)}")
        return Response(
            {'error': 'Failed to start reconciliation'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(
    request=TaxClassificationRequestSerializer,
    responses={200: AIResponseSerializer, 400: 'Bad Request', 500: 'Internal Server Error'},
    summary="Start Tax Classification",
    description="Start AI-powered tax classification for transactions"
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
@ai_endpoint_rate_limit
def start_tax_classification(request):
    """
    Start AI-powered tax classification.
    
    Expected payload:
    {
        "transaction_description": "Office supplies purchase",
        "amount": 250.0,
        "context": {...} (optional)
    }
    """
    try:
        # Get tenant and user context
        tenant_id = getattr(request, 'tenant_id', None)
        user_id = str(request.user.id)
        
        # Extract data from request
        transaction_description = request.data.get('transaction_description')
        amount = request.data.get('amount')
        context = request.data.get('context', {})
        
        # Validate required data
        if not transaction_description or amount is None:
            return Response(
                {'error': 'transaction_description and amount are required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Trigger classification task
        result = trigger_tax_classification(
            transaction_description=transaction_description,
            amount=amount,
            tenant_id=tenant_id,
            user_id=user_id,
            context=context,
            async_task=True
        )
        
        return Response(result, status=status.HTTP_202_ACCEPTED)
        
    except Exception as e:
        logger.error(f"Error starting tax classification: {str(e)}")
        return Response(
            {'error': 'Failed to start tax classification'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(
    request=ForecastRequestSerializer,
    responses={200: AIResponseSerializer, 400: 'Bad Request', 500: 'Internal Server Error'},
    summary="Start Tax Forecasting",
    description="Start AI-powered tax and cashflow forecasting"
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
@ai_endpoint_rate_limit
def start_forecast(request):
    """
    Start AI-powered financial forecasting.
    
    Expected payload:
    {
        "historical_data": [...],
        "forecast_period": 30,
        "forecast_type": "cashflow"
    }
    """
    try:
        # Get tenant and user context
        tenant_id = getattr(request, 'tenant_id', None)
        user_id = str(request.user.id)
        
        # Extract data from request
        historical_data = request.data.get('historical_data', [])
        forecast_period = request.data.get('forecast_period', 30)
        forecast_type = request.data.get('forecast_type', 'cashflow')
        
        # Validate required data
        if not historical_data:
            return Response(
                {'error': 'historical_data is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate forecast type
        valid_types = ['tax', 'cashflow', 'revenue', 'expenses']
        if forecast_type not in valid_types:
            return Response(
                {'error': f'forecast_type must be one of: {valid_types}'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Trigger forecast task
        result = trigger_forecast(
            historical_data=historical_data,
            forecast_period=forecast_period,
            forecast_type=forecast_type,
            tenant_id=tenant_id,
            user_id=user_id,
            async_task=True
        )
        
        return Response(result, status=status.HTTP_202_ACCEPTED)
        
    except Exception as e:
        logger.error(f"Error starting forecast: {str(e)}")
        return Response(
            {'error': 'Failed to start forecast'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(
    request=AnomalyDetectionRequestSerializer,
    responses={200: AIResponseSerializer, 400: 'Bad Request', 500: 'Internal Server Error'},
    summary="Start Anomaly Detection",
    description="Start AI-powered anomaly detection for fraud detection"
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
@ai_endpoint_rate_limit
def start_anomaly_detection(request):
    """
    Start AI-powered anomaly detection.
    
    Expected payload:
    {
        "transactions": [...],
        "user_profile": {...} (optional),
        "detection_rules": {...} (optional)
    }
    """
    try:
        # Get tenant and user context
        tenant_id = getattr(request, 'tenant_id', None)
        user_id = str(request.user.id)
        
        # Extract data from request
        transactions = request.data.get('transactions', [])
        user_profile = request.data.get('user_profile', {})
        detection_rules = request.data.get('detection_rules', {})
        
        # Validate required data
        if not transactions:
            return Response(
                {'error': 'transactions is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Trigger anomaly detection task
        result = trigger_anomaly_detection(
            transactions=transactions,
            tenant_id=tenant_id,
            user_id=user_id,
            user_profile=user_profile,
            detection_rules=detection_rules,
            async_task=True
        )
        
        return Response(result, status=status.HTTP_202_ACCEPTED)
        
    except Exception as e:
        logger.error(f"Error starting anomaly detection: {str(e)}")
        return Response(
            {'error': 'Failed to start anomaly detection'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(
    responses={200: AIResponseSerializer, 500: 'Internal Server Error'},
    summary="Check AI Engine Health",
    description="Check the health status of the AI Engine service"
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_health(request):
    """
    Check AI Engine health status.
    """
    try:
        result = check_ai_engine_health()
        return Response(result, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error checking AI Engine health: {str(e)}")
        return Response(
            {'error': 'Failed to check AI Engine health'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(
    parameters=[
        OpenApiParameter(
            name='task_id',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.PATH,
            description='Task ID to check status for'
        )
    ],
    responses={200: AIResponseSerializer, 404: 'Task Not Found', 500: 'Internal Server Error'},
    summary="Get Task Result",
    description="Get the result of an AI task by task ID"
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_task_result(request, task_id):
    """
    Get the result of a Celery task.
    
    Args:
        task_id: Celery task ID
    """
    try:
        result = get_task_status(task_id)
        return Response(result, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting task result: {str(e)}")
        return Response(
            {'error': 'Failed to get task result'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(
    parameters=[
        OpenApiParameter(
            name='task_id',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.PATH,
            description='Task ID to cancel'
        )
    ],
    responses={200: AIResponseSerializer, 404: 'Task Not Found', 500: 'Internal Server Error'},
    summary="Cancel Task",
    description="Cancel a running AI task"
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_task_request(request, task_id):
    """
    Cancel a Celery task.
    
    Args:
        task_id: Celery task ID
    """
    try:
        result = cancel_task(task_id)
        return Response(result, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error cancelling task: {str(e)}")
        return Response(
            {'error': 'Failed to cancel task'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
