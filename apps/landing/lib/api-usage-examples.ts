/**
 * API Usage Examples for Acurio Frontend
 * 
 * Demonstrates how to use the enhanced API utilities with automatic
 * tenant context injection and token refresh handling.
 */

import {
  fetchWithTenant,
  fetchWithTenantGet,
  fetchWithTenantPost,
  fetchWithTenantPut,
  fetchWithTenantDelete,
  ApiHelpers,
  Transaction,
  TaxRule,
  TaxFiling,
  AdvisoryInsight,
  AuditLog,
} from './api-helpers';

// Example 1: Basic API calls with automatic tenant context
export const basicApiExamples = {
  // Get all transactions for current tenant
  async getTransactions() {
    try {
      const response = await ApiHelpers.getTransactions();
      console.log('Transactions:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to fetch transactions:', error);
      throw error;
    }
  },

  // Create a new transaction
  async createTransaction(transactionData: Partial<Transaction>) {
    try {
      const response = await ApiHelpers.createTransaction(transactionData);
      console.log('Transaction created:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to create transaction:', error);
      throw error;
    }
  },

  // Update a transaction
  async updateTransaction(id: string, updates: Partial<Transaction>) {
    try {
      const response = await ApiHelpers.updateTransaction(id, updates);
      console.log('Transaction updated:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to update transaction:', error);
      throw error;
    }
  },
};

// Example 2: Advanced API calls with custom options
export const advancedApiExamples = {
  // Get transactions with custom headers
  async getTransactionsWithCustomHeaders() {
    try {
      const response = await fetchWithTenantGet<Transaction[]>('/api/v1/reconciliation/transactions/', {
        headers: {
          'X-Custom-Header': 'custom-value',
        },
        tenantId: 'specific-tenant-id', // Override current tenant
      });
      return response.data;
    } catch (error) {
      console.error('Failed to fetch transactions:', error);
      throw error;
    }
  },

  // Skip authentication for public endpoints
  async getPublicData() {
    try {
      const response = await fetchWithTenantGet('/api/public/health/', {
        skipAuth: true,
        skipTenant: true,
      });
      return response.data;
    } catch (error) {
      console.error('Failed to fetch public data:', error);
      throw error;
    }
  },

  // Skip tenant context for global operations
  async getGlobalSettings() {
    try {
      const response = await fetchWithTenantGet('/api/v1/core/settings/', {
        skipTenant: true,
      });
      return response.data;
    } catch (error) {
      console.error('Failed to fetch global settings:', error);
      throw error;
    }
  },
};

// Example 3: Error handling and retry logic
export const errorHandlingExamples = {
  async robustApiCall() {
    const maxRetries = 3;
    let retries = 0;

    while (retries < maxRetries) {
      try {
        const response = await ApiHelpers.getTransactions();
        return response.data;
      } catch (error: any) {
        retries++;
        console.error(`API call failed (attempt ${retries}/${maxRetries}):`, error);

        if (retries >= maxRetries) {
          throw new Error(`API call failed after ${maxRetries} attempts: ${error.message}`);
        }

        // Wait before retry
        await new Promise(resolve => setTimeout(resolve, 1000 * retries));
      }
    }
  },

  async handleTokenExpiry() {
    try {
      const response = await ApiHelpers.getTransactions();
      return response.data;
    } catch (error: any) {
      if (error.message.includes('Token refresh failed')) {
        // Redirect to login page
        window.location.href = '/login';
        return;
      }
      throw error;
    }
  },
};

// Example 4: Batch operations
export const batchOperationExamples = {
  async batchCreateTransactions(transactions: Partial<Transaction>[]) {
    try {
      const operations = transactions.map(transaction => ({
        method: 'POST' as const,
        url: '/api/v1/reconciliation/transactions/',
        data: transaction,
      }));

      const response = await ApiHelpers.batchOperation<Transaction>(operations);
      console.log('Batch transactions created:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to batch create transactions:', error);
      throw error;
    }
  },

  async batchUpdateTransactions(updates: Array<{ id: string; data: Partial<Transaction> }>) {
    try {
      const operations = updates.map(({ id, data }) => ({
        method: 'PUT' as const,
        url: `/api/v1/reconciliation/transactions/${id}/`,
        data,
      }));

      const response = await ApiHelpers.batchOperation<Transaction>(operations);
      console.log('Batch transactions updated:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to batch update transactions:', error);
      throw error;
    }
  },
};

// Example 5: File upload
export const fileUploadExamples = {
  async uploadTransactionFile(file: File) {
    try {
      const response = await ApiHelpers.uploadFile(
        file,
        '/api/v1/reconciliation/transactions/upload/',
        (progress) => {
          console.log(`Upload progress: ${progress}%`);
        }
      );
      console.log('File uploaded:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to upload file:', error);
      throw error;
    }
  },

  async uploadTaxDocument(file: File) {
    try {
      const response = await ApiHelpers.uploadFile(
        file,
        '/api/v1/compliance/tax-filings/upload/',
        (progress) => {
          console.log(`Tax document upload progress: ${progress}%`);
        }
      );
      return response.data;
    } catch (error) {
      console.error('Failed to upload tax document:', error);
      throw error;
    }
  },
};

// Example 6: Audit trail queries
export const auditTrailExamples = {
  async getRecentActivity() {
    try {
      const response = await ApiHelpers.getRecentActivity();
      console.log('Recent activity:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to fetch recent activity:', error);
      throw error;
    }
  },

  async getAuditLogsForUser(userId: string) {
    try {
      const response = await ApiHelpers.getAuditLogsByUser(userId);
      console.log('User audit logs:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to fetch user audit logs:', error);
      throw error;
    }
  },

  async getAuditLogsForResource(resourceType: string, resourceId?: string) {
    try {
      const response = await ApiHelpers.getAuditLogsByResource(resourceType, resourceId);
      console.log('Resource audit logs:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to fetch resource audit logs:', error);
      throw error;
    }
  },
};

// Example 7: Advisory insights
export const advisoryExamples = {
  async generateFinancialInsights(transactionDescription: string, amount: number) {
    try {
      const response = await ApiHelpers.generateSuggestions({
        transaction_description: transactionDescription,
        amount,
        context: 'financial_analysis',
      });
      console.log('Generated insights:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to generate insights:', error);
      throw error;
    }
  },

  async getAdvisoryInsights() {
    try {
      const response = await ApiHelpers.getAdvisoryInsights();
      console.log('Advisory insights:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to fetch advisory insights:', error);
      throw error;
    }
  },
};

// Example 8: Tax compliance
export const taxComplianceExamples = {
  async getTaxRules() {
    try {
      const response = await ApiHelpers.getTaxRules();
      console.log('Tax rules:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to fetch tax rules:', error);
      throw error;
    }
  },

  async createTaxFiling(filingData: Partial<TaxFiling>) {
    try {
      const response = await ApiHelpers.createTaxFiling(filingData);
      console.log('Tax filing created:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to create tax filing:', error);
      throw error;
    }
  },

  async submitTaxFiling(filingId: string) {
    try {
      const response = await ApiHelpers.submitTaxFiling(filingId);
      console.log('Tax filing submitted:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to submit tax filing:', error);
      throw error;
    }
  },
};

// Example 9: React component integration
export const reactComponentExamples = {
  // Example React hook for transactions
  async useTransactions() {
    const [transactions, setTransactions] = useState<Transaction[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
      const fetchTransactions = async () => {
        try {
          setLoading(true);
          setError(null);
          const response = await ApiHelpers.getTransactions();
          setTransactions(response.data);
        } catch (err: any) {
          setError(err.message);
        } finally {
          setLoading(false);
        }
      };

      fetchTransactions();
    }, []);

    return { transactions, loading, error };
  },

  // Example React hook for audit logs
  async useAuditLogs() {
    const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
      const fetchAuditLogs = async () => {
        try {
          setLoading(true);
          setError(null);
          const response = await ApiHelpers.getAuditLogs();
          setAuditLogs(response.data);
        } catch (err: any) {
          setError(err.message);
        } finally {
          setLoading(false);
        }
      };

      fetchAuditLogs();
    }, []);

    return { auditLogs, loading, error };
  },
};

// Example 10: Context management
export const contextManagementExamples = {
  // Set tenant context from user login
  async setTenantFromUser(user: any) {
    if (user.tenant_id) {
      ApiHelpers.setTenantContext(user.tenant_id);
      console.log('Tenant context set:', user.tenant_id);
    }
  },

  // Clear context on logout
  async clearContext() {
    ApiHelpers.clearTenantContext();
    console.log('Tenant context cleared');
  },

  // Check context availability
  async checkContext() {
    const hasTenant = ApiHelpers.hasTenantContext();
    const isAuthenticated = ApiHelpers.isAuthenticated();
    
    console.log('Has tenant context:', hasTenant);
    console.log('Is authenticated:', isAuthenticated);
    
    return { hasTenant, isAuthenticated };
  },
};

// Export all examples
export default {
  basicApiExamples,
  advancedApiExamples,
  errorHandlingExamples,
  batchOperationExamples,
  fileUploadExamples,
  auditTrailExamples,
  advisoryExamples,
  taxComplianceExamples,
  reactComponentExamples,
  contextManagementExamples,
};
