#!/usr/bin/env python
import requests
import sys
import time

BACKEND_URL = "http://localhost:8005"
FRONTEND_URL = "http://localhost:3001"
AI_ENGINE_URL = "http://localhost:8006"

def check_url(name, url, expected_status=200):
    print(f"Checking {name} at {url}...")
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == expected_status:
            print(f"✅ {name} is UP (Status: {response.status_code})")
            return True
        else:
            print(f"⚠️ {name} returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"❌ {name} is DOWN (Connection Refused)")
        return False
    except Exception as e:
        print(f"❌ {name} Error: {e}")
        return False

def check_backend_endpoints():
    print("\n🔍 Scanning Backend Health Endpoints...")
    endpoints = [
        "/api/v1/core/health/",
        "/api/v1/core/health/detailed/",
        "/api/health/"
    ]
    
    found = False
    for ep in endpoints:
        url = f"{BACKEND_URL}{ep}"
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ Found working health endpoint: {ep}")
                found = True
            elif response.status_code == 404:
                print(f"   Endpoint {ep} not found (404)")
            else:
                print(f"   Endpoint {ep} returned {response.status_code}")
        except:
            print(f"   Endpoint {ep} connection failed")
            
    return found

def main():
    print("🚀 Verifying Acurio Production Readiness")
    print("========================================")
    
    # 1. Check Service Availability
    be_alive = check_url("Backend (Django)", f"{BACKEND_URL}/admin/login/", 200) # Admin login usually returns 200
    fe_alive = check_url("Frontend (Next.js)", FRONTEND_URL, 200)
    ai_alive = check_url("AI Engine", f"{AI_ENGINE_URL}/health", 200)
    
    print("\n----------------------------------------")
    
    # 2. Detailed Backend Checks
    if be_alive:
        backend_healthy = check_backend_endpoints()
    else:
        print("Skipping backend checks as service is unreachable.")
        backend_healthy = False

    print("\n========================================")
    if be_alive and fe_alive and backend_healthy:
        print("🎉 System appears functional and accessible!")
    else:
        print("⚠️ System has availability issues.")

if __name__ == "__main__":
    main()
