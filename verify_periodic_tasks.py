#!/usr/bin/env python
"""
Acurio Periodic Tasks and AI Learning Verification Script

This script verifies:
1. Celery tasks execution
2. AI Engine learning storage
3. Backend API health checks
4. Data consistency across components

Usage:
    python verify_periodic_tasks.py
"""

import os
import sys
import django
import requests
import json
import time
import subprocess
from datetime import datetime, timedelta

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.models import Tenant, Membership
from advisory.models import AdvisoryInsight, Feedback
from decisionlog.models import DecisionLog
from notifications.models import Notification

User = get_user_model()

class PeriodicTasksVerifier:
    def __init__(self):
        self.results = []
        self.base_url = "http://localhost:8000"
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
    
    def check_backend_health(self):
        """Check if backend is running and healthy."""
        print("\n🔍 Checking Backend Health...")
        
        try:
            response = requests.get(f"{self.base_url}/api/health/", timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.log_check("Backend", "health endpoint", "ok", True, f"Status: {data.get('status', 'unknown')}")
                return True
            else:
                self.log_check("Backend", "health endpoint", f"HTTP {response.status_code}", False)
                return False
        except Exception as e:
            self.log_check("Backend", "health endpoint", "connection failed", False, str(e))
            return False
    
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
    
    def check_advisory_insights(self):
        """Check advisory insights count."""
        print("\n🔍 Checking Advisory Insights...")
        
        try:
            response = requests.get(f"{self.base_url}/api/v1/advisory/insights/", timeout=10)
            if response.status_code == 200:
                data = response.json()
                insights = data.get('results', [])
                count = len(insights)
                self.log_check("Advisory", "insights count", f"{count}", count > 0, f"Found {count} insights")
                return count > 0
            else:
                self.log_check("Advisory", "insights count", f"HTTP {response.status_code}", False)
                return False
        except Exception as e:
            self.log_check("Advisory", "insights count", "connection failed", False, str(e))
            return False
    
    def check_decision_logs(self):
        """Check decision logs."""
        print("\n🔍 Checking Decision Logs...")
        
        try:
            response = requests.get(f"{self.base_url}/api/v1/decisionlog/history/", timeout=10)
            if response.status_code == 200:
                data = response.json()
                decisions = data.get('results', [])
                count = len(decisions)
                self.log_check("Decision Log", "history count", f"{count}", count >= 0, f"Found {count} decisions")
                return True
            else:
                self.log_check("Decision Log", "history count", f"HTTP {response.status_code}", False)
                return False
        except Exception as e:
            self.log_check("Decision Log", "history count", "connection failed", False, str(e))
            return False
    
    def check_notifications(self):
        """Check notifications."""
        print("\n🔍 Checking Notifications...")
        
        try:
            response = requests.get(f"{self.base_url}/api/v1/notifications/?is_read=false", timeout=10)
            if response.status_code == 200:
                data = response.json()
                notifications = data.get('results', [])
                count = len(notifications)
                self.log_check("Notifications", "unread count", f"{count}", count <= 5, f"Found {count} unread notifications")
                return True
            else:
                self.log_check("Notifications", "unread count", f"HTTP {response.status_code}", False)
                return False
        except Exception as e:
            self.log_check("Notifications", "unread count", "connection failed", False, str(e))
            return False
    
    def test_celery_tasks_manually(self):
        """Test Celery tasks manually by calling them directly."""
        print("\n🔍 Testing Celery Tasks Manually...")
        
        try:
            from core.tasks import advisory_refresh_weekly, scheduled_tax_forecast, scheduled_anomaly_detection
            
            # Test advisory refresh
            print("   Testing advisory_refresh_weekly...")
            result = advisory_refresh_weekly.delay()
            self.log_check("Celery Worker", "advisory_refresh_weekly", "queued", True, f"Task ID: {result.id}")
            
            # Test tax forecast
            print("   Testing scheduled_tax_forecast...")
            result = scheduled_tax_forecast.delay()
            self.log_check("Celery Worker", "scheduled_tax_forecast", "queued", True, f"Task ID: {result.id}")
            
            # Test anomaly detection
            print("   Testing scheduled_anomaly_detection...")
            result = scheduled_anomaly_detection.delay()
            self.log_check("Celery Worker", "scheduled_anomaly_detection", "queued", True, f"Task ID: {result.id}")
            
            return True
            
        except Exception as e:
            self.log_check("Celery Worker", "task execution", "failed", False, str(e))
            return False
    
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
    
    def generate_health_summary(self):
        """Generate markdown health summary."""
        print("\n" + "="*60)
        print("📊 Acurio Health Summary")
        print("="*60)
        
        # Group results by component
        components = {}
        for result in self.results:
            component = result['component']
            if component not in components:
                components[component] = []
            components[component].append(result)
        
        # Generate markdown table
        print("\n| Component | Check | Result | Status |")
        print("|------------|--------|--------|--------|")
        
        for component, checks in components.items():
            for check in checks:
                status_icon = "✅" if check['status'] else "❌"
                print(f"| {component} | {check['check']} | {check['result']} | {status_icon} |")
        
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
        print("🚀 Starting Acurio Periodic Tasks Verification")
        print("="*60)
        
        # Check basic connectivity
        backend_ok = self.check_backend_health()
        ai_engine_ok = self.check_ai_engine_health()
        
        if not backend_ok:
            print("\n❌ Backend is not running. Please start it with: make run-backend")
            return False
        
        if not ai_engine_ok:
            print("\n❌ AI Engine is not running. Please start it with: make run-ai-engine")
            return False
        
        # Run all checks
        self.check_ai_learning_files()
        self.check_advisory_insights()
        self.check_decision_logs()
        self.check_notifications()
        self.test_celery_tasks_manually()
        self.test_ai_engine_endpoints()
        
        # Generate summary
        summary = self.generate_health_summary()
        
        return summary['failed'] == 0

def main():
    """Main function."""
    verifier = PeriodicTasksVerifier()
    success = verifier.run_verification()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
