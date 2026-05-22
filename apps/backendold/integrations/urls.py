from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router for viewsets (if any)
router = DefaultRouter()

urlpatterns = [
    # Connector endpoints
    path('connectors/', views.ConnectorListView.as_view(), name='connector-list'),
    path('connectors/<uuid:pk>/', views.ConnectorDetailView.as_view(), name='connector-detail'),
    path('connectors/<uuid:connector_id>/test/', views.ConnectorTestView.as_view(), name='connector-test'),
    path('connectors/<uuid:connector_id>/sync/', views.ConnectorSyncView.as_view(), name='connector-sync'),
    
    # API Key endpoints
    path('api-keys/', views.ApiKeyListView.as_view(), name='api-key-list'),
    path('api-keys/<uuid:pk>/', views.ApiKeyDetailView.as_view(), name='api-key-detail'),
    
    # Sync Log endpoints
    path('sync-logs/', views.SyncLogListView.as_view(), name='sync-log-list'),
    
    # Data Mapping endpoints
    path('data-mappings/', views.DataMappingListView.as_view(), name='data-mapping-list'),
    path('data-mappings/<uuid:pk>/', views.DataMappingDetailView.as_view(), name='data-mapping-detail'),
    
    # Statistics and health endpoints
    path('stats/', views.integration_stats, name='integration-stats'),
    path('health/', views.connector_health, name='connector-health'),
    
    # Data Import endpoints
    path('imports/', views.DataImportListView.as_view(), name='data-import-list'),
    path('imports/<uuid:pk>/', views.DataImportDetailView.as_view(), name='data-import-detail'),
    path('imports/<uuid:import_id>/parse/', views.DataImportParseView.as_view(), name='data-import-parse'),
    path('imports/<uuid:import_id>/validate/', views.DataImportValidateView.as_view(), name='data-import-validate'),
    path('imports/<uuid:import_id>/normalize/', views.DataImportNormalizeView.as_view(), name='data-import-normalize'),
    path('imports/<uuid:import_id>/preview/', views.DataImportPreviewView.as_view(), name='data-import-preview'),
    path('imports/<uuid:import_id>/staging-records/', views.StagingRecordListView.as_view(), name='staging-record-list'),
    
    # API Connector endpoints
    path('oauth/quickbooks/', views.QuickBooksOAuthView.as_view(), name='quickbooks-oauth'),
    path('oauth/xero/', views.XeroOAuthView.as_view(), name='xero-oauth'),
    path('oauth/myob/', views.MYOBOAuthView.as_view(), name='myob-oauth'),
    path('auth/sap/', views.SAPAuthView.as_view(), name='sap-auth'),
    path('auth/netsuite/', views.NetSuiteAuthView.as_view(), name='netsuite-auth'),
    path('api-sync/<uuid:connector_id>/', views.ApiConnectorSyncView.as_view(), name='api-connector-sync'),
    
    # Include router URLs
    path('', include(router.urls)),
]