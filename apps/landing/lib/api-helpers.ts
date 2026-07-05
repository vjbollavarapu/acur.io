/**
 * TypeScript API Helpers for Acurio Frontend
 * 
 * Enhanced API utilities with automatic tenant context injection
 * and SimpleJWT token refresh handling.
 */

import {
  fetchWithTenant,
  fetchWithTenantGet,
  fetchWithTenantPost,
  fetchWithTenantPut,
  fetchWithTenantPatch,
  fetchWithTenantDelete,
  ApiResponse,
  FetchOptions,
  tenantManager,
  tokenManager,
} from './api';

// API Base URLs
const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api';
const API_V1_URL = `${API_BASE_URL}/v1`;

// Type definitions for common API responses
export interface Transaction {
  id: string;
  tenant_id: string;
  source: 'BANK' | 'INVOICE' | 'RECEIPT' | 'PAYROLL';
  reference_no: string;
  amount: number;
  currency: string;
  txn_date: string;
  status: 'unmatched' | 'matched' | 'review' | 'rejected';
  description?: string;
  ai_processed: boolean;
  ai_confidence?: number;
  ai_reasoning?: string;
  created_at: string;
  updated_at: string;
}

export interface TaxRule {
  id: string;
  tenant_id: string;
  country_code: string;
  jurisdiction: string;
  rule_name: string;
  rate: number;
  effective_date: string;
  expiry_date?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface TaxFiling {
  id: string;
  tenant_id: string;
  period_start: string;
  period_end: string;
  liability_amount: number;
  filing_status: 'pending' | 'submitted' | 'approved' | 'rejected';
  tax_year: number;
  jurisdiction: string;
  country_code: string;
  due_date: string;
  submitted_at?: string;
  created_at: string;
  updated_at: string;
}

export interface AdvisoryInsight {
  id: string;
  tenant_id: string;
  category: 'CASHFLOW' | 'TAX_OPTIMIZATION' | 'FORECAST';
  recommendation: string;
  ai_reasoning: string;
  confidence_score: number;
  priority: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  status: 'PENDING' | 'REVIEWED' | 'IMPLEMENTED' | 'REJECTED';
  generated_at: string;
  created_at: string;
  updated_at: string;
}

export interface AuditLog {
  id: string;
  tenant_id: string;
  action: 'CREATE' | 'READ' | 'UPDATE' | 'DELETE';
  model_name: string;
  record_id: string;
  changes: Record<string, any>;
  actor: {
    id: string;
    username: string;
    email: string;
  };
  ip_address?: string;
  user_agent?: string;
  timestamp: string;
}

// API Helper Functions
export class ApiHelpers {
  /**
   * Get current tenant ID from context
   */
  static getCurrentTenantId(): string | null {
    return tenantManager.getTenantId();
  }

  /**
   * Set tenant context for API calls
   */
  static setTenantContext(tenantId: string): void {
    tenantManager.setTenantId(tenantId);
  }

  /**
   * Clear tenant context
   */
  static clearTenantContext(): void {
    tenantManager.clearTenantId();
  }

  /**
   * Check if user is authenticated
   */
  static isAuthenticated(): boolean {
    return tokenManager.isAuthenticated();
  }

  /**
   * Check if tenant context is available
   */
  static hasTenantContext(): boolean {
    return tenantManager.hasTenant();
  }

  // Transaction API helpers
  static async getTransactions(options: FetchOptions = {}): Promise<ApiResponse<Transaction[]>> {
    return fetchWithTenantGet<Transaction[]>(`${API_V1_URL}/reconciliation/transactions/`, options);
  }

  static async getTransaction(id: string, options: FetchOptions = {}): Promise<ApiResponse<Transaction>> {
    return fetchWithTenantGet<Transaction>(`${API_V1_URL}/reconciliation/transactions/${id}/`, options);
  }

  static async createTransaction(data: Partial<Transaction>, options: FetchOptions = {}): Promise<ApiResponse<Transaction>> {
    return fetchWithTenantPost<Transaction>(`${API_V1_URL}/reconciliation/transactions/`, data, options);
  }

  static async updateTransaction(id: string, data: Partial<Transaction>, options: FetchOptions = {}): Promise<ApiResponse<Transaction>> {
    return fetchWithTenantPut<Transaction>(`${API_V1_URL}/reconciliation/transactions/${id}/`, data, options);
  }

  static async deleteTransaction(id: string, options: FetchOptions = {}): Promise<ApiResponse<void>> {
    return fetchWithTenantDelete<void>(`${API_V1_URL}/reconciliation/transactions/${id}/`, options);
  }

  static async runReconciliation(transactionIds: string[], options: FetchOptions = {}): Promise<ApiResponse<any>> {
    return fetchWithTenantPost(`${API_V1_URL}/reconciliation/transactions/run_reconciliation/`, {
      transaction_ids: transactionIds
    }, options);
  }

  // Tax Rules API helpers
  static async getTaxRules(options: FetchOptions = {}): Promise<ApiResponse<TaxRule[]>> {
    return fetchWithTenantGet<TaxRule[]>(`${API_V1_URL}/compliance/tax-rules/`, options);
  }

  static async getTaxRule(id: string, options: FetchOptions = {}): Promise<ApiResponse<TaxRule>> {
    return fetchWithTenantGet<TaxRule>(`${API_V1_URL}/compliance/tax-rules/${id}/`, options);
  }

  static async createTaxRule(data: Partial<TaxRule>, options: FetchOptions = {}): Promise<ApiResponse<TaxRule>> {
    return fetchWithTenantPost<TaxRule>(`${API_V1_URL}/compliance/tax-rules/`, data, options);
  }

  static async updateTaxRule(id: string, data: Partial<TaxRule>, options: FetchOptions = {}): Promise<ApiResponse<TaxRule>> {
    return fetchWithTenantPut<TaxRule>(`${API_V1_URL}/compliance/tax-rules/${id}/`, data, options);
  }

  static async deleteTaxRule(id: string, options: FetchOptions = {}): Promise<ApiResponse<void>> {
    return fetchWithTenantDelete<void>(`${API_V1_URL}/compliance/tax-rules/${id}/`, options);
  }

  // Tax Filings API helpers
  static async getTaxFilings(options: FetchOptions = {}): Promise<ApiResponse<TaxFiling[]>> {
    return fetchWithTenantGet<TaxFiling[]>(`${API_V1_URL}/compliance/tax-filings/`, options);
  }

  static async getTaxFiling(id: string, options: FetchOptions = {}): Promise<ApiResponse<TaxFiling>> {
    return fetchWithTenantGet<TaxFiling>(`${API_V1_URL}/compliance/tax-filings/${id}/`, options);
  }

  static async createTaxFiling(data: Partial<TaxFiling>, options: FetchOptions = {}): Promise<ApiResponse<TaxFiling>> {
    return fetchWithTenantPost<TaxFiling>(`${API_V1_URL}/compliance/tax-filings/`, data, options);
  }

  static async updateTaxFiling(id: string, data: Partial<TaxFiling>, options: FetchOptions = {}): Promise<ApiResponse<TaxFiling>> {
    return fetchWithTenantPut<TaxFiling>(`${API_V1_URL}/compliance/tax-filings/${id}/`, data, options);
  }

  static async submitTaxFiling(id: string, options: FetchOptions = {}): Promise<ApiResponse<TaxFiling>> {
    return fetchWithTenantPost<TaxFiling>(`${API_V1_URL}/compliance/tax-filings/${id}/submit/`, {}, options);
  }

  // Advisory Insights API helpers
  static async getAdvisoryInsights(options: FetchOptions = {}): Promise<ApiResponse<AdvisoryInsight[]>> {
    return fetchWithTenantGet<AdvisoryInsight[]>(`${API_V1_URL}/advisory/insights/`, options);
  }

  static async getAdvisoryInsight(id: string, options: FetchOptions = {}): Promise<ApiResponse<AdvisoryInsight>> {
    return fetchWithTenantGet<AdvisoryInsight>(`${API_V1_URL}/advisory/insights/${id}/`, options);
  }

  static async generateSuggestions(data: {
    transaction_description: string;
    amount: number;
    context?: string;
  }, options: FetchOptions = {}): Promise<ApiResponse<AdvisoryInsight[]>> {
    return fetchWithTenantPost<AdvisoryInsight[]>(`${API_V1_URL}/advisory/suggestions/generate_suggestions/`, data, options);
  }

  // Audit Logs API helpers
  static async getAuditLogs(options: FetchOptions = {}): Promise<ApiResponse<AuditLog[]>> {
    return fetchWithTenantGet<AuditLog[]>(`${API_V1_URL}/audit-trail/logs/`, options);
  }

  static async getAuditLog(id: string, options: FetchOptions = {}): Promise<ApiResponse<AuditLog>> {
    return fetchWithTenantGet<AuditLog>(`${API_V1_URL}/audit-trail/logs/${id}/`, options);
  }

  static async getRecentActivity(options: FetchOptions = {}): Promise<ApiResponse<AuditLog[]>> {
    return fetchWithTenantGet<AuditLog[]>(`${API_V1_URL}/audit-trail/logs/recent_activity/`, options);
  }

  static async getAuditLogsByUser(userId: string, options: FetchOptions = {}): Promise<ApiResponse<AuditLog[]>> {
    return fetchWithTenantGet<AuditLog[]>(`${API_V1_URL}/audit-trail/logs/filter_by_user/?user_id=${userId}`, options);
  }

  static async getAuditLogsByResource(resourceType: string, resourceId?: string, options: FetchOptions = {}): Promise<ApiResponse<AuditLog[]>> {
    const params = new URLSearchParams({ resource_type: resourceType });
    if (resourceId) {
      params.append('resource_id', resourceId);
    }
    return fetchWithTenantGet<AuditLog[]>(`${API_V1_URL}/audit-trail/logs/filter_by_resource/?${params}`, options);
  }

  // Dashboard API helpers
  static async getDashboardData(options: FetchOptions = {}): Promise<ApiResponse<any>> {
    return fetchWithTenantGet(`${API_V1_URL}/core/dashboard/`, options);
  }

  static async getHealthCheck(options: FetchOptions = {}): Promise<ApiResponse<any>> {
    return fetchWithTenantGet(`${API_V1_URL}/core/health/`, options);
  }

  // File upload helper
  static async uploadFile(file: File, endpoint: string, onProgress?: (progress: number) => void, options: FetchOptions = {}): Promise<ApiResponse<any>> {
    const formData = new FormData();
    formData.append('file', file);

    return fetchWithTenant(endpoint, {
      ...options,
      method: 'POST',
      body: formData,
      headers: {
        // Don't set Content-Type for FormData, let browser set it
        ...options.headers,
      },
    });
  }

  // Batch operations helper
  static async batchOperation<T>(operations: Array<{
    method: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
    url: string;
    data?: any;
  }>, options: FetchOptions = {}): Promise<ApiResponse<T[]>> {
    const promises = operations.map(op => {
      switch (op.method) {
        case 'GET':
          return fetchWithTenantGet<T>(op.url, options);
        case 'POST':
          return fetchWithTenantPost<T>(op.url, op.data, options);
        case 'PUT':
          return fetchWithTenantPut<T>(op.url, op.data, options);
        case 'PATCH':
          return fetchWithTenantPatch<T>(op.url, op.data, options);
        case 'DELETE':
          return fetchWithTenantDelete<T>(op.url, options);
        default:
          throw new Error(`Unsupported method: ${op.method}`);
      }
    });

    const results = await Promise.all(promises);
    return {
      data: results.map(r => r.data),
      status: 200,
    };
  }
}

// Export individual helpers for convenience
export const {
  getTransactions,
  getTransaction,
  createTransaction,
  updateTransaction,
  deleteTransaction,
  runReconciliation,
  getTaxRules,
  getTaxRule,
  createTaxRule,
  updateTaxRule,
  deleteTaxRule,
  getTaxFilings,
  getTaxFiling,
  createTaxFiling,
  updateTaxFiling,
  submitTaxFiling,
  getAdvisoryInsights,
  getAdvisoryInsight,
  generateSuggestions,
  getAuditLogs,
  getAuditLog,
  getRecentActivity,
  getAuditLogsByUser,
  getAuditLogsByResource,
  getDashboardData,
  getHealthCheck,
  uploadFile,
  batchOperation,
} = ApiHelpers;

// Export the main class and utilities
export default ApiHelpers;
