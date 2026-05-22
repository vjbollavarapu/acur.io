#!/usr/bin/env python
"""
End-to-End API Test for Acurio Platform

Tests the complete data flow:
1. Data ingestion (bank, invoices, bills, trial balance)
2. AI processing (reconciliation, compliance, forecasting)
3. Insight generation and feedback learning
4. Notifications

Usage:
    python e2e_test.py
"""

import os
import sys
import django
import requests
import json
import time
import csv
import io
from datetime import datetime, timedelta
from decimal import Decimal

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.models import Tenant, Membership
from advisory.models import AdvisoryInsight, Feedback
from reconciliation.models import BankTransaction, Invoice, Bill, ReconciliationRun
from compliance.models import TrialBalance, ComplianceResult, ForecastResult

User = get_user_model()

# Configuration
BACKEND_URL = "http://localhost:8000"
AI_ENGINE_URL = "http://localhost:8001"
API_BASE = f"{BACKEND_URL}/api/v1"

class E2ETestRunner:
    def __init__(self):
        self.tenant = None
        self.user = None
        self.auth_headers = {}
        self.test_results = []
        self.insight_id = None
        
    def log_test(self, test_name, success, message="", data=None):
        """Log test result."""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if message:
            print(f"   {message}")
        if data:
            print(f"   Data: {json.dumps(data, indent=2, default=str)}")
        
        self.test_results.append({
            'test': test_name,
            'success': success,
            'message': message,
            'data': data
        })
        return success
    
    def setup_test_data(self):
        """Create test tenant and user."""
        print("🔧 Setting up test data...")
        
        # Create tenant
        self.tenant, created = Tenant.objects.get_or_create(
            slug="e2e-test-tenant",
            defaults={
                'name': 'E2E Test Tenant',
                'is_active': True
            }
        )
        
        # Create user
        self.user, created = User.objects.get_or_create(
            email="e2e-test@example.com",
            defaults={
                'first_name': 'E2E',
                'last_name': 'Test',
                'is_staff': True
            }
        )
        if created:
            self.user.set_password('testpass123')
            self.user.save()
        
        # Create membership
        membership, created = Membership.objects.get_or_create(
            user=self.user,
            tenant=self.tenant,
            defaults={
                'role': 'admin',
                'is_active': True
            }
        )
        
        # Get auth token
        from rest_framework_simplejwt.tokens import RefreshToken
        refresh = RefreshToken.for_user(self.user)
        access_token = str(refresh.access_token)
        
        self.auth_headers = {
            'Authorization': f'Bearer {access_token}',
            'X-Tenant-ID': str(self.tenant.id),
            'Content-Type': 'application/json'
        }
        
        print(f"✅ Test data setup complete - Tenant: {self.tenant.name}, User: {self.user.email}")
        return True
    
    def create_sample_csv_data(self):
        """Create sample CSV data for testing."""
        print("📊 Creating sample CSV data...")
        
        # Sample bank transactions
        self.bank_csv = """Date,Reference,Description,Amount,Currency,Account
2024-01-15,TXN001,Payment from Client A,5000.00,USD,Main Account
2024-01-16,TXN002,Office Rent Payment,-1200.00,USD,Main Account
2024-01-17,TXN003,Software Subscription,-99.00,USD,Main Account
2024-01-18,TXN004,Payment from Client B,3200.00,USD,Main Account
2024-01-19,TXN005,Marketing Expense,-500.00,USD,Main Account"""
        
        # Sample invoices
        self.invoices_csv = """InvoiceNo,Customer,Amount,IssueDate,Description
INV-001,Client A,5000.00,2024-01-15,Web Development Services
INV-002,Client B,3200.00,2024-01-18,Consulting Services
INV-003,Client C,1800.00,2024-01-20,Design Services"""
        
        # Sample bills
        self.bills_csv = """BillNo,Vendor,Amount,DueDate,Description
BILL-001,Office Rent Co,1200.00,2024-01-16,Monthly Office Rent
BILL-002,Software Inc,99.00,2024-01-17,Monthly Software Subscription
BILL-003,Marketing Pro,500.00,2024-01-19,Marketing Campaign"""
        
        # Sample trial balance
        self.trial_balance_csv = """AccountCode,AccountName,Debit,Credit
1000,Cash,10000.00,0.00
2000,Accounts Receivable,5000.00,0.00
3000,Office Equipment,2000.00,0.00
4000,Revenue,0.00,10000.00
5000,Office Rent,1200.00,0.00
6000,Software Expenses,99.00,0.00
7000,Marketing Expenses,500.00,0.00"""
        
        print("✅ Sample CSV data created")
        return True
    
    def test_1_upload_sample_data(self):
        """Test Step 1: Upload sample data."""
        print("\n1️⃣ Testing data upload...")
        
        # Upload bank transactions
        bank_file = io.StringIO(self.bank_csv)
        bank_data = {'file': ('bank.csv', bank_file, 'text/csv')}
        
        try:
            response = requests.post(
                f"{API_BASE}/reconciliation/upload/bank/",
                files=bank_data,
                headers={'Authorization': self.auth_headers['Authorization'], 'X-Tenant-ID': self.auth_headers['X-Tenant-ID']},
                timeout=30
            )
            
            success = self.log_test(
                "Bank Data Upload",
                response.status_code == 200,
                f"Status: {response.status_code}",
                response.json() if response.status_code == 200 else response.text
            )
            
            if not success:
                return False
                
        except Exception as e:
            return self.log_test("Bank Data Upload", False, f"Exception: {e}")
        
        # Upload invoices
        invoices_file = io.StringIO(self.invoices_csv)
        invoices_data = {'file': ('invoices.csv', invoices_file, 'text/csv')}
        
        try:
            response = requests.post(
                f"{API_BASE}/reconciliation/upload/invoices/",
                files=invoices_data,
                headers={'Authorization': self.auth_headers['Authorization'], 'X-Tenant-ID': self.auth_headers['X-Tenant-ID']},
                timeout=30
            )
            
            success = self.log_test(
                "Invoices Data Upload",
                response.status_code == 200,
                f"Status: {response.status_code}",
                response.json() if response.status_code == 200 else response.text
            )
            
            if not success:
                return False
                
        except Exception as e:
            return self.log_test("Invoices Data Upload", False, f"Exception: {e}")
        
        # Upload bills
        bills_file = io.StringIO(self.bills_csv)
        bills_data = {'file': ('bills.csv', bills_file, 'text/csv')}
        
        try:
            response = requests.post(
                f"{API_BASE}/reconciliation/upload/bills/",
                files=bills_data,
                headers={'Authorization': self.auth_headers['Authorization'], 'X-Tenant-ID': self.auth_headers['X-Tenant-ID']},
                timeout=30
            )
            
            success = self.log_test(
                "Bills Data Upload",
                response.status_code == 200,
                f"Status: {response.status_code}",
                response.json() if response.status_code == 200 else response.text
            )
            
            return success
            
        except Exception as e:
            return self.log_test("Bills Data Upload", False, f"Exception: {e}")
    
    def test_2_trigger_ai_reconciliation(self):
        """Test Step 2: Trigger AI reconciliation."""
        print("\n2️⃣ Testing AI reconciliation...")
        
        try:
            response = requests.post(
                f"{API_BASE}/reconciliation/run_reconciliation/",
                headers=self.auth_headers,
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                match_rate = data.get('match_rate', 0)
                
                success = self.log_test(
                    "AI Reconciliation",
                    match_rate >= 0.8,
                    f"Match rate: {match_rate:.2%} (expected ≥ 80%)",
                    data
                )
                
                return success
            else:
                return self.log_test(
                    "AI Reconciliation",
                    False,
                    f"Status: {response.status_code}",
                    response.text
                )
                
        except Exception as e:
            return self.log_test("AI Reconciliation", False, f"Exception: {e}")
    
    def test_3_upload_trial_balance_and_tax_analysis(self):
        """Test Step 3: Upload trial balance and run tax analysis."""
        print("\n3️⃣ Testing compliance data upload and tax analysis...")
        
        # Upload trial balance
        trial_balance_file = io.StringIO(self.trial_balance_csv)
        trial_balance_data = {'file': ('trial_balance.csv', trial_balance_file, 'text/csv')}
        
        try:
            response = requests.post(
                f"{API_BASE}/compliance/upload/trial_balance/",
                files=trial_balance_data,
                headers={'Authorization': self.auth_headers['Authorization'], 'X-Tenant-ID': self.auth_headers['X-Tenant-ID']},
                timeout=30
            )
            
            success = self.log_test(
                "Trial Balance Upload",
                response.status_code == 200,
                f"Status: {response.status_code}",
                response.json() if response.status_code == 200 else response.text
            )
            
            if not success:
                return False
                
        except Exception as e:
            return self.log_test("Trial Balance Upload", False, f"Exception: {e}")
        
        # Run tax analysis
        try:
            response = requests.post(
                f"{API_BASE}/compliance/run_tax_analysis/",
                headers=self.auth_headers,
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                summary = data.get('summary', [])
                
                # Check for GST payable in summary
                gst_found = any('GST' in str(item) or 'gst' in str(item).lower() for item in summary)
                
                success = self.log_test(
                    "Tax Analysis",
                    gst_found,
                    f"GST found in summary: {gst_found}",
                    data
                )
                
                return success
            else:
                return self.log_test(
                    "Tax Analysis",
                    False,
                    f"Status: {response.status_code}",
                    response.text
                )
                
        except Exception as e:
            return self.log_test("Tax Analysis", False, f"Exception: {e}")
    
    def test_4_generate_forecast(self):
        """Test Step 4: Generate forecast."""
        print("\n4️⃣ Testing forecast generation...")
        
        try:
            response = requests.post(
                f"{API_BASE}/compliance/run_tax_forecast/",
                headers=self.auth_headers,
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                forecast_amount = data.get('forecast_amount') or data.get('next_month')
                
                success = self.log_test(
                    "Tax Forecast",
                    forecast_amount is not None,
                    f"Forecast amount: {forecast_amount}",
                    data
                )
                
                return success
            else:
                return self.log_test(
                    "Tax Forecast",
                    False,
                    f"Status: {response.status_code}",
                    response.text
                )
                
        except Exception as e:
            return self.log_test("Tax Forecast", False, f"Exception: {e}")
    
    def test_5_aggregate_insights(self):
        """Test Step 5: Generate and retrieve insights."""
        print("\n5️⃣ Testing insight generation...")
        
        # Generate insights
        try:
            response = requests.post(
                f"{API_BASE}/advisory/refresh/",
                headers=self.auth_headers,
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                insights_count = len(data.get('insights', []))
                
                success = self.log_test(
                    "Insight Generation",
                    insights_count >= 1,
                    f"Generated {insights_count} insights",
                    data
                )
                
                if not success:
                    return False
                    
            else:
                return self.log_test(
                    "Insight Generation",
                    False,
                    f"Status: {response.status_code}",
                    response.text
                )
                
        except Exception as e:
            return self.log_test("Insight Generation", False, f"Exception: {e}")
        
        # Retrieve insights
        try:
            response = requests.get(
                f"{API_BASE}/advisory/insights/",
                headers=self.auth_headers,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                insights = data.get('results', [])
                
                if insights:
                    first_insight = insights[0]
                    self.insight_id = first_insight.get('id')
                    
                    has_recommendation = 'recommendation' in first_insight
                    has_confidence = 'confidence' in first_insight
                    
                    success = self.log_test(
                        "Insight Retrieval",
                        has_recommendation and has_confidence,
                        f"Has recommendation: {has_recommendation}, Has confidence: {has_confidence}",
                        first_insight
                    )
                    
                    return success
                else:
                    return self.log_test("Insight Retrieval", False, "No insights found")
            else:
                return self.log_test(
                    "Insight Retrieval",
                    False,
                    f"Status: {response.status_code}",
                    response.text
                )
                
        except Exception as e:
            return self.log_test("Insight Retrieval", False, f"Exception: {e}")
    
    def test_6_simulate_feedback_loop(self):
        """Test Step 6: Simulate feedback loop."""
        print("\n6️⃣ Testing feedback loop...")
        
        if not self.insight_id:
            return self.log_test("Feedback Loop", False, "No insight ID available")
        
        # Submit feedback
        feedback_data = {
            "insight": self.insight_id,
            "helpful": True,
            "notes": "Recommendation was relevant and actionable"
        }
        
        try:
            response = requests.post(
                f"{API_BASE}/advisory/feedback/",
                json=feedback_data,
                headers=self.auth_headers,
                timeout=30
            )
            
            success = self.log_test(
                "Feedback Submission",
                response.status_code in [200, 201],
                f"Status: {response.status_code}",
                response.json() if response.status_code in [200, 201] else response.text
            )
            
            if not success:
                return False
                
        except Exception as e:
            return self.log_test("Feedback Submission", False, f"Exception: {e}")
        
        # Verify AI learning file was updated
        try:
            time.sleep(2)  # Wait for async processing
            
            learning_file_path = "/Users/vijayababubollavarapu/dev/acurio/apps/ai_engine/data/learning.jsonl"
            
            if os.path.exists(learning_file_path):
                with open(learning_file_path, 'r') as f:
                    lines = f.readlines()
                    if lines:
                        last_entry = json.loads(lines[-1])
                        has_insight_id = last_entry.get('insight_id') == self.insight_id
                        has_helpful = last_entry.get('helpful') == True
                        has_notes = 'actionable' in last_entry.get('notes', '')
                        
                        success = self.log_test(
                            "AI Learning File Update",
                            has_insight_id and has_helpful and has_notes,
                            f"Insight ID match: {has_insight_id}, Helpful: {has_helpful}, Notes: {has_notes}",
                            last_entry
                        )
                        
                        return success
                    else:
                        return self.log_test("AI Learning File Update", False, "Learning file is empty")
            else:
                return self.log_test("AI Learning File Update", False, "Learning file not found")
                
        except Exception as e:
            return self.log_test("AI Learning File Update", False, f"Exception: {e}")
    
    def test_7_notifications(self):
        """Test Step 7: Test notifications (optional)."""
        print("\n7️⃣ Testing notifications...")
        
        # Get notifications
        try:
            response = requests.get(
                f"{API_BASE}/notifications/",
                headers=self.auth_headers,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                notifications = data.get('results', [])
                
                success = self.log_test(
                    "Notification Retrieval",
                    True,
                    f"Found {len(notifications)} notifications",
                    data
                )
                
                if notifications:
                    # Test mark as read
                    notification_id = notifications[0]['id']
                    mark_read_data = {"ids": [notification_id]}
                    
                    try:
                        response = requests.post(
                            f"{API_BASE}/notifications/mark-read/",
                            json=mark_read_data,
                            headers=self.auth_headers,
                            timeout=30
                        )
                        
                        mark_success = self.log_test(
                            "Mark as Read",
                            response.status_code == 200,
                            f"Status: {response.status_code}",
                            response.json() if response.status_code == 200 else response.text
                        )
                        
                        return success and mark_success
                        
                    except Exception as e:
                        return self.log_test("Mark as Read", False, f"Exception: {e}")
                else:
                    return success
            else:
                return self.log_test(
                    "Notification Retrieval",
                    False,
                    f"Status: {response.status_code}",
                    response.text
                )
                
        except Exception as e:
            return self.log_test("Notification Retrieval", False, f"Exception: {e}")
    
    def run_all_tests(self):
        """Run all end-to-end tests."""
        print("🚀 Starting Acurio End-to-End API Test")
        print("=" * 60)
        
        # Setup
        if not self.setup_test_data():
            print("❌ Setup failed")
            return False
        
        if not self.create_sample_csv_data():
            print("❌ CSV data creation failed")
            return False
        
        # Run tests
        tests = [
            ("Data Upload", self.test_1_upload_sample_data),
            ("AI Reconciliation", self.test_2_trigger_ai_reconciliation),
            ("Compliance & Tax Analysis", self.test_3_upload_trial_balance_and_tax_analysis),
            ("Forecast Generation", self.test_4_generate_forecast),
            ("Insight Generation", self.test_5_aggregate_insights),
            ("Feedback Loop", self.test_6_simulate_feedback_loop),
            ("Notifications", self.test_7_notifications),
        ]
        
        results = []
        for test_name, test_func in tests:
            try:
                result = test_func()
                results.append((test_name, result))
            except Exception as e:
                print(f"❌ {test_name} failed with exception: {e}")
                results.append((test_name, False))
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 End-to-End Test Results:")
        print("=" * 60)
        
        passed = 0
        for test_name, result in results:
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name}: {status}")
            if result:
                passed += 1
        
        print(f"\nOverall: {passed}/{len(results)} tests passed")
        
        if passed == len(results):
            print("🎉 All end-to-end tests passed!")
            return True
        else:
            print("💥 Some end-to-end tests failed!")
            return False


def main():
    """Main function."""
    runner = E2ETestRunner()
    success = runner.run_all_tests()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
