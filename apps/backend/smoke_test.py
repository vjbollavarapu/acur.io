#!/usr/bin/env python
"""
Smoke test script for Acurio backend functionality.

Tests:
1. Creates sample AdvisoryInsight
2. Triggers send_advisory_alert
3. Calls export CSV/PDF
4. Posts feedback and checks AI file written
"""

import os
import sys
import django
import requests
import json
import time
from datetime import datetime

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.models import Tenant, Membership
from advisory.models import AdvisoryInsight
from notifications.tasks import send_advisory_alert

User = get_user_model()


def create_test_data():
    """Create test tenant, user, and insight."""
    print("Creating test data...")
    
    # Create tenant
    tenant, created = Tenant.objects.get_or_create(
        slug="smoke-test-tenant",
        defaults={
            'name': 'Smoke Test Tenant',
            'is_active': True
        }
    )
    print(f"Tenant: {'created' if created else 'exists'}")
    
    # Create user
    user, created = User.objects.get_or_create(
        email="smoke-test@example.com",
        defaults={
            'first_name': 'Smoke',
            'last_name': 'Test',
            'is_staff': True
        }
    )
    if created:
        user.set_password('testpass123')
        user.save()
    print(f"User: {'created' if created else 'exists'}")
    
    # Create membership
    membership, created = Membership.objects.get_or_create(
        user=user,
        tenant=tenant,
        defaults={
            'role': 'admin',
            'is_active': True
        }
    )
    print(f"Membership: {'created' if created else 'exists'}")
    
    # Create insight
    insight, created = AdvisoryInsight.objects.get_or_create(
        tenant=tenant,
        title="Smoke Test Insight",
        defaults={
            'category': 'Cashflow',
            'recommendation': 'This is a test insight for smoke testing',
            'confidence': 0.85,
            'impact': 'HIGH',
            'meta': {'test': True, 'created_at': datetime.now().isoformat()}
        }
    )
    print(f"Insight: {'created' if created else 'exists'} - ID: {insight.id}")
    
    return tenant, user, insight


def test_ai_engine_connection():
    """Test connection to AI Engine."""
    print("\nTesting AI Engine connection...")
    
    try:
        response = requests.get("http://localhost:8001/health", timeout=5)
        if response.status_code == 200:
            print("✅ AI Engine is running")
            return True
        else:
            print(f"❌ AI Engine returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ AI Engine connection failed: {e}")
        return False


def test_advisory_alert(insight):
    """Test sending advisory alert."""
    print("\nTesting advisory alert...")
    
    try:
        # Trigger the Celery task
        result = send_advisory_alert.delay(
            user_id=str(insight.tenant.memberships.first().user.id),
            tenant_id=str(insight.tenant.id),
            insight_id=str(insight.id)
        )
        
        # Wait for task to complete
        result.get(timeout=30)
        print("✅ Advisory alert sent successfully")
        return True
    except Exception as e:
        print(f"❌ Advisory alert failed: {e}")
        return False


def test_exports(tenant, user):
    """Test CSV and PDF exports."""
    print("\nTesting exports...")
    
    # Get auth token (simplified - in real scenario would use proper auth)
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user)
    access_token = str(refresh.access_token)
    
    headers = {
        'Authorization': f'Bearer {access_token}',
        'X-Tenant-ID': str(tenant.id)
    }
    
    base_url = "http://localhost:8000/api/v1"
    
    # Test CSV export
    try:
        response = requests.get(
            f"{base_url}/advisory/export.csv",
            headers=headers,
            timeout=10
        )
        if response.status_code == 200 and response.headers.get('content-type') == 'text/csv':
            print("✅ CSV export successful")
        else:
            print(f"❌ CSV export failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ CSV export error: {e}")
        return False
    
    # Test PDF export
    try:
        response = requests.get(
            f"{base_url}/advisory/export.pdf",
            headers=headers,
            timeout=10
        )
        if response.status_code == 200 and response.headers.get('content-type') == 'application/pdf':
            print("✅ PDF export successful")
        else:
            print(f"❌ PDF export failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ PDF export error: {e}")
        return False
    
    return True


def test_feedback_and_ai_learning(insight, user):
    """Test feedback submission and AI learning."""
    print("\nTesting feedback and AI learning...")
    
    # Get auth token
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user)
    access_token = str(refresh.access_token)
    
    headers = {
        'Authorization': f'Bearer {access_token}',
        'X-Tenant-ID': str(insight.tenant.id)
    }
    
    # Submit feedback
    feedback_data = {
        "insight": str(insight.id),
        "helpful": True,
        "notes": "This insight was very helpful for our cashflow management!"
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/advisory/feedback/",
            json=feedback_data,
            headers=headers,
            timeout=10
        )
        
        if response.status_code in [200, 201]:
            print("✅ Feedback submitted successfully")
        else:
            print(f"❌ Feedback submission failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Feedback submission error: {e}")
        return False
    
    # Check AI learning files
    ai_engine_data_dir = "/Users/vijayababubollavarapu/dev/acurio/apps/ai_engine/data"
    
    # Check learning.jsonl
    learning_file = os.path.join(ai_engine_data_dir, "learning.jsonl")
    if os.path.exists(learning_file):
        with open(learning_file, 'r') as f:
            lines = f.readlines()
            if lines:
                last_entry = json.loads(lines[-1])
                if last_entry.get('insight_id') == str(insight.id):
                    print("✅ AI learning data written to learning.jsonl")
                else:
                    print("❌ AI learning data not found in learning.jsonl")
                    return False
            else:
                print("❌ learning.jsonl is empty")
                return False
    else:
        print("❌ learning.jsonl file not found")
        return False
    
    # Check learning_stats.json
    stats_file = os.path.join(ai_engine_data_dir, "learning_stats.json")
    if os.path.exists(stats_file):
        with open(stats_file, 'r') as f:
            stats = json.load(f)
            tenant_id = str(insight.tenant.id)
            if tenant_id in stats and stats[tenant_id]['total_feedback'] > 0:
                print("✅ AI learning statistics updated")
            else:
                print("❌ AI learning statistics not updated")
                return False
    else:
        print("❌ learning_stats.json file not found")
        return False
    
    return True


def main():
    """Run the complete smoke test."""
    print("🚀 Starting Acurio Smoke Test")
    print("=" * 50)
    
    # Test AI Engine connection first
    if not test_ai_engine_connection():
        print("\n❌ Smoke test failed: AI Engine not available")
        return False
    
    # Create test data
    tenant, user, insight = create_test_data()
    
    # Run tests
    tests = [
        ("Advisory Alert", lambda: test_advisory_alert(insight)),
        ("Exports", lambda: test_exports(tenant, user)),
        ("Feedback & AI Learning", lambda: test_feedback_and_ai_learning(insight, user))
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
    print("\n" + "=" * 50)
    print("📊 Smoke Test Results:")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All smoke tests passed!")
        return True
    else:
        print("💥 Some smoke tests failed!")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
