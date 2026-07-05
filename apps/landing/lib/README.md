# Acurio Frontend API Service Layer

This directory contains the unified API service layer for the Acurio frontend application.

## Files

- `api.ts` - Main API client with authentication, tenant context, and error handling
- `aiClient.ts` - AI Engine client for ML/AI operations
- `api-examples.ts` - Usage examples and patterns
- `README.md` - This documentation

## Quick Start

### 1. Basic API Usage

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

### 2. AI Engine Usage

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

## Features

### Main API Client (`api.ts`)

- ✅ **Automatic Authentication**: Bearer token injection
- ✅ **Tenant Context**: X-Tenant-ID header injection
- ✅ **Token Refresh**: Automatic refresh token flow
- ✅ **Error Handling**: Unified ApiError class
- ✅ **TypeScript**: Full type safety
- ✅ **Persistence**: localStorage token storage

### AI Client (`aiClient.ts`)

- ✅ **AI Reconciliation**: Transaction matching
- ✅ **Tax Classification**: Automatic categorization
- ✅ **Tax Forecasting**: Predictive analytics
- ✅ **Anomaly Detection**: Fraud detection
- ✅ **Health Checks**: Service monitoring

## Environment Variables

Add these to your `.env.local`:

```bash
# Main API
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1

# AI Engine
NEXT_PUBLIC_AI_URL=http://localhost:8001
```

## API Methods

### Authentication
```typescript
authApi.login(credentials)     // Login with email/password
authApi.logout()               // Logout and clear tokens
authApi.refresh()              // Refresh access token
```

### User Management
```typescript
userApi.getProfile()           // Get current user profile
userApi.updateProfile(data)    // Update user profile
userApi.getUsers()             // Get all users
```

### Reconciliation
```typescript
reconciliationApi.getTransactions()           // Get transactions
reconciliationApi.createTransaction(data)     // Create transaction
reconciliationApi.runReconciliation(data)     // Run AI reconciliation
```

### Compliance
```typescript
complianceApi.getTaxRules()                   // Get tax rules
complianceApi.getTaxFilings()                 // Get tax filings
complianceApi.runClassification(data)         // Run AI classification
```

### Advisory
```typescript
advisoryApi.getInsights()                     // Get AI insights
advisoryApi.getReports()                      // Get reports
advisoryApi.getSuggestions()                  // Get suggestions
```

## AI Engine Methods

### Core AI Operations
```typescript
ai.reconcile(data)             // Transaction reconciliation
ai.classify(data)              // Tax classification
ai.forecast(data)              // Tax forecasting
ai.detectAnomalies(data)       // Anomaly detection
ai.health()                    // Health check
```

### Helper Methods
```typescript
aiHelpers.reconcileTransaction(transaction, invoices)
aiHelpers.classifyTransaction(description, amount, context)
aiHelpers.getTaxForecast(transactions, days)
aiHelpers.checkAnomalies(transactions, sensitivity)
```

## Error Handling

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

## React Integration

### Custom Hook Example
```typescript
import { useState, useEffect } from 'react';
import { userApi, authApi } from '@/lib/api';

export function useAuth() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadUser();
  }, []);

  const loadUser = async () => {
    try {
      const response = await userApi.getProfile();
      setUser(response.data);
    } catch (error) {
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  const login = async (credentials) => {
    const response = await authApi.login(credentials);
    setUser(response.data.user);
  };

  const logout = async () => {
    await authApi.logout();
    setUser(null);
  };

  return { user, loading, login, logout };
}
```

## Best Practices

1. **Always handle errors** with try-catch blocks
2. **Use TypeScript** for type safety
3. **Check authentication** before making API calls
4. **Handle token refresh** gracefully
5. **Use helper methods** for common operations
6. **Cache responses** when appropriate
7. **Show loading states** during API calls

## Testing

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
