from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from django.db.models import Q, Count, Avg, Sum
from django.utils import timezone
from datetime import timedelta, date
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes

from .models import (
    Connector, ApiKey, SyncLog, DataMapping, IntegrationWebhook, WebhookLog,
    DataImport, StagingRecord, OAuthToken, ApiCredential, DataSync
)
from .serializers import (
    ConnectorSerializer, ConnectorCreateSerializer,
    ApiKeySerializer, ApiKeyCreateSerializer,
    SyncLogSerializer, DataMappingSerializer,
    IntegrationWebhookSerializer, WebhookLogSerializer,
    ConnectorStatsSerializer, ConnectorHealthSerializer,
    DataImportSerializer, StagingRecordSerializer,
    OAuthTokenSerializer, ApiCredentialSerializer, DataSyncSerializer
)
from .tasks import sync_connector_data, test_connector_connection
from .import_manager import ImportManager
from .connectors.quickbooks import QuickBooksConnector
from .connectors.xero import XeroConnector
from .connectors.myob import MYOBConnector
from .connectors.sap import SAPConnector
from .connectors.oracle_netsuite import OracleNetSuiteConnector


class ConnectorListView(generics.ListCreateAPIView):
    """List and create connectors"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Connector.objects.filter(tenant=self.request.user.tenant)
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ConnectorCreateSerializer
        return ConnectorSerializer
    
    @extend_schema(
        summary="List Connectors",
        description="Get a list of all connectors for the current tenant",
        tags=["Integrations"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Create Connector",
        description="Create a new integration connector",
        tags=["Integrations"]
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class ConnectorDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a connector"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Connector.objects.filter(tenant=self.request.user.tenant)
    
    serializer_class = ConnectorSerializer
    
    @extend_schema(
        summary="Get Connector",
        description="Retrieve a specific connector by ID",
        tags=["Integrations"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Update Connector",
        description="Update a connector's configuration",
        tags=["Integrations"]
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)
    
    @extend_schema(
        summary="Delete Connector",
        description="Delete a connector and all associated data",
        tags=["Integrations"]
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


class ConnectorTestView(APIView):
    """Test connector connection"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Test Connector Connection",
        description="Test the connection to an external system",
        tags=["Integrations"],
        parameters=[
            OpenApiParameter(
                name='connector_id',
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.PATH,
                description='Connector ID to test'
            )
        ]
    )
    def post(self, request, connector_id):
        try:
            connector = Connector.objects.get(
                id=connector_id,
                tenant=request.user.tenant
            )
            
            # Trigger async connection test
            task = test_connector_connection.delay(connector.id)
            
            return Response({
                'message': 'Connection test initiated',
                'task_id': task.id,
                'connector_id': str(connector.id)
            })
            
        except Connector.DoesNotExist:
            return Response(
                {'error': 'Connector not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class ConnectorSyncView(APIView):
    """Trigger manual sync for a connector"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Sync Connector Data",
        description="Trigger manual synchronization for a connector",
        tags=["Integrations"],
        parameters=[
            OpenApiParameter(
                name='connector_id',
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.PATH,
                description='Connector ID to sync'
            )
        ]
    )
    def post(self, request, connector_id):
        try:
            connector = Connector.objects.get(
                id=connector_id,
                tenant=request.user.tenant
            )
            
            # Trigger async sync
            task = sync_connector_data.delay(connector.id)
            
            return Response({
                'message': 'Sync initiated',
                'task_id': task.id,
                'connector_id': str(connector.id)
            })
            
        except Connector.DoesNotExist:
            return Response(
                {'error': 'Connector not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class ApiKeyListView(generics.ListCreateAPIView):
    """List and create API keys"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return ApiKey.objects.filter(
            connector__tenant=self.request.user.tenant
        ).select_related('connector')
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ApiKeyCreateSerializer
        return ApiKeySerializer
    
    @extend_schema(
        summary="List API Keys",
        description="Get a list of all API keys for connectors",
        tags=["Integrations"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Create API Key",
        description="Create a new API key for a connector",
        tags=["Integrations"]
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class ApiKeyDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete an API key"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return ApiKey.objects.filter(
            connector__tenant=self.request.user.tenant
        ).select_related('connector')
    
    serializer_class = ApiKeySerializer
    
    @extend_schema(
        summary="Get API Key",
        description="Retrieve a specific API key by ID",
        tags=["Integrations"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Update API Key",
        description="Update an API key's configuration",
        tags=["Integrations"]
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)
    
    @extend_schema(
        summary="Delete API Key",
        description="Delete an API key",
        tags=["Integrations"]
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


class SyncLogListView(generics.ListAPIView):
    """List sync logs"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = SyncLogSerializer
    
    def get_queryset(self):
        queryset = SyncLog.objects.filter(
            connector__tenant=self.request.user.tenant
        ).select_related('connector')
        
        # Filter by connector if specified
        connector_id = self.request.query_params.get('connector_id')
        if connector_id:
            queryset = queryset.filter(connector_id=connector_id)
        
        # Filter by status if specified
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        return queryset
    
    @extend_schema(
        summary="List Sync Logs",
        description="Get a list of synchronization logs",
        tags=["Integrations"],
        parameters=[
            OpenApiParameter(
                name='connector_id',
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.QUERY,
                description='Filter by connector ID'
            ),
            OpenApiParameter(
                name='status',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Filter by sync status'
            )
        ]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class DataMappingListView(generics.ListCreateAPIView):
    """List and create data mappings"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = DataMappingSerializer
    
    def get_queryset(self):
        return DataMapping.objects.filter(
            connector__tenant=self.request.user.tenant
        ).select_related('connector')
    
    @extend_schema(
        summary="List Data Mappings",
        description="Get a list of data field mappings",
        tags=["Integrations"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Create Data Mapping",
        description="Create a new data field mapping",
        tags=["Integrations"]
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class DataMappingDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a data mapping"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = DataMappingSerializer
    
    def get_queryset(self):
        return DataMapping.objects.filter(
            connector__tenant=self.request.user.tenant
        ).select_related('connector')
    
    @extend_schema(
        summary="Get Data Mapping",
        description="Retrieve a specific data mapping by ID",
        tags=["Integrations"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Update Data Mapping",
        description="Update a data mapping configuration",
        tags=["Integrations"]
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)
    
    @extend_schema(
        summary="Delete Data Mapping",
        description="Delete a data mapping",
        tags=["Integrations"]
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@extend_schema(
    summary="Get Integration Statistics",
    description="Get comprehensive statistics for integrations",
    tags=["Integrations"]
)
def integration_stats(request):
    """Get integration statistics for the tenant"""
    
    tenant = request.user.tenant
    today = timezone.now().date()
    
    # Connector statistics
    total_connectors = Connector.objects.filter(tenant=tenant).count()
    active_connectors = Connector.objects.filter(tenant=tenant, is_active=True).count()
    connected_connectors = Connector.objects.filter(tenant=tenant, status='connected').count()
    error_connectors = Connector.objects.filter(tenant=tenant, status='error').count()
    
    # Sync statistics for today
    today_syncs = SyncLog.objects.filter(
        connector__tenant=tenant,
        started_at__date=today
    )
    
    total_syncs_today = today_syncs.count()
    successful_syncs_today = today_syncs.filter(status='success').count()
    failed_syncs_today = today_syncs.filter(status='error').count()
    
    # Health statistics
    health_scores = Connector.objects.filter(
        tenant=tenant,
        is_active=True
    ).values_list('health_score', flat=True)
    
    average_health_score = sum(health_scores) / len(health_scores) if health_scores else 0
    
    # Total records synced
    total_records_synced = SyncLog.objects.filter(
        connector__tenant=tenant,
        status='success'
    ).aggregate(total=Sum('records_synced'))['total'] or 0
    
    stats = {
        'total_connectors': total_connectors,
        'active_connectors': active_connectors,
        'connected_connectors': connected_connectors,
        'error_connectors': error_connectors,
        'total_syncs_today': total_syncs_today,
        'successful_syncs_today': successful_syncs_today,
        'failed_syncs_today': failed_syncs_today,
        'average_health_score': round(average_health_score, 2),
        'total_records_synced': total_records_synced,
    }
    
    serializer = ConnectorStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@extend_schema(
    summary="Get Connector Health",
    description="Get health metrics for all connectors",
    tags=["Integrations"]
)
def connector_health(request):
    """Get health metrics for all connectors"""
    
    tenant = request.user.tenant
    yesterday = timezone.now() - timedelta(days=1)
    
    connectors = Connector.objects.filter(tenant=tenant, is_active=True)
    health_data = []
    
    for connector in connectors:
        # Get error count in last 24 hours
        error_count_24h = SyncLog.objects.filter(
            connector=connector,
            status='error',
            started_at__gte=yesterday
        ).count()
        
        # Get success rate in last 24 hours
        recent_syncs = SyncLog.objects.filter(
            connector=connector,
            started_at__gte=yesterday
        )
        
        if recent_syncs.exists():
            total_syncs = recent_syncs.count()
            successful_syncs = recent_syncs.filter(status='success').count()
            success_rate_24h = (successful_syncs / total_syncs) * 100
        else:
            success_rate_24h = 0
        
        health_data.append({
            'connector_id': connector.id,
            'connector_name': connector.name,
            'health_score': connector.health_score,
            'status': connector.status,
            'last_sync': connector.last_sync,
            'next_sync': connector.next_sync,
            'total_records': connector.total_records,
            'error_count_24h': error_count_24h,
            'success_rate_24h': round(success_rate_24h, 2),
        })
    
    serializer = ConnectorHealthSerializer(health_data, many=True)
    return Response(serializer.data)


# Data Import Views
class DataImportListView(generics.ListCreateAPIView):
    """List and create data imports"""
    
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    
    def get_queryset(self):
        return DataImport.objects.filter(tenant=self.request.user.tenant)
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return DataImportSerializer
        return DataImportSerializer
    
    @extend_schema(
        summary="List Data Imports",
        description="Get a list of all data imports for the current tenant",
        tags=["Data Imports"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Upload File for Import",
        description="Upload a file for data import",
        tags=["Data Imports"]
    )
    def post(self, request, *args, **kwargs):
        try:
            file = request.FILES.get('file')
            connector_id = request.data.get('connector_id')
            import_config = request.data.get('import_config', {})
            
            if not file:
                return Response(
                    {'error': 'No file provided'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if not connector_id:
                return Response(
                    {'error': 'Connector ID is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Get connector
            try:
                connector = Connector.objects.get(
                    id=connector_id,
                    tenant=request.user.tenant
                )
            except Connector.DoesNotExist:
                return Response(
                    {'error': 'Connector not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Create import session
            import_manager = ImportManager(request.user.tenant, request.user)
            data_import = import_manager.create_import_session(
                file, connector, import_config
            )
            
            serializer = DataImportSerializer(data_import)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class DataImportDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a data import"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = DataImportSerializer
    
    def get_queryset(self):
        return DataImport.objects.filter(tenant=self.request.user.tenant)
    
    @extend_schema(
        summary="Get Data Import",
        description="Retrieve a specific data import by ID",
        tags=["Data Imports"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Update Data Import",
        description="Update a data import configuration",
        tags=["Data Imports"]
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)
    
    @extend_schema(
        summary="Delete Data Import",
        description="Delete a data import and all associated staging records",
        tags=["Data Imports"]
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


class DataImportParseView(APIView):
    """Parse uploaded file and create staging records"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Parse Import File",
        description="Parse the uploaded file and create staging records",
        tags=["Data Imports"],
        parameters=[
            OpenApiParameter(
                name='import_id',
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.PATH,
                description='Data import ID to parse'
            )
        ]
    )
    def post(self, request, import_id):
        try:
            data_import = DataImport.objects.get(
                id=import_id,
                tenant=request.user.tenant
            )
            
            import_manager = ImportManager(request.user.tenant, request.user)
            result = import_manager.parse_file(data_import)
            
            return Response(result)
            
        except DataImport.DoesNotExist:
            return Response(
                {'error': 'Data import not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class DataImportValidateView(APIView):
    """Validate staging records"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Validate Staging Data",
        description="Validate all staging records for a data import",
        tags=["Data Imports"],
        parameters=[
            OpenApiParameter(
                name='import_id',
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.PATH,
                description='Data import ID to validate'
            )
        ]
    )
    def post(self, request, import_id):
        try:
            data_import = DataImport.objects.get(
                id=import_id,
                tenant=request.user.tenant
            )
            
            import_manager = ImportManager(request.user.tenant, request.user)
            result = import_manager.validate_staging_data(data_import)
            
            return Response(result)
            
        except DataImport.DoesNotExist:
            return Response(
                {'error': 'Data import not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class DataImportNormalizeView(APIView):
    """Normalize validated staging records"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Normalize Staging Data",
        description="Normalize validated staging records to standard schema",
        tags=["Data Imports"],
        parameters=[
            OpenApiParameter(
                name='import_id',
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.PATH,
                description='Data import ID to normalize'
            )
        ]
    )
    def post(self, request, import_id):
        try:
            data_import = DataImport.objects.get(
                id=import_id,
                tenant=request.user.tenant
            )
            
            import_manager = ImportManager(request.user.tenant, request.user)
            result = import_manager.normalize_staging_data(data_import)
            
            return Response(result)
            
        except DataImport.DoesNotExist:
            return Response(
                {'error': 'Data import not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class DataImportPreviewView(APIView):
    """Get preview of imported data"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Get Import Preview",
        description="Get preview of imported data without creating staging records",
        tags=["Data Imports"],
        parameters=[
            OpenApiParameter(
                name='import_id',
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.PATH,
                description='Data import ID to preview'
            )
        ]
    )
    def get(self, request, import_id):
        try:
            data_import = DataImport.objects.get(
                id=import_id,
                tenant=request.user.tenant
            )
            
            import_manager = ImportManager(request.user.tenant, request.user)
            result = import_manager.get_import_preview(data_import)
            
            return Response(result)
            
        except DataImport.DoesNotExist:
            return Response(
                {'error': 'Data import not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class StagingRecordListView(generics.ListAPIView):
    """List staging records for a data import"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = StagingRecordSerializer
    
    def get_queryset(self):
        import_id = self.kwargs.get('import_id')
        queryset = StagingRecord.objects.filter(
            tenant=self.request.user.tenant,
            data_import_id=import_id
        )
        
        # Filter by status if specified
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        return queryset
    
    @extend_schema(
        summary="List Staging Records",
        description="Get staging records for a data import",
        tags=["Data Imports"],
        parameters=[
            OpenApiParameter(
                name='import_id',
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.PATH,
                description='Data import ID'
            ),
            OpenApiParameter(
                name='status',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Filter by record status'
            )
        ]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


# API Connector Views
class QuickBooksOAuthView(APIView):
    """QuickBooks OAuth2 authentication"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Get QuickBooks OAuth URL",
        description="Get OAuth2 authorization URL for QuickBooks",
        tags=["API Connectors"]
    )
    def get(self, request):
        try:
            # This would typically generate the OAuth URL
            # For now, return a placeholder
            oauth_url = "https://appcenter.intuit.com/connect/oauth2"
            
            return Response({
                'oauth_url': oauth_url,
                'client_id': 'your_client_id',  # From settings
                'redirect_uri': 'your_redirect_uri'  # From settings
            })
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @extend_schema(
        summary="Handle QuickBooks OAuth Callback",
        description="Handle OAuth2 callback from QuickBooks",
        tags=["API Connectors"]
    )
    def post(self, request):
        try:
            auth_code = request.data.get('auth_code')
            realm_id = request.data.get('realm_id')
            
            if not auth_code or not realm_id:
                return Response(
                    {'error': 'Auth code and realm ID are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Create or update connector
            connector, created = Connector.objects.get_or_create(
                tenant=request.user.tenant,
                type='QuickBooks',
                provider='QuickBooks',
                defaults={
                    'name': 'QuickBooks Integration',
                    'status': 'disconnected',
                    'configuration': {
                        'realm_id': realm_id,
                        'auth_code': auth_code
                    }
                }
            )
            
            # Store OAuth tokens (in practice, these would be encrypted)
            # This is a simplified example
            connector.configuration.update({
                'realm_id': realm_id,
                'auth_code': auth_code
            })
            connector.save()
            
            return Response({
                'message': 'QuickBooks OAuth completed successfully',
                'connector_id': str(connector.id),
                'created': created
            })
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class XeroOAuthView(APIView):
    """Xero OAuth2 authentication"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Get Xero OAuth URL",
        description="Get OAuth2 authorization URL for Xero",
        tags=["API Connectors"]
    )
    def get(self, request):
        try:
            oauth_url = "https://login.xero.com/identity/connect/authorize"
            
            return Response({
                'oauth_url': oauth_url,
                'client_id': 'your_client_id',  # From settings
                'redirect_uri': 'your_redirect_uri'  # From settings
            })
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @extend_schema(
        summary="Handle Xero OAuth Callback",
        description="Handle OAuth2 callback from Xero",
        tags=["API Connectors"]
    )
    def post(self, request):
        try:
            auth_code = request.data.get('auth_code')
            tenant_id = request.data.get('tenant_id')
            
            if not auth_code or not tenant_id:
                return Response(
                    {'error': 'Auth code and tenant ID are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Create or update connector
            connector, created = Connector.objects.get_or_create(
                tenant=request.user.tenant,
                type='Xero',
                provider='Xero',
                defaults={
                    'name': 'Xero Integration',
                    'status': 'disconnected',
                    'configuration': {
                        'tenant_id': tenant_id,
                        'auth_code': auth_code
                    }
                }
            )
            
            connector.configuration.update({
                'tenant_id': tenant_id,
                'auth_code': auth_code
            })
            connector.save()
            
            return Response({
                'message': 'Xero OAuth completed successfully',
                'connector_id': str(connector.id),
                'created': created
            })
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class ApiConnectorSyncView(APIView):
    """Sync data from API connectors"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Sync API Connector Data",
        description="Sync data from API-based connectors (QuickBooks, Xero, etc.)",
        tags=["API Connectors"],
        parameters=[
            OpenApiParameter(
                name='connector_id',
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.PATH,
                description='Connector ID to sync'
            )
        ]
    )
    def post(self, request, connector_id):
        try:
            connector = Connector.objects.get(
                id=connector_id,
                tenant=request.user.tenant
            )
            
            # Get date range from request
            start_date_str = request.data.get('start_date')
            end_date_str = request.data.get('end_date')
            
            if not start_date_str or not end_date_str:
                return Response(
                    {'error': 'Start date and end date are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            
            # Initialize appropriate connector
            if connector.type == 'QuickBooks':
                api_connector = QuickBooksConnector(connector, connector.configuration)
            elif connector.type == 'Xero':
                api_connector = XeroConnector(connector, connector.configuration)
            else:
                return Response(
                    {'error': f'Unsupported connector type: {connector.type}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Authenticate
            if not api_connector.authenticate():
                return Response(
                    {'error': 'Authentication failed'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            # Fetch transactions
            transactions = api_connector.fetch_transactions(start_date, end_date)
            
            # Create data import record
            data_import = DataImport.objects.create(
                tenant=request.user.tenant,
                connector=connector,
                import_type='api',
                filename=f"{connector.name}_sync_{start_date}_{end_date}",
                file_path='',  # No file for API sync
                file_size=0,
                mime_type='application/json',
                import_config={
                    'start_date': start_date_str,
                    'end_date': end_date_str,
                    'sync_type': 'api'
                },
                created_by=request.user
            )
            
            # Create staging records
            staging_records = []
            for i, transaction in enumerate(transactions):
                staging_record = StagingRecord.objects.create(
                    tenant=request.user.tenant,
                    data_import=data_import,
                    raw_data=transaction,
                    row_number=i + 1,
                    transaction_date=transaction.get('transaction_date'),
                    account_code=transaction.get('account_code'),
                    account_name=transaction.get('account_name'),
                    debit_amount=transaction.get('debit_amount'),
                    credit_amount=transaction.get('credit_amount'),
                    description=transaction.get('description'),
                    reference=transaction.get('reference'),
                    status='pending'
                )
                staging_records.append(staging_record)
            
            # Update import statistics
            data_import.total_records = len(transactions)
            data_import.status = 'parsed'
            data_import.save()
            
            return Response({
                'message': 'API sync completed successfully',
                'import_id': str(data_import.id),
                'transactions_fetched': len(transactions),
                'staging_records_created': len(staging_records)
            })
            
        except Connector.DoesNotExist:
            return Response(
                {'error': 'Connector not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class MYOBOAuthView(APIView):
    """Handle MYOB OAuth2 flow"""
    
    def get(self, request):
        """Generate MYOB OAuth2 authorization URL"""
        try:
            connector_id = request.query_params.get('connector_id')
            if not connector_id:
                return Response({'error': 'connector_id is required'}, status=400)
            
            connector = get_object_or_404(Connector, id=connector_id, tenant=request.user.tenant)
            
            # Generate OAuth2 authorization URL
            auth_url = (
                f"https://secure.myob.com/oauth2/account/authorize?"
                f"client_id={connector.configuration.get('client_id')}&"
                f"redirect_uri={connector.configuration.get('redirect_uri')}&"
                f"response_type=code&"
                f"scope=CompanyFile"
            )
            
            return Response({'auth_url': auth_url})
            
        except Exception as e:
            return Response({'error': str(e)}, status=500)
    
    def post(self, request):
        """Handle MYOB OAuth2 callback"""
        try:
            code = request.data.get('code')
            connector_id = request.data.get('connector_id')
            
            if not code or not connector_id:
                return Response({'error': 'code and connector_id are required'}, status=400)
            
            connector = get_object_or_404(Connector, id=connector_id, tenant=request.user.tenant)
            
            # Exchange code for tokens
            token_data = {
                'grant_type': 'authorization_code',
                'code': code,
                'client_id': connector.configuration.get('client_id'),
                'client_secret': connector.configuration.get('client_secret'),
                'redirect_uri': connector.configuration.get('redirect_uri')
            }
            
            response = requests.post(
                'https://secure.myob.com/oauth2/v1/authorize',
                data=token_data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                timeout=30
            )
            
            if response.status_code == 200:
                tokens = response.json()
                
                # Update connector configuration
                connector.configuration.update({
                    'access_token': tokens.get('access_token'),
                    'refresh_token': tokens.get('refresh_token'),
                    'expires_in': tokens.get('expires_in'),
                    'token_type': tokens.get('token_type', 'Bearer')
                })
                connector.status = 'connected'
                connector.save()
                
                # Store OAuth tokens
                OAuthToken.objects.update_or_create(
                    connector=connector,
                    token_type='access_token',
                    defaults={
                        'token_value': tokens.get('access_token'),
                        'refresh_token': tokens.get('refresh_token'),
                        'expires_at': timezone.now() + timedelta(seconds=tokens.get('expires_in', 3600)),
                        'scope': tokens.get('scope', ''),
                        'is_active': True
                    }
                )
                
                return Response({'message': 'MYOB OAuth2 authentication successful'})
            else:
                return Response({'error': 'Failed to exchange code for tokens'}, status=400)
                
        except Exception as e:
            return Response({'error': str(e)}, status=500)


class SAPAuthView(APIView):
    """Handle SAP authentication (Basic, OAuth2, or API Key)"""
    
    def post(self, request):
        """Test SAP authentication"""
        try:
            connector_id = request.data.get('connector_id')
            auth_type = request.data.get('auth_type', 'basic')
            
            if not connector_id:
                return Response({'error': 'connector_id is required'}, status=400)
            
            connector = get_object_or_404(Connector, id=connector_id, tenant=request.user.tenant)
            
            # Update connector configuration
            connector.configuration.update({
                'auth_type': auth_type,
                'base_url': request.data.get('base_url'),
                'username': request.data.get('username'),
                'password': request.data.get('password'),
                'api_key': request.data.get('api_key'),
                'client_id': request.data.get('client_id'),
                'client_secret': request.data.get('client_secret'),
                'access_token': request.data.get('access_token')
            })
            
            # Test connection
            sap_connector = SAPConnector(connector)
            if sap_connector.authenticate(connector.configuration):
                connector.status = 'connected'
                connector.save()
                return Response({'message': 'SAP authentication successful'})
            else:
                return Response({'error': 'SAP authentication failed'}, status=400)
                
        except Exception as e:
            return Response({'error': str(e)}, status=500)


class NetSuiteAuthView(APIView):
    """Handle NetSuite Token-Based Authentication"""
    
    def post(self, request):
        """Test NetSuite authentication"""
        try:
            connector_id = request.data.get('connector_id')
            
            if not connector_id:
                return Response({'error': 'connector_id is required'}, status=400)
            
            connector = get_object_or_404(Connector, id=connector_id, tenant=request.user.tenant)
            
            # Update connector configuration
            connector.configuration.update({
                'base_url': request.data.get('base_url'),
                'account_id': request.data.get('account_id'),
                'access_token': request.data.get('access_token'),
                'consumer_key': request.data.get('consumer_key'),
                'consumer_secret': request.data.get('consumer_secret'),
                'token_id': request.data.get('token_id'),
                'token_secret': request.data.get('token_secret')
            })
            
            # Test connection
            netsuite_connector = OracleNetSuiteConnector(connector)
            if netsuite_connector.authenticate(connector.configuration):
                connector.status = 'connected'
                connector.save()
                return Response({'message': 'NetSuite authentication successful'})
            else:
                return Response({'error': 'NetSuite authentication failed'}, status=400)
                
        except Exception as e:
            return Response({'error': str(e)}, status=500)