"""
Smoke tests for deployment verification.

These tests verify that the deployed application is working correctly
and all critical endpoints are accessible.
"""

import pytest
import requests
import time
from django.test import TestCase
from django.core.management import call_command


class TestDeploymentSmokeTests:
    """Smoke tests for deployment verification."""
    
    def test_health_endpoint(self):
        """Test that health endpoint is accessible."""
        try:
            response = requests.get('http://localhost:8000/health/', timeout=10)
            assert response.status_code == 200
            assert 'status' in response.json()
        except requests.exceptions.RequestException as e:
            pytest.fail(f"Health endpoint not accessible: {e}")
    
    def test_api_health_endpoint(self):
        """Test that API health endpoint is accessible."""
        try:
            response = requests.get('http://localhost:8000/api/health/', timeout=10)
            assert response.status_code == 200
            assert response.json()['status'] == 'healthy'
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API health endpoint not accessible: {e}")
    
    def test_database_connectivity(self):
        """Test database connectivity."""
        try:
            from django.db import connection
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                assert result[0] == 1
        except Exception as e:
            pytest.fail(f"Database not accessible: {e}")
    
    def test_redis_connectivity(self):
        """Test Redis connectivity."""
        try:
            from django.core.cache import cache
            cache.set('smoke_test', 'test_value', 10)
            value = cache.get('smoke_test')
            assert value == 'test_value'
        except Exception as e:
            pytest.fail(f"Redis not accessible: {e}")
    
    def test_static_files_serving(self):
        """Test that static files are being served."""
        try:
            response = requests.get('http://localhost:8000/static/admin/css/base.css', timeout=10)
            # Should return 200 or 404 (if not found), but not 500
            assert response.status_code in [200, 404]
        except requests.exceptions.RequestException as e:
            pytest.fail(f"Static files not accessible: {e}")
    
    def test_admin_interface(self):
        """Test that Django admin interface is accessible."""
        try:
            response = requests.get('http://localhost:8000/admin/', timeout=10)
            # Should redirect to login page
            assert response.status_code in [200, 302]
        except requests.exceptions.RequestException as e:
            pytest.fail(f"Admin interface not accessible: {e}")
    
    def test_api_documentation(self):
        """Test that API documentation is accessible."""
        try:
            response = requests.get('http://localhost:8000/api/public/docs/', timeout=10)
            assert response.status_code == 200
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API documentation not accessible: {e}")
    
    def test_tenant_api_documentation(self):
        """Test that tenant API documentation is accessible."""
        try:
            response = requests.get('http://localhost:8000/api/tenant/docs/', timeout=10)
            assert response.status_code == 200
        except requests.exceptions.RequestException as e:
            pytest.fail(f"Tenant API documentation not accessible: {e}")


class TestCriticalEndpoints:
    """Test critical API endpoints."""
    
    def test_public_endpoints(self):
        """Test that public endpoints are accessible."""
        public_endpoints = [
            '/api/public/auth/login/',
            '/api/public/auth/register/',
            '/api/public/waitlist/',
        ]
        
        for endpoint in public_endpoints:
            try:
                response = requests.get(f'http://localhost:8000{endpoint}', timeout=10)
                # Should return 405 (Method Not Allowed) for GET, which is expected
                assert response.status_code in [200, 405]
            except requests.exceptions.RequestException as e:
                pytest.fail(f"Public endpoint {endpoint} not accessible: {e}")
    
    def test_authentication_flow(self):
        """Test basic authentication flow."""
        try:
            # Test registration endpoint
            registration_data = {
                'email': 'smoketest@example.com',
                'password': 'testpass123',
                'first_name': 'Smoke',
                'last_name': 'Test'
            }
            
            response = requests.post(
                'http://localhost:8000/api/public/auth/register/',
                json=registration_data,
                timeout=10
            )
            
            # Should succeed or return validation error (user might exist)
            assert response.status_code in [200, 201, 400]
            
        except requests.exceptions.RequestException as e:
            pytest.fail(f"Authentication flow failed: {e}")
    
    def test_cors_headers(self):
        """Test that CORS headers are present."""
        try:
            response = requests.options(
                'http://localhost:8000/api/public/auth/login/',
                headers={'Origin': 'http://localhost:3000'},
                timeout=10
            )
            
            # Should have CORS headers
            assert 'Access-Control-Allow-Origin' in response.headers
            assert 'Access-Control-Allow-Methods' in response.headers
            
        except requests.exceptions.RequestException as e:
            pytest.fail(f"CORS headers test failed: {e}")


class TestSystemComponents:
    """Test system components are working."""
    
    def test_celery_worker_status(self):
        """Test that Celery workers are running."""
        try:
            from celery import current_app
            inspect = current_app.control.inspect()
            stats = inspect.stats()
            
            # Should have at least one worker
            assert stats is not None
            assert len(stats) > 0
            
        except Exception as e:
            pytest.fail(f"Celery workers not accessible: {e}")
    
    def test_stripe_connectivity(self):
        """Test Stripe API connectivity."""
        try:
            import stripe
            # Test with fake key - should return authentication error, not connection error
            stripe.api_key = "sk_test_fake_key"
            stripe.Customer.list(limit=1)
        except stripe.error.AuthenticationError:
            # Expected - fake key should cause auth error, not connection error
            pass
        except Exception as e:
            pytest.fail(f"Stripe connectivity issue: {e}")
    
    def test_email_service(self):
        """Test email service configuration."""
        try:
            from django.core.mail import get_connection
            connection = get_connection()
            # Should be able to create connection without error
            assert connection is not None
        except Exception as e:
            pytest.fail(f"Email service configuration issue: {e}")


class TestDataIntegrity:
    """Test data integrity and migrations."""
    
    def test_database_migrations_applied(self):
        """Test that all database migrations are applied."""
        try:
            from django.core.management import call_command
            from io import StringIO
            
            out = StringIO()
            call_command('showmigrations', '--plan', stdout=out)
            output = out.getvalue()
            
            # Should not have unapplied migrations
            assert '[ ]' not in output
            
        except Exception as e:
            pytest.fail(f"Database migrations issue: {e}")
    
    def test_default_data_created(self):
        """Test that default data is created."""
        try:
            from admin_management.models import SubscriptionPlan
            
            # Should have at least one subscription plan
            plans = SubscriptionPlan.objects.all()
            assert plans.count() > 0
            
        except Exception as e:
            pytest.fail(f"Default data creation issue: {e}")


class TestPerformanceBaseline:
    """Test basic performance baseline."""
    
    def test_response_times(self):
        """Test that response times are within acceptable limits."""
        endpoints_to_test = [
            '/health/',
            '/api/health/',
            '/api/public/docs/',
        ]
        
        for endpoint in endpoints_to_test:
            start_time = time.time()
            try:
                response = requests.get(f'http://localhost:8000{endpoint}', timeout=5)
                end_time = time.time()
                response_time = end_time - start_time
                
                # Response time should be less than 2 seconds
                assert response_time < 2.0
                assert response.status_code in [200, 404, 405]
                
            except requests.exceptions.RequestException as e:
                pytest.fail(f"Endpoint {endpoint} performance issue: {e}")
    
    def test_concurrent_requests(self):
        """Test handling of concurrent requests."""
        import concurrent.futures
        
        def make_request():
            try:
                response = requests.get('http://localhost:8000/health/', timeout=5)
                return response.status_code
            except:
                return 500
        
        # Make 10 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(10)]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
        
        # At least 80% should succeed
        success_rate = sum(1 for r in results if r == 200) / len(results)
        assert success_rate >= 0.8


def run_smoke_tests():
    """Run all smoke tests."""
    test_classes = [
        TestDeploymentSmokeTests,
        TestCriticalEndpoints,
        TestSystemComponents,
        TestDataIntegrity,
        TestPerformanceBaseline,
    ]
    
    total_tests = 0
    passed_tests = 0
    
    for test_class in test_classes:
        instance = test_class()
        methods = [method for method in dir(instance) if method.startswith('test_')]
        
        for method_name in methods:
            total_tests += 1
            try:
                method = getattr(instance, method_name)
                method()
                passed_tests += 1
                print(f"✅ {test_class.__name__}.{method_name}")
            except Exception as e:
                print(f"❌ {test_class.__name__}.{method_name}: {e}")
    
    print(f"\nSmoke tests completed: {passed_tests}/{total_tests} passed")
    
    if passed_tests == total_tests:
        print("🎉 All smoke tests passed!")
        return True
    else:
        print("⚠️  Some smoke tests failed!")
        return False


if __name__ == '__main__':
    success = run_smoke_tests()
    exit(0 if success else 1)
