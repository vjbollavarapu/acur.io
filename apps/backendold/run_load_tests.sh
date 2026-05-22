#!/bin/bash

# Acurio Load Testing Script
# This script runs comprehensive load tests for the Acurio platform

set -e

echo "🎯 Acurio Load Testing Suite"
echo "=============================="

# Check if Django server is running
if ! curl -f http://localhost:8000/api/public/health/ > /dev/null 2>&1; then
    echo "❌ Django server is not running on http://localhost:8000"
    echo "Please start the Django server first:"
    echo "  cd backend && source venv/bin/activate && python manage.py runserver 8000"
    exit 1
fi

echo "✅ Django server is running"

# Check if Locust is installed
if ! command -v locust &> /dev/null; then
    echo "❌ Locust is not installed"
    echo "Installing Locust and dependencies..."
    pip install -r requirements-dev.txt
fi

echo "✅ Locust is available"

# Create results directory
mkdir -p load_test_results
echo "📁 Results will be saved to: load_test_results/"

# Function to run a test scenario
run_test() {
    local scenario=$1
    local users=$2
    local spawn_rate=$3
    local duration=$4
    local description=$5
    
    echo ""
    echo "🚀 Running $description"
    echo "   Users: $users, Spawn Rate: $spawn_rate, Duration: $duration"
    
    timestamp=$(date +"%Y%m%d_%H%M%S")
    
    locust -f locustfile_enhanced.py \
        --host http://localhost:8000 \
        --users $users \
        --spawn-rate $spawn_rate \
        --run-time $duration \
        --headless \
        --html "load_test_results/${scenario}_${timestamp}.html" \
        --csv "load_test_results/${scenario}_${timestamp}" \
        --logfile "load_test_results/${scenario}_${timestamp}.log"
    
    echo "✅ $description completed"
}

# Parse command line arguments
SCENARIO=${1:-"all"}

case $SCENARIO in
    "quick")
        echo "⚡ Running Quick Performance Test"
        run_test "quick" 50 10 "2m" "Quick Performance Test"
        ;;
    
    "normal")
        echo "📊 Running Normal Production Load Test"
        run_test "normal" 200 20 "10m" "Normal Production Load"
        ;;
    
    "stress")
        echo "🔥 Running Stress Test (10x Load)"
        run_test "stress" 1000 50 "15m" "Stress Test (10x Load)"
        ;;
    
    "spike")
        echo "⚡ Running Spike Test"
        run_test "spike" 2000 100 "5m" "Spike Test"
        ;;
    
    "comprehensive")
        echo "🎯 Running Comprehensive Test Suite"
        
        # Quick validation
        run_test "quick" 50 10 "2m" "Quick Performance Test"
        sleep 60
        
        # Normal load
        run_test "normal" 200 20 "5m" "Normal Production Load"
        sleep 120
        
        # Stress test
        run_test "stress" 1000 50 "10m" "Stress Test (10x Load)"
        sleep 120
        
        # Spike test
        run_test "spike" 2000 100 "3m" "Spike Test"
        
        echo "🎉 Comprehensive test suite completed"
        ;;
    
    "all")
        echo "🎯 Running All Test Scenarios"
        
        # Quick validation
        run_test "quick" 50 10 "2m" "Quick Performance Test"
        sleep 30
        
        # Normal load
        run_test "normal" 200 20 "5m" "Normal Production Load"
        sleep 60
        
        # Stress test
        run_test "stress" 1000 50 "10m" "Stress Test (10x Load)"
        sleep 60
        
        # Spike test
        run_test "spike" 2000 100 "3m" "Spike Test"
        
        echo "🎉 All test scenarios completed"
        ;;
    
    *)
        echo "Usage: $0 [quick|normal|stress|spike|comprehensive|all]"
        echo ""
        echo "Test scenarios:"
        echo "  quick         - Quick performance validation (50 users, 2min)"
        echo "  normal        - Normal production load (200 users, 10min)"
        echo "  stress        - Stress test 10x load (1000 users, 15min)"
        echo "  spike         - Spike test (2000 users, 5min)"
        echo "  comprehensive - All tests with proper spacing"
        echo "  all           - All tests back-to-back"
        exit 1
        ;;
esac

echo ""
echo "📋 Test Results Summary:"
echo "========================"

# Generate summary
if [ -d "load_test_results" ]; then
    echo "📁 Results saved in: load_test_results/"
    ls -la load_test_results/*.html 2>/dev/null | tail -5 || echo "No HTML reports found"
    echo ""
    echo "📊 View results:"
    echo "  - Open HTML files in browser for detailed charts"
    echo "  - Check CSV files for raw data"
    echo "  - Review log files for detailed execution logs"
fi

echo ""
echo "🎯 Performance Thresholds:"
echo "  ✅ Response Time: <2 seconds"
echo "  ✅ Error Rate: <1%"
echo "  ✅ Throughput: >100 RPS"
echo "  ✅ Concurrent Users: 1000+"

echo ""
echo "🎉 Load testing completed successfully!"
