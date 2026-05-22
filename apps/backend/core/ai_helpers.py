"""
AI Engine helper functions for Django integration.

Provides convenient functions to trigger AI processing tasks.
"""

from typing import Dict, Any, List, Optional
from django.conf import settings
import logging

from .tasks import (
    run_reconciliation, run_classification, run_forecast, 
    run_anomaly_detection, check_ai_engine_status,
    bulk_reconciliation, scheduled_anomaly_detection
)

logger = logging.getLogger(__name__)


def trigger_reconciliation(
    bank_transactions: List[Dict[str, Any]], 
    invoices: List[Dict[str, Any]], 
    receipts: List[Dict[str, Any]],
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None,
    matching_rules: Optional[List[Dict[str, Any]]] = None,
    async_task: bool = True
) -> Dict[str, Any]:
    """
    Trigger AI-powered transaction reconciliation.
    
    Args:
        bank_transactions: List of bank transactions to reconcile
        invoices: List of invoices to match against
        receipts: List of receipts to match against
        tenant_id: Tenant identifier for context
        user_id: User identifier for audit trail
        matching_rules: Optional custom matching rules
        async_task: Whether to run as async task (default: True)
        
    Returns:
        Task result or direct result
    """
    if async_task:
        task = run_reconciliation.delay(
            bank_transactions=bank_transactions,
            invoices=invoices,
            receipts=receipts,
            tenant_id=tenant_id,
            user_id=user_id,
            matching_rules=matching_rules
        )
        return {
            'task_id': task.id,
            'status': 'queued',
            'message': 'Reconciliation task queued successfully'
        }
    else:
        # Run synchronously (not recommended for production)
        return run_reconciliation(
            bank_transactions=bank_transactions,
            invoices=invoices,
            receipts=receipts,
            tenant_id=tenant_id,
            user_id=user_id,
            matching_rules=matching_rules
        )


def trigger_tax_classification(
    transaction_description: str,
    amount: float,
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None,
    context: Optional[Dict[str, Any]] = None,
    async_task: bool = True
) -> Dict[str, Any]:
    """
    Trigger AI-powered tax classification.
    
    Args:
        transaction_description: Transaction description to classify
        amount: Transaction amount
        tenant_id: Tenant identifier for context
        user_id: User identifier for audit trail
        context: Additional context for classification
        async_task: Whether to run as async task (default: True)
        
    Returns:
        Task result or direct result
    """
    if async_task:
        task = run_classification.delay(
            transaction_description=transaction_description,
            amount=amount,
            tenant_id=tenant_id,
            user_id=user_id,
            context=context
        )
        return {
            'task_id': task.id,
            'status': 'queued',
            'message': 'Classification task queued successfully'
        }
    else:
        # Run synchronously (not recommended for production)
        return run_classification(
            transaction_description=transaction_description,
            amount=amount,
            tenant_id=tenant_id,
            user_id=user_id,
            context=context
        )


def trigger_forecast(
    historical_data: List[Dict[str, Any]],
    forecast_period: int,
    forecast_type: str,
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None,
    async_task: bool = True
) -> Dict[str, Any]:
    """
    Trigger AI-powered financial forecasting.
    
    Args:
        historical_data: Historical transaction data
        forecast_period: Number of days to forecast
        forecast_type: Type of forecast (tax, cashflow, revenue, expenses)
        tenant_id: Tenant identifier for context
        user_id: User identifier for audit trail
        async_task: Whether to run as async task (default: True)
        
    Returns:
        Task result or direct result
    """
    if async_task:
        task = run_forecast.delay(
            historical_data=historical_data,
            forecast_period=forecast_period,
            forecast_type=forecast_type,
            tenant_id=tenant_id,
            user_id=user_id
        )
        return {
            'task_id': task.id,
            'status': 'queued',
            'message': 'Forecast task queued successfully'
        }
    else:
        # Run synchronously (not recommended for production)
        return run_forecast(
            historical_data=historical_data,
            forecast_period=forecast_period,
            forecast_type=forecast_type,
            tenant_id=tenant_id,
            user_id=user_id
        )


def trigger_anomaly_detection(
    transactions: List[Dict[str, Any]],
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None,
    user_profile: Optional[Dict[str, Any]] = None,
    detection_rules: Optional[Dict[str, Any]] = None,
    async_task: bool = True
) -> Dict[str, Any]:
    """
    Trigger AI-powered anomaly detection.
    
    Args:
        transactions: List of transactions to analyze
        tenant_id: Tenant identifier for context
        user_id: User identifier for audit trail
        user_profile: User profile for behavioral analysis
        detection_rules: Custom detection rules
        async_task: Whether to run as async task (default: True)
        
    Returns:
        Task result or direct result
    """
    if async_task:
        task = run_anomaly_detection.delay(
            transactions=transactions,
            tenant_id=tenant_id,
            user_id=user_id,
            user_profile=user_profile,
            detection_rules=detection_rules
        )
        return {
            'task_id': task.id,
            'status': 'queued',
            'message': 'Anomaly detection task queued successfully'
        }
    else:
        # Run synchronously (not recommended for production)
        return run_anomaly_detection(
            transactions=transactions,
            tenant_id=tenant_id,
            user_id=user_id,
            user_profile=user_profile,
            detection_rules=detection_rules
        )


def check_ai_engine_health() -> Dict[str, Any]:
    """
    Check AI Engine health status.
    
    Returns:
        Health status information
    """
    task = check_ai_engine_status.delay()
    return {
        'task_id': task.id,
        'status': 'queued',
        'message': 'Health check task queued successfully'
    }


def trigger_bulk_reconciliation(
    reconciliation_batch_id: str,
    tenant_id: str,
    user_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Trigger bulk reconciliation for a batch of transactions.
    
    Args:
        reconciliation_batch_id: ID of the reconciliation batch
        tenant_id: Tenant identifier
        user_id: User identifier for audit trail
        
    Returns:
        Task result
    """
    task = bulk_reconciliation.delay(
        reconciliation_batch_id=reconciliation_batch_id,
        tenant_id=tenant_id,
        user_id=user_id
    )
    return {
        'task_id': task.id,
        'status': 'queued',
        'message': 'Bulk reconciliation task queued successfully'
    }


def trigger_scheduled_anomaly_detection(
    tenant_id: str,
    user_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Trigger scheduled anomaly detection for a tenant.
    
    Args:
        tenant_id: Tenant identifier
        user_id: User identifier for audit trail
        
    Returns:
        Task result
    """
    task = scheduled_anomaly_detection.delay(
        tenant_id=tenant_id,
        user_id=user_id
    )
    return {
        'task_id': task.id,
        'status': 'queued',
        'message': 'Scheduled anomaly detection task queued successfully'
    }


def get_task_status(task_id: str) -> Dict[str, Any]:
    """
    Get the status of a Celery task.
    
    Args:
        task_id: Celery task ID
        
    Returns:
        Task status information
    """
    from celery.result import AsyncResult
    
    result = AsyncResult(task_id)
    
    return {
        'task_id': task_id,
        'status': result.status,
        'result': result.result if result.ready() else None,
        'ready': result.ready(),
        'successful': result.successful() if result.ready() else None,
        'failed': result.failed() if result.ready() else None
    }


def cancel_task(task_id: str) -> Dict[str, Any]:
    """
    Cancel a Celery task.
    
    Args:
        task_id: Celery task ID
        
    Returns:
        Cancellation result
    """
    from celery.result import AsyncResult
    
    result = AsyncResult(task_id)
    result.revoke(terminate=True)
    
    return {
        'task_id': task_id,
        'status': 'cancelled',
        'message': 'Task cancelled successfully'
    }
