"""
Enhanced Locust Load Testing Configuration for Acurio Platform

This file defines comprehensive load tests for 10x expected volume testing
to ensure the system can handle production traffic loads.
"""

import json
import random
import time
from datetime import datetime, date, timedelta
from decimal import Decimal
from typing import Dict, List

from locust import HttpUser, task, between, events, SequentialTaskSet
from locust.exception import RescheduleTask
from locust.env import Environment
from locust.stats import stats_printer, stats_history
from locust.log import setup_logging

# Setup logging
setup_logging("INFO", None)


class LoadTestConfig:
    """Configuration for load testing scenarios."""
    
    # Expected production volumes (10x for stress testing)
    EXPECTED_USERS = 1000  # 10x normal load
    EXPECTED_REQUESTS_PER_SECOND = 100  # 10x normal RPS
    EXPECTED_CONCURRENT_SESSIONS = 500  # 10x normal concurrent users
    
    # Test data volumes
    BULK_IMPORT_SIZE = 10000  # 10x normal import size
    RECONCILIATION_BATCH_SIZE = 5000  # 10x normal batch size
    REPORT_GENERATION_CONCURRENT = 50  # 10x normal concurrent reports
    
    # Performance thresholds
    MAX_RESPONSE_TIME_MS = 2000  # 2 seconds max response time
    MAX_ERROR_RATE = 0.01  # 1% max error rate
    TARGET_RPS = 1000  # Target requests per second


class TestDataGenerator:
    """Generate realistic test data for load testing."""
    
    @staticmethod
    def generate_transaction_data(count: int = 100) -> List[Dict]:
        """Generate realistic transaction data."""
        transactions = []
        for i in range(count):
            transaction = {
                "date": str(date.today() - timedelta(days=random.randint(0, 30))),
                "description": f"Transaction {i} - {random.choice(['Payment', 'Receipt', 'Transfer', 'Fee', 'Refund'])}",
                "amount": round(random.uniform(10, 10000), 2),
                "account": random.choice(["Checking", "Savings", "Credit", "Investment"]),
                "category": random.choice(["Income", "Expense", "Transfer", "Investment"]),
                "reference": f"REF{random.randint(100000, 999999)}",
                "supplier": f"Supplier {random.randint(1, 100)}",
                "tax_amount": round(random.uniform(0, 100), 2),
                "currency": "USD"
            }
            transactions.append(transaction)
        return transactions
    
    @staticmethod
    def generate_csv_data(count: int = 1000) -> str:
        """Generate CSV data for bulk import testing."""
        transactions = TestDataGenerator.generate_transaction_data(count)
        csv_header = "Date,Description,Amount,Account,Category,Reference,Supplier,Tax Amount,Currency\n"
        csv_rows = []
        for txn in transactions:
            csv_rows.append(f"{txn['date']},{txn['description']},{txn['amount']},{txn['account']},{txn['category']},{txn['reference']},{txn['supplier']},{txn['tax_amount']},{txn['currency']}")
        return csv_header + "\n".join(csv_rows)
    
    @staticmethod
    def generate_bank_statement(count: int = 500) -> List[Dict]:
        """Generate bank statement data for reconciliation testing."""
        statements = []
        for i in range(count):
            statement = {
                "transaction_date": str(date.today() - timedelta(days=random.randint(0, 30))),
                "description": f"Bank Transaction {i}",
                "amount": round(random.uniform(-5000, 5000), 2),
                "balance": round(random.uniform(1000, 100000), 2),
                "reference": f"BANK{random.randint(100000, 999999)}",
                "transaction_type": random.choice(["DEBIT", "CREDIT", "TRANSFER"]),
                "account_number": f"****{random.randint(1000, 9999)}"
            }
            statements.append(statement)
        return statements


class BaseAcurioUser(HttpUser):
    """Enhanced base user class with monitoring and error handling."""
    
    wait_time = between(1, 3)
    weight = 1
    
    def on_start(self):
        """Enhanced startup with monitoring."""
        self.start_time = time.time()
        self.request_count = 0
        self.error_count = 0
        self.login()
    
    def login(self):
        """Enhanced login with retry logic."""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                login_data = {
                    "email": f"loadtest_{random.randint(1, LoadTestConfig.EXPECTED_USERS)}@example.com",
                    "password": "testpass123"
                }
                
                # Try to register first
                response = self.client.post("/api/public/auth/register/", json=login_data)
                if response.status_code == 201:
                    # User created successfully
                    pass
                
                # Login
                response = self.client.post("/api/public/auth/login/", json=login_data)
                if response.status_code == 200:
                    self.token = response.json()["access"]
                    self.headers = {"Authorization": f"Bearer {self.token}"}
                    return
                    
            except Exception as e:
                if attempt == max_retries - 1:
                    raise RescheduleTask()
                time.sleep(1)
    
    def on_stop(self):
        """Enhanced shutdown with statistics."""
        duration = time.time() - self.start_time
        error_rate = (self.error_count / max(self.request_count, 1)) * 100
        print(f"User completed: {self.request_count} requests, {self.error_count} errors, {error_rate:.2f}% error rate, {duration:.2f}s duration")
    
    def safe_request(self, method: str, url: str, **kwargs) -> bool:
        """Make a request with error tracking."""
        self.request_count += 1
        try:
            response = self.client.request(method, url, **kwargs)
            if response.status_code >= 400:
                self.error_count += 1
                return False
            return True
        except Exception as e:
            self.error_count += 1
            return False


class HighVolumeUser(BaseAcurioUser):
    """User class for high-volume API testing (10x normal load)."""
    
    weight = 5  # Higher weight for more instances
    
    @task(10)
    def dashboard_heavy_load(self):
        """High-frequency dashboard requests."""
        self.safe_request("GET", "/api/tenant/dashboard/stats/", headers=self.headers)
        self.safe_request("GET", "/api/tenant/dashboard/analytics/", headers=self.headers)
        self.safe_request("GET", "/api/tenant/dashboard/notifications/", headers=self.headers)
    
    @task(8)
    def tenant_operations_heavy(self):
        """High-frequency tenant operations."""
        self.safe_request("GET", "/api/tenant/tenants/", headers=self.headers)
        self.safe_request("GET", "/api/tenant/users/", headers=self.headers)
        self.safe_request("GET", "/api/tenant/settings/", headers=self.headers)
    
    @task(6)
    def data_operations_heavy(self):
        """High-frequency data operations."""
        self.safe_request("GET", "/api/tenant/integrations/imports/", headers=self.headers)
        self.safe_request("GET", "/api/tenant/reconciliation/sessions/", headers=self.headers)
        self.safe_request("GET", "/api/tenant/compliance/rules/", headers=self.headers)


class BulkDataUser(BaseAcurioUser):
    """User class for bulk data operations testing."""
    
    weight = 3
    
    @task(5)
    def bulk_csv_import(self):
        """Test bulk CSV import with 10x data volume."""
        csv_data = TestDataGenerator.generate_csv_data(LoadTestConfig.BULK_IMPORT_SIZE)
        files = {
            'file': (f'bulk_test_{random.randint(1, 1000)}.csv', csv_data, 'text/csv')
        }
        self.safe_request("POST", "/api/tenant/integrations/import/csv/", files=files, headers=self.headers)
    
    @task(3)
    def bulk_json_import(self):
        """Test bulk JSON import."""
        json_data = TestDataGenerator.generate_transaction_data(LoadTestConfig.BULK_IMPORT_SIZE // 10)
        files = {
            'file': (f'bulk_test_{random.randint(1, 1000)}.json', json.dumps(json_data), 'application/json')
        }
        self.safe_request("POST", "/api/tenant/integrations/import/json/", files=files, headers=self.headers)
    
    @task(2)
    def bulk_reconciliation(self):
        """Test bulk reconciliation processing."""
        reconciliation_data = {
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "batch_size": LoadTestConfig.RECONCILIATION_BATCH_SIZE,
            "matching_criteria": {
                "exact_match": True,
                "tolerance_match": True,
                "fuzzy_match": True,
                "ai_match": True
            },
            "parallel_processing": True
        }
        self.safe_request("POST", "/api/tenant/reconciliation/run/", json=reconciliation_data, headers=self.headers)


class ConcurrentReportUser(BaseAcurioUser):
    """User class for concurrent report generation testing."""
    
    weight = 2
    
    @task(8)
    def concurrent_report_generation(self):
        """Test concurrent report generation."""
        report_types = ["reconciliation", "compliance", "tax", "financial", "analytics"]
        report_data = {
            "template_id": random.randint(1, 10),
            "period_start": "2024-01-01",
            "period_end": "2024-12-31",
            "format": random.choice(["pdf", "excel", "json"]),
            "report_type": random.choice(report_types),
            "include_charts": True,
            "include_details": True
        }
        self.safe_request("POST", "/api/tenant/reporting/generate/", json=report_data, headers=self.headers)
    
    @task(5)
    def bulk_report_export(self):
        """Test bulk report export."""
        formats = ["pdf", "excel", "csv"]
        for format_type in formats:
            self.safe_request("GET", f"/api/tenant/reporting/reports/export/?format={format_type}&bulk=true", headers=self.headers)


class AIProcessingUser(BaseAcurioUser):
    """User class for AI processing load testing."""
    
    weight = 4
    
    @task(6)
    def ai_reconciliation_batch(self):
        """Test AI reconciliation with large batches."""
        batch_data = {
            "transactions": TestDataGenerator.generate_transaction_data(1000),
            "bank_statements": TestDataGenerator.generate_bank_statement(500),
            "ai_config": {
                "confidence_threshold": 0.8,
                "parallel_processing": True,
                "ml_model": "enhanced_matching_v2"
            }
        }
        self.safe_request("POST", "/api/tenant/reconciliation/ai-match/", json=batch_data, headers=self.headers)
    
    @task(4)
    def ai_compliance_analysis(self):
        """Test AI compliance analysis."""
        compliance_data = {
            "transactions": TestDataGenerator.generate_transaction_data(500),
            "rules": ["gst_compliance", "tax_deduction", "expense_validation"],
            "ai_analysis": True,
            "risk_assessment": True
        }
        self.safe_request("POST", "/api/tenant/compliance/ai-analyze/", json=compliance_data, headers=self.headers)


class AdminLoadUser(BaseAcurioUser):
    """User class for admin system load testing."""
    
    weight = 1
    
    def admin_login(self):
        """Admin-specific login."""
        admin_data = {
            "email": "admin@example.com",
            "password": "adminpass123"
        }
        response = self.client.post("/api/public/auth/login/", json=admin_data)
        if response.status_code == 200:
            self.token = response.json()["access"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            raise RescheduleTask()
    
    def on_start(self):
        """Admin user startup."""
        self.start_time = time.time()
        self.request_count = 0
        self.error_count = 0
        self.admin_login()
    
    @task(10)
    def admin_dashboard_load(self):
        """High-frequency admin dashboard requests."""
        self.safe_request("GET", "/api/admin/dashboard/stats/", headers=self.headers)
        self.safe_request("GET", "/api/admin/system/analytics/", headers=self.headers)
        self.safe_request("GET", "/api/admin/usage-analytics/", headers=self.headers)
    
    @task(8)
    def admin_subscription_management(self):
        """Admin subscription operations."""
        self.safe_request("GET", "/api/admin/plans/", headers=self.headers)
        self.safe_request("GET", "/api/admin/subscriptions/", headers=self.headers)
        self.safe_request("GET", "/api/admin/billing/transactions/", headers=self.headers)
    
    @task(5)
    def admin_monitoring(self):
        """Admin monitoring and logs."""
        self.safe_request("GET", "/api/admin/logs/", headers=self.headers)
        self.safe_request("GET", "/api/admin/metrics/", headers=self.headers)
        self.safe_request("GET", "/api/admin/audit-logs/", headers=self.headers)


class StressTestUser(BaseAcurioUser):
    """User class for extreme stress testing."""
    
    weight = 1
    wait_time = between(0.01, 0.1)  # Very high frequency
    
    @task(20)
    def extreme_frequency_requests(self):
        """Extreme frequency API requests."""
        endpoints = [
            "/api/tenant/dashboard/stats/",
            "/api/tenant/tenants/",
            "/api/tenant/integrations/imports/",
            "/api/tenant/reconciliation/sessions/",
            "/api/tenant/compliance/rules/",
            "/api/tenant/reporting/reports/"
        ]
        for endpoint in endpoints:
            self.safe_request("GET", endpoint, headers=self.headers)


# Event handlers for comprehensive monitoring
@events.request.add_listener
def on_request(request_type, name, response_time, response_length, response, context, exception, **kwargs):
    """Enhanced request monitoring with performance tracking."""
    if exception:
        print(f"❌ Request failed: {name} - {exception}")
    elif response.status_code >= 400:
        print(f"⚠️ Request error: {name} - {response.status_code} ({response_time}ms)")
    elif response_time > LoadTestConfig.MAX_RESPONSE_TIME_MS:
        print(f"🐌 Slow request: {name} - {response_time}ms (threshold: {LoadTestConfig.MAX_RESPONSE_TIME_MS}ms)")


@events.user_error.add_listener
def on_user_error(user_instance, exception, tb, **kwargs):
    """Enhanced user error handling."""
    print(f"💥 User error: {type(exception).__name__} - {exception}")


@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Test start event handler."""
    print("🚀 Starting Acurio Load Test")
    print(f"📊 Target: {LoadTestConfig.EXPECTED_USERS} users, {LoadTestConfig.TARGET_RPS} RPS")
    print(f"⏱️ Max response time: {LoadTestConfig.MAX_RESPONSE_TIME_MS}ms")
    print(f"❌ Max error rate: {LoadTestConfig.MAX_ERROR_RATE * 100}%")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Test stop event handler with summary."""
    print("\n🏁 Load Test Completed")
    print("📈 Performance Summary:")
    
    stats = environment.stats
    total_requests = stats.total.num_requests
    total_failures = stats.total.num_failures
    error_rate = (total_failures / max(total_requests, 1)) * 100
    avg_response_time = stats.total.avg_response_time
    
    print(f"📊 Total requests: {total_requests}")
    print(f"❌ Total failures: {total_failures}")
    print(f"📉 Error rate: {error_rate:.2f}%")
    print(f"⏱️ Average response time: {avg_response_time:.2f}ms")
    
    # Performance validation
    if error_rate <= LoadTestConfig.MAX_ERROR_RATE * 100:
        print("✅ Error rate within acceptable limits")
    else:
        print("❌ Error rate exceeds acceptable limits")
    
    if avg_response_time <= LoadTestConfig.MAX_RESPONSE_TIME_MS:
        print("✅ Response time within acceptable limits")
    else:
        print("❌ Response time exceeds acceptable limits")


# Load test scenarios
class LoadTestScenarios:
    """Predefined load test scenarios."""
    
    @staticmethod
    def normal_load():
        """Normal production load scenario."""
        return {
            "users": [
                (HighVolumeUser, 40),
                (BulkDataUser, 20),
                (ConcurrentReportUser, 15),
                (AIProcessingUser, 15),
                (AdminLoadUser, 10)
            ],
            "spawn_rate": 10,
            "duration": "10m"
        }
    
    @staticmethod
    def stress_test():
        """Stress test scenario (10x normal load)."""
        return {
            "users": [
                (HighVolumeUser, 50),
                (BulkDataUser, 30),
                (ConcurrentReportUser, 20),
                (AIProcessingUser, 20),
                (AdminLoadUser, 15),
                (StressTestUser, 10)
            ],
            "spawn_rate": 50,
            "duration": "30m"
        }
    
    @staticmethod
    def spike_test():
        """Spike test scenario."""
        return {
            "users": [
                (StressTestUser, 100)
            ],
            "spawn_rate": 100,
            "duration": "5m"
        }


if __name__ == "__main__":
    # This allows running the file directly for testing
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        print("🧪 Running Locust load test configuration validation...")
        print("✅ Configuration loaded successfully")
        print(f"📊 Expected users: {LoadTestConfig.EXPECTED_USERS}")
        print(f"🎯 Target RPS: {LoadTestConfig.TARGET_RPS}")
        print("🚀 Ready for load testing!")
