"""
Database sharding configuration for horizontal scaling
"""
from django.conf import settings
from django.db import connections
from django.db.models import Model
from django.db.models.query import QuerySet
from django.utils import timezone
import hashlib
import logging

logger = logging.getLogger(__name__)


class ShardRouter:
    """
    Database router for tenant-based sharding
    """
    
    def __init__(self):
        self.shard_databases = getattr(settings, 'SHARD_DATABASES', [])
        self.default_database = settings.DATABASES['default']['NAME']
    
    def get_shard_for_tenant(self, tenant_id):
        """
        Determine which shard a tenant should use based on tenant ID
        """
        if not self.shard_databases:
            return 'default'
        
        # Use consistent hashing to determine shard
        hash_value = int(hashlib.md5(str(tenant_id).encode()).hexdigest(), 16)
        shard_index = hash_value % len(self.shard_databases)
        return self.shard_databases[shard_index]
    
    def db_for_read(self, model, **hints):
        """
        Determine which database to read from
        """
        if hasattr(model, '_tenant_id'):
            return self.get_shard_for_tenant(model._tenant_id)
        
        if 'instance' in hints and hasattr(hints['instance'], 'tenant_id'):
            return self.get_shard_for_tenant(hints['instance'].tenant_id)
        
        return 'default'
    
    def db_for_write(self, model, **hints):
        """
        Determine which database to write to
        """
        if hasattr(model, '_tenant_id'):
            return self.get_shard_for_tenant(model._tenant_id)
        
        if 'instance' in hints and hasattr(hints['instance'], 'tenant_id'):
            return self.get_shard_for_tenant(hints['instance'].tenant_id)
        
        return 'default'
    
    def allow_relation(self, obj1, obj2, **hints):
        """
        Allow relations between objects in the same shard
        """
        if hasattr(obj1, 'tenant_id') and hasattr(obj2, 'tenant_id'):
            return obj1.tenant_id == obj2.tenant_id
        return True
    
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Allow migrations on all databases
        """
        return True


class ShardedQuerySet(QuerySet):
    """
    QuerySet that handles sharding automatically
    """
    
    def __init__(self, model=None, query=None, using=None, hints=None):
        super().__init__(model, query, using, hints)
        self._shard_hint = None
    
    def using_shard(self, shard_name):
        """
        Specify which shard to use for this query
        """
        self._shard_hint = shard_name
        return self
    
    def _clone(self):
        clone = super()._clone()
        clone._shard_hint = self._shard_hint
        return clone
    
    def _get_db(self):
        """
        Get the database to use for this query
        """
        if self._shard_hint:
            return self._shard_hint
        
        # Try to determine shard from model
        if hasattr(self.model, '_tenant_id'):
            router = ShardRouter()
            return router.get_shard_for_tenant(self.model._tenant_id)
        
        return super()._get_db()


class ShardedModel(Model):
    """
    Base model class for sharded models
    """
    
    class Meta:
        abstract = True
    
    def save(self, using=None, **kwargs):
        """
        Save to the appropriate shard
        """
        if using is None and hasattr(self, 'tenant_id'):
            router = ShardRouter()
            using = router.get_shard_for_tenant(self.tenant_id)
        
        return super().save(using=using, **kwargs)
    
    def delete(self, using=None, **kwargs):
        """
        Delete from the appropriate shard
        """
        if using is None and hasattr(self, 'tenant_id'):
            router = ShardRouter()
            using = router.get_shard_for_tenant(self.tenant_id)
        
        return super().delete(using=using, **kwargs)


class ShardManager:
    """
    Manager for handling shard operations
    """
    
    def __init__(self):
        self.router = ShardRouter()
    
    def create_tenant_shard(self, tenant_id, tenant_name):
        """
        Create a new shard for a tenant
        """
        shard_name = f"shard_{tenant_id}"
        
        # Create database
        self._create_database(shard_name)
        
        # Run migrations
        self._run_migrations(shard_name)
        
        # Update tenant record
        self._update_tenant_shard(tenant_id, shard_name)
        
        logger.info(f"Created shard {shard_name} for tenant {tenant_id}")
    
    def _create_database(self, shard_name):
        """
        Create a new database for the shard
        """
        # This would typically involve:
        # 1. Creating a new database
        # 2. Setting up replication
        # 3. Configuring connection pooling
        pass
    
    def _run_migrations(self, shard_name):
        """
        Run migrations on the new shard
        """
        # This would run Django migrations on the new shard
        pass
    
    def _update_tenant_shard(self, tenant_id, shard_name):
        """
        Update tenant record with shard information
        """
        # Update tenant model with shard information
        pass
    
    def get_tenant_shard(self, tenant_id):
        """
        Get the shard name for a tenant
        """
        return self.router.get_shard_for_tenant(tenant_id)
    
    def migrate_tenant_data(self, tenant_id, from_shard, to_shard):
        """
        Migrate tenant data from one shard to another
        """
        # This would involve:
        # 1. Copying data from source to destination
        # 2. Verifying data integrity
        # 3. Updating routing information
        # 4. Cleaning up old shard
        pass


class ShardHealthCheck:
    """
    Health check for shard databases
    """
    
    def __init__(self):
        self.router = ShardRouter()
    
    def check_shard_health(self, shard_name):
        """
        Check if a shard is healthy
        """
        try:
            connection = connections[shard_name]
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                return True
        except Exception as e:
            logger.error(f"Shard {shard_name} health check failed: {e}")
            return False
    
    def check_all_shards(self):
        """
        Check health of all shards
        """
        shard_status = {}
        
        # Check default database
        shard_status['default'] = self.check_shard_health('default')
        
        # Check shard databases
        for shard in self.router.shard_databases:
            shard_status[shard] = self.check_shard_health(shard)
        
        return shard_status
    
    def get_unhealthy_shards(self):
        """
        Get list of unhealthy shards
        """
        status = self.check_all_shards()
        return [shard for shard, healthy in status.items() if not healthy]


# Shard configuration
SHARD_CONFIG = {
    'databases': [
        'shard_1',
        'shard_2', 
        'shard_3',
        'shard_4',
    ],
    'replication': {
        'enabled': True,
        'replica_count': 2,
    },
    'load_balancing': {
        'strategy': 'round_robin',  # or 'least_connections', 'weighted'
        'weights': {
            'shard_1': 1.0,
            'shard_2': 1.0,
            'shard_3': 1.0,
            'shard_4': 1.0,
        }
    },
    'monitoring': {
        'enabled': True,
        'metrics_interval': 60,  # seconds
        'alert_thresholds': {
            'connection_pool_exhaustion': 0.8,
            'query_timeout': 5.0,  # seconds
            'replication_lag': 10.0,  # seconds
        }
    }
}
