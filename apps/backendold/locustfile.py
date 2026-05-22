"""
Locust load testing configuration for Acurio platform.

This file defines load tests for various API endpoints to ensure
the system can handle expected traffic loads.
"""

import json
import random
from datetime import datetime, date
from decimal import Decimal

from locust import HttpUser, task, between, events
from locust.exception import RescheduleTask


class AcurioUser(HttpUser):
    """Base user class for Acurio load testing."""
    
    wait_time = between(1, 3)
    
    def on_start(self):
        """Called when a user starts."""
        self.login()
    
    def login(self):
        """Login and get authentication token."""
        login_data = {
            "email": f"testuser{random.randint(1, 1000)}@example.com",
            "password": "testpass123"
        }
        
        response = self.client.post("/api/public/auth/register/", json=login_data)
        if response.status_code == 201:
            # User created, now login
            response = self.client.post("/api/public/auth/login/", json=login_data)
        
        if response.status_code == 200:
            self.token = response.json()["access"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            # Use existing test user
            existing_user = {
                "email": "test@example.com",
                "password": "testpass123"
            }
            response = self.client.post("/api/public/auth/login/", json=existing_user)
            if response.status_code == 200:
                self.token = response.json()["access"]
                self.headers = {"Authorization": f"Bearer {self.token}"}
            else:
                raise RescheduleTask()
    
    @task(3)
    def get_dashboard_stats(self):
        """Test dashboard stats endpoint."""
        response = self.client.get(
            "/api/tenant/dashboard/stats/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Dashboard stats failed: {response.status_code}")
    
    @task(2)
    def get_tenant_list(self):
        """Test tenant listing endpoint."""
        response = self.client.get(
            "/api/tenant/tenants/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Tenant list failed: {response.status_code}")
    
    @task(1)
    def create_tenant(self):
        """Test tenant creation endpoint."""
        tenant_data = {
            "name": f"Test Tenant {random.randint(1, 10000)}",
            "description": "Load test tenant"
        }
        
        response = self.client.post(
            "/api/tenant/tenants/",
            json=tenant_data,
            headers=self.headers
        )
        if response.status_code not in [200, 201]:
            print(f"Tenant creation failed: {response.status_code}")
    
    @task(2)
    def get_import_sessions(self):
        """Test import sessions listing endpoint."""
        response = self.client.get(
            "/api/tenant/integrations/imports/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Import sessions failed: {response.status_code}")
    
    @task(1)
    def get_reconciliation_sessions(self):
        """Test reconciliation sessions listing endpoint."""
        response = self.client.get(
            "/api/tenant/reconciliation/sessions/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Reconciliation sessions failed: {response.status_code}")
    
    @task(1)
    def get_compliance_rules(self):
        """Test compliance rules listing endpoint."""
        response = self.client.get(
            "/api/tenant/compliance/rules/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Compliance rules failed: {response.status_code}")
    
    @task(1)
    def get_reports(self):
        """Test reports listing endpoint."""
        response = self.client.get(
            "/api/tenant/reporting/reports/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Reports failed: {response.status_code}")


class DataImportUser(HttpUser):
    """User class for testing data import functionality."""
    
    wait_time = between(2, 5)
    
    def on_start(self):
        """Called when a user starts."""
        self.login()
    
    def login(self):
        """Login and get authentication token."""
        existing_user = {
            "email": "test@example.com",
            "password": "testpass123"
        }
        response = self.client.post("/api/public/auth/login/", json=existing_user)
        if response.status_code == 200:
            self.token = response.json()["access"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            raise RescheduleTask()
    
    @task(5)
    def import_csv_data(self):
        """Test CSV data import endpoint."""
        csv_data = f"""Date,Description,Amount,Account,Category
{date.today()},Test Transaction {random.randint(1, 1000)},{random.randint(10, 1000)}.00,Checking,Income
{date.today()},Test Expense {random.randint(1, 1000)},-{random.randint(10, 500)}.00,Checking,Expense"""
        
        files = {
            'file': ('test_data.csv', csv_data, 'text/csv')
        }
        
        response = self.client.post(
            "/api/tenant/integrations/import/csv/",
            files=files,
            headers=self.headers
        )
        if response.status_code not in [200, 201]:
            print(f"CSV import failed: {response.status_code}")
    
    @task(3)
    def import_json_data(self):
        """Test JSON data import endpoint."""
        json_data = [
            {
                "date": str(date.today()),
                "description": f"Test Transaction {random.randint(1, 1000)}",
                "amount": float(random.randint(10, 1000)),
                "account": "Checking",
                "category": "Income"
            }
        ]
        
        files = {
            'file': ('test_data.json', json.dumps(json_data), 'application/json')
        }
        
        response = self.client.post(
            "/api/tenant/integrations/import/json/",
            files=files,
            headers=self.headers
        )
        if response.status_code not in [200, 201]:
            print(f"JSON import failed: {response.status_code}")
    
    @task(1)
    def get_import_status(self):
        """Test import status checking."""
        response = self.client.get(
            "/api/tenant/integrations/imports/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Import status failed: {response.status_code}")


class ReconciliationUser(HttpUser):
    """User class for testing reconciliation functionality."""
    
    wait_time = between(3, 7)
    
    def on_start(self):
        """Called when a user starts."""
        self.login()
    
    def login(self):
        """Login and get authentication token."""
        existing_user = {
            "email": "test@example.com",
            "password": "testpass123"
        }
        response = self.client.post("/api/public/auth/login/", json=existing_user)
        if response.status_code == 200:
            self.token = response.json()["access"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            raise RescheduleTask()
    
    @task(3)
    def run_reconciliation(self):
        """Test reconciliation run endpoint."""
        reconciliation_data = {
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "matching_criteria": {
                "exact_match": True,
                "tolerance_match": True,
                "fuzzy_match": True,
                "ai_match": False
            }
        }
        
        response = self.client.post(
            "/api/tenant/reconciliation/run/",
            json=reconciliation_data,
            headers=self.headers
        )
        if response.status_code not in [200, 201]:
            print(f"Reconciliation run failed: {response.status_code}")
    
    @task(5)
    def get_reconciliation_sessions(self):
        """Test reconciliation sessions listing."""
        response = self.client.get(
            "/api/tenant/reconciliation/sessions/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Reconciliation sessions failed: {response.status_code}")
    
    @task(2)
    def get_reconciliation_report(self):
        """Test reconciliation report generation."""
        # First get sessions to find an existing one
        sessions_response = self.client.get(
            "/api/tenant/reconciliation/sessions/",
            headers=self.headers
        )
        
        if sessions_response.status_code == 200 and sessions_response.json():
            session_id = sessions_response.json()[0]["id"]
            response = self.client.get(
                f"/api/tenant/reconciliation/sessions/{session_id}/report/",
                headers=self.headers
            )
            if response.status_code != 200:
                print(f"Reconciliation report failed: {response.status_code}")


class ComplianceUser(HttpUser):
    """User class for testing compliance functionality."""
    
    wait_time = between(2, 4)
    
    def on_start(self):
        """Called when a user starts."""
        self.login()
    
    def login(self):
        """Login and get authentication token."""
        existing_user = {
            "email": "test@example.com",
            "password": "testpass123"
        }
        response = self.client.post("/api/public/auth/login/", json=existing_user)
        if response.status_code == 200:
            self.token = response.json()["access"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            raise RescheduleTask()
    
    @task(4)
    def run_compliance_check(self):
        """Test compliance check endpoint."""
        transaction_data = {
            "amount": random.randint(10, 2000),
            "tax_amount": random.randint(0, 200),
            "supplier_type": random.choice(["business", "individual"]),
            "description": f"Test transaction {random.randint(1, 1000)}"
        }
        
        compliance_data = {
            "transaction_data": transaction_data,
            "rule_ids": []  # Will use default rules
        }
        
        response = self.client.post(
            "/api/tenant/compliance/check/",
            json=compliance_data,
            headers=self.headers
        )
        if response.status_code not in [200, 201]:
            print(f"Compliance check failed: {response.status_code}")
    
    @task(2)
    def get_compliance_rules(self):
        """Test compliance rules listing."""
        response = self.client.get(
            "/api/tenant/compliance/rules/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Compliance rules failed: {response.status_code}")
    
    @task(1)
    def create_compliance_rule(self):
        """Test compliance rule creation."""
        rule_data = {
            "name": f"Test Rule {random.randint(1, 10000)}",
            "description": "Load test compliance rule",
            "condition": f"amount > {random.randint(50, 500)}",
            "action": "flag",
            "severity": random.choice(["warning", "error", "info"])
        }
        
        response = self.client.post(
            "/api/tenant/compliance/rules/",
            json=rule_data,
            headers=self.headers
        )
        if response.status_code not in [200, 201]:
            print(f"Compliance rule creation failed: {response.status_code}")


class ReportingUser(HttpUser):
    """User class for testing reporting functionality."""
    
    wait_time = between(5, 10)
    
    def on_start(self):
        """Called when a user starts."""
        self.login()
    
    def login(self):
        """Login and get authentication token."""
        existing_user = {
            "email": "test@example.com",
            "password": "testpass123"
        }
        response = self.client.post("/api/public/auth/login/", json=existing_user)
        if response.status_code == 200:
            self.token = response.json()["access"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            raise RescheduleTask()
    
    @task(2)
    def generate_report(self):
        """Test report generation endpoint."""
        report_data = {
            "template_id": 1,  # Assuming template exists
            "period_start": "2024-01-01",
            "period_end": "2024-12-31",
            "format": random.choice(["pdf", "excel", "json"])
        }
        
        response = self.client.post(
            "/api/tenant/reporting/generate/",
            json=report_data,
            headers=self.headers
        )
        if response.status_code not in [200, 201]:
            print(f"Report generation failed: {response.status_code}")
    
    @task(3)
    def get_reports(self):
        """Test reports listing endpoint."""
        response = self.client.get(
            "/api/tenant/reporting/reports/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Reports listing failed: {response.status_code}")
    
    @task(1)
    def export_report(self):
        """Test report export endpoint."""
        # First get reports to find an existing one
        reports_response = self.client.get(
            "/api/tenant/reporting/reports/",
            headers=self.headers
        )
        
        if reports_response.status_code == 200 and reports_response.json():
            report_id = reports_response.json()[0]["id"]
            format_type = random.choice(["pdf", "excel"])
            
            response = self.client.get(
                f"/api/tenant/reporting/reports/{report_id}/export/?format={format_type}",
                headers=self.headers
            )
            if response.status_code != 200:
                print(f"Report export failed: {response.status_code}")


class AdminUser(HttpUser):
    """User class for testing admin functionality."""
    
    wait_time = between(1, 3)
    
    def on_start(self):
        """Called when a user starts."""
        self.admin_login()
    
    def admin_login(self):
        """Login as admin user."""
        admin_user = {
            "email": "admin@example.com",
            "password": "adminpass123"
        }
        response = self.client.post("/api/public/auth/login/", json=admin_user)
        if response.status_code == 200:
            self.token = response.json()["access"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            raise RescheduleTask()
    
    @task(5)
    def get_dashboard_stats(self):
        """Test admin dashboard stats endpoint."""
        response = self.client.get(
            "/api/admin/dashboard/stats/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Admin dashboard stats failed: {response.status_code}")
    
    @task(3)
    def get_subscription_plans(self):
        """Test admin subscription plans endpoint."""
        response = self.client.get(
            "/api/admin/plans/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Admin subscription plans failed: {response.status_code}")
    
    @task(3)
    def get_tenant_subscriptions(self):
        """Test admin tenant subscriptions endpoint."""
        response = self.client.get(
            "/api/admin/subscriptions/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Admin tenant subscriptions failed: {response.status_code}")
    
    @task(2)
    def get_usage_analytics(self):
        """Test admin usage analytics endpoint."""
        response = self.client.get(
            "/api/admin/usage-analytics/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Admin usage analytics failed: {response.status_code}")
    
    @task(2)
    def get_system_logs(self):
        """Test admin system logs endpoint."""
        response = self.client.get(
            "/api/admin/logs/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Admin system logs failed: {response.status_code}")
    
    @task(1)
    def get_system_metrics(self):
        """Test admin system metrics endpoint."""
        response = self.client.get(
            "/api/admin/metrics/",
            headers=self.headers
        )
        if response.status_code != 200:
            print(f"Admin system metrics failed: {response.status_code}")


# Event handlers for monitoring
@events.request.add_listener
def on_request(request_type, name, response_time, response_length, response, context, exception, **kwargs):
    """Log request details for monitoring."""
    if exception:
        print(f"Request failed: {name} - {exception}")
    elif response.status_code >= 400:
        print(f"Request error: {name} - {response.status_code}")


@events.user_error.add_listener
def on_user_error(user_instance, exception, tb, **kwargs):
    """Handle user errors."""
    print(f"User error: {exception}")


# Test scenarios for different load patterns
class HighFrequencyUser(AcurioUser):
    """User class for high-frequency API calls."""
    wait_time = between(0.1, 0.5)


class BurstUser(AcurioUser):
    """User class for burst traffic testing."""
    wait_time = between(0.01, 0.1)


class SustainedLoadUser(AcurioUser):
    """User class for sustained load testing."""
    wait_time = between(2, 5)
