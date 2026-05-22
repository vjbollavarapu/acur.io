"""
Compliance tasks for async processing.

Handles background tasks for tax classification and compliance operations.
"""

import asyncio
from celery import shared_task
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)


@shared_task
def run_classification_task(tenant_id, tax_filing_id):
    """
    Run tax classification task for a specific tax filing.
    
    Args:
        tenant_id (str): UUID of the tenant
        tax_filing_id (str): UUID of the tax filing to process
        
    Returns:
        dict: Task result with status and processed count
    """
    try:
        from .models import TaxFiling, TaxRule, TaxCategory
        from core.services.ai_client import classify_tax_sync
        
        logger.info(f"Starting classification task for tax filing {tax_filing_id} in tenant {tenant_id}")
        
        # Get the tax filing
        try:
            tax_filing = TaxFiling.objects.get(
                id=tax_filing_id,
                tenant_id=tenant_id
            )
        except TaxFiling.DoesNotExist:
            logger.error(f"Tax filing {tax_filing_id} not found for tenant {tenant_id}")
            return {
                'status': 'error',
                'message': f'Tax filing {tax_filing_id} not found',
                'processed_count': 0
            }
        
        # Get transactions associated with this tax filing
        # For now, we'll get all transactions in the period
        transactions = []
        try:
            from reconciliation.models import Transaction
            transactions = list(Transaction.objects.filter(
                tenant_id=tenant_id,
                txn_date__gte=tax_filing.period_start,
                txn_date__lte=tax_filing.period_end,
                status='matched'  # Only process matched transactions
            ).values(
                'id', 'amount', 'description', 'source', 'reference_no', 
                'txn_date', 'counterparty'
            ))
        except Exception as e:
            logger.warning(f"Could not fetch transactions for tax filing {tax_filing_id}: {str(e)}")
            transactions = []
        
        if not transactions:
            logger.info(f"No transactions found for tax filing {tax_filing_id}")
            return {
                'status': 'success',
                'message': 'No transactions to classify',
                'processed_count': 0
            }
        
        logger.info(f"Found {len(transactions)} transactions for tax filing {tax_filing_id}")
        
        # Prepare payload for AI classification
        classification_payload = {
            'transactions': transactions,
            'tax_filing': {
                'id': str(tax_filing.id),
                'period_start': tax_filing.period_start.isoformat(),
                'period_end': tax_filing.period_end.isoformat(),
                'liability_amount': float(tax_filing.liability_amount)
            },
            'tenant_context': {
                'tenant_id': tenant_id,
                'country_code': 'US',  # Default, could be from tenant settings
                'jurisdiction': 'Federal'  # Default, could be from tenant settings
            }
        }
        
        # Run AI classification
        try:
            result = classify_tax_sync(classification_payload)
            logger.info(f"AI classification completed for tax filing {tax_filing_id}")
        except Exception as e:
            logger.error(f"AI classification failed for tax filing {tax_filing_id}: {str(e)}")
            return {
                'status': 'error',
                'message': f'AI classification failed: {str(e)}',
                'processed_count': 0
            }
        
        # Process classification results
        processed_count = 0
        if result and 'classifications' in result:
            for classification in result['classifications']:
                try:
                    transaction_id = classification.get('transaction_id')
                    tax_category = classification.get('category')
                    confidence_score = classification.get('confidence_score', 0.0)
                    reasoning = classification.get('reasoning', '')
                    
                    if not transaction_id or not tax_category:
                        continue
                    
                    # Get or create tax category
                    category_obj, created = TaxCategory.objects.get_or_create(
                        tenant_id=tenant_id,
                        name=tax_category,
                        defaults={
                            'description': f'AI-classified category: {tax_category}',
                            'is_active': True
                        }
                    )
                    
                    # Update transaction with classification
                    try:
                        transaction = Transaction.objects.get(
                            id=transaction_id,
                            tenant_id=tenant_id
                        )
                        transaction.tax_category = category_obj
                        transaction.ai_classified = True
                        transaction.ai_confidence = confidence_score
                        transaction.ai_reasoning = reasoning
                        transaction.save(update_fields=[
                            'tax_category', 'ai_classified', 
                            'ai_confidence', 'ai_reasoning'
                        ])
                        processed_count += 1
                        
                    except Transaction.DoesNotExist:
                        logger.warning(f"Transaction {transaction_id} not found")
                        continue
                    
                except Exception as e:
                    logger.error(f"Error processing classification for transaction {classification.get('transaction_id')}: {str(e)}")
                    continue
        
        # Update tax filing status
        tax_filing.ai_processed = True
        tax_filing.ai_processed_at = timezone.now()
        tax_filing.save(update_fields=['ai_processed', 'ai_processed_at'])
        
        logger.info(f"Classification completed for tax filing {tax_filing_id}. Processed {processed_count} transactions.")
        
        return {
            'status': 'success',
            'message': f'Classification completed for tax filing {tax_filing_id}',
            'processed_count': processed_count,
            'total_transactions': len(transactions),
            'tax_filing_id': str(tax_filing_id)
        }
        
    except Exception as e:
        logger.error(f"Classification task failed for tax filing {tax_filing_id}: {str(e)}")
        return {
            'status': 'error',
            'message': f'Classification failed: {str(e)}',
            'processed_count': 0
        }


@shared_task
def run_bulk_classification_task(tenant_id, tax_filing_ids):
    """
    Run tax classification task for multiple tax filings.
    
    Args:
        tenant_id (str): UUID of the tenant
        tax_filing_ids (list): List of tax filing UUIDs to process
        
    Returns:
        dict: Task result with status and processed count
    """
    try:
        from .models import TaxFiling
        
        logger.info(f"Starting bulk classification for {len(tax_filing_ids)} tax filings in tenant {tenant_id}")
        
        total_processed = 0
        results = []
        
        for tax_filing_id in tax_filing_ids:
            try:
                result = run_classification_task(tenant_id, tax_filing_id)
                results.append({
                    'tax_filing_id': tax_filing_id,
                    'result': result
                })
                
                if result['status'] == 'success':
                    total_processed += result['processed_count']
                    
            except Exception as e:
                logger.error(f"Error processing tax filing {tax_filing_id}: {str(e)}")
                results.append({
                    'tax_filing_id': tax_filing_id,
                    'result': {
                        'status': 'error',
                        'message': str(e),
                        'processed_count': 0
                    }
                })
        
        logger.info(f"Bulk classification completed for tenant {tenant_id}. Total processed: {total_processed}")
        
        return {
            'status': 'success',
            'message': f'Bulk classification completed for {len(tax_filing_ids)} tax filings',
            'total_processed': total_processed,
            'results': results
        }
        
    except Exception as e:
        logger.error(f"Bulk classification task failed for tenant {tenant_id}: {str(e)}")
        return {
            'status': 'error',
            'message': f'Bulk classification failed: {str(e)}',
            'total_processed': 0
        }


@shared_task
def cleanup_old_classifications(tenant_id, days_old=90):
    """
    Clean up old classification data for a tenant.
    
    Args:
        tenant_id (str): UUID of the tenant
        days_old (int): Number of days old data to clean up
        
    Returns:
        dict: Task result with cleanup statistics
    """
    try:
        from .models import TaxFiling
        from reconciliation.models import Transaction
        from django.utils import timezone
        from datetime import timedelta
        
        cutoff_date = timezone.now() - timedelta(days=days_old)
        
        # Clean up old tax filings
        old_filings = TaxFiling.objects.filter(
            tenant_id=tenant_id,
            ai_processed=True,
            ai_processed_at__lt=cutoff_date
        )
        filings_count = old_filings.count()
        
        # Reset AI processing flags for old filings
        old_filings.update(
            ai_processed=False,
            ai_processed_at=None
        )
        
        # Clean up old transaction classifications
        old_transactions = Transaction.objects.filter(
            tenant_id=tenant_id,
            ai_classified=True,
            updated_at__lt=cutoff_date
        )
        transactions_count = old_transactions.count()
        
        # Reset AI classification flags for old transactions
        old_transactions.update(
            ai_classified=False,
            ai_confidence=None,
            ai_reasoning=''
        )
        
        logger.info(f"Cleanup completed for tenant {tenant_id}. Reset {filings_count} filings and {transactions_count} transactions.")
        
        return {
            'status': 'success',
            'message': f'Cleanup completed for tenant {tenant_id}',
            'filings_reset': filings_count,
            'transactions_reset': transactions_count
        }
        
    except Exception as e:
        logger.error(f"Cleanup task failed for tenant {tenant_id}: {str(e)}")
        return {
            'status': 'error',
            'message': f'Cleanup failed: {str(e)}',
            'filings_reset': 0,
            'transactions_reset': 0
        }


@shared_task
def update_tax_rules_from_classifications(tenant_id):
    """
    Update tax rules based on classification results.
    
    Args:
        tenant_id (str): UUID of the tenant
        
    Returns:
        dict: Task result with update statistics
    """
    try:
        from .models import TaxRule, TaxCategory
        from reconciliation.models import Transaction
        
        logger.info(f"Starting tax rules update for tenant {tenant_id}")
        
        # Get all classified transactions
        classified_transactions = Transaction.objects.filter(
            tenant_id=tenant_id,
            ai_classified=True,
            tax_category__isnull=False
        )
        
        if not classified_transactions.exists():
            logger.info(f"No classified transactions found for tenant {tenant_id}")
            return {
                'status': 'success',
                'message': 'No classified transactions to process',
                'rules_updated': 0
            }
        
        # Group by tax category and analyze patterns
        category_stats = {}
        for transaction in classified_transactions:
            category = transaction.tax_category.name
            if category not in category_stats:
                category_stats[category] = {
                    'count': 0,
                    'total_amount': Decimal('0.0'),
                    'avg_confidence': 0.0,
                    'confidence_sum': 0.0
                }
            
            category_stats[category]['count'] += 1
            category_stats[category]['total_amount'] += transaction.amount
            category_stats[category]['confidence_sum'] += transaction.ai_confidence or 0.0
        
        # Calculate averages
        for category, stats in category_stats.items():
            stats['avg_confidence'] = stats['confidence_sum'] / stats['count']
        
        # Update or create tax rules based on patterns
        rules_updated = 0
        for category, stats in category_stats.items():
            if stats['count'] >= 5:  # Only create rules for categories with sufficient data
                try:
                    # Get or create tax rule
                    rule, created = TaxRule.objects.get_or_create(
                        tenant_id=tenant_id,
                        rule_name=f"AI-Generated Rule for {category}",
                        defaults={
                            'country_code': 'US',
                            'jurisdiction': 'Federal',
                            'rate': Decimal('0.0'),  # Default rate
                            'effective_date': timezone.now().date(),
                            'is_active': True,
                            'ai_generated': True
                        }
                    )
                    
                    if not created:
                        # Update existing rule
                        rule.last_updated = timezone.now()
                        rule.save(update_fields=['last_updated'])
                    
                    rules_updated += 1
                    
                except Exception as e:
                    logger.error(f"Error creating/updating tax rule for category {category}: {str(e)}")
                    continue
        
        logger.info(f"Tax rules update completed for tenant {tenant_id}. Updated {rules_updated} rules.")
        
        return {
            'status': 'success',
            'message': f'Tax rules update completed for tenant {tenant_id}',
            'rules_updated': rules_updated,
            'categories_analyzed': len(category_stats)
        }
        
    except Exception as e:
        logger.error(f"Tax rules update task failed for tenant {tenant_id}: {str(e)}")
        return {
            'status': 'error',
            'message': f'Tax rules update failed: {str(e)}',
            'rules_updated': 0
        }
