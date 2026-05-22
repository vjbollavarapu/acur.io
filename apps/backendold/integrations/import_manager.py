"""
Import manager for handling file imports and data staging
"""
import os
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime
from django.core.files.uploadedfile import UploadedFile
from django.db import transaction
from django.utils import timezone

from .models import DataImport, StagingRecord, Connector
from .importers.csv_importer import CSVImporter
from .importers.excel_importer import ExcelImporter
from .importers.pdf_importer import PDFImporter
from .connectors.base import StandardTransactionSchema

import logging
logger = logging.getLogger(__name__)


class ImportManager:
    """Manages file imports and data staging"""
    
    IMPORTERS = {
        'csv': CSVImporter,
        'excel': ExcelImporter,
        'pdf': PDFImporter,
    }
    
    def __init__(self, tenant, user=None):
        self.tenant = tenant
        self.user = user
    
    def create_import_session(self, file: UploadedFile, connector: Connector, 
                            import_config: Dict[str, Any] = None) -> DataImport:
        """Create a new import session"""
        try:
            # Determine file type
            file_extension = file.name.lower().split('.')[-1]
            import_type = self._get_import_type(file_extension, file.content_type)
            
            # Create file path
            file_path = self._save_uploaded_file(file)
            
            # Create import record
            data_import = DataImport.objects.create(
                tenant=self.tenant,
                connector=connector,
                import_type=import_type,
                filename=file.name,
                file_path=file_path,
                file_size=file.size,
                mime_type=file.content_type,
                import_config=import_config or {},
                created_by=self.user
            )
            
            return data_import
            
        except Exception as e:
            logger.error(f"Error creating import session: {str(e)}")
            raise
    
    def parse_file(self, data_import: DataImport) -> Dict[str, Any]:
        """Parse the uploaded file and create staging records"""
        try:
            # Update status
            data_import.status = 'parsing'
            data_import.save()
            
            # Get appropriate importer
            importer_class = self.IMPORTERS.get(data_import.import_type)
            if not importer_class:
                raise ValueError(f"Unsupported import type: {data_import.import_type}")
            
            importer = importer_class(data_import.file_path, data_import.import_config)
            
            # Parse file and create staging records
            staging_records = []
            row_number = 0
            
            with transaction.atomic():
                for raw_data in importer.parse_file():
                    row_number += 1
                    
                    # Normalize data
                    normalized_data = importer.normalize_data(raw_data)
                    
                    # Create staging record
                    staging_record = StagingRecord.objects.create(
                        tenant=self.tenant,
                        data_import=data_import,
                        raw_data=raw_data,
                        row_number=row_number,
                        transaction_date=normalized_data.get('transaction_date'),
                        account_code=normalized_data.get('account_code'),
                        account_name=normalized_data.get('account_name'),
                        debit_amount=normalized_data.get('debit_amount'),
                        credit_amount=normalized_data.get('credit_amount'),
                        description=normalized_data.get('description'),
                        tax_code=normalized_data.get('tax_code'),
                        reference=normalized_data.get('reference')
                    )
                    
                    staging_records.append(staging_record)
            
            # Update import statistics
            data_import.total_records = row_number
            data_import.status = 'parsed'
            data_import.save()
            
            return {
                'success': True,
                'total_records': row_number,
                'staging_records': len(staging_records)
            }
            
        except Exception as e:
            logger.error(f"Error parsing file: {str(e)}")
            data_import.status = 'error'
            data_import.error_message = str(e)
            data_import.save()
            raise
    
    def validate_staging_data(self, data_import: DataImport) -> Dict[str, Any]:
        """Validate all staging records"""
        try:
            # Update status
            data_import.status = 'validating'
            data_import.save()
            
            # Get importer for validation
            importer_class = self.IMPORTERS.get(data_import.import_type)
            importer = importer_class(data_import.file_path, data_import.import_config)
            
            # Validate each staging record
            valid_count = 0
            invalid_count = 0
            
            staging_records = StagingRecord.objects.filter(
                tenant=self.tenant,
                data_import=data_import
            )
            
            for staging_record in staging_records:
                # Create normalized data for validation
                normalized_data = {
                    'transaction_date': staging_record.transaction_date,
                    'account_code': staging_record.account_code,
                    'account_name': staging_record.account_name,
                    'debit_amount': staging_record.debit_amount,
                    'credit_amount': staging_record.credit_amount,
                    'description': staging_record.description,
                    'tax_code': staging_record.tax_code,
                    'reference': staging_record.reference
                }
                
                # Validate record
                validation_result = importer.validate_record(normalized_data)
                
                # Update staging record
                staging_record.validation_errors = validation_result['errors']
                staging_record.validation_warnings = validation_result['warnings']
                
                if validation_result['errors']:
                    staging_record.status = 'error'
                    invalid_count += 1
                else:
                    staging_record.status = 'validated'
                    valid_count += 1
                
                staging_record.save()
            
            # Update import statistics
            data_import.valid_records = valid_count
            data_import.invalid_records = invalid_count
            data_import.status = 'validated'
            data_import.save()
            
            return {
                'success': True,
                'valid_records': valid_count,
                'invalid_records': invalid_count,
                'total_records': data_import.total_records
            }
            
        except Exception as e:
            logger.error(f"Error validating staging data: {str(e)}")
            data_import.status = 'error'
            data_import.error_message = str(e)
            data_import.save()
            raise
    
    def normalize_staging_data(self, data_import: DataImport) -> Dict[str, Any]:
        """Normalize validated staging records"""
        try:
            # Update status
            data_import.status = 'importing'
            data_import.save()
            
            # Get validated staging records
            staging_records = StagingRecord.objects.filter(
                tenant=self.tenant,
                data_import=data_import,
                status='validated'
            )
            
            normalized_count = 0
            
            for staging_record in staging_records:
                # Create normalized data
                normalized_data = {
                    'transaction_date': staging_record.transaction_date,
                    'account_code': staging_record.account_code,
                    'account_name': staging_record.account_name,
                    'debit_amount': staging_record.debit_amount,
                    'credit_amount': staging_record.credit_amount,
                    'description': staging_record.description,
                    'tax_code': staging_record.tax_code,
                    'reference': staging_record.reference,
                    'source_system': data_import.connector.name,
                    'source_id': str(staging_record.id),
                    'created_at': datetime.now(),
                    'updated_at': datetime.now()
                }
                
                # Validate normalized data
                validation_result = StandardTransactionSchema.validate_transaction(normalized_data)
                
                if not validation_result['errors']:
                    staging_record.normalized_data = normalized_data
                    staging_record.status = 'normalized'
                    staging_record.processed_at = timezone.now()
                    staging_record.save()
                    normalized_count += 1
                else:
                    staging_record.validation_errors.extend(validation_result['errors'])
                    staging_record.status = 'error'
                    staging_record.save()
            
            # Update import statistics
            data_import.status = 'imported'
            data_import.completed_at = timezone.now()
            data_import.save()
            
            return {
                'success': True,
                'normalized_records': normalized_count,
                'total_records': data_import.total_records
            }
            
        except Exception as e:
            logger.error(f"Error normalizing staging data: {str(e)}")
            data_import.status = 'error'
            data_import.error_message = str(e)
            data_import.save()
            raise
    
    def get_import_preview(self, data_import: DataImport, limit: int = 10) -> Dict[str, Any]:
        """Get preview of imported data"""
        try:
            # Get importer
            importer_class = self.IMPORTERS.get(data_import.import_type)
            importer = importer_class(data_import.file_path, data_import.import_config)
            
            # Get sample data
            sample_data = importer.get_sample_data(limit)
            
            # Get file statistics
            file_stats = importer.get_file_statistics()
            
            return {
                'success': True,
                'sample_data': sample_data,
                'file_statistics': file_stats,
                'import_config': data_import.import_config
            }
            
        except Exception as e:
            logger.error(f"Error getting import preview: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_staging_records(self, data_import: DataImport, status: str = None, 
                          limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        """Get staging records with optional filtering"""
        try:
            queryset = StagingRecord.objects.filter(
                tenant=self.tenant,
                data_import=data_import
            )
            
            if status:
                queryset = queryset.filter(status=status)
            
            total_count = queryset.count()
            records = queryset[offset:offset + limit]
            
            return {
                'success': True,
                'records': [
                    {
                        'id': str(record.id),
                        'row_number': record.row_number,
                        'status': record.status,
                        'transaction_date': record.transaction_date,
                        'account_code': record.account_code,
                        'account_name': record.account_name,
                        'debit_amount': record.debit_amount,
                        'credit_amount': record.credit_amount,
                        'description': record.description,
                        'reference': record.reference,
                        'validation_errors': record.validation_errors,
                        'validation_warnings': record.validation_warnings,
                        'net_amount': record.net_amount
                    }
                    for record in records
                ],
                'total_count': total_count,
                'limit': limit,
                'offset': offset
            }
            
        except Exception as e:
            logger.error(f"Error getting staging records: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _get_import_type(self, file_extension: str, mime_type: str) -> str:
        """Determine import type from file extension and MIME type"""
        if file_extension in ['csv', 'txt']:
            return 'csv'
        elif file_extension in ['xlsx', 'xls', 'xlsm']:
            return 'excel'
        elif file_extension == 'pdf':
            return 'pdf'
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")
    
    def _save_uploaded_file(self, file: UploadedFile) -> str:
        """Save uploaded file to storage"""
        # Create unique filename
        file_extension = file.name.split('.')[-1]
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        
        # Create directory if it doesn't exist
        upload_dir = f"uploads/{self.tenant.id}/imports"
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save file
        file_path = os.path.join(upload_dir, unique_filename)
        with open(file_path, 'wb') as destination:
            for chunk in file.chunks():
                destination.write(chunk)
        
        return file_path
