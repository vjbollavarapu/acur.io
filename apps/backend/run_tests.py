#!/usr/bin/env python3
"""
Comprehensive test runner for Acurio backend.

Runs all tests including unit, integration, and API tests.
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')

import django
django.setup()


def run_command(command, description):
    """Run a command and return the result."""
    print(f"\n{'='*60}")
    print(f"🧪 {description}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return result.returncode == 0
    except Exception as e:
        print(f"Error running command: {e}")
        return False


def run_unit_tests():
    """Run unit tests."""
    return run_command(
        "python -m pytest tests/test_authentication.py -v --tb=short",
        "Running Authentication Unit Tests"
    )


def run_integration_tests():
    """Run integration tests."""
    return run_command(
        "python -m pytest tests/test_reconciliation.py -v --tb=short",
        "Running Reconciliation Integration Tests"
    )


def run_ai_tests():
    """Run AI integration tests."""
    return run_command(
        "python -m pytest tests/test_ai_integration.py -v --tb=short",
        "Running AI Integration Tests"
    )


def run_api_tests():
    """Run API tests."""
    return run_command(
        "python -m pytest tests/ -k 'test_api' -v --tb=short",
        "Running API Tests"
    )


def run_tenant_isolation_tests():
    """Run tenant isolation tests."""
    return run_command(
        "python -m pytest tests/ -k 'tenant_isolation' -v --tb=short",
        "Running Tenant Isolation Tests"
    )


def run_all_tests():
    """Run all tests."""
    return run_command(
        "python -m pytest tests/ -v --tb=short --cov=. --cov-report=html --cov-report=term-missing",
        "Running All Tests with Coverage"
    )


def run_specific_test(test_path):
    """Run a specific test file or test."""
    return run_command(
        f"python -m pytest {test_path} -v --tb=short",
        f"Running Specific Test: {test_path}"
    )


def run_performance_tests():
    """Run performance tests."""
    return run_command(
        "python -m pytest tests/ -k 'performance' -v --tb=short",
        "Running Performance Tests"
    )


def run_load_tests():
    """Run load tests."""
    return run_command(
        "python -m pytest tests/ -k 'load' -v --tb=short",
        "Running Load Tests"
    )


def check_test_coverage():
    """Check test coverage."""
    return run_command(
        "python -m pytest tests/ --cov=. --cov-report=html --cov-report=term-missing --cov-fail-under=80",
        "Checking Test Coverage"
    )


def main():
    """Main test runner."""
    parser = argparse.ArgumentParser(description='Acurio Backend Test Runner')
    parser.add_argument('--type', choices=[
        'unit', 'integration', 'ai', 'api', 'tenant', 'all', 'coverage', 'performance', 'load'
    ], default='all', help='Type of tests to run')
    parser.add_argument('--test', help='Specific test file or test to run')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    parser.add_argument('--coverage', action='store_true', help='Run with coverage')
    
    args = parser.parse_args()
    
    print("🚀 Acurio Backend Test Runner")
    print("=" * 60)
    
    success = True
    
    if args.test:
        success = run_specific_test(args.test)
    elif args.type == 'unit':
        success = run_unit_tests()
    elif args.type == 'integration':
        success = run_integration_tests()
    elif args.type == 'ai':
        success = run_ai_tests()
    elif args.type == 'api':
        success = run_api_tests()
    elif args.type == 'tenant':
        success = run_tenant_isolation_tests()
    elif args.type == 'performance':
        success = run_performance_tests()
    elif args.type == 'load':
        success = run_load_tests()
    elif args.type == 'coverage':
        success = check_test_coverage()
    elif args.type == 'all':
        if args.coverage:
            success = run_all_tests()
        else:
            success = run_unit_tests() and run_integration_tests() and run_ai_tests()
    
    if success:
        print("\n✅ All tests passed!")
        return 0
    else:
        print("\n❌ Some tests failed!")
        return 1


if __name__ == '__main__':
    sys.exit(main())
