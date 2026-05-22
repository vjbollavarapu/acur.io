"""
Reconciliation Celery Tasks

Background tasks for processing transaction imports and AI reconciliation.
"""

import pandas as pd
import json
import os
from datetime import datetime, date
from decimal import Decimal, InvalidOperation
from celery import shared_task
from django.conf import settings
from django.core.files.storage import default_storage
from django.utils import timezone
from .models import TransactionImport, Transaction, ReconciliationJob
from .ai_engine import AIReconciliationEngine
from .utils import validate_transaction_data, normalize_transaction_data


@shared_task(bind=True)
def process_imported_transactions(self, import_id):
    """
    Process imported transaction file and create transaction records
    """
    try:
        import_record = TransactionImport.objects.get(id=import_id)
        import_record.status = 'processing'
        import_record.save()
        
        # Update task progress
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Reading file...'})
        
        # Read file based on type
        file_path = import_record.file_path
        if not default_storage.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Read file content
        with default_storage.open(file_path, 'r') as f:
            if import_record.file_type == 'csv':
                df = pd.read_csv(f)
            elif import_record.file_type == 'excel':
                df = pd.read_excel(f)
            elif import_record.file_type == 'json':
                data = json.load(f)
                df = pd.DataFrame(data)
            else:
                raise ValueError(f"Unsupported file type: {import_record.file_type}")
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'current': 20, 'total': 100, 'status': 'Processing records...'})
        
        # Process records
        total_records = len(df)
        valid_records = 0
        invalid_records = 0
        errors = []
        
        import_record.total_records = total_records
        import_record.save()
        
        # Process each row
        for index, row in df.iterrows():
            try:
                # Map fields based on configuration
                mapped_data = map_transaction_fields(row, import_record.mapping_config)
                
                # Validate transaction data
                validation_result = validate_transaction_data(mapped_data)
                if not validation_result['is_valid']:
                    invalid_records += 1
                    errors.append({
                        'row': index + 1,
                        'errors': validation_result['errors']
                    })
                    continue
                
                # Normalize data
                normalized_data = normalize_transaction_data(mapped_data)
                
                # Create transaction record
                transaction = Transaction.objects.create(
                    tenant=import_record.tenant,
                    import_record=import_record,
                    transaction_id=normalized_data.get('transaction_id', f"TXN_{index}"),
                    transaction_date=normalized_data['transaction_date'],
                    amount=normalized_data['amount'],
                    currency=normalized_data.get('currency', 'USD'),
                    transaction_type=normalized_data.get('transaction_type', 'debit'),
                    description=normalized_data.get('description', ''),
                    reference=normalized_data.get('reference', ''),
                    category=normalized_data.get('category', ''),
                    account_number=normalized_data.get('account_number', ''),
                    account_name=normalized_data.get('account_name', ''),
                    source_system=import_record.source_system,
                    source_data=row.to_dict()
                )
                
                valid_records += 1
                
                # Update progress
                progress = 20 + int((index / total_records) * 60)
                self.update_state(
                    state='PROGRESS', 
                    meta={
                        'current': progress, 
                        'total': 100, 
                        'status': f'Processed {index + 1}/{total_records} records...'
                    }
                )
                
            except Exception as e:
                invalid_records += 1
                errors.append({
                    'row': index + 1,
                    'error': str(e)
                })
        
        # Update import record
        import_record.valid_records = valid_records
        import_record.invalid_records = invalid_records
        import_record.error_details = errors
        import_record.status = 'completed'
        import_record.processed_at = timezone.now()
        import_record.save()
        
        # Update final progress
        self.update_state(
            state='SUCCESS', 
            meta={
                'current': 100, 
                'total': 100, 
                'status': 'Import completed successfully',
                'valid_records': valid_records,
                'invalid_records': invalid_records
            }
        )
        
        return {
            'import_id': str(import_id),
            'status': 'completed',
            'valid_records': valid_records,
            'invalid_records': invalid_records,
            'total_errors': len(errors)
        }
        
    except Exception as e:
        # Update import record with error
        try:
            import_record = TransactionImport.objects.get(id=import_id)
            import_record.status = 'failed'
            import_record.error_details = [{'error': str(e)}]
            import_record.save()
        except:
            pass
        
        self.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise


@shared_task(bind=True)
def run_ai_reconciliation(self, job_id):
    """
    Run AI-powered reconciliation job
    """
    try:
        job = ReconciliationJob.objects.get(id=job_id)
        job.status = 'running'
        job.started_at = timezone.now()
        job.save()
        
        # Initialize AI engine
        ai_engine = AIReconciliationEngine(
            model_name=job.ai_model,
            confidence_threshold=job.confidence_threshold
        )
        
        # Get source and target transactions
        source_transactions = Transaction.objects.filter(
            tenant=job.tenant,
            source_system=job.source_data.get('system', 'bank'),
            status='pending'
        )
        
        target_transactions = Transaction.objects.filter(
            tenant=job.tenant,
            source_system=job.target_data.get('system', 'erp'),
            status='pending'
        )
        
        total_records = source_transactions.count()
        matched_records = 0
        unmatched_records = 0
        
        # Process each source transaction
        for index, source_txn in enumerate(source_transactions):
            try:
                # Find best matches using AI
                matches = ai_engine.find_matches(
                    source_txn, 
                    target_transactions,
                    job.config
                )
                
                if matches:
                    best_match = matches[0]
                    if best_match['confidence'] >= job.confidence_threshold:
                        # Create reconciliation result
                        from .models import ReconciliationResult
                        ReconciliationResult.objects.create(
                            job=job,
                            source_record_id=str(source_txn.id),
                            target_record_id=str(best_match['transaction'].id),
                            match_type='ai_suggested',
                            confidence_score=best_match['confidence'],
                            source_data=source_txn.source_data,
                            target_data=best_match['transaction'].source_data,
                            ai_analysis=best_match.get('analysis', {})
                        )
                        
                        # Update transaction status
                        source_txn.status = 'matched'
                        source_txn.matched_transaction = best_match['transaction']
                        source_txn.match_confidence = best_match['confidence']
                        source_txn.save()
                        
                        matched_records += 1
                    else:
                        unmatched_records += 1
                else:
                    unmatched_records += 1
                
                # Update progress
                progress = int((index / total_records) * 100)
                self.update_state(
                    state='PROGRESS',
                    meta={
                        'current': progress,
                        'total': 100,
                        'status': f'Processed {index + 1}/{total_records} transactions...'
                    }
                )
                
            except Exception as e:
                # Log error but continue processing
                print(f"Error processing transaction {source_txn.id}: {str(e)}")
                unmatched_records += 1
        
        # Update job results
        job.total_records = total_records
        job.matched_records = matched_records
        job.unmatched_records = unmatched_records
        job.status = 'completed'
        job.completed_at = timezone.now()
        job.save()
        
        return {
            'job_id': str(job_id),
            'status': 'completed',
            'total_records': total_records,
            'matched_records': matched_records,
            'unmatched_records': unmatched_records
        }
        
    except Exception as e:
        # Update job with error
        try:
            job = ReconciliationJob.objects.get(id=job_id)
            job.status = 'failed'
            job.save()
        except:
            pass
        
        self.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise


@shared_task
def flag_anomalies(tenant_id):
    """
    Flag anomalous transactions using AI analysis
    """
    try:
        from tenants.models import Tenant
        tenant = Tenant.objects.get(id=tenant_id)
        
        # Get unmatched transactions
        unmatched_transactions = Transaction.objects.filter(
            tenant=tenant,
            status='unmatched'
        )
        
        flagged_count = 0
        
        for transaction in unmatched_transactions:
            # AI analysis for anomalies
            anomaly_score = analyze_transaction_anomaly(transaction)
            
            if anomaly_score > 0.7:  # High anomaly score
                transaction.is_flagged = True
                transaction.flag_reason = f"AI detected anomaly (score: {anomaly_score:.2f})"
                transaction.save()
                flagged_count += 1
        
        return {
            'tenant_id': str(tenant_id),
            'flagged_count': flagged_count,
            'total_analyzed': unmatched_transactions.count()
        }
        
    except Exception as e:
        print(f"Error flagging anomalies: {str(e)}")
        raise


def map_transaction_fields(row, mapping_config):
    """
    Map CSV/Excel row data to transaction fields based on configuration
    """
    mapped_data = {}
    
    # Default field mappings
    default_mappings = {
        'transaction_id': ['id', 'transaction_id', 'ref', 'reference'],
        'transaction_date': ['date', 'transaction_date', 'posting_date'],
        'amount': ['amount', 'value', 'sum', 'total'],
        'description': ['description', 'memo', 'details', 'narration'],
        'reference': ['reference', 'ref', 'check_number'],
        'account_number': ['account', 'account_number', 'acct'],
        'account_name': ['account_name', 'account_title']
    }
    
    # Apply custom mappings if provided
    if mapping_config:
        for field, source_field in mapping_config.items():
            if source_field in row:
                mapped_data[field] = row[source_field]
    
    # Apply default mappings for unmapped fields
    for field, possible_names in default_mappings.items():
        if field not in mapped_data:
            for name in possible_names:
                if name in row and pd.notna(row[name]):
                    mapped_data[field] = row[name]
                    break
    
    return mapped_data


def analyze_transaction_anomaly(transaction):
    """
    Analyze transaction for anomalies using simple heuristics
    In a real implementation, this would use more sophisticated AI
    """
    anomaly_score = 0.0
    
    # Check for unusual amounts
    if abs(float(transaction.amount)) > 100000:  # Very large amount
        anomaly_score += 0.3
    
    # Check for unusual descriptions
    suspicious_keywords = ['test', 'duplicate', 'error', 'refund']
    if any(keyword in transaction.description.lower() for keyword in suspicious_keywords):
        anomaly_score += 0.2
    
    # Check for weekend transactions (if business logic requires)
    if transaction.transaction_date.weekday() >= 5:  # Weekend
        anomaly_score += 0.1
    
    # Check for future dates
    if transaction.transaction_date > date.today():
        anomaly_score += 0.4
    
    return min(anomaly_score, 1.0)
