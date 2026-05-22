# Unified API Service Layer for Acurio Frontend

## 🎯 **Overview**

Created a comprehensive, unified API service layer for the Acurio frontend that provides:

- **Main API Client** (`api.ts`) - Django backend integration
- **AI Client** (`aiClient.ts`) - AI Engine microservice integration  
- **React Hooks** - Easy integration with React components
- **TypeScript Support** - Full type safety
- **Error Handling** - Unified error management
- **Authentication** - Automatic token management
- **Tenant Context** - Multi-tenant support

## 📁 **File Structure**

```
apps/frontend/lib/
├── api.ts                    # Main API client
├── aiClient.ts              # AI Engine client
├── api-examples.ts         # Usage examples
├── README.md               # Documentation
├── hooks/
│   ├── useAuth.ts          # Authentication hook
│   └── useAI.ts            # AI operations hooks
└── components/
    └── ai-dashboard-example.tsx  # Example component
```

## 🚀 **Key Features**

### Main API Client (`api.ts`)

✅ **Automatic Authentication**
- Bearer token injection
- Automatic token refresh
- Persistent token storage

✅ **Tenant Context**
- X-Tenant-ID header injection
- Multi-tenant support
- Tenant switching

✅ **Error Handling**
- Unified `ApiError` class
- HTTP status codes
- Detailed error messages

✅ **TypeScript Support**
- Full type safety
- Interface definitions
- Generic type support

### AI Client (`aiClient.ts`)

✅ **AI Reconciliation**
- Transaction matching
- Confidence scoring
- Reasoning explanations

✅ **Tax Classification**
- Automatic categorization
- Tax rate calculation
- Deductible identification

✅ **Tax Forecasting**
- Predictive analytics
- Confidence intervals
- Trend analysis

✅ **Anomaly Detection**
- Fraud detection
- Risk scoring
- Severity classification

## 🔧 **Usage Examples**

### Basic API Usage

```typescript
import { api, authApi, userApi } from '@/lib/api';

// Login
const response = await authApi.login({
  email: 'user@example.com',
  password: 'password123'
});

// Get user profile
const profile = await userApi.getProfile();

// Generic API calls
const data = await api.get('/some/endpoint');
const result = await api.post('/some/endpoint', { data: 'value' });
```

### AI Operations

```typescript
import { ai, aiHelpers } from '@/lib/aiClient';

// Reconcile transactions
const reconcileResult = await ai.reconcile({
  bank_transactions: [...],
  invoices: [...]
});

// Classify transaction
const classifyResult = await aiHelpers.classifyTransaction(
  'Office supplies purchase',
  75.50
);
```

### React Hooks

```typescript
import { useAuth } from '@/lib/hooks/useAuth';
import { useReconciliation } from '@/lib/hooks/useAI';

function MyComponent() {
  const { user, login, logout, isAuthenticated } = useAuth();
  const { reconcileTransactions, isProcessing } = useReconciliation();

  const handleReconcile = async () => {
    const result = await reconcileTransactions(bankTxs, invoices);
    console.log(result);
  };

  return (
    <div>
      {isAuthenticated ? (
        <button onClick={handleReconcile}>
          {isProcessing ? 'Processing...' : 'Reconcile'}
        </button>
      ) : (
        <button onClick={() => login(credentials)}>Login</button>
      )}
    </div>
  );
}
```

## 🌐 **Environment Variables**

Add to `.env.local`:

```bash
# Main API
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1

# AI Engine  
NEXT_PUBLIC_AI_URL=http://localhost:8001
```

## 📋 **API Methods**

### Authentication
- `authApi.login(credentials)` - Login with email/password
- `authApi.logout()` - Logout and clear tokens
- `authApi.refresh()` - Refresh access token

### User Management
- `userApi.getProfile()` - Get current user profile
- `userApi.updateProfile(data)` - Update user profile
- `userApi.getUsers()` - Get all users

### Reconciliation
- `reconciliationApi.getTransactions()` - Get transactions
- `reconciliationApi.createTransaction(data)` - Create transaction
- `reconciliationApi.runReconciliation(data)` - Run AI reconciliation

### Compliance
- `complianceApi.getTaxRules()` - Get tax rules
- `complianceApi.getTaxFilings()` - Get tax filings
- `complianceApi.runClassification(data)` - Run AI classification

### Advisory
- `advisoryApi.getInsights()` - Get AI insights
- `advisoryApi.getReports()` - Get reports
- `advisoryApi.getSuggestions()` - Get suggestions

## 🤖 **AI Engine Methods**

### Core AI Operations
- `ai.reconcile(data)` - Transaction reconciliation
- `ai.classify(data)` - Tax classification
- `ai.forecast(data)` - Tax forecasting
- `ai.detectAnomalies(data)` - Anomaly detection
- `ai.health()` - Health check

### Helper Methods
- `aiHelpers.reconcileTransaction(transaction, invoices)`
- `aiHelpers.classifyTransaction(description, amount, context)`
- `aiHelpers.getTaxForecast(transactions, days)`
- `aiHelpers.checkAnomalies(transactions, sensitivity)`

## 🎣 **React Hooks**

### Authentication Hook
```typescript
const { user, isAuthenticated, login, logout, isLoading, error } = useAuth();
```

### AI Hooks
```typescript
// General AI operations
const { reconcile, classify, forecast, detectAnomalies, isProcessing } = useAI();

// Specialized hooks
const { reconcileTransactions } = useReconciliation();
const { classifyTransaction } = useTaxClassification();
const { forecastTax } = useTaxForecasting();
const { detectTransactionAnomalies } = useAnomalyDetection();
```

## 🛡️ **Error Handling**

All API calls throw `ApiError` with:
- `status`: HTTP status code
- `message`: Error message
- `details`: Additional error details

```typescript
try {
  const data = await api.get('/some/endpoint');
} catch (error) {
  if (error instanceof ApiError) {
    console.log(`Error ${error.status}: ${error.message}`);
  }
}
```

## 🧪 **Testing**

The API clients can be easily mocked for testing:

```typescript
// Mock the API client
jest.mock('@/lib/api', () => ({
  authApi: {
    login: jest.fn(),
    logout: jest.fn(),
  },
  userApi: {
    getProfile: jest.fn(),
  },
}));
```

## 📊 **Example Component**

See `components/ai-dashboard-example.tsx` for a complete example showing:
- Authentication state management
- AI operations with loading states
- Error handling
- Results display
- User interaction

## 🔄 **Integration with Existing Code**

The new API service layer is designed to work alongside existing code:

1. **Gradual Migration**: Can be adopted incrementally
2. **Backward Compatibility**: Existing API calls continue to work
3. **Enhanced Features**: New features use the unified client
4. **Type Safety**: Full TypeScript support for new code

## 🎯 **Benefits**

1. **Centralized**: All API logic in one place
2. **Type Safe**: Full TypeScript support
3. **Reusable**: Consistent across components
4. **Maintainable**: Easy to update and extend
5. **Testable**: Easy to mock and test
6. **Error Handling**: Consistent error management
7. **Authentication**: Automatic token management
8. **Multi-tenant**: Built-in tenant support

## 🚀 **Next Steps**

1. **Environment Setup**: Add environment variables
2. **Component Integration**: Use hooks in components
3. **Testing**: Add unit tests for API clients
4. **Documentation**: Update component documentation
5. **Migration**: Gradually migrate existing API calls

The unified API service layer provides a solid foundation for the Acurio frontend with full TypeScript support, comprehensive error handling, and easy integration with React components! 🎉
