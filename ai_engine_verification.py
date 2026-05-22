#!/usr/bin/env python
"""
AI Engine Verification Script

This script verifies:
1. AI Engine health and endpoints
2. Learning file creation and structure
3. Basic functionality without backend dependency

Usage:
    python ai_engine_verification.py
"""

import requests
import json
import os
from datetime import datetime

class AIEngineVerifier:
    def __init__(self):
        self.results = []
        self.ai_engine_url = "http://localhost:8001"
        
    def log_check(self, component, check, result, status, details=""):
        """Log a verification check result."""
        self.results.append({
            'component': component,
            'check': check,
            'result': result,
            'status': status,
            'details': details,
            'timestamp': datetime.now().isoformat()
        })
        
        status_icon = "✅" if status else "❌"
        print(f"{status_icon} {component} - {check}: {result}")
        if details:
            print(f"   Details: {details}")
    
    def check_ai_engine_health(self):
        """Check if AI Engine is running and healthy."""
        print("\n🔍 Checking AI Engine Health...")
        
        try:
            response = requests.get(f"{self.ai_engine_url}/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.log_check("AI Engine", "health endpoint", "healthy", True, f"Services: {data.get('services', {})}")
                return True
            else:
                self.log_check("AI Engine", "health endpoint", f"HTTP {response.status_code}", False)
                return False
        except Exception as e:
            self.log_check("AI Engine", "health endpoint", "connection failed", False, str(e))
            return False
    
    def check_ai_learning_files(self):
        """Check AI Engine learning files."""
        print("\n🔍 Checking AI Learning Files...")
        
        learning_dir = "/Users/vijayababubollavarapu/dev/acurio/apps/ai_engine/data"
        
        # Check if data directory exists
        if not os.path.exists(learning_dir):
            self.log_check("AI Engine", "data directory", "not found", False, f"Path: {learning_dir}")
            return False
        
        # Check for learning.jsonl
        learning_file = os.path.join(learning_dir, "learning.jsonl")
        if os.path.exists(learning_file):
            try:
                with open(learning_file, 'r') as f:
                    lines = f.readlines()
                    record_count = len(lines)
                    self.log_check("AI Engine", "learning.jsonl exists", "true", True, f"Records: {record_count}")
                    
                    # Check for recent records
                    if lines:
                        last_record = json.loads(lines[-1])
                        has_insight_id = 'insight_id' in last_record
                        has_helpful = 'helpful' in last_record
                        self.log_check("AI Engine", "recent record structure", "valid", has_insight_id and has_helpful, 
                                     f"Has insight_id: {has_insight_id}, Has helpful: {has_helpful}")
            except Exception as e:
                self.log_check("AI Engine", "learning.jsonl read", "failed", False, str(e))
        else:
            self.log_check("AI Engine", "learning.jsonl exists", "false", False, "File not found")
        
        # Check for learning_stats.json
        stats_file = os.path.join(learning_dir, "learning_stats.json")
        if os.path.exists(stats_file):
            try:
                with open(stats_file, 'r') as f:
                    stats = json.load(f)
                    has_helpful_ratio = 'helpful_ratio' in stats
                    self.log_check("AI Engine", "learning_stats.json exists", "true", True, 
                                 f"Has helpful_ratio: {has_helpful_ratio}")
            except Exception as e:
                self.log_check("AI Engine", "learning_stats.json read", "failed", False, str(e))
        else:
            self.log_check("AI Engine", "learning_stats.json exists", "false", False, "File not found")
    
    def test_ai_engine_endpoints(self):
        """Test AI Engine endpoints directly."""
        print("\n🔍 Testing AI Engine Endpoints...")
        
        # Test feedback learning endpoint
        try:
            feedback_data = {
                "tenant_id": "test-tenant-123",
                "insight_id": "test-insight-456",
                "helpful": True,
                "notes": "Test feedback for verification",
                "signals": {
                    "match_rate": 0.85,
                    "estimated_gst": 450.0,
                    "net_cash": 2500.0
                },
                "timestamp": datetime.now().isoformat()
            }
            
            response = requests.post(f"{self.ai_engine_url}/feedback/learn", json=feedback_data, timeout=10)
            if response.status_code == 200:
                self.log_check("AI Engine", "feedback/learn", "success", True, "Feedback recorded")
            else:
                self.log_check("AI Engine", "feedback/learn", f"HTTP {response.status_code}", False)
        except Exception as e:
            self.log_check("AI Engine", "feedback/learn", "failed", False, str(e))
        
        # Test retrain endpoint
        try:
            retrain_data = {
                "tenant_id": "test-tenant-123",
                "feedback_count": 5,
                "helpful_ratio": 0.8
            }
            
            response = requests.post(f"{self.ai_engine_url}/models/retrain", json=retrain_data, timeout=10)
            if response.status_code == 200:
                self.log_check("AI Engine", "models/retrain", "success", True, "Model retrained")
            else:
                self.log_check("AI Engine", "models/retrain", f"HTTP {response.status_code}", False)
        except Exception as e:
            self.log_check("AI Engine", "models/retrain", "failed", False, str(e))
        
        # Test reconciliation endpoint
        try:
            reconcile_data = {
                "bank": [
                    {"amount": 1000, "reference": "TXN001", "description": "Payment from Client A"},
                    {"amount": -500, "reference": "TXN002", "description": "Office Rent"}
                ],
                "invoices": [
                    {"amount": 1000, "invoice_no": "INV-001", "customer": "Client A"},
                    {"amount": 800, "invoice_no": "INV-002", "customer": "Client B"}
                ],
                "bills": [
                    {"amount": 500, "bill_no": "BILL-001", "vendor": "Office Rent Co"},
                    {"amount": 200, "bill_no": "BILL-002", "vendor": "Software Inc"}
                ]
            }
            
            response = requests.post(f"{self.ai_engine_url}/reconcile-simple", json=reconcile_data, timeout=10)
            if response.status_code == 200:
                data = response.json()
                match_rate = data.get('match_rate', 0)
                self.log_check("AI Engine", "reconcile-simple", "success", True, f"Match rate: {match_rate:.2%}")
            else:
                self.log_check("AI Engine", "reconcile-simple", f"HTTP {response.status_code}", False)
        except Exception as e:
            self.log_check("AI Engine", "reconcile-simple", "failed", False, str(e))
        
        # Test tax compliance endpoint
        try:
            compliance_data = {
                "trial_balance": [
                    {"account_code": "4000", "account_name": "Revenue", "debit": 0, "credit": 10000},
                    {"account_code": "5000", "account_name": "Office Rent", "debit": 1200, "credit": 0},
                    {"account_code": "6000", "account_name": "Software", "debit": 99, "credit": 0}
                ]
            }
            
            response = requests.post(f"{self.ai_engine_url}/tax/compliance", json=compliance_data, timeout=10)
            if response.status_code == 200:
                data = response.json()
                has_gst = 'Estimated GST Payable' in str(data.get('compliance_summary', []))
                self.log_check("AI Engine", "tax/compliance", "success", True, f"GST calculation: {has_gst}")
            else:
                self.log_check("AI Engine", "tax/compliance", f"HTTP {response.status_code}", False)
        except Exception as e:
            self.log_check("AI Engine", "tax/compliance", "failed", False, str(e))
        
        # Test forecast endpoint
        try:
            forecast_data = {
                "historical_liabilities": [400, 450, 500, 480, 520, 550]
            }
            
            response = requests.post(f"{self.ai_engine_url}/tax/forecast", json=forecast_data, timeout=10)
            if response.status_code == 200:
                data = response.json()
                has_forecast = 'next_month' in data
                self.log_check("AI Engine", "tax/forecast", "success", True, f"Forecast generated: {has_forecast}")
            else:
                self.log_check("AI Engine", "tax/forecast", f"HTTP {response.status_code}", False)
        except Exception as e:
            self.log_check("AI Engine", "tax/forecast", "failed", False, str(e))
        
        # Test anomaly detection endpoint
        try:
            anomaly_data = {
                "data": {
                    "bank": [1000, 1200, 1100, 1300, 1050],
                    "bills": [500, 600, 550, 650, 520],
                    "invoices": [800, 900, 850, 950, 820]
                }
            }
            
            response = requests.post(f"{self.ai_engine_url}/anomalies/detect", json=anomaly_data, timeout=10)
            if response.status_code == 200:
                data = response.json()
                has_anomalies = 'anomalies' in data
                self.log_check("AI Engine", "anomalies/detect", "success", True, f"Anomaly detection: {has_anomalies}")
            else:
                self.log_check("AI Engine", "anomalies/detect", f"HTTP {response.status_code}", False)
        except Exception as e:
            self.log_check("AI Engine", "anomalies/detect", "failed", False, str(e))
    
    def generate_health_summary(self):
        """Generate markdown health summary."""
        print("\n" + "="*60)
        print("📊 Acurio AI Engine Health Summary")
        print("="*60)
        
        # Generate markdown table
        print("\n| Component | Check | Result | Status |")
        print("|------------|--------|--------|--------|")
        
        for result in self.results:
            status_icon = "✅" if result['status'] else "❌"
            print(f"| {result['component']} | {result['check']} | {result['result']} | {status_icon} |")
        
        # Summary statistics
        total_checks = len(self.results)
        passed_checks = sum(1 for r in self.results if r['status'])
        failed_checks = total_checks - passed_checks
        
        print(f"\n**Summary:** {passed_checks}/{total_checks} checks passed")
        
        if failed_checks > 0:
            print(f"\n**Failed Checks:**")
            for result in self.results:
                if not result['status']:
                    print(f"- {result['component']}: {result['check']} - {result['result']}")
        
        return {
            'total': total_checks,
            'passed': passed_checks,
            'failed': failed_checks,
            'results': self.results
        }
    
    def run_verification(self):
        """Run complete verification."""
        print("🚀 Starting Acurio AI Engine Verification")
        print("="*60)
        
        # Check basic connectivity
        ai_engine_ok = self.check_ai_engine_health()
        
        if not ai_engine_ok:
            print("\n❌ AI Engine is not running. Please start it with: make run-ai-engine")
            return False
        
        # Run all checks
        self.check_ai_learning_files()
        self.test_ai_engine_endpoints()
        
        # Generate summary
        summary = self.generate_health_summary()
        
        return summary['failed'] == 0

def main():
    """Main function."""
    verifier = AIEngineVerifier()
    success = verifier.run_verification()
    return success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
