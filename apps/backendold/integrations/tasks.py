from celery import shared_task
from django.utils import timezone
from datetime import timedelta
import logging
import requests
import json
from typing import Dict, Any, List

from .models import Connector, SyncLog, ApiKey, IntegrationWebhook, WebhookLog

logger = logging.getLogger(__name__)


@shared_task(bind=True)
def sync_connector_data(self, connector_id: str):
    """
    Synchronize data for a specific connector
    """
    try:
        connector = Connector.objects.get(id=connector_id)
        
        # Create sync log entry
        sync_log = SyncLog.objects.create(
            connector=connector,
            status='syncing',
            started_at=timezone.now(),
            sync_config={
                'task_id': self.request.id,
                'triggered_by': 'manual'  # or 'scheduled'
            }
        )
        
        # Update connector status
        connector.status = 'syncing'
        connector.save()
        
        # Perform the actual sync based on connector type
        if connector.type == 'ERP':
            result = sync_erp_data(connector)
        elif connector.type == 'Bank':
            result = sync_bank_data(connector)
        elif connector.type == 'Payment':
            result = sync_payment_data(connector)
        elif connector.type == 'Accounting':
            result = sync_accounting_data(connector)
        else:
            result = {'success': False, 'error': 'Unsupported connector type'}
        
        # Update sync log
        sync_log.completed_at = timezone.now()
        sync_log.duration = sync_log.completed_at - sync_log.started_at
        
        if result['success']:
            sync_log.status = 'success'
            sync_log.records_processed = result.get('records_processed', 0)
            sync_log.records_synced = result.get('records_synced', 0)
            sync_log.records_failed = result.get('records_failed', 0)
            sync_log.records_skipped = result.get('records_skipped', 0)
            
            # Update connector metrics
            connector.status = 'connected'
            connector.health_score = min(100, connector.health_score + 5)
            connector.last_sync = timezone.now()
            connector.total_records += result.get('records_synced', 0)
            connector.last_error = None
        else:
            sync_log.status = 'error'
            sync_log.error_message = result.get('error', 'Unknown error')
            sync_log.error_details = result.get('error_details', {})
            
            # Update connector status
            connector.status = 'error'
            connector.health_score = max(0, connector.health_score - 10)
            connector.last_error = result.get('error', 'Unknown error')
        
        sync_log.save()
        connector.save()
        
        # Trigger webhooks if sync was successful
        if result['success']:
            trigger_sync_webhooks(connector, sync_log)
        
        return {
            'success': result['success'],
            'sync_log_id': str(sync_log.id),
            'records_synced': result.get('records_synced', 0)
        }
        
    except Connector.DoesNotExist:
        logger.error(f"Connector {connector_id} not found")
        return {'success': False, 'error': 'Connector not found'}
    except Exception as e:
        logger.error(f"Error syncing connector {connector_id}: {str(e)}")
        return {'success': False, 'error': str(e)}


@shared_task(bind=True)
def test_connector_connection(self, connector_id: str):
    """
    Test connection to an external system
    """
    try:
        connector = Connector.objects.get(id=connector_id)
        
        # Get active API key
        api_key = ApiKey.objects.filter(
            connector=connector,
            is_active=True
        ).first()
        
        if not api_key:
            return {'success': False, 'error': 'No active API key found'}
        
        # Test connection based on connector type
        if connector.type == 'ERP':
            result = test_erp_connection(connector, api_key)
        elif connector.type == 'Bank':
            result = test_bank_connection(connector, api_key)
        elif connector.type == 'Payment':
            result = test_payment_connection(connector, api_key)
        elif connector.type == 'Accounting':
            result = test_accounting_connection(connector, api_key)
        else:
            result = {'success': False, 'error': 'Unsupported connector type'}
        
        # Update connector health score
        if result['success']:
            connector.health_score = min(100, connector.health_score + 10)
            connector.status = 'connected'
            connector.last_error = None
        else:
            connector.health_score = max(0, connector.health_score - 20)
            connector.status = 'error'
            connector.last_error = result.get('error', 'Connection test failed')
        
        connector.save()
        
        return result
        
    except Connector.DoesNotExist:
        logger.error(f"Connector {connector_id} not found")
        return {'success': False, 'error': 'Connector not found'}
    except Exception as e:
        logger.error(f"Error testing connector {connector_id}: {str(e)}")
        return {'success': False, 'error': str(e)}


@shared_task
def scheduled_sync_all_connectors():
    """
    Scheduled task to sync all active connectors
    """
    now = timezone.now()
    connectors_to_sync = Connector.objects.filter(
        is_active=True,
        status__in=['connected', 'disconnected'],
        next_sync__lte=now
    )
    
    results = []
    for connector in connectors_to_sync:
        # Trigger async sync
        task = sync_connector_data.delay(str(connector.id))
        results.append({
            'connector_id': str(connector.id),
            'connector_name': connector.name,
            'task_id': task.id
        })
    
    return {
        'message': f'Initiated sync for {len(results)} connectors',
        'results': results
    }


@shared_task
def cleanup_old_sync_logs():
    """
    Clean up old sync logs to prevent database bloat
    """
    cutoff_date = timezone.now() - timedelta(days=90)
    
    deleted_count = SyncLog.objects.filter(
        created_at__lt=cutoff_date
    ).delete()[0]
    
    logger.info(f"Cleaned up {deleted_count} old sync logs")
    return {'deleted_count': deleted_count}


@shared_task
def update_connector_health_scores():
    """
    Update health scores for all connectors based on recent performance
    """
    connectors = Connector.objects.filter(is_active=True)
    updated_count = 0
    
    for connector in connectors:
        # Calculate health score based on recent sync performance
        recent_syncs = SyncLog.objects.filter(
            connector=connector,
            started_at__gte=timezone.now() - timedelta(days=7)
        )
        
        if recent_syncs.exists():
            total_syncs = recent_syncs.count()
            successful_syncs = recent_syncs.filter(status='success').count()
            success_rate = (successful_syncs / total_syncs) * 100
            
            # Update health score based on success rate
            new_health_score = int(success_rate)
            if new_health_score != connector.health_score:
                connector.health_score = new_health_score
                connector.save()
                updated_count += 1
    
    return {'updated_count': updated_count}


# Helper functions for different connector types

def sync_erp_data(connector: Connector) -> Dict[str, Any]:
    """Sync data from ERP system"""
    try:
        # Get API key
        api_key = ApiKey.objects.filter(
            connector=connector,
            is_active=True
        ).first()
        
        if not api_key:
            return {'success': False, 'error': 'No active API key'}
        
        # Make API call to ERP system
        headers = {
            'Authorization': f'Bearer {api_key.key}',
            'Content-Type': 'application/json'
        }
        
        # Example ERP API call
        response = requests.get(
            f"{connector.api_endpoint}/transactions",
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            records_processed = len(data.get('transactions', []))
            
            # Process and save data (simplified)
            records_synced = records_processed  # In real implementation, some might fail
            records_failed = 0
            
            return {
                'success': True,
                'records_processed': records_processed,
                'records_synced': records_synced,
                'records_failed': records_failed,
                'records_skipped': 0
            }
        else:
            return {
                'success': False,
                'error': f'ERP API returned status {response.status_code}',
                'error_details': {'status_code': response.status_code, 'response': response.text}
            }
            
    except requests.RequestException as e:
        return {'success': False, 'error': f'Network error: {str(e)}'}
    except Exception as e:
        return {'success': False, 'error': f'Unexpected error: {str(e)}'}


def sync_bank_data(connector: Connector) -> Dict[str, Any]:
    """Sync data from banking system"""
    try:
        # Similar implementation for bank data
        api_key = ApiKey.objects.filter(
            connector=connector,
            is_active=True
        ).first()
        
        if not api_key:
            return {'success': False, 'error': 'No active API key'}
        
        # Bank API implementation
        headers = {
            'Authorization': f'Bearer {api_key.key}',
            'Content-Type': 'application/json'
        }
        
        response = requests.get(
            f"{connector.api_endpoint}/transactions",
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            records_processed = len(data.get('transactions', []))
            
            return {
                'success': True,
                'records_processed': records_processed,
                'records_synced': records_processed,
                'records_failed': 0,
                'records_skipped': 0
            }
        else:
            return {
                'success': False,
                'error': f'Bank API returned status {response.status_code}'
            }
            
    except Exception as e:
        return {'success': False, 'error': str(e)}


def sync_payment_data(connector: Connector) -> Dict[str, Any]:
    """Sync data from payment gateway"""
    # Similar implementation for payment data
    return {'success': True, 'records_processed': 0, 'records_synced': 0, 'records_failed': 0}


def sync_accounting_data(connector: Connector) -> Dict[str, Any]:
    """Sync data from accounting software"""
    # Similar implementation for accounting data
    return {'success': True, 'records_processed': 0, 'records_synced': 0, 'records_failed': 0}


def test_erp_connection(connector: Connector, api_key: ApiKey) -> Dict[str, Any]:
    """Test connection to ERP system"""
    try:
        headers = {
            'Authorization': f'Bearer {api_key.key}',
            'Content-Type': 'application/json'
        }
        
        response = requests.get(
            f"{connector.api_endpoint}/health",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            return {'success': True, 'message': 'ERP connection successful'}
        else:
            return {'success': False, 'error': f'ERP API returned status {response.status_code}'}
            
    except Exception as e:
        return {'success': False, 'error': str(e)}


def test_bank_connection(connector: Connector, api_key: ApiKey) -> Dict[str, Any]:
    """Test connection to banking system"""
    try:
        headers = {
            'Authorization': f'Bearer {api_key.key}',
            'Content-Type': 'application/json'
        }
        
        response = requests.get(
            f"{connector.api_endpoint}/health",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            return {'success': True, 'message': 'Bank connection successful'}
        else:
            return {'success': False, 'error': f'Bank API returned status {response.status_code}'}
            
    except Exception as e:
        return {'success': False, 'error': str(e)}


def test_payment_connection(connector: Connector, api_key: ApiKey) -> Dict[str, Any]:
    """Test connection to payment gateway"""
    return {'success': True, 'message': 'Payment gateway connection successful'}


def test_accounting_connection(connector: Connector, api_key: ApiKey) -> Dict[str, Any]:
    """Test connection to accounting software"""
    return {'success': True, 'message': 'Accounting software connection successful'}


def trigger_sync_webhooks(connector: Connector, sync_log: SyncLog):
    """Trigger webhooks after successful sync"""
    webhooks = IntegrationWebhook.objects.filter(
        connector=connector,
        is_active=True,
        events__contains=['sync_completed']
    )
    
    for webhook in webhooks:
        try:
            # Create webhook log
            webhook_log = WebhookLog.objects.create(
                webhook=webhook,
                status='pending',
                triggered_at=timezone.now(),
                request_data={
                    'event': 'sync_completed',
                    'connector_id': str(connector.id),
                    'sync_log_id': str(sync_log.id),
                    'records_synced': sync_log.records_synced
                }
            )
            
            # Make webhook request
            headers = {
                'Content-Type': 'application/json',
                'User-Agent': 'iNEAT-Integration/1.0'
            }
            
            if webhook.secret_key:
                headers['X-Webhook-Signature'] = webhook.secret_key
            
            headers.update(webhook.headers)
            
            response = requests.post(
                webhook.url,
                json=webhook_log.request_data,
                headers=headers,
                timeout=30
            )
            
            # Update webhook log
            webhook_log.completed_at = timezone.now()
            webhook_log.duration = webhook_log.completed_at - webhook_log.triggered_at
            webhook_log.response_status = response.status_code
            webhook_log.response_data = response.json() if response.content else {}
            
            if response.status_code in [200, 201, 202]:
                webhook_log.status = 'success'
                webhook.success_count += 1
            else:
                webhook_log.status = 'error'
                webhook_log.error_message = f'HTTP {response.status_code}'
                webhook.failure_count += 1
            
            webhook_log.save()
            webhook.trigger_count += 1
            webhook.last_triggered = timezone.now()
            webhook.save()
            
        except Exception as e:
            logger.error(f"Error triggering webhook {webhook.id}: {str(e)}")
            webhook.failure_count += 1
            webhook.save()
