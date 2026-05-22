"""
Reconciliation Import Views

Handles importing transactions from CSV, Excel, and JSON files
with validation and preprocessing for AI reconciliation.
"""

import pandas as pd
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import uuid
import os
from datetime import datetime
from tenants.middleware import get_current_tenant
from .models import TransactionImport, Transaction, ReconciliationJob
from .serializers import TransactionImportSerializer, TransactionSerializer
from .tasks import process_imported_transactions


@extend_schema(
    summary="Import Transactions from File",
    description="Import transactions from CSV, Excel, or JSON files for reconciliation",
    tags=["Reconciliation"],
    parameters=[
        OpenApiParameter(
            name='file',
            type=OpenApiTypes.BINARY,
            location=OpenApiParameter.QUERY,
            description='Transaction file (CSV, Excel, or JSON)',
            required=True
        ),
        OpenApiParameter(
            name='file_type',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='File type (csv, excel, json)',
            enum=['csv', 'excel', 'json'],
            required=True
        ),
        OpenApiParameter(
            name='source_system',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Source system (bank, erp, manual)',
            enum=['bank', 'erp', 'manual'],
            required=True
        ),
        OpenApiParameter(
            name='mapping_config',
            type=OpenApiTypes.OBJECT,
            location=OpenApiParameter.QUERY,
            description='Field mapping configuration (JSON string)',
            required=False
        )
    ],
    responses={
        201: {
            "description": "File imported successfully",
            "examples": {
                "application/json": {
                    "import_id": "uuid",
                    "status": "processing",
                    "total_records": 150,
                    "valid_records": 145,
                    "invalid_records": 5,
                    "message": "File imported successfully"
                }
            }
        },
        400: {
            "description": "Invalid file or parameters",
            "examples": {
                "application/json": {
                    "error": "Invalid file format",
                    "details": "Supported formats: CSV, Excel, JSON"
                }
            }
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def import_transactions(request):
    """Import transactions from uploaded file"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Get uploaded file
        file = request.FILES.get('file')
        if not file:
            return Response({
                'error': 'No file provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get parameters
        file_type = request.data.get('file_type', '').lower()
        source_system = request.data.get('source_system', 'manual')
        mapping_config = request.data.get('mapping_config', '{}')
        
        # Validate file type
        if file_type not in ['csv', 'excel', 'json']:
            return Response({
                'error': 'Invalid file type',
                'details': 'Supported types: csv, excel, json'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Parse mapping config
        try:
            mapping_config = json.loads(mapping_config) if isinstance(mapping_config, str) else mapping_config
        except json.JSONDecodeError:
            return Response({
                'error': 'Invalid mapping configuration',
                'details': 'Must be valid JSON'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create import record
        import_record = TransactionImport.objects.create(
            tenant=tenant,
            user=request.user,
            file_name=file.name,
            file_type=file_type,
            source_system=source_system,
            mapping_config=mapping_config,
            status='uploaded',
            total_records=0,
            valid_records=0,
            invalid_records=0
        )
        
        # Save file
        file_path = f"imports/{tenant.id}/{import_record.id}_{file.name}"
        saved_path = default_storage.save(file_path, ContentFile(file.read()))
        
        # Update import record with file path
        import_record.file_path = saved_path
        import_record.save()
        
        # Process file asynchronously
        process_imported_transactions.delay(import_record.id)
        
        return Response({
            'import_id': str(import_record.id),
            'status': 'processing',
            'message': 'File uploaded successfully. Processing started.',
            'file_name': file.name,
            'file_type': file_type,
            'source_system': source_system
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'error': 'Import failed',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Get Import Status",
    description="Get the status of a transaction import",
    tags=["Reconciliation"],
    responses={
        200: {
            "description": "Import status",
            "examples": {
                "application/json": {
                    "import_id": "uuid",
                    "status": "completed",
                    "total_records": 150,
                    "valid_records": 145,
                    "invalid_records": 5,
                    "processing_time": "00:02:30",
                    "created_at": "2024-01-15T10:30:00Z"
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_import_status(request, import_id):
    """Get import status and details"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        import_record = TransactionImport.objects.get(
            id=import_id,
            tenant=tenant
        )
        
        serializer = TransactionImportSerializer(import_record)
        return Response(serializer.data, status=status.HTTP_200_OK)
        
    except TransactionImport.DoesNotExist:
        return Response({
            'error': 'Import record not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'error': 'Failed to get import status',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="List Import History",
    description="Get list of all transaction imports for the tenant",
    tags=["Reconciliation"],
    parameters=[
        OpenApiParameter(
            name='status',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Filter by status',
            enum=['uploaded', 'processing', 'completed', 'failed']
        ),
        OpenApiParameter(
            name='source_system',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Filter by source system',
            enum=['bank', 'erp', 'manual']
        ),
        OpenApiParameter(
            name='limit',
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
            description='Number of records to return',
            default=20
        )
    ],
    responses={
        200: {
            "description": "List of imports",
            "examples": {
                "application/json": {
                    "count": 5,
                    "results": [
                        {
                            "id": "uuid",
                            "file_name": "transactions.csv",
                            "status": "completed",
                            "total_records": 150,
                            "created_at": "2024-01-15T10:30:00Z"
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_imports(request):
    """List all imports for the tenant"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        imports = TransactionImport.objects.filter(tenant=tenant).order_by('-created_at')
        
        # Apply filters
        status_filter = request.query_params.get('status')
        if status_filter:
            imports = imports.filter(status=status_filter)
        
        source_filter = request.query_params.get('source_system')
        if source_filter:
            imports = imports.filter(source_system=source_filter)
        
        # Apply limit
        limit = int(request.query_params.get('limit', 20))
        imports = imports[:limit]
        
        serializer = TransactionImportSerializer(imports, many=True)
        
        return Response({
            'count': len(serializer.data),
            'results': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': 'Failed to list imports',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Get Import Errors",
    description="Get detailed error information for failed imports",
    tags=["Reconciliation"],
    responses={
        200: {
            "description": "Import errors",
            "examples": {
                "application/json": {
                    "import_id": "uuid",
                    "errors": [
                        {
                            "row": 5,
                            "field": "amount",
                            "error": "Invalid amount format",
                            "value": "abc"
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_import_errors(request, import_id):
    """Get detailed errors for an import"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        import_record = TransactionImport.objects.get(
            id=import_id,
            tenant=tenant
        )
        
        return Response({
            'import_id': str(import_record.id),
            'status': import_record.status,
            'errors': import_record.error_details or [],
            'total_errors': len(import_record.error_details or [])
        }, status=status.HTTP_200_OK)
        
    except TransactionImport.DoesNotExist:
        return Response({
            'error': 'Import record not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'error': 'Failed to get import errors',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
