"""
Celery tasks for AI Engine integration.

Provides background tasks for AI processing operations.
"""

from celery import shared_task
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.utils import timezone
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import traceback

from .services.ai_client import (
    reconcile_transactions, classify_tax, forecast_tax, detect_anomalies,
    check_ai_engine_health, AIEngineError
)
from accounts.models import Tenant
import requests

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def run_reconciliation(
    self, 
    bank_transactions: List[Dict[str, Any]], 
    invoices: List[Dict[str, Any]], 
    receipts: List[Dict[str, Any]],
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None,
    matching_rules: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Run AI-powered transaction reconciliation in background.
    
    Args:
        bank_transactions: List of bank transactions to reconcile
        invoices: List of invoices to match against
        receipts: List of receipts to match against
        tenant_id: Tenant identifier for context
        user_id: User identifier for audit trail
        matching_rules: Optional custom matching rules
        
    Returns:
        Reconciliation results with matches and confidence scores
    """
    try:
        logger.info(f"Starting reconciliation task for tenant {tenant_id}")
        
        # Prepare payload for AI Engine
        payload = {
            'bank_transactions': bank_transactions,
            'invoices': invoices,
            'receipts': receipts,
            'matching_rules': matching_rules or [],
            'tenant_id': tenant_id
        }
        
        # Call AI Engine reconciliation service
        result = reconcile_transactions(payload)
        
        # Log successful reconciliation
        logger.info(f"Reconciliation completed for tenant {tenant_id}: {len(result.get('matches', []))} matches found")
        
        # Store results in database or cache if needed
        # This could be implemented based on specific requirements
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'tenant_id': tenant_id,
            'user_id': user_id,
            'result': result,
            'completed_at': datetime.utcnow().isoformat()
        }
        
    except AIEngineError as e:
        logger.error(f"AI Engine error in reconciliation task: {str(e)}")
        # Retry the task
        raise self.retry(exc=e, countdown=60)
        
    except Exception as e:
        logger.error(f"Unexpected error in reconciliation task: {str(e)}")
        logger.error(traceback.format_exc())
        # Retry the task
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def run_classification(
    self,
    transaction_description: str,
    amount: float,
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None,
    context: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Run AI-powered tax classification in background.
    
    Args:
        transaction_description: Transaction description to classify
        amount: Transaction amount
        tenant_id: Tenant identifier for context
        user_id: User identifier for audit trail
        context: Additional context for classification
        
    Returns:
        Classification results with tax category and confidence
    """
    try:
        logger.info(f"Starting classification task for tenant {tenant_id}")
        
        # Prepare payload for AI Engine
        payload = {
            'transaction_description': transaction_description,
            'amount': amount,
            'context': context or {},
            'tenant_id': tenant_id
        }
        
        # Call AI Engine classification service
        result = classify_tax(payload)
        
        # Log successful classification
        logger.info(f"Classification completed for tenant {tenant_id}: {result.get('tax_category', 'unknown')}")
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'tenant_id': tenant_id,
            'user_id': user_id,
            'result': result,
            'completed_at': datetime.utcnow().isoformat()
        }
        
    except AIEngineError as e:
        logger.error(f"AI Engine error in classification task: {str(e)}")
        # Retry the task
        raise self.retry(exc=e, countdown=60)
        
    except Exception as e:
        logger.error(f"Unexpected error in classification task: {str(e)}")
        logger.error(traceback.format_exc())
        # Retry the task
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def run_forecast(
    self,
    historical_data: List[Dict[str, Any]],
    forecast_period: int,
    forecast_type: str,
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Run AI-powered financial forecasting in background.
    
    Args:
        historical_data: Historical transaction data
        forecast_period: Number of days to forecast
        forecast_type: Type of forecast (tax, cashflow, revenue, expenses)
        tenant_id: Tenant identifier for context
        user_id: User identifier for audit trail
        
    Returns:
        Forecast results with predictions and confidence
    """
    try:
        logger.info(f"Starting forecast task for tenant {tenant_id}")
        
        # Prepare payload for AI Engine
        payload = {
            'historical_data': historical_data,
            'forecast_period': forecast_period,
            'forecast_type': forecast_type,
            'tenant_id': tenant_id
        }
        
        # Call AI Engine forecasting service
        result = forecast_tax(payload)
        
        # Log successful forecasting
        logger.info(f"Forecast completed for tenant {tenant_id}: {forecast_type} forecast for {forecast_period} days")
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'tenant_id': tenant_id,
            'user_id': user_id,
            'result': result,
            'completed_at': datetime.utcnow().isoformat()
        }
        
    except AIEngineError as e:
        logger.error(f"AI Engine error in forecast task: {str(e)}")
        # Retry the task
        raise self.retry(exc=e, countdown=60)
        
    except Exception as e:
        logger.error(f"Unexpected error in forecast task: {str(e)}")
        logger.error(traceback.format_exc())
        # Retry the task
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def run_anomaly_detection(
    self,
    transactions: List[Dict[str, Any]],
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None,
    user_profile: Optional[Dict[str, Any]] = None,
    detection_rules: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Run AI-powered anomaly detection in background.
    
    Args:
        transactions: List of transactions to analyze
        tenant_id: Tenant identifier for context
        user_id: User identifier for audit trail
        user_profile: User profile for behavioral analysis
        detection_rules: Custom detection rules
        
    Returns:
        Anomaly detection results with flagged transactions
    """
    try:
        logger.info(f"Starting anomaly detection task for tenant {tenant_id}")
        
        # Prepare payload for AI Engine
        payload = {
            'transactions': transactions,
            'user_profile': user_profile or {},
            'detection_rules': detection_rules or {},
            'tenant_id': tenant_id
        }
        
        # Call AI Engine anomaly detection service
        result = detect_anomalies(payload)
        
        # Log successful anomaly detection
        anomaly_count = len(result.get('anomalies', []))
        logger.info(f"Anomaly detection completed for tenant {tenant_id}: {anomaly_count} anomalies found")
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'tenant_id': tenant_id,
            'user_id': user_id,
            'result': result,
            'completed_at': datetime.utcnow().isoformat()
        }
        
    except AIEngineError as e:
        logger.error(f"AI Engine error in anomaly detection task: {str(e)}")
        # Retry the task
        raise self.retry(exc=e, countdown=60)
        
    except Exception as e:
        logger.error(f"Unexpected error in anomaly detection task: {str(e)}")
        logger.error(traceback.format_exc())
        # Retry the task
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=2, default_retry_delay=30)
def check_ai_engine_status(self) -> Dict[str, Any]:
    """
    Check AI Engine health status in background.
    
    Returns:
        AI Engine health status information
    """
    try:
        logger.info("Checking AI Engine health status")
        
        # Call AI Engine health check
        result = check_ai_engine_health()
        
        # Log health status
        status = result.get('status', 'unknown')
        logger.info(f"AI Engine health check completed: {status}")
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'result': result,
            'completed_at': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error checking AI Engine health: {str(e)}")
        logger.error(traceback.format_exc())
        # Retry the task
        raise self.retry(exc=e, countdown=30)


@shared_task(bind=True)
def bulk_reconciliation(
    self,
    reconciliation_batch_id: str,
    tenant_id: str,
    user_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Run bulk reconciliation for a batch of transactions.
    
    Args:
        reconciliation_batch_id: ID of the reconciliation batch
        tenant_id: Tenant identifier
        user_id: User identifier for audit trail
        
    Returns:
        Bulk reconciliation results
    """
    try:
        logger.info(f"Starting bulk reconciliation for batch {reconciliation_batch_id}")
        
        # This would typically:
        # 1. Fetch the reconciliation batch from database
        # 2. Get all transactions in the batch
        # 3. Call AI Engine reconciliation service
        # 4. Update batch status and results
        # 5. Store results in database
        
        # For now, return a placeholder response
        return {
            'status': 'success',
            'task_id': self.request.id,
            'reconciliation_batch_id': reconciliation_batch_id,
            'tenant_id': tenant_id,
            'user_id': user_id,
            'message': 'Bulk reconciliation completed',
            'completed_at': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in bulk reconciliation: {str(e)}")
        logger.error(traceback.format_exc())
        raise


@shared_task(bind=True)
def scheduled_anomaly_detection(
    self,
    tenant_id: str,
    user_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Scheduled anomaly detection for a specific tenant.
    
    Args:
        tenant_id: Tenant identifier
        user_id: User identifier for audit trail
        
    Returns:
        Scheduled anomaly detection results
    """
    try:
        logger.info(f"Starting scheduled anomaly detection for tenant {tenant_id}")
        
        # This would typically:
        # 1. Fetch recent transactions for the tenant
        # 2. Get user profiles for behavioral analysis
        # 3. Call AI Engine anomaly detection service
        # 4. Store results and send alerts if needed
        
        # For now, return a placeholder response
        return {
            'status': 'success',
            'task_id': self.request.id,
            'tenant_id': tenant_id,
            'user_id': user_id,
            'message': 'Scheduled anomaly detection completed',
            'completed_at': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in scheduled anomaly detection: {str(e)}")
        logger.error(traceback.format_exc())
        raise


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def scheduled_anomaly_detection_all_tenants(self) -> Dict[str, Any]:
    """
    Scheduled anomaly detection for all active tenants.
    
    This task iterates through all active tenants and runs anomaly detection for each.
    
    Returns:
        Summary of anomaly detection results for all tenants
    """
    try:
        logger.info("Starting scheduled anomaly detection for all tenants")

        from accounts.models import Tenant
        tenants = Tenant.objects.filter(is_active=True)
        total_tenants = tenants.count()
        processed_tenants = 0
        successful_detections = 0
        failed_detections = 0

        for tenant in tenants:
            try:
                logger.info(f"Running anomaly detection for tenant: {tenant.name} (ID: {tenant.id})")
                
                # Get a user from this tenant for audit trail
                from django.contrib.auth import get_user_model
                User = get_user_model()
                user = User.objects.filter(
                    memberships__tenant=tenant,
                    memberships__is_active=True
                ).first()

                if not user:
                    logger.warning(f"No active user found for tenant {tenant.name}")
                    continue

                # Call the single-tenant anomaly detection task
                result = scheduled_anomaly_detection.delay(
                    tenant_id=str(tenant.id),
                    user_id=str(user.id)
                )
                
                processed_tenants += 1
                successful_detections += 1
                logger.info(f"Anomaly detection queued for tenant {tenant.name}: {result.id}")

            except Exception as e:
                logger.error(f"Error processing tenant {tenant.name}: {str(e)}")
                failed_detections += 1
                continue

        logger.info(f"Scheduled anomaly detection completed. Processed: {processed_tenants}/{total_tenants} tenants, "
                   f"Successful: {successful_detections}, Failed: {failed_detections}")

        return {
            "status": "completed",
            "total_tenants": total_tenants,
            "processed_tenants": processed_tenants,
            "successful_detections": successful_detections,
            "failed_detections": failed_detections,
            "timestamp": datetime.utcnow().isoformat()
        }

    except Exception as e:
        logger.error(f"Error in scheduled anomaly detection for all tenants: {str(e)}")
        logger.error(traceback.format_exc())
        raise self.retry(exc=e, countdown=300)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_invitation_email(self, email: str, token: str, tenant_name: str) -> Dict[str, Any]:
    """
    Send invitation email to a user.
    
    Args:
        email: Email address of the invited user
        token: Invitation token
        tenant_name: Name of the tenant they're being invited to
        
    Returns:
        Email sending result
    """
    try:
        logger.info(f"Sending invitation email to {email} for tenant {tenant_name}")
        
        # Email content
        subject = f"You've been invited to {tenant_name} on Acurio"
        invite_url = f"https://app.acurio.ai/join?token={token}"
        
        # Create HTML email body
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Invitation to {tenant_name}</title>
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    text-align: center;
                    padding: 20px 0;
                    border-bottom: 1px solid #eee;
                }}
                .logo {{
                    font-size: 24px;
                    font-weight: bold;
                    color: #2F80ED;
                }}
                .content {{
                    padding: 30px 0;
                }}
                .button {{
                    display: inline-block;
                    background-color: #2F80ED;
                    color: white;
                    padding: 12px 24px;
                    text-decoration: none;
                    border-radius: 6px;
                    font-weight: 500;
                    margin: 20px 0;
                }}
                .button:hover {{
                    background-color: #1e5bb8;
                }}
                .footer {{
                    text-align: center;
                    padding: 20px 0;
                    border-top: 1px solid #eee;
                    color: #666;
                    font-size: 14px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <div class="logo">AcurIO</div>
            </div>
            
            <div class="content">
                <h2>You've been invited to join {tenant_name}</h2>
                
                <p>You've been invited to join <strong>{tenant_name}</strong> on AcurIO, the AI-powered tax compliance platform.</p>
                
                <p>Click the button below to accept your invitation and get started:</p>
                
                <div style="text-align: center;">
                    <a href="{invite_url}" class="button">Accept Invitation</a>
                </div>
                
                <p>If the button doesn't work, you can copy and paste this link into your browser:</p>
                <p style="word-break: break-all; color: #2F80ED;">{invite_url}</p>
                
                <p><strong>What's next?</strong></p>
                <ul>
                    <li>Click the invitation link above</li>
                    <li>Create your account or sign in if you already have one</li>
                    <li>Start using AcurIO's intelligent tax compliance features</li>
                </ul>
                
                <p>This invitation will expire in 7 days.</p>
            </div>
            
            <div class="footer">
                <p>This invitation was sent by AcurIO. If you didn't expect this invitation, you can safely ignore this email.</p>
                <p>&copy; 2024 AcurIO. All rights reserved.</p>
            </div>
        </body>
        </html>
        """
        
        # Create plain text version
        text_body = f"""
        You've been invited to join {tenant_name} on AcurIO
        
        Click to join: {invite_url}
        
        What's next?
        - Click the invitation link above
        - Create your account or sign in if you already have one
        - Start using AcurIO's intelligent tax compliance features
        
        This invitation will expire in 7 days.
        
        This invitation was sent by AcurIO. If you didn't expect this invitation, you can safely ignore this email.
        """
        
        # Create email message with plain text body
        email_message = EmailMessage(
            subject=subject,
            body=text_body,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@acurio.com'),
            to=[email],
            reply_to=[getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@acurio.com')]
        )
        
        # Send email
        email_message.send()
        
        logger.info(f"Invitation email sent successfully to {email}")
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'email': email,
            'tenant_name': tenant_name,
            'sent_at': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error sending invitation email to {email}: {str(e)}")
        logger.error(traceback.format_exc())
        # Retry the task
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def cleanup_expired_invitations(self) -> Dict[str, Any]:
    """
    Clean up expired invitations by deleting them from the database.
    
    Returns:
        Cleanup result with count of deleted invitations
    """
    try:
        from accounts.models import Invitation
        
        logger.info("Starting cleanup of expired invitations")
        
        # Get current time
        now = timezone.now()
        
        # Find all expired invitations
        expired_invitations = Invitation.objects.filter(
            expires_at__lt=now,
            accepted=False  # Only delete non-accepted invitations
        )
        
        # Count before deletion
        count = expired_invitations.count()
        
        if count > 0:
            # Delete expired invitations
            deleted_count, _ = expired_invitations.delete()
            
            logger.info(f"Successfully deleted {deleted_count} expired invitations")
            
            return {
                'status': 'success',
                'task_id': self.request.id,
                'deleted_count': deleted_count,
                'cleaned_at': now.isoformat()
            }
        else:
            logger.info("No expired invitations found to clean up")
            
            return {
                'status': 'success',
                'task_id': self.request.id,
                'deleted_count': 0,
                'cleaned_at': now.isoformat(),
                'message': 'No expired invitations found'
            }
            
    except Exception as e:
        logger.error(f"Error cleaning up expired invitations: {str(e)}")
        logger.error(traceback.format_exc())
        # Retry the task
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=2, default_retry_delay=300)
def scheduled_reconciliation(self) -> Dict[str, Any]:
    """
    Scheduled reconciliation task that runs for all tenants.
    
    This task is designed to be run periodically (e.g., daily) to automatically
    reconcile transactions for all active tenants.
    
    Returns:
        Scheduled reconciliation results
    """
    try:
        from accounts.models import Tenant
        from reconciliation.views import ReconciliationRunViewSet
        from django.contrib.auth import get_user_model
        
        User = get_user_model()
        logger.info("Starting scheduled reconciliation for all tenants")
        
        # Get all active tenants
        tenants = Tenant.objects.filter(is_active=True)
        total_tenants = tenants.count()
        successful_runs = 0
        failed_runs = 0
        results = []
        
        logger.info(f"Found {total_tenants} active tenants for reconciliation")
        
        for tenant in tenants:
            try:
                logger.info(f"Running reconciliation for tenant: {tenant.name} (ID: {tenant.id})")
                
                # Get a system user for the reconciliation run
                # In a real scenario, you might want to use a specific system user
                system_user = User.objects.filter(is_superuser=True).first()
                if not system_user:
                    logger.warning(f"No system user found for tenant {tenant.id}, skipping")
                    failed_runs += 1
                    continue
                
                # Create a mock request object for the reconciliation run
                class MockRequest:
                    def __init__(self, user, tenant_id):
                        self.user = user
                        self.tenant_id = tenant_id
                
                mock_request = MockRequest(system_user, tenant.id)
                
                # Get the reconciliation viewset and run reconciliation
                viewset = ReconciliationRunViewSet()
                viewset.request = mock_request
                
                # Fetch tenant data and run reconciliation
                from reconciliation.models import BankTransaction, Bill, Invoice
                
                # Get all transactions for this tenant
                bank_transactions = list(BankTransaction.objects.filter(tenant_id=tenant.id).values())
                invoices = list(Invoice.objects.filter(tenant_id=tenant.id).values())
                bills = list(Bill.objects.filter(tenant_id=tenant.id).values())
                
                if not bank_transactions and not invoices and not bills:
                    logger.info(f"No data found for tenant {tenant.id}, skipping reconciliation")
                    continue
                
                # Convert Decimal fields to float for JSON serialization
                for transaction in bank_transactions:
                    if 'amount' in transaction and transaction['amount']:
                        transaction['amount'] = float(transaction['amount'])
                
                for invoice in invoices:
                    if 'amount' in invoice and invoice['amount']:
                        invoice['amount'] = float(invoice['amount'])
                
                for bill in bills:
                    if 'amount' in bill and bill['amount']:
                        bill['amount'] = float(bill['amount'])
                
                # Prepare data for AI engine
                data = {
                    'bank': bank_transactions,
                    'invoices': invoices,
                    'bills': bills
                }
                
                # Call AI engine reconciliation
                import requests
                ai_engine_url = getattr(settings, 'AI_ENGINE_URL', 'http://localhost:8001')
                response = requests.post(
                    f"{ai_engine_url}/reconcile-simple",
                    json=data,
                    timeout=30
                )
                response.raise_for_status()
                ai_result = response.json()
                
                # Create reconciliation run record
                from reconciliation.models import ReconciliationRun
                reconciliation_run = ReconciliationRun.objects.create(
                    tenant_id=tenant.id,
                    source='scheduled',
                    payload=data,
                    result=ai_result,
                    run_date=timezone.now().date(),
                    total_bank_transactions=len(bank_transactions),
                    total_invoices=len(invoices),
                    total_bills=len(bills),
                    matches_found=len(ai_result.get('matches', [])),
                    match_rate=ai_result.get('summary', {}).get('match_rate', 0),
                    processing_time=0,  # Could be calculated if needed
                    ai_engine_url=ai_engine_url,
                    created_by=system_user
                )
                
                successful_runs += 1
                results.append({
                    'tenant_id': str(tenant.id),
                    'tenant_name': tenant.name,
                    'status': 'success',
                    'reconciliation_run_id': str(reconciliation_run.id),
                    'matches_found': len(ai_result.get('matches', [])),
                    'match_rate': ai_result.get('summary', {}).get('match_rate', 0)
                })
                
                logger.info(f"Reconciliation completed for tenant {tenant.name}: {len(ai_result.get('matches', []))} matches found")
                
            except Exception as e:
                logger.error(f"Error running reconciliation for tenant {tenant.id}: {str(e)}")
                failed_runs += 1
                results.append({
                    'tenant_id': str(tenant.id),
                    'tenant_name': tenant.name,
                    'status': 'error',
                    'error': str(e)
                })
        
        logger.info(f"Scheduled reconciliation completed: {successful_runs} successful, {failed_runs} failed")
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'total_tenants': total_tenants,
            'successful_runs': successful_runs,
            'failed_runs': failed_runs,
            'results': results,
            'completed_at': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in scheduled reconciliation: {str(e)}")
        logger.error(traceback.format_exc())
        # Retry the task
        raise self.retry(exc=e, countdown=300)


@shared_task(bind=True, max_retries=2, default_retry_delay=300)
def scheduled_tax_analysis(self) -> Dict[str, Any]:
    """
    Scheduled tax analysis task that runs for all tenants.
    
    This task is designed to be run periodically (e.g., weekly) to automatically
    run tax compliance analysis for all active tenants.
    
    Returns:
        Scheduled tax analysis results
    """
    try:
        from accounts.models import Tenant
        from compliance.models import TrialBalance, ComplianceResult
        from django.contrib.auth import get_user_model
        
        User = get_user_model()
        logger.info("Starting scheduled tax analysis for all tenants")
        
        # Get all active tenants
        tenants = Tenant.objects.filter(is_active=True)
        total_tenants = tenants.count()
        successful_runs = 0
        failed_runs = 0
        results = []
        
        logger.info(f"Found {total_tenants} active tenants for tax analysis")
        
        for tenant in tenants:
            try:
                logger.info(f"Running tax analysis for tenant: {tenant.name} (ID: {tenant.id})")
                
                # Get a system user for the tax analysis
                system_user = User.objects.filter(is_superuser=True).first()
                if not system_user:
                    logger.warning(f"No system user found for tenant {tenant.id}, skipping")
                    failed_runs += 1
                    continue
                
                # Get the latest trial balance for this tenant
                latest_trial_balance = TrialBalance.objects.filter(
                    tenant_id=tenant.id
                ).order_by('-as_of').first()
                
                if not latest_trial_balance:
                    logger.info(f"No trial balance data found for tenant {tenant.id}, skipping tax analysis")
                    continue
                
                # Convert trial balance data for AI engine
                trial_balance_data = []
                for entry in TrialBalance.objects.filter(tenant_id=tenant.id, as_of=latest_trial_balance.as_of):
                    trial_balance_data.append({
                        'account_code': entry.account_code,
                        'account_name': entry.account_name,
                        'debit': float(entry.debit),
                        'credit': float(entry.credit)
                    })
                
                # Call AI engine tax compliance
                import requests
                ai_engine_url = getattr(settings, 'AI_ENGINE_URL', 'http://localhost:8001')
                response = requests.post(
                    f"{ai_engine_url}/tax/compliance",
                    json={'trial_balance': trial_balance_data},
                    timeout=30
                )
                response.raise_for_status()
                ai_result = response.json()
                
                # Create compliance result record
                compliance_result = ComplianceResult.objects.create(
                    tenant_id=tenant.id,
                    report_date=latest_trial_balance.as_of,
                    summary=ai_result,
                    confidence_score=ai_result.get('confidence_score', 0.95),
                    analysis_type='scheduled_tax_compliance',
                    processing_time=0,  # Could be calculated if needed
                    ai_engine_version='1.0.0',
                    remarks='Scheduled tax analysis',
                    created_by=system_user
                )
                
                successful_runs += 1
                results.append({
                    'tenant_id': str(tenant.id),
                    'tenant_name': tenant.name,
                    'status': 'success',
                    'compliance_result_id': str(compliance_result.id),
                    'confidence_score': ai_result.get('confidence_score', 0.95),
                    'compliance_summary_count': len(ai_result.get('compliance_summary', []))
                })
                
                logger.info(f"Tax analysis completed for tenant {tenant.name}: confidence {ai_result.get('confidence_score', 0.95)}")
                
            except Exception as e:
                logger.error(f"Error running tax analysis for tenant {tenant.id}: {str(e)}")
                failed_runs += 1
                results.append({
                    'tenant_id': str(tenant.id),
                    'tenant_name': tenant.name,
                    'status': 'error',
                    'error': str(e)
                })
        
        logger.info(f"Scheduled tax analysis completed: {successful_runs} successful, {failed_runs} failed")
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'total_tenants': total_tenants,
            'successful_runs': successful_runs,
            'failed_runs': failed_runs,
            'results': results,
            'completed_at': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in scheduled tax analysis: {str(e)}")
        logger.error(traceback.format_exc())
        # Retry the task
        raise self.retry(exc=e, countdown=300)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def advisory_refresh_weekly(self):
    """
    Weekly advisory refresh task for all active tenants.
    Runs every Monday at 08:00 (tenant timezone if available, otherwise UTC).
    """
    try:
        logger.info("Starting weekly advisory refresh for all tenants")
        
        # Get all active tenants
        tenants = Tenant.objects.filter(is_active=True)
        total_tenants = tenants.count()
        successful_refreshes = 0
        failed_refreshes = 0
        
        for tenant in tenants:
            try:
                logger.info(f"Refreshing advisory insights for tenant: {tenant.name} (ID: {tenant.id})")
                
                # Make internal API call to refresh advisory insights
                # We'll use the Django test client or direct view call
                from django.test import Client
                from django.contrib.auth import get_user_model
                
                # Get a user from this tenant to make the API call
                User = get_user_model()
                user = User.objects.filter(
                    membership__tenant=tenant,
                    membership__is_active=True
                ).first()
                
                if not user:
                    logger.warning(f"No active user found for tenant {tenant.name}")
                    failed_refreshes += 1
                    continue
                
                # Create a test client and make the API call
                client = Client()
                client.force_login(user)
                
                # Set the tenant context
                response = client.post(
                    '/api/v1/advisory/refresh/',
                    HTTP_X_TENANT_ID=str(tenant.id),
                    content_type='application/json'
                )
                
                if response.status_code == 200:
                    logger.info(f"Successfully refreshed advisory insights for tenant {tenant.name}")
                    successful_refreshes += 1
                else:
                    logger.error(f"Failed to refresh advisory insights for tenant {tenant.name}: {response.status_code}")
                    failed_refreshes += 1
                    
            except Exception as e:
                logger.error(f"Error refreshing advisory insights for tenant {tenant.name}: {str(e)}")
                failed_refreshes += 1
                continue
        
        logger.info(f"Weekly advisory refresh completed. Total: {total_tenants}, Success: {successful_refreshes}, Failed: {failed_refreshes}")
        
        return {
            "status": "completed",
            "total_tenants": total_tenants,
            "successful_refreshes": successful_refreshes,
            "failed_refreshes": failed_refreshes,
            "timestamp": timezone.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in weekly advisory refresh: {str(e)}")
        logger.error(traceback.format_exc())
        # Retry the task
        raise self.retry(exc=e, countdown=300)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_invoice_reminder(self, invoice_id: str) -> Dict[str, Any]:
    """
    Send reminder email for an overdue invoice.
    
    Args:
        invoice_id: ID of the overdue invoice
        
    Returns:
        Email sending result
    """
    try:
        from creditcontrol.models import OverdueInvoice
        from notifications.tasks import send_credit_reminder
        
        logger.info(f"Sending reminder email for overdue invoice {invoice_id}")
        
        # Get the overdue invoice
        try:
            invoice = OverdueInvoice.objects.get(id=invoice_id)
        except OverdueInvoice.DoesNotExist:
            logger.error(f"Overdue invoice {invoice_id} not found")
            return {
                'status': 'error',
                'task_id': self.request.id,
                'invoice_id': invoice_id,
                'error': 'Invoice not found'
            }
        
        # Use the new notification system
        result = send_credit_reminder.delay(invoice_id)
        
        return {
            'status': 'success',
            'task_id': self.request.id,
            'invoice_id': invoice_id,
            'notification_task_id': result.id,
            'message': 'Credit reminder notification queued'
        }
        
    except Exception as e:
        logger.error(f"Error sending reminder email for invoice {invoice_id}: {str(e)}")
        logger.error(traceback.format_exc())
        # Retry the task
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def advisory_credit_check(self):
    """
    Automated credit check task triggered by high-impact cashflow insights.
    
    For each tenant:
    1. Get recent AdvisoryInsight where category="Cashflow" and impact="HIGH"
    2. Auto-trigger /api/v1/creditcontrol/overdue/ → update OverdueInvoice
    3. If overdue invoices found → schedule send_reminders()
    4. Create DecisionLog entry summarizing action
    """
    try:
        logger.info("Starting advisory credit check for all tenants")

        # Get all active tenants
        from accounts.models import Tenant
        tenants = Tenant.objects.filter(is_active=True)
        total_tenants = tenants.count()
        processed_tenants = 0
        total_overdue_invoices = 0
        total_reminders_scheduled = 0

        for tenant in tenants:
            try:
                logger.info(f"Processing credit check for tenant: {tenant.name} (ID: {tenant.id})")

                # 1. Get recent high-impact cashflow insights
                from advisory.models import AdvisoryInsight
                from datetime import timedelta
                
                recent_cashflow_insights = AdvisoryInsight.objects.filter(
                    tenant_id=tenant.id,
                    category="Cashflow",
                    impact="HIGH",
                    created_at__gte=timezone.now() - timedelta(days=7)  # Last 7 days
                ).order_by('-created_at')

                if not recent_cashflow_insights.exists():
                    logger.info(f"No recent high-impact cashflow insights for tenant {tenant.name}")
                    continue

                logger.info(f"Found {recent_cashflow_insights.count()} high-impact cashflow insights for tenant {tenant.name}")

                # 2. Auto-trigger credit control overdue check
                from django.contrib.auth import get_user_model
                from creditcontrol.models import OverdueInvoice
                from reconciliation.models import Invoice
                from datetime import timedelta

                # Get a user from this tenant to make the API call
                User = get_user_model()
                user = User.objects.filter(
                    memberships__tenant=tenant,
                    memberships__is_active=True
                ).first()

                if not user:
                    logger.warning(f"No active user found for tenant {tenant.name}")
                    continue

                # Directly call the overdue invoices logic instead of using test client
                # Query unpaid invoices that are overdue (30 days from issue date)
                today = timezone.now().date()
                thirty_days_ago = today - timedelta(days=30)
                overdue_invoices = Invoice.objects.filter(
                    tenant_id=tenant.id,
                    status="unpaid",
                    issue_date__lt=thirty_days_ago
                )

                created_count = 0
                updated_count = 0
                overdue_list = []

                for invoice in overdue_invoices:
                    # Calculate due date (30 days from issue date) and days overdue
                    due_date = invoice.issue_date + timedelta(days=30)
                    days_overdue = max(0, (today - due_date).days)

                    # Create or update OverdueInvoice
                    overdue_invoice, created = OverdueInvoice.objects.update_or_create(
                        tenant_id=tenant.id,
                        invoice_no=invoice.invoice_no,
                        defaults={
                            'customer': invoice.customer,
                            'amount': invoice.amount,
                            'due_date': due_date,
                            'days_overdue': days_overdue,
                            'status': 'pending'  # Always set to pending for new entries
                        }
                    )

                    if created:
                        created_count += 1
                    else:
                        updated_count += 1

                    overdue_list.append(overdue_invoice)

                overdue_count = len(overdue_list)
                total_overdue_invoices += overdue_count
                reminders_sent = 0

                logger.info(f"Found {overdue_count} overdue invoices for tenant {tenant.name}")

                # 3. If overdue invoices found, schedule send_reminders
                if overdue_count > 0:
                    # Get pending overdue invoices
                    pending_invoices = OverdueInvoice.objects.filter(
                        tenant_id=tenant.id,
                        status="pending"
                    )

                    reminders_sent = 0
                    failed_reminders = 0

                    for invoice in pending_invoices:
                        try:
                            # Send reminder email via Celery
                            from core.tasks import send_invoice_reminder
                            send_invoice_reminder.delay(str(invoice.id))

                            # Update status to reminded
                            invoice.status = "reminded"
                            invoice.save()

                            # Log the action
                            from creditcontrol.models import CreditAction
                            CreditAction.objects.create(
                                tenant_id=tenant.id,
                                invoice=invoice,
                                action_type="REMINDER",
                                notes=f"Reminder email sent for invoice {invoice.invoice_no}"
                            )

                            reminders_sent += 1

                        except Exception as e:
                            logger.error(f"Failed to send reminder for invoice {invoice.invoice_no}: {e}")
                            failed_reminders += 1
                            continue

                    total_reminders_scheduled += reminders_sent
                    logger.info(f"Scheduled {reminders_sent} reminder emails for tenant {tenant.name}")

                # 4. Create DecisionLog entry summarizing action
                from decisionlog.models import DecisionLog
                
                action_summary = f"Auto credit reminder run for {overdue_count} overdue invoices"
                result_summary = f"Processed {overdue_count} overdue invoices, scheduled {reminders_sent if overdue_count > 0 else 0} reminder emails"
                
                DecisionLog.objects.create(
                    tenant_id=tenant.id,
                    insight_id=None,  # This is an automated action, not tied to a specific insight
                    category="Cashflow",
                    action_taken=action_summary,
                    result=result_summary,
                    acted_by=user,
                    created_by=user
                )

                logger.info(f"Created DecisionLog entry for tenant {tenant.name}")
                processed_tenants += 1

            except Exception as e:
                logger.error(f"Error processing credit check for tenant {tenant.name}: {str(e)}")
                logger.error(traceback.format_exc())
                continue

        logger.info(f"Advisory credit check completed. Processed: {processed_tenants}/{total_tenants} tenants, "
                   f"Total overdue invoices: {total_overdue_invoices}, Total reminders scheduled: {total_reminders_scheduled}")

        return {
            "status": "completed",
            "total_tenants": total_tenants,
            "processed_tenants": processed_tenants,
            "total_overdue_invoices": total_overdue_invoices,
            "total_reminders_scheduled": total_reminders_scheduled,
            "timestamp": timezone.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Error in advisory credit check: {str(e)}")
        logger.error(traceback.format_exc())
        # Retry the task
        raise self.retry(exc=e, countdown=300)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def monthly_model_retrain(self):
    """
    Monthly task to retrain AI models based on accumulated feedback.
    
    For each tenant:
    1. Get feedback count and helpful ratio
    2. Call AI Engine /models/retrain endpoint
    3. Log retrain results
    """
    try:
        logger.info("Starting monthly model retraining for all tenants")

        from accounts.models import Tenant
        tenants = Tenant.objects.filter(is_active=True)
        total_tenants = tenants.count()
        processed_tenants = 0
        successful_retrains = 0
        failed_retrains = 0

        for tenant in tenants:
            try:
                logger.info(f"Retraining model for tenant: {tenant.name} (ID: {tenant.id})")

                from advisory.models import Feedback, AdvisoryRetrainLog
                from django.contrib.auth import get_user_model
                import requests

                User = get_user_model()
                user = User.objects.filter(
                    memberships__tenant=tenant,
                    memberships__is_active=True
                ).first()

                if not user:
                    logger.warning(f"No active user found for tenant {tenant.name}")
                    continue

                # Get feedback statistics
                feedback_count = Feedback.objects.filter(tenant_id=tenant.id).count()
                helpful_count = Feedback.objects.filter(tenant_id=tenant.id, helpful=True).count()
                helpful_ratio = helpful_count / feedback_count if feedback_count > 0 else 0.0

                # Create retrain log entry
                retrain_log = AdvisoryRetrainLog.objects.create(
                    tenant_id=tenant.id,
                    retrain_type='monthly',
                    status='started',
                    feedback_count=feedback_count,
                    helpful_ratio=helpful_ratio
                )

                # Call AI Engine retrain endpoint
                ai_engine_url = "http://localhost:8001/models/retrain"
                payload = {
                    "tenant_id": str(tenant.id),
                    "feedback_count": feedback_count,
                    "helpful_ratio": helpful_ratio
                }

                response = requests.post(
                    ai_engine_url,
                    json=payload,
                    timeout=30
                )

                if response.status_code == 200:
                    result = response.json()
                    retrain_log.status = 'completed'
                    retrain_log.parameters_updated = result.get('parameters_updated', {})
                    retrain_log.new_helpful_ratio = result.get('new_helpful_ratio')
                    retrain_log.completed_at = timezone.now()
                    retrain_log.save()

                    successful_retrains += 1
                    logger.info(f"Model retrained successfully for tenant {tenant.name}")

                else:
                    retrain_log.status = 'failed'
                    retrain_log.error_message = f"AI Engine returned status {response.status_code}: {response.text}"
                    retrain_log.completed_at = timezone.now()
                    retrain_log.save()

                    failed_retrains += 1
                    logger.error(f"Model retraining failed for tenant {tenant.name}: {response.text}")

                processed_tenants += 1

            except Exception as e:
                logger.error(f"Error retraining model for tenant {tenant.name}: {str(e)}")
                logger.error(traceback.format_exc())
                failed_retrains += 1
                continue

        logger.info(f"Monthly model retraining completed. Processed: {processed_tenants}/{total_tenants} tenants, "
                   f"Successful: {successful_retrains}, Failed: {failed_retrains}")

        return {
            "status": "completed",
            "total_tenants": total_tenants,
            "processed_tenants": processed_tenants,
            "successful_retrains": successful_retrains,
            "failed_retrains": failed_retrains,
            "timestamp": timezone.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Error in monthly model retraining: {str(e)}")
        logger.error(traceback.format_exc())
        raise self.retry(exc=e, countdown=300)
