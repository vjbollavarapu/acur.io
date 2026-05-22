#!/usr/bin/env python3
"""
Acurio Load Testing Runner

This script provides comprehensive load testing capabilities for the Acurio platform,
including stress testing, performance validation, and automated reporting.
"""

import os
import sys
import json
import time
import subprocess
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# Add the backend directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class LoadTestRunner:
    """Comprehensive load testing runner for Acurio."""
    
    def __init__(self):
        self.results_dir = Path("load_test_results")
        self.results_dir.mkdir(exist_ok=True)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
    def run_locust_test(self, 
                       scenario: str = "normal", 
                       users: int = 100, 
                       spawn_rate: int = 10, 
                       duration: str = "10m",
                       host: str = "http://localhost:8000") -> Dict:
        """Run Locust load test with specified parameters."""
        
        print(f"🚀 Starting {scenario} load test...")
        print(f"👥 Users: {users}, Spawn Rate: {spawn_rate}, Duration: {duration}")
        print(f"🌐 Host: {host}")
        
        # Prepare Locust command
        locust_cmd = [
            "locust",
            "-f", "locustfile_enhanced.py",
            "--host", host,
            "--users", str(users),
            "--spawn-rate", str(spawn_rate),
            "--run-time", duration,
            "--headless",
            "--html", str(self.results_dir / f"load_test_{scenario}_{self.timestamp}.html"),
            "--csv", str(self.results_dir / f"load_test_{scenario}_{self.timestamp}"),
            "--logfile", str(self.results_dir / f"load_test_{scenario}_{self.timestamp}.log")
        ]
        
        try:
            # Run the load test
            start_time = time.time()
            result = subprocess.run(locust_cmd, capture_output=True, text=True, cwd=".")
            end_time = time.time()
            
            # Parse results
            test_results = self._parse_locust_results(scenario, start_time, end_time, result)
            
            print(f"✅ Load test completed: {scenario}")
            return test_results
            
        except Exception as e:
            print(f"❌ Load test failed: {e}")
            return {"error": str(e), "success": False}
    
    def _parse_locust_results(self, scenario: str, start_time: float, end_time: float, result: subprocess.CompletedProcess) -> Dict:
        """Parse Locust test results."""
        
        duration = end_time - start_time
        
        # Read CSV results if available
        stats_file = self.results_dir / f"load_test_{scenario}_{self.timestamp}_stats.csv"
        if stats_file.exists():
            stats = self._parse_stats_csv(stats_file)
        else:
            stats = {}
        
        return {
            "scenario": scenario,
            "duration": duration,
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "stats": stats,
            "timestamp": self.timestamp
        }
    
    def _parse_stats_csv(self, stats_file: Path) -> Dict:
        """Parse Locust stats CSV file."""
        try:
            import pandas as pd
            df = pd.read_csv(stats_file)
            
            # Get aggregate statistics
            total_row = df[df['Name'] == 'Aggregated']
            if not total_row.empty:
                return {
                    "total_requests": int(total_row.iloc[0]['Request Count']),
                    "total_failures": int(total_row.iloc[0]['Failure Count']),
                    "avg_response_time": float(total_row.iloc[0]['Average Response Time']),
                    "min_response_time": float(total_row.iloc[0]['Min Response Time']),
                    "max_response_time": float(total_row.iloc[0]['Max Response Time']),
                    "requests_per_second": float(total_row.iloc[0]['Requests/s']),
                    "failure_rate": float(total_row.iloc[0]['Failure Count']) / max(int(total_row.iloc[0]['Request Count']), 1) * 100
                }
        except ImportError:
            print("⚠️ pandas not available for CSV parsing")
        except Exception as e:
            print(f"⚠️ Error parsing CSV: {e}")
        
        return {}
    
    def run_stress_test(self, host: str = "http://localhost:8000") -> Dict:
        """Run comprehensive stress test (10x normal load)."""
        
        print("🔥 Running Stress Test (10x Normal Load)")
        
        stress_scenarios = [
            {"name": "normal_load", "users": 100, "spawn_rate": 10, "duration": "5m"},
            {"name": "high_load", "users": 500, "spawn_rate": 25, "duration": "5m"},
            {"name": "stress_load", "users": 1000, "spawn_rate": 50, "duration": "10m"},
            {"name": "spike_test", "users": 2000, "spawn_rate": 100, "duration": "2m"},
        ]
        
        results = []
        for scenario in stress_scenarios:
            print(f"\n📊 Running {scenario['name']} scenario...")
            result = self.run_locust_test(
                scenario=scenario["name"],
                users=scenario["users"],
                spawn_rate=scenario["spawn_rate"],
                duration=scenario["duration"],
                host=host
            )
            results.append(result)
            
            # Wait between tests
            if scenario != stress_scenarios[-1]:
                print("⏳ Waiting 2 minutes between tests...")
                time.sleep(120)
        
        # Generate comprehensive report
        self._generate_stress_test_report(results)
        return {"scenarios": results, "success": True}
    
    def _generate_stress_test_report(self, results: List[Dict]):
        """Generate comprehensive stress test report."""
        
        report_file = self.results_dir / f"stress_test_report_{self.timestamp}.json"
        
        report = {
            "test_timestamp": self.timestamp,
            "test_type": "comprehensive_stress_test",
            "scenarios": results,
            "summary": self._generate_summary(results),
            "recommendations": self._generate_recommendations(results)
        }
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📋 Comprehensive report saved: {report_file}")
    
    def _generate_summary(self, results: List[Dict]) -> Dict:
        """Generate test summary."""
        
        total_requests = sum(r.get("stats", {}).get("total_requests", 0) for r in results)
        total_failures = sum(r.get("stats", {}).get("total_failures", 0) for r in results)
        avg_response_times = [r.get("stats", {}).get("avg_response_time", 0) for r in results if r.get("stats", {}).get("avg_response_time")]
        max_response_time = max(avg_response_times) if avg_response_times else 0
        
        return {
            "total_scenarios": len(results),
            "total_requests": total_requests,
            "total_failures": total_failures,
            "overall_failure_rate": (total_failures / max(total_requests, 1)) * 100,
            "max_avg_response_time": max_response_time,
            "successful_scenarios": len([r for r in results if r.get("success", False)])
        }
    
    def _generate_recommendations(self, results: List[Dict]) -> List[str]:
        """Generate performance recommendations."""
        
        recommendations = []
        
        for result in results:
            stats = result.get("stats", {})
            failure_rate = stats.get("failure_rate", 0)
            avg_response_time = stats.get("avg_response_time", 0)
            
            if failure_rate > 1:
                recommendations.append(f"⚠️ {result['scenario']}: High failure rate ({failure_rate:.2f}%) - investigate error handling")
            
            if avg_response_time > 2000:
                recommendations.append(f"🐌 {result['scenario']}: Slow response time ({avg_response_time:.2f}ms) - optimize performance")
        
        if not recommendations:
            recommendations.append("✅ All scenarios passed performance thresholds")
        
        return recommendations
    
    def validate_performance(self, results: Dict) -> bool:
        """Validate if performance meets requirements."""
        
        stats = results.get("stats", {})
        failure_rate = stats.get("failure_rate", 0)
        avg_response_time = stats.get("avg_response_time", 0)
        
        # Performance thresholds
        max_failure_rate = 1.0  # 1%
        max_response_time = 2000  # 2 seconds
        
        if failure_rate > max_failure_rate:
            print(f"❌ Failure rate too high: {failure_rate:.2f}% (max: {max_failure_rate}%)")
            return False
        
        if avg_response_time > max_response_time:
            print(f"❌ Response time too slow: {avg_response_time:.2f}ms (max: {max_response_time}ms)")
            return False
        
        print("✅ Performance validation passed")
        return True
    
    def run_quick_test(self, host: str = "http://localhost:8000") -> Dict:
        """Run quick performance validation test."""
        
        print("⚡ Running Quick Performance Test")
        
        result = self.run_locust_test(
            scenario="quick_test",
            users=50,
            spawn_rate=10,
            duration="2m",
            host=host
        )
        
        if result.get("success"):
            self.validate_performance(result)
        
        return result


def main():
    """Main entry point for load testing."""
    
    parser = argparse.ArgumentParser(description="Acurio Load Testing Runner")
    parser.add_argument("--scenario", choices=["quick", "normal", "stress", "custom"], 
                       default="quick", help="Test scenario to run")
    parser.add_argument("--users", type=int, default=100, help="Number of concurrent users")
    parser.add_argument("--spawn-rate", type=int, default=10, help="User spawn rate")
    parser.add_argument("--duration", default="10m", help="Test duration")
    parser.add_argument("--host", default="http://localhost:8000", help="Target host")
    
    args = parser.parse_args()
    
    runner = LoadTestRunner()
    
    print("🎯 Acurio Load Testing Suite")
    print("=" * 50)
    
    if args.scenario == "quick":
        result = runner.run_quick_test(args.host)
    elif args.scenario == "stress":
        result = runner.run_stress_test(args.host)
    else:
        result = runner.run_locust_test(
            scenario=args.scenario,
            users=args.users,
            spawn_rate=args.spawn_rate,
            duration=args.duration,
            host=args.host
        )
    
    if result.get("success"):
        print("\n🎉 Load testing completed successfully!")
    else:
        print("\n💥 Load testing failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
