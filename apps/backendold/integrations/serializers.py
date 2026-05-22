from rest_framework import serializers
from .models import (
    Connector, ApiKey, SyncLog, DataMapping, IntegrationWebhook, WebhookLog,
    DataImport, StagingRecord, OAuthToken, ApiCredential, DataSync
)
from tenants.models import Tenant


class ConnectorSerializer(serializers.ModelSerializer):
    """Serializer for Connector model"""
    
    is_healthy = serializers.ReadOnlyField()
    sync_status = serializers.ReadOnlyField()
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = Connector
        fields = [
            'id', 'tenant', 'name', 'type', 'provider', 'status',
            'api_endpoint', 'api_version', 'sync_frequency',
            'health_score', 'total_records', 'last_sync', 'next_sync',
            'last_error', 'configuration', 'is_active',
            'created_by', 'created_by_name', 'created_at', 'updated_at',
            'is_healthy', 'sync_status'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'health_score', 'total_records']
    
    def validate_name(self, value):
        """Ensure connector name is unique within tenant"""
        tenant = self.context['request'].user.tenant
        if self.instance:
            if Connector.objects.filter(tenant=tenant, name=value).exclude(id=self.instance.id).exists():
                raise serializers.ValidationError("A connector with this name already exists.")
        else:
            if Connector.objects.filter(tenant=tenant, name=value).exists():
                raise serializers.ValidationError("A connector with this name already exists.")
        return value


class ConnectorCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new connectors"""
    
    class Meta:
        model = Connector
        fields = [
            'name', 'type', 'provider', 'api_endpoint', 'api_version',
            'sync_frequency', 'configuration'
        ]
    
    def create(self, validated_data):
        validated_data['tenant'] = self.context['request'].user.tenant
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class ApiKeySerializer(serializers.ModelSerializer):
    """Serializer for ApiKey model"""
    
    is_expired = serializers.ReadOnlyField()
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    connector_name = serializers.CharField(source='connector.name', read_only=True)
    
    class Meta:
        model = ApiKey
        fields = [
            'id', 'connector', 'connector_name', 'name', 'key', 'masked_key',
            'permissions', 'last_used', 'usage_count', 'is_active',
            'expires_at', 'created_by', 'created_by_name', 'created_at',
            'updated_at', 'is_expired'
        ]
        read_only_fields = ['id', 'masked_key', 'usage_count', 'created_at', 'updated_at']
        extra_kwargs = {
            'key': {'write_only': True}
        }
    
    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        api_key = super().create(validated_data)
        api_key.masked_key = api_key.mask_key()
        api_key.save()
        return api_key


class ApiKeyCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new API keys"""
    
    class Meta:
        model = ApiKey
        fields = ['connector', 'name', 'key', 'permissions', 'expires_at']
        extra_kwargs = {
            'key': {'write_only': True}
        }
    
    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        api_key = super().create(validated_data)
        api_key.masked_key = api_key.mask_key()
        api_key.save()
        return api_key


class SyncLogSerializer(serializers.ModelSerializer):
    """Serializer for SyncLog model"""
    
    success_rate = serializers.ReadOnlyField()
    connector_name = serializers.CharField(source='connector.name', read_only=True)
    
    class Meta:
        model = SyncLog
        fields = [
            'id', 'connector', 'connector_name', 'status',
            'records_processed', 'records_synced', 'records_failed',
            'records_skipped', 'started_at', 'completed_at', 'duration',
            'error_message', 'error_details', 'sync_config',
            'success_rate', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class DataMappingSerializer(serializers.ModelSerializer):
    """Serializer for DataMapping model"""
    
    connector_name = serializers.CharField(source='connector.name', read_only=True)
    
    class Meta:
        model = DataMapping
        fields = [
            'id', 'connector', 'connector_name', 'mapping_type', 'name',
            'source_field', 'target_field', 'transformation',
            'is_required', 'validation_rules', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class IntegrationWebhookSerializer(serializers.ModelSerializer):
    """Serializer for IntegrationWebhook model"""
    
    success_rate = serializers.ReadOnlyField()
    connector_name = serializers.CharField(source='connector.name', read_only=True)
    
    class Meta:
        model = IntegrationWebhook
        fields = [
            'id', 'connector', 'connector_name', 'name', 'url', 'method',
            'secret_key', 'headers', 'events', 'is_active',
            'last_triggered', 'trigger_count', 'success_count',
            'failure_count', 'success_rate', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'last_triggered', 'trigger_count', 'success_count',
            'failure_count', 'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'secret_key': {'write_only': True}
        }


class WebhookLogSerializer(serializers.ModelSerializer):
    """Serializer for WebhookLog model"""
    
    webhook_name = serializers.CharField(source='webhook.name', read_only=True)
    
    class Meta:
        model = WebhookLog
        fields = [
            'id', 'webhook', 'webhook_name', 'status',
            'request_data', 'response_data', 'response_status',
            'triggered_at', 'completed_at', 'duration',
            'error_message', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ConnectorStatsSerializer(serializers.Serializer):
    """Serializer for connector statistics"""
    
    total_connectors = serializers.IntegerField()
    active_connectors = serializers.IntegerField()
    connected_connectors = serializers.IntegerField()
    error_connectors = serializers.IntegerField()
    total_syncs_today = serializers.IntegerField()
    successful_syncs_today = serializers.IntegerField()
    failed_syncs_today = serializers.IntegerField()
    average_health_score = serializers.FloatField()
    total_records_synced = serializers.IntegerField()


class ConnectorHealthSerializer(serializers.Serializer):
    """Serializer for connector health metrics"""
    
    connector_id = serializers.UUIDField()
    connector_name = serializers.CharField()
    health_score = serializers.IntegerField()
    status = serializers.CharField()
    last_sync = serializers.DateTimeField()
    next_sync = serializers.DateTimeField()
    total_records = serializers.IntegerField()
    error_count_24h = serializers.IntegerField()
    success_rate_24h = serializers.FloatField()


# Data Import Serializers
class DataImportSerializer(serializers.ModelSerializer):
    """Serializer for DataImport model"""
    
    success_rate = serializers.ReadOnlyField()
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    
    class Meta:
        model = DataImport
        fields = [
            'id', 'tenant', 'tenant_name', 'import_type', 'filename',
            'file_path', 'file_size', 'status', 'progress_percentage', 'total_records',
            'processed_records', 'valid_records', 'invalid_records',
            'error_message', 'created_by', 'created_by_name',
            'created_at', 'updated_at', 'success_rate'
        ]
        read_only_fields = [
            'id', 'file_path', 'file_size', 'progress_percentage', 'total_records',
            'processed_records', 'valid_records', 'invalid_records',
            'error_message', 'created_at', 'updated_at'
        ]


class DataImportCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new data imports"""
    
    class Meta:
        model = DataImport
        fields = ['import_type', 'filename', 'metadata']
    
    def create(self, validated_data):
        validated_data['tenant'] = self.context['request'].user.tenant
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class StagingRecordSerializer(serializers.ModelSerializer):
    """Serializer for StagingRecord model"""
    
    has_errors = serializers.ReadOnlyField()
    net_amount = serializers.ReadOnlyField()
    import_filename = serializers.CharField(source='data_import.filename', read_only=True)
    
    class Meta:
        model = StagingRecord
        fields = [
            'id', 'data_import', 'import_filename', 'tenant', 'row_number',
            'raw_data', 'transaction_date', 'account_code', 'account_name',
            'debit_amount', 'credit_amount', 'description', 'reference',
            'tax_code', 'status', 'validation_errors',
            'validation_warnings', 'created_at',
            'updated_at', 'has_errors', 'net_amount'
        ]
        read_only_fields = [
            'id', 'tenant', 'validation_errors', 'validation_warnings',
            'created_at', 'updated_at'
        ]


class StagingRecordListSerializer(serializers.ModelSerializer):
    """Simplified serializer for listing staging records"""
    
    has_errors = serializers.ReadOnlyField()
    net_amount = serializers.ReadOnlyField()
    
    class Meta:
        model = StagingRecord
        fields = [
            'id', 'row_number', 'transaction_date', 'account_code',
            'account_name', 'debit_amount', 'credit_amount', 'description',
            'reference', 'tax_code', 'tax_amount', 'status', 'has_errors',
            'net_amount', 'created_at'
        ]


# OAuth Token Serializers
class OAuthTokenSerializer(serializers.ModelSerializer):
    """Serializer for OAuthToken model"""
    
    is_expired = serializers.ReadOnlyField()
    is_valid = serializers.ReadOnlyField()
    connector_name = serializers.CharField(source='connector.name', read_only=True)
    
    class Meta:
        model = OAuthToken
        fields = [
            'id', 'connector', 'connector_name', 'token_type', 'token_value',
            'refresh_token', 'id_token', 'expires_at', 'scope', 'usage_count',
            'last_used', 'is_active', 'created_at', 'updated_at',
            'is_expired', 'is_valid'
        ]
        read_only_fields = [
            'id', 'usage_count', 'last_used', 'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'token_value': {'write_only': True},
            'refresh_token': {'write_only': True},
            'id_token': {'write_only': True}
        }


class OAuthTokenCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating OAuth tokens"""
    
    class Meta:
        model = OAuthToken
        fields = [
            'connector', 'token_type', 'token_value', 'refresh_token',
            'id_token', 'expires_at', 'scope'
        ]
        extra_kwargs = {
            'token_value': {'write_only': True},
            'refresh_token': {'write_only': True},
            'id_token': {'write_only': True}
        }


# API Credential Serializers
class ApiCredentialSerializer(serializers.ModelSerializer):
    """Serializer for ApiCredential model"""
    
    masked_credentials = serializers.ReadOnlyField()
    connector_name = serializers.CharField(source='connector.name', read_only=True)
    
    class Meta:
        model = ApiCredential
        fields = [
            'id', 'connector', 'connector_name', 'credential_type', 'name',
            'client_id', 'client_secret', 'api_key', 'username', 'password',
            'bearer_token', 'oauth_urls', 'custom_headers', 'custom_params',
            'is_active', 'created_at', 'updated_at', 'masked_credentials'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {
            'client_secret': {'write_only': True},
            'api_key': {'write_only': True},
            'password': {'write_only': True},
            'bearer_token': {'write_only': True}
        }


class ApiCredentialCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating API credentials"""
    
    class Meta:
        model = ApiCredential
        fields = [
            'connector', 'credential_type', 'name', 'client_id', 'client_secret',
            'api_key', 'username', 'password', 'bearer_token', 'oauth_urls',
            'custom_headers', 'custom_params'
        ]
        extra_kwargs = {
            'client_secret': {'write_only': True},
            'api_key': {'write_only': True},
            'password': {'write_only': True},
            'bearer_token': {'write_only': True}
        }


# Data Sync Serializers
class DataSyncSerializer(serializers.ModelSerializer):
    """Serializer for DataSync model"""
    
    success_rate = serializers.ReadOnlyField()
    connector_name = serializers.CharField(source='connector.name', read_only=True)
    
    class Meta:
        model = DataSync
        fields = [
            'id', 'connector', 'connector_name', 'sync_type', 'status',
            'records_fetched', 'records_processed', 'records_created',
            'records_updated', 'records_failed', 'started_at', 'completed_at',
            'duration', 'error_message', 'sync_config', 'created_at',
            'updated_at', 'success_rate'
        ]
        read_only_fields = [
            'id', 'records_fetched', 'records_processed', 'records_created',
            'records_updated', 'records_failed', 'started_at', 'completed_at',
            'duration', 'error_message', 'created_at', 'updated_at'
        ]


class DataSyncCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating data sync sessions"""
    
    class Meta:
        model = DataSync
        fields = ['connector', 'sync_type', 'sync_config']
    
    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


# Import Preview Serializers
class ImportPreviewSerializer(serializers.Serializer):
    """Serializer for import preview data"""
    
    total_rows = serializers.IntegerField()
    preview_data = serializers.ListField(
        child=serializers.DictField()
    )
    detected_columns = serializers.ListField(
        child=serializers.CharField()
    )
    sample_errors = serializers.ListField(
        child=serializers.CharField()
    )
    estimated_processing_time = serializers.CharField()


class ImportValidationResultSerializer(serializers.Serializer):
    """Serializer for import validation results"""
    
    total_records = serializers.IntegerField()
    valid_records = serializers.IntegerField()
    invalid_records = serializers.IntegerField()
    validation_errors = serializers.ListField(
        child=serializers.DictField()
    )
    validation_warnings = serializers.ListField(
        child=serializers.DictField()
    )


class ImportNormalizationResultSerializer(serializers.Serializer):
    """Serializer for import normalization results"""
    
    total_records = serializers.IntegerField()
    normalized_records = serializers.IntegerField()
    normalization_notes = serializers.ListField(
        child=serializers.DictField()
    )
    schema_mapping = serializers.DictField()