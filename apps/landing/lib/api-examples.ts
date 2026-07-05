/**
 * API Usage Examples for Acurio Frontend
 * 
 * Demonstrates how to use the unified API service layer and AI client.
 */

import { api, authApi, userApi, reconciliationApi, complianceApi, advisoryApi } from './api';
import { ai, aiHelpers } from './aiClient';
import type { LoginRequest, User, ReconcileRequest, ClassifyRequest } from './api';

// Example 1: Authentication Flow
export async function loginExample() {
  try {
    const credentials: LoginRequest = {
      email: 'user@example.com',
      password: 'password123',
    };

    const response = await authApi.login(credentials);
    console.log('Login successful:', response.data.user);
    
    // Tokens are automatically stored and will be used for subsequent requests
    return response.data;
  } catch (error) {
    console.error('Login failed:', error);
    throw error;
  }
}

// Example 2: Get User Profile
export async function getProfileExample() {
  try {
    const response = await userApi.getProfile();
    console.log('User profile:', response.data);
    return response.data;
  } catch (error) {
    console.error('Failed to get profile:', error);
    throw error;
  }
}

// Example 3: Transaction Reconciliation
export async function reconcileTransactionsExample() {
  try {
    // Get transactions from API
    const transactionsResponse = await reconciliationApi.getTransactions();
    const transactions = transactionsResponse.data;

    // Prepare data for AI reconciliation
    const reconcileData: ReconcileRequest = {
      bank_transactions: transactions
        .filter(t => t.source === 'BANK')
        .map(t => ({
          id: t.id,
          amount: parseFloat(t.amount),
          date: t.txn_date,
          description: t.description || '',
          reference: t.reference_no,
        })),
      invoices: transactions
        .filter(t => t.source === 'INVOICE')
        .map(t => ({
          id: t.id,
          amount: parseFloat(t.amount),
          date: t.txn_date,
          description: t.description || '',
          reference: t.reference_no,
        })),
    };

    // Run AI reconciliation
    const aiResponse = await ai.reconcile(reconcileData);
    console.log('Reconciliation results:', aiResponse);

    return aiResponse;
  } catch (error) {
    console.error('Reconciliation failed:', error);
    throw error;
  }
}

// Example 4: Tax Classification
export async function classifyTransactionExample() {
  try {
    const classifyData: ClassifyRequest = {
      transaction_description: 'Office supplies from Staples',
      amount: 150.00,
      context: {
        merchant: 'Staples',
        date: '2024-01-15',
      },
    };

    const response = await ai.classify(classifyData);
    console.log('Classification result:', response);

    return response;
  } catch (error) {
    console.error('Classification failed:', error);
    throw error;
  }
}

// Example 5: Tax Forecasting
export async function forecastTaxExample() {
  try {
    // Get recent transactions
    const transactionsResponse = await reconciliationApi.getTransactions();
    const transactions = transactionsResponse.data;

    // Prepare forecast data
    const forecastData = {
      transactions: transactions.map(t => ({
        amount: parseFloat(t.amount),
        date: t.txn_date,
        category: t.category || 'general',
        type: parseFloat(t.amount) > 0 ? 'revenue' : 'expense',
      })),
      forecast_period: 30, // 30 days
    };

    const response = await ai.forecast(forecastData);
    console.log('Tax forecast:', response);

    return response;
  } catch (error) {
    console.error('Forecasting failed:', error);
    throw error;
  }
}

// Example 6: Anomaly Detection
export async function detectAnomaliesExample() {
  try {
    // Get recent transactions
    const transactionsResponse = await reconciliationApi.getTransactions();
    const transactions = transactionsResponse.data;

    // Prepare anomaly detection data
    const anomalyData = {
      transactions: transactions.map(t => ({
        id: t.id,
        amount: parseFloat(t.amount),
        date: t.txn_date,
        description: t.description || '',
        category: t.category || 'general',
      })),
      detection_sensitivity: 0.3, // Lower = more sensitive
    };

    const response = await ai.detectAnomalies(anomalyData);
    console.log('Anomaly detection results:', response);

    return response;
  } catch (error) {
    console.error('Anomaly detection failed:', error);
    throw error;
  }
}

// Example 7: Complete Dashboard Data Loading
export async function loadDashboardData() {
  try {
    // Load all dashboard data in parallel
    const [
      profile,
      transactions,
      taxRules,
      insights,
      aiHealth,
    ] = await Promise.all([
      userApi.getProfile(),
      reconciliationApi.getTransactions(),
      complianceApi.getTaxRules(),
      advisoryApi.getInsights(),
      ai.health(),
    ]);

    return {
      user: profile.data,
      transactions: transactions.data,
      taxRules: taxRules.data,
      insights: insights.data,
      aiHealth: aiHealth,
    };
  } catch (error) {
    console.error('Failed to load dashboard data:', error);
    throw error;
  }
}

// Example 8: Error Handling
export async function errorHandlingExample() {
  try {
    // This will fail if user is not authenticated
    const response = await userApi.getProfile();
    return response.data;
  } catch (error) {
    if (error instanceof Error) {
      if (error.message.includes('401')) {
        console.log('User not authenticated, redirecting to login');
        // Redirect to login page
        return null;
      } else if (error.message.includes('403')) {
        console.log('User not authorized for this action');
        // Show unauthorized message
        return null;
      } else if (error.message.includes('500')) {
        console.log('Server error, please try again later');
        // Show server error message
        return null;
      }
    }
    
    console.error('Unexpected error:', error);
    throw error;
  }
}

// Example 9: Using AI Helpers
export async function aiHelpersExample() {
  try {
    // Quick transaction reconciliation
    const reconcileResult = await aiHelpers.reconcileTransaction(
      {
        id: 'txn-123',
        amount: 100.00,
        date: '2024-01-15',
        description: 'Payment to vendor',
      },
      [
        {
          id: 'inv-456',
          amount: 100.00,
          date: '2024-01-15',
          description: 'Invoice from vendor',
        },
      ]
    );

    // Quick tax classification
    const classifyResult = await aiHelpers.classifyTransaction(
      'Office supplies purchase',
      75.50,
      { merchant: 'Office Depot' }
    );

    // Quick tax forecast
    const forecastResult = await aiHelpers.getTaxForecast([
      { amount: 1000, date: '2024-01-01', category: 'revenue', type: 'revenue' },
      { amount: 200, date: '2024-01-02', category: 'expense', type: 'expense' },
    ], 30);

    // Quick anomaly check
    const anomalyResult = await aiHelpers.checkAnomalies([
      { id: 'txn-1', amount: 100, date: '2024-01-01', description: 'Normal transaction' },
      { id: 'txn-2', amount: 10000, date: '2024-01-02', description: 'Unusual large amount' },
    ], 0.5);

    return {
      reconcile: reconcileResult,
      classify: classifyResult,
      forecast: forecastResult,
      anomalies: anomalyResult,
    };
  } catch (error) {
    console.error('AI helpers failed:', error);
    throw error;
  }
}

// Example 10: React Hook Integration
export function useApiExample() {
  // This would typically be used in a React hook
  const handleLogin = async (credentials: LoginRequest) => {
    try {
      const response = await authApi.login(credentials);
      // Update React state/context
      return response.data;
    } catch (error) {
      // Handle error in UI
      throw error;
    }
  };

  const handleLogout = async () => {
    try {
      await authApi.logout();
      // Clear React state/context
    } catch (error) {
      console.error('Logout failed:', error);
    }
  };

  const loadUserData = async () => {
    try {
      const [profile, transactions] = await Promise.all([
        userApi.getProfile(),
        reconciliationApi.getTransactions(),
      ]);
      
      return {
        user: profile.data,
        transactions: transactions.data,
      };
    } catch (error) {
      console.error('Failed to load user data:', error);
      throw error;
    }
  };

  return {
    handleLogin,
    handleLogout,
    loadUserData,
  };
}
