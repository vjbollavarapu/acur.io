"""
Load and performance tests for the Acurio platform.

These tests ensure the system can handle expected load and performs
within acceptable parameters.
"""

import pytest
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from django.test import TestCase
from django.core.management import call_command
from django.db import transaction

from users.models import User
from tenants.models import Tenant
from integrations.models import ImportSession, DataImport
from reconciliation.models import Transaction, ReconciliationSession
from compliance.models import ComplianceRule, ComplianceCheck


@pytest.mark.load
@pytest.mark.slow
class TestDatabasePerformance:
    """Test database performance under load."""
    
    def test_bulk_user_creation(self, tenant, db):
        """Test bulk user creation performance."""
        start_time = time.time()
        
        users = []
        for i in range(1000):
            users.append(User(
                email=f'user{i}@example.com',
                first_name=f'User{i}',
                last_name='Test',
                tenant=tenant
            ))
        
        User.objects.bulk_create(users)
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should create 1000 users in less than 5 seconds
        assert duration < 5.0
        assert User.objects.count() >= 1000
    
    def test_bulk_transaction_creation(self, tenant, db):
        """Test bulk transaction creation performance."""
        start_time = time.time()
        
        transactions = []
        for i in range(5000):
            transactions.append(Transaction(
                tenant=tenant,
                date='2024-01-01',
                description=f'Transaction {i}',
                amount=100.00,
                reference=f'TXN{i}',
                source='system'
            ))
        
        Transaction.objects.bulk_create(transactions)
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should create 5000 transactions in less than 10 seconds
        assert duration < 10.0
        assert Transaction.objects.count() >= 5000
    
    def test_complex_query_performance(self, tenant, db):
        """Test complex query performance."""
        # Create test data
        users = []
        for i in range(100):
            users.append(User(
                email=f'user{i}@example.com',
                first_name=f'User{i}',
                last_name='Test',
                tenant=tenant
            ))
        User.objects.bulk_create(users)
        
        transactions = []
        for i in range(1000):
            transactions.append(Transaction(
                tenant=tenant,
                date='2024-01-01',
                description=f'Transaction {i}',
                amount=100.00,
                reference=f'TXN{i}',
                source='system'
            ))
        Transaction.objects.bulk_create(transactions)
        
        # Test complex query performance
        start_time = time.time()
        
        # Complex query with joins and aggregations
        result = Transaction.objects.filter(
            tenant=tenant,
            date__gte='2024-01-01',
            amount__gt=50
        ).select_related('tenant').aggregate(
            total_amount=models.Sum('amount'),
            count=models.Count('id'),
            avg_amount=models.Avg('amount')
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should execute complex query in less than 1 second
        assert duration < 1.0
        assert result['count'] == 1000


@pytest.mark.load
@pytest.mark.slow
class TestConcurrentOperations:
    """Test concurrent operations performance."""
    
    def test_concurrent_data_imports(self, tenant, user, db):
        """Test concurrent data import operations."""
        def create_import_session(session_id):
            return ImportSession.objects.create(
                tenant=tenant,
                created_by=user,
                import_type='csv',
                status='processing'
            )
        
        start_time = time.time()
        
        # Run 10 concurrent import sessions
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(create_import_session, i) for i in range(10)]
            results = [future.result() for future in as_completed(futures)]
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should handle 10 concurrent operations in reasonable time
        assert duration < 5.0
        assert len(results) == 10
        assert ImportSession.objects.filter(tenant=tenant).count() == 10
    
    def test_concurrent_reconciliation_runs(self, tenant, user, db):
        """Test concurrent reconciliation runs."""
        # Create test transactions
        transactions = []
        for i in range(100):
            transactions.append(Transaction(
                tenant=tenant,
                date='2024-01-01',
                description=f'Transaction {i}',
                amount=100.00,
                reference=f'TXN{i}',
                source='system'
            ))
        Transaction.objects.bulk_create(transactions)
        
        def create_reconciliation_session(session_id):
            return ReconciliationSession.objects.create(
                tenant=tenant,
                created_by=user,
                status='processing'
            )
        
        start_time = time.time()
        
        # Run 5 concurrent reconciliation sessions
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(create_reconciliation_session, i) for i in range(5)]
            results = [future.result() for future in as_completed(futures)]
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should handle concurrent reconciliation operations
        assert duration < 10.0
        assert len(results) == 5
    
    def test_concurrent_compliance_checks(self, tenant, db):
        """Test concurrent compliance checks."""
        # Create test rules
        rules = []
        for i in range(10):
            rules.append(ComplianceRule(
                tenant=tenant,
                name=f'Rule {i}',
                condition='amount > 100',
                action='flag',
                severity='warning'
            ))
        ComplianceRule.objects.bulk_create(rules)
        
        def create_compliance_check(check_id):
            return ComplianceCheck.objects.create(
                tenant=tenant,
                rule=rules[check_id % len(rules)],
                transaction_data={'amount': 150},
                status='pending'
            )
        
        start_time = time.time()
        
        # Run 20 concurrent compliance checks
        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = [executor.submit(create_compliance_check, i) for i in range(20)]
            results = [future.result() for future in as_completed(futures)]
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should handle concurrent compliance checks
        assert duration < 5.0
        assert len(results) == 20


@pytest.mark.load
@pytest.mark.slow
class TestMemoryUsage:
    """Test memory usage under load."""
    
    def test_large_dataset_handling(self, tenant, db):
        """Test handling of large datasets."""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Create large dataset
        transactions = []
        for i in range(10000):
            transactions.append(Transaction(
                tenant=tenant,
                date='2024-01-01',
                description=f'Transaction {i}',
                amount=100.00,
                reference=f'TXN{i}',
                source='system'
            ))
        
        Transaction.objects.bulk_create(transactions)
        
        peak_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = peak_memory - initial_memory
        
        # Memory increase should be reasonable (less than 100MB)
        assert memory_increase < 100.0
    
    def test_memory_cleanup(self, tenant, db):
        """Test memory cleanup after large operations."""
        import psutil
        import os
        import gc
        
        process = psutil.Process(os.getpid())
        
        # Create and delete large dataset
        transactions = []
        for i in range(5000):
            transactions.append(Transaction(
                tenant=tenant,
                date='2024-01-01',
                description=f'Transaction {i}',
                amount=100.00,
                reference=f'TXN{i}',
                source='system'
            ))
        
        Transaction.objects.bulk_create(transactions)
        
        # Delete all transactions
        Transaction.objects.filter(tenant=tenant).delete()
        
        # Force garbage collection
        gc.collect()
        
        # Memory should be cleaned up
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Should not have excessive memory usage
        assert final_memory < 200.0


@pytest.mark.load
@pytest.mark.slow
class TestAPIResponseTimes:
    """Test API response times under load."""
    
    def test_dashboard_api_response_time(self, authenticated_client, db):
        """Test dashboard API response time."""
        response_times = []
        
        for _ in range(10):
            start_time = time.time()
            response = authenticated_client.get('/api/tenant/dashboard/stats/')
            end_time = time.time()
            
            response_times.append(end_time - start_time)
            assert response.status_code == 200
        
        avg_response_time = statistics.mean(response_times)
        max_response_time = max(response_times)
        
        # Average response time should be less than 500ms
        assert avg_response_time < 0.5
        # Max response time should be less than 1 second
        assert max_response_time < 1.0
    
    def test_tenant_list_api_response_time(self, authenticated_client, tenant, db):
        """Test tenant list API response time."""
        response_times = []
        
        for _ in range(10):
            start_time = time.time()
            response = authenticated_client.get('/api/tenant/tenants/')
            end_time = time.time()
            
            response_times.append(end_time - start_time)
            assert response.status_code == 200
        
        avg_response_time = statistics.mean(response_times)
        max_response_time = max(response_times)
        
        # Average response time should be less than 300ms
        assert avg_response_time < 0.3
        # Max response time should be less than 500ms
        assert max_response_time < 0.5
    
    def test_data_import_api_response_time(self, authenticated_client, tenant, db):
        """Test data import API response time."""
        csv_data = """Date,Description,Amount,Account,Category
2024-01-01,Test Transaction,100.00,Checking,Income"""
        
        response_times = []
        
        for i in range(5):
            csv_file = SimpleUploadedFile(
                f"test{i}.csv",
                csv_data.encode('utf-8'),
                content_type="text/csv"
            )
            
            start_time = time.time()
            response = authenticated_client.post(
                '/api/tenant/integrations/import/csv/',
                {'file': csv_file},
                format='multipart'
            )
            end_time = time.time()
            
            response_times.append(end_time - start_time)
            assert response.status_code in [200, 201]
        
        avg_response_time = statistics.mean(response_times)
        max_response_time = max(response_times)
        
        # Average response time should be less than 2 seconds
        assert avg_response_time < 2.0
        # Max response time should be less than 5 seconds
        assert max_response_time < 5.0


@pytest.mark.load
@pytest.mark.slow
class TestSystemLimits:
    """Test system limits and boundaries."""
    
    def test_max_concurrent_users(self, db):
        """Test maximum concurrent users."""
        # This test would simulate many concurrent users
        # In a real scenario, this would use load testing tools
        
        def simulate_user():
            client = APIClient()
            # Simulate user login and basic operations
            response = client.post('/api/public/auth/login/', {
                'email': 'test@example.com',
                'password': 'testpass123'
            })
            return response.status_code
        
        # Test with 50 concurrent users
        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = [executor.submit(simulate_user) for _ in range(50)]
            results = [future.result() for future in as_completed(futures)]
        
        # Most requests should succeed (allow for some failures due to test environment)
        success_rate = sum(1 for r in results if r == 200) / len(results)
        assert success_rate > 0.8  # 80% success rate
    
    def test_database_connection_pool(self, tenant, db):
        """Test database connection pool limits."""
        def create_tenant_operation(operation_id):
            try:
                with transaction.atomic():
                    tenant.name = f'Updated Tenant {operation_id}'
                    tenant.save()
                    return True
            except Exception:
                return False
        
        # Test with 100 concurrent database operations
        with ThreadPoolExecutor(max_workers=100) as executor:
            futures = [executor.submit(create_tenant_operation, i) for i in range(100)]
            results = [future.result() for future in as_completed(futures)]
        
        # Most operations should succeed
        success_rate = sum(1 for r in results if r) / len(results)
        assert success_rate > 0.9  # 90% success rate
    
    def test_file_upload_limits(self, authenticated_client, tenant, db):
        """Test file upload size limits."""
        # Test with large file (should be rejected)
        large_data = 'x' * (10 * 1024 * 1024)  # 10MB
        large_file = SimpleUploadedFile(
            "large.csv",
            large_data.encode('utf-8'),
            content_type="text/csv"
        )
        
        response = authenticated_client.post(
            '/api/tenant/integrations/import/csv/',
            {'file': large_file},
            format='multipart'
        )
        
        # Should reject large file
        assert response.status_code == 413  # Payload Too Large


@pytest.mark.load
@pytest.mark.slow
class TestStressScenarios:
    """Test stress scenarios and edge cases."""
    
    def test_rapid_api_calls(self, authenticated_client, db):
        """Test rapid API calls."""
        response_times = []
        errors = 0
        
        # Make 100 rapid API calls
        for _ in range(100):
            start_time = time.time()
            response = authenticated_client.get('/api/tenant/tenants/')
            end_time = time.time()
            
            response_times.append(end_time - start_time)
            if response.status_code != 200:
                errors += 1
        
        avg_response_time = statistics.mean(response_times)
        
        # Should handle rapid calls without degradation
        assert avg_response_time < 1.0  # Less than 1 second average
        assert errors < 10  # Less than 10% error rate
    
    def test_memory_stress(self, tenant, db):
        """Test system under memory stress."""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Create many objects to stress memory
        for batch in range(10):
            transactions = []
            for i in range(1000):
                transactions.append(Transaction(
                    tenant=tenant,
                    date='2024-01-01',
                    description=f'Stress Transaction {batch}-{i}',
                    amount=100.00,
                    reference=f'STRESS{batch}-{i}',
                    source='system'
                ))
            
            Transaction.objects.bulk_create(transactions)
            
            # Check memory usage
            current_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_increase = current_memory - initial_memory
            
            # Memory should not grow excessively
            assert memory_increase < 200.0  # Less than 200MB increase
        
        # Clean up
        Transaction.objects.filter(tenant=tenant).delete()
    
    def test_database_stress(self, tenant, db):
        """Test database under stress."""
        # Create many concurrent transactions
        def stress_database_operation(operation_id):
            try:
                with transaction.atomic():
                    # Complex query to stress database
                    Transaction.objects.filter(
                        tenant=tenant,
                        amount__gt=50
                    ).aggregate(
                        total=models.Sum('amount'),
                        count=models.Count('id')
                    )
                    return True
            except Exception:
                return False
        
        # Run 50 concurrent database stress operations
        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = [executor.submit(stress_database_operation, i) for i in range(50)]
            results = [future.result() for future in as_completed(futures)]
        
        # Most operations should succeed
        success_rate = sum(1 for r in results if r) / len(results)
        assert success_rate > 0.8  # 80% success rate
