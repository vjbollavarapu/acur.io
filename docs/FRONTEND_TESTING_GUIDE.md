# Acurio Frontend Testing Guide

This guide covers frontend user journey testing for the complete Acurio application experience.

## 🎯 Test Types

### 1. User Journey Test (Browser-based)
**Location**: `apps/frontend/user_journey_test.js`
**Purpose**: Simulates complete user interactions through the app

#### Test Journey Steps:
1. **🔐 Login** → `/auth/login` (JWT authentication)
2. **📊 Dashboard** → Load KPIs and advisory insights
3. **🔄 Reconciliation** → Run reconciliation and view match rate
4. **📋 Compliance** → Upload trial balance and run tax analysis
5. **📈 Forecast** → Generate tax forecast and view charts
6. **🤖 Advisory** → Refresh insights and view AI recommendations
7. **👍 Feedback** → Submit helpful feedback and see toast notifications
8. **🔔 Notifications** → Check notification bell and mark as read
9. **💳 Credit Control** → Auto-detect overdue invoices
10. **📝 Decision History** → View logged user actions

#### Expected UI Behaviors:
- ✅ Sidebar navigation consistent across all pages
- ✅ Topbar includes NotificationBell with correct badge count
- ✅ All charts render without console errors
- ✅ No unauthorized API responses (403/401)
- ✅ Toast notifications appear for user actions
- ✅ Loading states show during API calls
- ✅ Error handling displays user-friendly messages

## 🚀 Running Tests

### Prerequisites
All three services must be running:
```bash
# Terminal 1: Django Backend
make run-backend

# Terminal 2: AI Engine  
make run-ai-engine

# Terminal 3: Next.js Frontend
make run-frontend
```

### Test Execution Methods

#### 1. Browser Test Runner (Recommended)
```bash
# Open interactive test runner in browser
make frontend-test-ui
```
- Opens `http://localhost:3000/test_runner.html`
- Interactive UI with real-time results
- Visual feedback and console output
- Server connectivity checks

#### 2. Command Line Interface
```bash
# Run headless test
make frontend-test

# Run with verbose output
make frontend-test-verbose
```

#### 3. Manual Browser Console
```javascript
// Open browser console on http://localhost:3000
// Load and run the test
const script = document.createElement('script');
script.src = '/user_journey_test.js';
document.head.appendChild(script);

// Run test
new UserJourneyTest().runCompleteJourney();
```

## 📊 Test Results

### Success Criteria
Each test step must pass for overall success:

1. **Login Flow**: ✅ Redirects to dashboard after authentication
2. **Dashboard KPIs**: ✅ KPI cards load with data
3. **Reconciliation**: ✅ Match rate card updates after reconciliation
4. **Compliance**: ✅ GST card shows estimated tax amount
5. **Forecast**: ✅ Chart updates with forecast data
6. **Advisory**: ✅ Insight cards populate with recommendations
7. **Feedback**: ✅ Toast notification appears on feedback submission
8. **Notifications**: ✅ Badge count decreases when marked as read
9. **Credit Control**: ✅ Overdue table updates after auto-detect
10. **Decision History**: ✅ Recent actions are logged and displayed

### Sample Output
```
🚀 Starting Acurio User Journey Simulation
==========================================

1️⃣ Testing Login Flow...
✅ Navigate to Login
   Current path: /auth/login
✅ Login Form Filled
   Email and password entered
✅ Login Success
   Redirected to: /app/dashboard
✅ Auth Token Retrieved
   Token: Present
✅ Tenant ID Retrieved
   Tenant: Present

2️⃣ Testing Dashboard KPIs...
✅ Navigate to Dashboard
   Current path: /app/dashboard
✅ KPI Cards Found
   Found 4 cards
✅ Match Rate Card
   Match rate KPI card present
✅ GST Card
   GST KPI card present
✅ Cash Flow Card
   Cash flow KPI card present
✅ No Loading States
   Found 0 loading indicators

[... continues for all test steps ...]

==========================================
📊 User Journey Test Results:
==========================================
✅ Login Flow
✅ Dashboard KPIs
✅ Reconciliation
✅ Compliance
✅ Compliance Forecast
✅ Advisory Insights
✅ Feedback System
✅ Notifications
✅ Credit Control
✅ Decision History
✅ UI Consistency

Overall: 11/11 tests passed
🎉 Complete user journey simulation successful!
```

## 🔧 Configuration

### Test Credentials
```javascript
// Default test user
email: 'admin@acurio.com'
password: 'admin123'
```

### Timeout Settings
```javascript
// Default timeouts (milliseconds)
pageLoad: 2000
apiCall: 3000
userAction: 1000
```

### Browser Settings
```javascript
// Puppeteer configuration
headless: true
viewport: { width: 1280, height: 720 }
args: ['--no-sandbox', '--disable-setuid-sandbox']
```

## 🐛 Troubleshooting

### Common Issues

#### 1. "Cannot connect to servers"
```bash
# Check if all services are running
curl http://localhost:8000/api/health/  # Backend
curl http://localhost:8001/health       # AI Engine
curl http://localhost:3000              # Frontend

# Start missing services
make run-backend    # Django
make run-ai-engine  # AI Engine
make run-frontend   # Next.js
```

#### 2. "Login failed" or "Authentication error"
- Verify test credentials are correct
- Check if user exists in database
- Ensure JWT tokens are being set correctly
- Check browser console for API errors

#### 3. "Element not found" errors
- Verify page has loaded completely
- Check if selectors match actual DOM elements
- Ensure proper wait times for dynamic content
- Use browser dev tools to inspect elements

#### 4. "API calls failing"
- Check network tab in browser dev tools
- Verify API endpoints are accessible
- Check for CORS issues
- Ensure proper headers are being sent

#### 5. "Charts not rendering"
- Check for JavaScript errors in console
- Verify Recharts library is loaded
- Check if data is being passed to chart components
- Ensure proper chart container sizing

### Debug Mode
Run tests with verbose output to see detailed logs:
```bash
make frontend-test-verbose
```

### Manual Testing
Use browser dev tools to debug specific issues:
1. Open `http://localhost:3000`
2. Open browser dev tools (F12)
3. Go to Console tab
4. Run individual test functions:
```javascript
// Test specific functionality
const test = new UserJourneyTest();
await test.test1_Login();
await test.test2_DashboardKPIs();
// etc.
```

## 📝 Writing Custom Tests

### Test Structure
```javascript
async testCustomFeature() {
    console.log('\n🔍 Testing Custom Feature...');
    
    try {
        // Navigate to page
        window.location.href = `${this.baseUrl}/app/custom-feature`;
        await this.sleep(2000);
        
        // Check if page loaded
        const isCorrectPage = window.location.pathname.includes('/custom-feature');
        this.log('Navigate to Custom Feature', isCorrectPage);
        
        if (!isCorrectPage) return false;
        
        // Find and interact with elements
        const button = document.querySelector('[data-testid="custom-button"]');
        this.log('Custom Button Found', !!button);
        
        if (button) {
            button.click();
            await this.sleep(1000);
            
            // Check for expected result
            const result = document.querySelector('[data-testid="result"]');
            const hasResult = !!result;
            this.log('Custom Action Result', hasResult);
        }
        
        return true;
        
    } catch (error) {
        return this.log('Custom Feature Test', false, `Exception: ${error}`);
    }
}
```

### Adding to Test Suite
```javascript
// Add to runCompleteJourney() method
const tests = [
    { name: 'Login Flow', fn: () => this.test1_Login() },
    { name: 'Dashboard KPIs', fn: () => this.test2_DashboardKPIs() },
    // ... existing tests
    { name: 'Custom Feature', fn: () => this.testCustomFeature() }
];
```

## 🎨 UI Testing Best Practices

### 1. Element Selection
- Use `data-testid` attributes for reliable selection
- Prefer semantic selectors over CSS classes
- Use text content as fallback for user-visible elements

### 2. Timing
- Always wait for page loads and API calls
- Use appropriate sleep intervals
- Check for loading states before proceeding

### 3. Error Handling
- Wrap all operations in try-catch blocks
- Provide meaningful error messages
- Log both success and failure cases

### 4. Assertions
- Verify both positive and negative cases
- Check for expected UI state changes
- Validate API responses when possible

### 5. Cleanup
- Reset state between tests when possible
- Clear localStorage/sessionStorage if needed
- Close modals or overlays that might interfere

## 📈 Performance Testing

### Load Time Testing
```javascript
// Measure page load times
const startTime = performance.now();
await this.page.goto(url);
const loadTime = performance.now() - startTime;
this.log('Page Load Time', loadTime < 3000, `${loadTime}ms`);
```

### Memory Usage
```javascript
// Check for memory leaks
const memoryBefore = performance.memory?.usedJSHeapSize || 0;
// ... perform actions
const memoryAfter = performance.memory?.usedJSHeapSize || 0;
const memoryIncrease = memoryAfter - memoryBefore;
this.log('Memory Usage', memoryIncrease < 10000000, `${memoryIncrease} bytes`);
```

---

**Happy Testing! 🧪✨**
