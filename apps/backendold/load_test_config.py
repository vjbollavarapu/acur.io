"""
Load Testing Configuration for Acurio Platform

This module defines comprehensive load testing configurations and scenarios
for validating system performance under various load conditions.
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass
from enum import Enum


class TestScenario(Enum):
    """Load test scenario types."""
    QUICK = "quick"
    NORMAL = "normal"
    STRESS = "stress"
    SPIKE = "spike"
    ENDURANCE = "endurance"


@dataclass
class LoadTestConfig:
    """Configuration for a load test scenario."""
    name: str
    users: int
    spawn_rate: int
    duration: str
    description: str
    expected_rps: int
    max_response_time_ms: int
    max_error_rate_percent: float


class AcurioLoadTestConfigs:
    """Comprehensive load test configurations for Acurio platform."""
    
    # Performance thresholds
    MAX_RESPONSE_TIME_MS = 2000  # 2 seconds
    MAX_ERROR_RATE_PERCENT = 1.0  # 1%
    TARGET_RPS = 1000  # Target requests per second
    
    # Test scenarios
    SCENARIOS = {
        TestScenario.QUICK: LoadTestConfig(
            name="Quick Performance Test",
            users=50,
            spawn_rate=10,
            duration="2m",
            description="Quick validation of system performance",
            expected_rps=50,
            max_response_time_ms=1000,
            max_error_rate_percent=0.5
        ),
        
        TestScenario.NORMAL: LoadTestConfig(
            name="Normal Production Load",
            users=200,
            spawn_rate=20,
            duration="10m",
            description="Simulates normal production traffic",
            expected_rps=200,
            max_response_time_ms=1500,
            max_error_rate_percent=0.5
        ),
        
        TestScenario.STRESS: LoadTestConfig(
            name="Stress Test (10x Load)",
            users=1000,
            spawn_rate=50,
            duration="15m",
            description="10x normal load stress testing",
            expected_rps=1000,
            max_response_time_ms=2000,
            max_error_rate_percent=1.0
        ),
        
        TestScenario.SPIKE: LoadTestConfig(
            name="Spike Test",
            users=2000,
            spawn_rate=100,
            duration="5m",
            description="Sudden traffic spike testing",
            expected_rps=2000,
            max_response_time_ms=3000,
            max_error_rate_percent=2.0
        ),
        
        TestScenario.ENDURANCE: LoadTestConfig(
            name="Endurance Test",
            users=500,
            spawn_rate=25,
            duration="60m",
            description="Long-duration stability testing",
            expected_rps=500,
            max_response_time_ms=1500,
            max_error_rate_percent=0.5
        )
    }
    
    # User class weights for realistic load distribution
    USER_WEIGHTS = {
        "HighVolumeUser": 40,      # 40% - High frequency API calls
        "BulkDataUser": 25,        # 25% - Bulk data operations
        "AIProcessingUser": 20,    # 20% - AI processing tasks
        "ConcurrentReportUser": 10, # 10% - Report generation
        "AdminLoadUser": 5         # 5% - Admin operations
    }
    
    # Critical API endpoints for monitoring
    CRITICAL_ENDPOINTS = [
        "/api/public/auth/login/",
        "/api/tenant/dashboard/stats/",
        "/api/tenant/reconciliation/run/",
        "/api/tenant/compliance/check/",
        "/api/tenant/integrations/import/csv/",
        "/api/admin/dashboard/stats/"
    ]
    
    # Performance monitoring thresholds
    PERFORMANCE_THRESHOLDS = {
        "response_time_p95": 1500,  # 95th percentile response time
        "response_time_p99": 2000,  # 99th percentile response time
        "error_rate": 1.0,          # Maximum error rate percentage
        "throughput": 500,          # Minimum requests per second
        "concurrent_users": 1000,   # Maximum concurrent users
        "memory_usage": 80,         # Maximum memory usage percentage
        "cpu_usage": 80             # Maximum CPU usage percentage
    }
    
    # Test data volumes for bulk operations
    BULK_TEST_DATA = {
        "small_batch": {
            "transactions": 100,
            "csv_rows": 1000,
            "reconciliation_items": 500
        },
        "medium_batch": {
            "transactions": 1000,
            "csv_rows": 10000,
            "reconciliation_items": 5000
        },
        "large_batch": {
            "transactions": 5000,
            "csv_rows": 50000,
            "reconciliation_items": 25000
        }
    }
    
    # AI processing test configurations
    AI_PROCESSING_CONFIGS = {
        "light_ai": {
            "confidence_threshold": 0.9,
            "parallel_processing": False,
            "ml_model": "basic_matching"
        },
        "heavy_ai": {
            "confidence_threshold": 0.7,
            "parallel_processing": True,
            "ml_model": "enhanced_matching_v2"
        },
        "stress_ai": {
            "confidence_threshold": 0.5,
            "parallel_processing": True,
            "ml_model": "deep_learning_v1"
        }
    }


class LoadTestValidation:
    """Validation rules for load test results."""
    
    @staticmethod
    def validate_response_time(avg_response_time: float, max_threshold: int = 2000) -> bool:
        """Validate average response time."""
        return avg_response_time <= max_threshold
    
    @staticmethod
    def validate_error_rate(error_rate: float, max_threshold: float = 1.0) -> bool:
        """Validate error rate percentage."""
        return error_rate <= max_threshold
    
    @staticmethod
    def validate_throughput(requests_per_second: float, min_threshold: int = 100) -> bool:
        """Validate throughput."""
        return requests_per_second >= min_threshold
    
    @staticmethod
    def validate_critical_endpoints(endpoint_results: Dict[str, Dict]) -> bool:
        """Validate critical endpoint performance."""
        for endpoint, results in endpoint_results.items():
            if results.get("avg_response_time", 0) > 3000:  # 3 seconds
                return False
            if results.get("error_rate", 0) > 2.0:  # 2%
                return False
        return True
    
    @staticmethod
    def generate_validation_report(test_results: Dict) -> Dict:
        """Generate comprehensive validation report."""
        
        report = {
            "overall_status": "PASS",
            "validations": {},
            "recommendations": [],
            "critical_issues": []
        }
        
        stats = test_results.get("stats", {})
        
        # Response time validation
        avg_response_time = stats.get("avg_response_time", 0)
        if LoadTestValidation.validate_response_time(avg_response_time):
            report["validations"]["response_time"] = "PASS"
        else:
            report["validations"]["response_time"] = "FAIL"
            report["critical_issues"].append(f"Response time too slow: {avg_response_time:.2f}ms")
            report["recommendations"].append("Optimize database queries and caching")
        
        # Error rate validation
        error_rate = stats.get("failure_rate", 0)
        if LoadTestValidation.validate_error_rate(error_rate):
            report["validations"]["error_rate"] = "PASS"
        else:
            report["validations"]["error_rate"] = "FAIL"
            report["critical_issues"].append(f"Error rate too high: {error_rate:.2f}%")
            report["recommendations"].append("Review error handling and system stability")
        
        # Throughput validation
        rps = stats.get("requests_per_second", 0)
        if LoadTestValidation.validate_throughput(rps):
            report["validations"]["throughput"] = "PASS"
        else:
            report["validations"]["throughput"] = "FAIL"
            report["critical_issues"].append(f"Throughput too low: {rps:.2f} RPS")
            report["recommendations"].append("Scale horizontally or optimize performance")
        
        # Overall status
        if any(v == "FAIL" for v in report["validations"].values()):
            report["overall_status"] = "FAIL"
        
        return report


class LoadTestScenarios:
    """Predefined load test scenario combinations."""
    
    @staticmethod
    def get_production_readiness_test() -> List[LoadTestConfig]:
        """Get comprehensive production readiness test scenarios."""
        return [
            AcurioLoadTestConfigs.SCENARIOS[TestScenario.QUICK],
            AcurioLoadTestConfigs.SCENARIOS[TestScenario.NORMAL],
            AcurioLoadTestConfigs.SCENARIOS[TestScenario.STRESS],
            AcurioLoadTestConfigs.SCENARIOS[TestScenario.SPIKE]
        ]
    
    @staticmethod
    def get_performance_validation_test() -> List[LoadTestConfig]:
        """Get performance validation test scenarios."""
        return [
            AcurioLoadTestConfigs.SCENARIOS[TestScenario.QUICK],
            AcurioLoadTestConfigs.SCENARIOS[TestScenario.NORMAL]
        ]
    
    @staticmethod
    def get_stress_test_suite() -> List[LoadTestConfig]:
        """Get comprehensive stress test scenarios."""
        return [
            AcurioLoadTestConfigs.SCENARIOS[TestScenario.STRESS],
            AcurioLoadTestConfigs.SCENARIOS[TestScenario.SPIKE],
            AcurioLoadTestConfigs.SCENARIOS[TestScenario.ENDURANCE]
        ]


# Export configurations
__all__ = [
    "AcurioLoadTestConfigs",
    "LoadTestValidation", 
    "LoadTestScenarios",
    "TestScenario",
    "LoadTestConfig"
]
