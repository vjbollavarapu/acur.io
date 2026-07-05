/**
 * Unified API Service Layer for Acurio Frontend
 * 
 * Provides a centralized API client with automatic authentication,
 * tenant context, and error handling.
 */

// Types
export interface ApiResponse<T = any> {
  data: T;
  status: number;
  message?: string;
}

export interface ApiError {
  status: number;
  message: string;
  details?: any;
}

export interface User {
  id: string;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  tenant_id: string;
}

export interface LoginRequest {
  email: string;
  password: string;
  mfa_code?: string;
}

export interface LoginResponse {
  access: string;
  refresh: string;
  user: User;
}

export interface RefreshResponse {
  access: string;
  refresh: string;
}

// API Error Class
export class ApiError extends Error {
  public status: number;
  public details?: any;

  constructor(status: number, message: string, details?: any) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.details = details;
  }
}

// Token Management
class TokenManager {
  private static instance: TokenManager;
  private accessToken: string | null = null;
  private refreshToken: string | null = null;

  static getInstance(): TokenManager {
    if (!TokenManager.instance) {
      TokenManager.instance = new TokenManager();
    }
    return TokenManager.instance;
  }

  setTokens(access: string, refresh: string) {
    this.accessToken = access;
    this.refreshToken = refresh;
    
    // Store in localStorage for persistence
    if (typeof window !== 'undefined') {
      localStorage.setItem('access_token', access);
      localStorage.setItem('refresh_token', refresh);
    }
  }

  getAccessToken(): string | null {
    if (this.accessToken) return this.accessToken;
    
    // Try to get from localStorage
    if (typeof window !== 'undefined') {
      return localStorage.getItem('access_token');
    }
    
    return null;
  }

  getRefreshToken(): string | null {
    if (this.refreshToken) return this.refreshToken;
    
    // Try to get from localStorage
    if (typeof window !== 'undefined') {
      return localStorage.getItem('refresh_token');
    }
    
    return null;
  }

  clearTokens() {
    this.accessToken = null;
    this.refreshToken = null;
    
    if (typeof window !== 'undefined') {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
    }
  }

  hasTokens(): boolean {
    return !!(this.getAccessToken() && this.getRefreshToken());
  }
}

// Tenant Context Management
class TenantManager {
  private static instance: TenantManager;
  private tenantId: string | null = null;

  static getInstance(): TenantManager {
    if (!TenantManager.instance) {
      TenantManager.instance = new TenantManager();
    }
    return TenantManager.instance;
  }

  setTenantId(tenantId: string) {
    this.tenantId = tenantId;
    
    if (typeof window !== 'undefined') {
      localStorage.setItem('tenant_id', tenantId);
    }
  }

  getTenantId(): string | null {
    if (this.tenantId) return this.tenantId;
    
    if (typeof window !== 'undefined') {
      return localStorage.getItem('tenant_id');
    }
    
    return null;
  }

  clearTenantId() {
    this.tenantId = null;
    
    if (typeof window !== 'undefined') {
      localStorage.removeItem('tenant_id');
    }
  }

  hasTenantId(): boolean {
    return !!this.getTenantId();
  }
}

// Main API Client
class ApiClient {
  private baseURL: string;
  private tokenManager: TokenManager;
  private tenantManager: TenantManager;

  constructor() {
    this.baseURL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';
    this.tokenManager = TokenManager.getInstance();
    this.tenantManager = TenantManager.getInstance();
  }

  private async makeRequest<T>(
    url: string,
    options: RequestInit = {}
  ): Promise<ApiResponse<T>> {
    const fullUrl = url.startsWith('http') ? url : `${this.baseURL}${url}`;
    
    // Prepare headers
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    // Add authorization header
    const accessToken = this.tokenManager.getAccessToken();
    if (accessToken) {
      headers['Authorization'] = `Bearer ${accessToken}`;
    }

    // Add tenant ID header
    const tenantId = this.tenantManager.getTenantId();
    if (tenantId) {
      headers['X-Tenant-ID'] = tenantId;
    }

    try {
      const response = await fetch(fullUrl, {
        ...options,
        headers,
      });

      // Handle token refresh for 401 errors
      if (response.status === 401 && this.tokenManager.hasTokens()) {
        const refreshed = await this.refreshToken();
        if (refreshed) {
          // Retry the original request with new token
          const newHeaders = { ...headers };
          const newAccessToken = this.tokenManager.getAccessToken();
          if (newAccessToken) {
            newHeaders['Authorization'] = `Bearer ${newAccessToken}`;
          }
          
          const retryResponse = await fetch(fullUrl, {
            ...options,
            headers: newHeaders,
          });
          
          return this.handleResponse<T>(retryResponse);
        }
      }

      return this.handleResponse<T>(response);
    } catch (error) {
      if (error instanceof ApiError) {
        throw error;
      }
      throw new ApiError(0, 'Network error', error);
    }
  }

  private async handleResponse<T>(response: Response): Promise<ApiResponse<T>> {
    let data: any;
    
    try {
      data = await response.json();
    } catch {
      data = null;
    }

    if (!response.ok) {
      const message = data?.message || data?.detail || `HTTP ${response.status}`;
      throw new ApiError(response.status, message, data);
    }

    return {
      data,
      status: response.status,
      message: data?.message,
    };
  }

  private async refreshToken(): Promise<boolean> {
    const refreshToken = this.tokenManager.getRefreshToken();
    if (!refreshToken) return false;

    try {
      const response = await fetch(`${this.baseURL}/accounts/auth/refresh/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ refresh: refreshToken }),
      });

      if (response.ok) {
        const data: RefreshResponse = await response.json();
        this.tokenManager.setTokens(data.access, data.refresh);
        return true;
      } else {
        // Refresh failed, clear tokens
        this.tokenManager.clearTokens();
        this.tenantManager.clearTenantId();
        return false;
      }
    } catch {
      this.tokenManager.clearTokens();
      this.tenantManager.clearTenantId();
      return false;
    }
  }

  // HTTP Methods
  async get<T>(url: string): Promise<ApiResponse<T>> {
    return this.makeRequest<T>(url, { method: 'GET' });
  }

  async post<T>(url: string, data?: any): Promise<ApiResponse<T>> {
    return this.makeRequest<T>(url, {
      method: 'POST',
      body: data ? JSON.stringify(data) : undefined,
    });
  }

  async put<T>(url: string, data?: any): Promise<ApiResponse<T>> {
    return this.makeRequest<T>(url, {
      method: 'PUT',
      body: data ? JSON.stringify(data) : undefined,
    });
  }

  async patch<T>(url: string, data?: any): Promise<ApiResponse<T>> {
    return this.makeRequest<T>(url, {
      method: 'PATCH',
      body: data ? JSON.stringify(data) : undefined,
    });
  }

  async del<T>(url: string): Promise<ApiResponse<T>> {
    return this.makeRequest<T>(url, { method: 'DELETE' });
  }

  // Authentication Methods
  async login(credentials: LoginRequest): Promise<ApiResponse<LoginResponse>> {
    const response = await this.post<LoginResponse>('/accounts/auth/login/', credentials);
    
    if (response.data.access && response.data.refresh) {
      this.tokenManager.setTokens(response.data.access, response.data.refresh);
      
      if (response.data.user.tenant_id) {
        this.tenantManager.setTenantId(response.data.user.tenant_id);
      }
    }
    
    return response;
  }

  async logout(): Promise<ApiResponse<void>> {
    try {
      await this.post('/accounts/auth/logout/');
    } catch (error) {
      // Continue with logout even if API call fails
    } finally {
      this.tokenManager.clearTokens();
      this.tenantManager.clearTenantId();
    }
    
    return { data: undefined, status: 200 };
  }

  async refresh(): Promise<ApiResponse<RefreshResponse>> {
    const refreshToken = this.tokenManager.getRefreshToken();
    if (!refreshToken) {
      throw new ApiError(401, 'No refresh token available');
    }

    const response = await this.post<RefreshResponse>('/accounts/auth/refresh/', {
      refresh: refreshToken,
    });

    if (response.data.access && response.data.refresh) {
      this.tokenManager.setTokens(response.data.access, response.data.refresh);
    }

    return response;
  }

  // Utility Methods
  isAuthenticated(): boolean {
    return this.tokenManager.hasTokens();
  }

  getCurrentUser(): User | null {
    // This would typically be stored in context or retrieved from API
    return null;
  }
}

// Create singleton instance
const apiClient = new ApiClient();

// Export typed helpers
export const api = {
  get: <T>(url: string) => apiClient.get<T>(url),
  post: <T>(url: string, data?: any) => apiClient.post<T>(url, data),
  put: <T>(url: string, data?: any) => apiClient.put<T>(url, data),
  patch: <T>(url: string, data?: any) => apiClient.patch<T>(url, data),
  del: <T>(url: string) => apiClient.del<T>(url),
  login: (credentials: LoginRequest) => apiClient.login(credentials),
  logout: () => apiClient.logout(),
  refresh: () => apiClient.refresh(),
  isAuthenticated: () => apiClient.isAuthenticated(),
  getCurrentUser: () => apiClient.getCurrentUser(),
};

// Example API methods
export const authApi = {
  login: (credentials: LoginRequest) => api.login(credentials),
  logout: () => api.logout(),
  refresh: () => api.refresh(),
};

export const userApi = {
  getProfile: () => api.get<User>('/accounts/users/me/'),
  updateProfile: (data: Partial<User>) => api.patch<User>('/accounts/users/me/', data),
  getUsers: () => api.get<User[]>('/accounts/users/'),
  getUser: (id: string) => api.get<User>(`/accounts/users/${id}/`),
};

export const tenantApi = {
  getTenants: () => api.get('/accounts/tenants/'),
  getCurrentTenant: () => api.get('/accounts/tenants/me/'),
  createTenant: (data: any) => api.post('/accounts/tenants/', data),
  updateTenant: (id: string, data: any) => api.patch(`/accounts/tenants/${id}/`, data),
};

export const reconciliationApi = {
  getTransactions: (params?: any) => api.get('/reconciliation/transactions/', params),
  createTransaction: (data: any) => api.post('/reconciliation/transactions/', data),
  getMatchResults: () => api.get('/reconciliation/match-results/'),
  runReconciliation: (data: any) => api.post('/reconciliation/transactions/run_reconciliation/', data),
};

export const complianceApi = {
  getTaxRules: () => api.get('/compliance/tax/rules/'),
  getTaxFilings: () => api.get('/compliance/tax/filings/'),
  createTaxFiling: (data: any) => api.post('/compliance/tax/filings/', data),
  runClassification: (data: any) => api.post('/compliance/tax/filings/run_ai_classification/', data),
};

export const advisoryApi = {
  getInsights: () => api.get('/advisory/insights/'),
  getReports: () => api.get('/advisory/reports/'),
  createInsight: (data: any) => api.post('/advisory/insights/', data),
  getSuggestions: () => api.get('/advisory/suggestions/'),
};

// Export the main API client instance
export default apiClient;

// Export tokenManager for external use
export const tokenManager = {
  getAccessToken: () => apiClient['tokenManager'].getAccessToken(),
  getRefreshToken: () => apiClient['tokenManager'].getRefreshToken(),
  setTokens: (access: string, refresh: string) => apiClient['tokenManager'].setTokens(access, refresh),
  clearTokens: () => apiClient['tokenManager'].clearTokens(),
  hasTokens: () => apiClient['tokenManager'].hasTokens(),
};

// Export tenantApiMethods for external use
export const tenantApiMethods = {
  getCurrentUser: () => api.get('/accounts/users/me/'),
  getTransactions: (params?: any) => api.get('/reconciliation/transactions/', params),
  createTransaction: (data: any) => api.post('/reconciliation/transactions/', data),
  runAIReconciliation: (transactionId: string) => api.post(`/reconciliation/transactions/${transactionId}/run_reconciliation/`),
  getTaxRules: () => api.get('/compliance/tax/rules/'),
  getInsights: () => api.get('/advisory/insights/'),
  getDashboard: () => api.get('/core/health/'),
  getReconciliationJobs: () => api.get('/reconciliation/jobs/'),
  getComplianceChecks: () => api.get('/compliance/checks/'),
};

// Export fetchWithTenant for external use
export const fetchWithTenant = (url: string, options: RequestInit = {}) => {
  return apiClient.makeRequest(url, options);
};