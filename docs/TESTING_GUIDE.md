# Acurio Testing Guide

This guide covers all testing approaches for the Acurio platform, from unit tests to end-to-end integration tests.

## 🧪 Test Types

### 1. Unit Tests
**Location**: `apps/backend/tests/`
**Purpose**: Test individual components in isolation

#### Available Test Modules:
- `test_notifications.py` - Notification functionality, tenant isolation, feature flags
- `test_exports.py` - CSV/PDF export endpoints, file generation
- `test_feedback.py` - Feedback submission, AI engine integration, rate limiting

#### Running Unit Tests:
```bash
# Run all unit tests
make test

# Run specific test module
cd apps/backend
python manage.py test tests.test_notifications -v 2

# Run specific test class
python manage.py test tests.test_notifications.NotificationTenantIsolationTest -v 2
```

### 2. Smoke Test
**Location**: `apps/backend/smoke_test.py`
**Purpose**: Basic functionality verification with minimal setup

#### What it tests:
- AI Engine connectivity
- Advisory alert sending
- CSV/PDF exports
- Feedback submission and AI learning file updates

#### Running Smoke Test:
```bash
# Prerequisites: Both servers must be running
make run-backend    # Terminal 1
make run-ai-engine  # Terminal 2
make smoke-test     # Terminal 3
```

### 3. End-to-End API Test
**Location**: `apps/backend/e2e_test.py`
**Purpose**: Complete data flow testing from ingestion to AI processing

#### What it tests:
1. **Data Upload** - Bank transactions, invoices, bills, trial balance
2. **AI Reconciliation** - Automated matching with ≥80% match rate
3. **Compliance Analysis** - Tax analysis with GST calculations
4. **Forecasting** - Tax liability predictions
5. **Insight Generation** - AI-powered recommendations
6. **Feedback Loop** - User feedback and AI learning
7. **Notifications** - Alert system and mark-as-read functionality

#### Running E2E Test:
```bash
# Prerequisites: Both servers must be running
make run-backend    # Terminal 1
make run-ai-engine  # Terminal 2
make e2e-test       # Terminal 3

# Or use the dedicated script
./run_e2e_test.sh
```

## 🚀 Quick Start Testing

### Prerequisites
1. **Install dependencies**:
   ```bash
   make install
   ```

2. **Run migrations**:
   ```bash
   make migrate
   ```

3. **Start services** (3 terminals):
   ```bash
   # Terminal 1: Django Backend
   make run-backend
   
   # Terminal 2: AI Engine
   make run-ai-engine
   
   # Terminal 3: Frontend (optional for UI testing)
   make run-frontend
   ```

### Test Execution Order
1. **Unit Tests** (fastest, no external dependencies):
   ```bash
   make test
   ```

2. **Smoke Test** (basic integration):
   ```bash
   make smoke-test
   ```

3. **E2E Test** (comprehensive integration):
   ```bash
   make e2e-test
   ```

## 📊 Test Data

### Sample CSV Files
The E2E test uses realistic sample data:

#### Bank Transactions (`bank.csv`)
```csv
Date,Reference,Description,Amount,Currency,Account
2024-01-15,TXN001,Payment from Client A,5000.00,USD,Main Account
2024-01-16,TXN002,Office Rent Payment,-1200.00,USD,Main Account
2024-01-17,TXN003,Software Subscription,-99.00,USD,Main Account
2024-01-18,TXN004,Payment from Client B,3200.00,USD,Main Account
2024-01-19,TXN005,Marketing Expense,-500.00,USD,Main Account
```

#### Invoices (`invoices.csv`)
```csv
InvoiceNo,Customer,Amount,IssueDate,Description
INV-001,Client A,5000.00,2024-01-15,Web Development Services
INV-002,Client B,3200.00,2024-01-18,Consulting Services
INV-003,Client C,1800.00,2024-01-20,Design Services
```

#### Bills (`bills.csv`)
```csv
BillNo,Vendor,Amount,DueDate,Description
BILL-001,Office Rent Co,1200.00,2024-01-16,Monthly Office Rent
BILL-002,Software Inc,99.00,2024-01-17,Monthly Software Subscription
BILL-003,Marketing Pro,500.00,2024-01-19,Marketing Campaign
```

#### Trial Balance (`trial_balance.csv`)
```csv
AccountCode,AccountName,Debit,Credit
1000,Cash,10000.00,0.00
2000,Accounts Receivable,5000.00,0.00
3000,Office Equipment,2000.00,0.00
4000,Revenue,0.00,10000.00
5000,Office Rent,1200.00,0.00
6000,Software Expenses,99.00,0.00
7000,Marketing Expenses,500.00,0.00
```

## 🔧 Test Configuration

### Environment Variables
```bash
# Feature Flags (for testing disabled features)
ACURIO_FEATURES_NOTIFICATIONS=false
ACURIO_FEATURES_EXPORTS=false
ACURIO_FEATURES_LEARNING_LOOP=false

# Rate Limiting (for testing limits)
REST_FRAMEWORK_THROTTLE_RATES='{"feedback": "1/minute", "notifications_send": "1/minute"}'
```

### Test Database
- Unit tests use in-memory SQLite
- E2E tests use the configured database
- Test data is automatically cleaned up

## 📈 Expected Results

### Unit Tests
- **Notifications**: 3 test classes, ~8 test methods
- **Exports**: 2 test classes, ~6 test methods  
- **Feedback**: 1 test class, ~6 test methods
- **Total**: ~20 test methods, all should pass

### Smoke Test
- ✅ AI Engine connectivity
- ✅ Advisory alert sent
- ✅ CSV export successful
- ✅ PDF export successful
- ✅ Feedback submitted
- ✅ AI learning file updated

### E2E Test
- ✅ Data upload (bank, invoices, bills, trial balance)
- ✅ AI reconciliation (≥80% match rate)
- ✅ Tax analysis (GST calculations)
- ✅ Forecast generation
- ✅ Insight generation (≥1 insight)
- ✅ Feedback loop (AI learning)
- ✅ Notifications (optional)

## 🐛 Troubleshooting

### Common Issues

#### 1. "Connection refused" errors
```bash
# Check if servers are running
curl http://localhost:8000/api/health/
curl http://localhost:8001/health

# Start missing services
make run-backend    # Django
make run-ai-engine  # AI Engine
```

#### 2. "Module not found" errors
```bash
# Ensure virtual environment is activated
cd apps/backend
source venv/bin/activate

# Install dependencies
make install
```

#### 3. "Database table doesn't exist" errors
```bash
# Run migrations
make migrate
```

#### 4. "Rate limit exceeded" errors
```bash
# Wait a minute and retry, or reset rate limits
# Rate limits: feedback (10/min), notifications_send (5/min)
```

#### 5. "AI Engine not responding" errors
```bash
# Check AI Engine logs
cd apps/ai_engine
python main.py

# Check if data directory exists
ls -la apps/ai_engine/data/
```

### Debug Mode
Run tests with verbose output:
```bash
# Unit tests with verbose output
cd apps/backend
python manage.py test tests/ -v 2

# E2E test with debug prints
cd apps/backend
python e2e_test.py
```

### Log Locations
- **Django**: `apps/backend/logs/`
- **AI Engine**: Console output
- **Test Results**: Console output

## 📝 Writing New Tests

### Unit Test Template
```python
from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status

class MyFeatureTest(APITestCase):
    def setUp(self):
        # Setup test data
        pass
    
    def test_my_feature(self):
        # Test implementation
        response = self.client.get('/api/v1/my-endpoint/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
```

### E2E Test Template
```python
def test_my_e2e_scenario(self):
    """Test my end-to-end scenario."""
    print("\n🔍 Testing my scenario...")
    
    try:
        response = requests.post(
            f"{API_BASE}/my-endpoint/",
            json={"data": "test"},
            headers=self.auth_headers,
            timeout=30
        )
        
        success = self.log_test(
            "My Scenario",
            response.status_code == 200,
            f"Status: {response.status_code}",
            response.json()
        )
        
        return success
        
    except Exception as e:
        return self.log_test("My Scenario", False, f"Exception: {e}")
```

## 🎯 Best Practices

1. **Test Isolation**: Each test should be independent
2. **Clean Data**: Clean up test data after each test
3. **Realistic Data**: Use realistic sample data
4. **Error Handling**: Test both success and failure scenarios
5. **Timeout Handling**: Use appropriate timeouts for API calls
6. **Logging**: Provide clear success/failure messages
7. **Documentation**: Document what each test validates

---

**Happy Testing! 🧪**
