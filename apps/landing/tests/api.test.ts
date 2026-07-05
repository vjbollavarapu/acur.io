/**
 * API Client Tests for Acurio Frontend
 * 
 * Tests the API client functionality including authentication,
 * tenant context, error handling, and token management.
 */

import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { authApi, tenantApiMethods, tokenManager, tenantManager } from '../lib/api';

// Mock fetch globally
global.fetch = vi.fn();

describe('API Client Tests', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    // Clear any stored tokens
    tokenManager.clearTokens();
    tenantManager.clearTenantId();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  describe('Authentication API', () => {
    it('should login successfully with email', async () => {
      const mockResponse = {
        access: 'mock-access-token',
        refresh: 'mock-refresh-token',
        user: {
          id: 'user-123',
          email: 'test@example.com',
          username: 'testuser',
          first_name: 'Test',
          last_name: 'User',
          tenant_id: 'tenant-123'
        }
      };

      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: () => Promise.resolve(mockResponse)
      });

      const result = await authApi.login({
        email: 'test@example.com',
        password: 'password123'
      });

      expect(result.status).toBe(200);
      expect(result.data).toEqual(mockResponse);
      expect(fetch).toHaveBeenCalledWith(
        expect.stringContaining('/accounts/auth/login/'),
        expect.objectContaining({
          method: 'POST',
          headers: expect.objectContaining({
            'Content-Type': 'application/json'
          }),
          body: JSON.stringify({
            email: 'test@example.com',
            password: 'password123'
          })
        })
      );
    });

    it('should handle login errors', async () => {
      (global.fetch as any).mockResolvedValueOnce({
        ok: false,
        status: 400,
        json: () => Promise.resolve({
          non_field_errors: ['Invalid credentials.']
        })
      });

      await expect(authApi.login({
        email: 'test@example.com',
        password: 'wrongpassword'
      })).rejects.toThrow();
    });

    it('should refresh tokens successfully', async () => {
      const mockResponse = {
        access: 'new-access-token',
        refresh: 'new-refresh-token'
      };

      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: () => Promise.resolve(mockResponse)
      });

      // Set initial tokens
      tokenManager.setTokens({
        access: 'old-access-token',
        refresh: 'old-refresh-token'
      });

      const result = await authApi.refresh();

      expect(result.status).toBe(200);
      expect(result.data).toEqual(mockResponse);
    });

    it('should logout successfully', async () => {
      // Set tokens first
      tokenManager.setTokens({
        access: 'access-token',
        refresh: 'refresh-token'
      });

      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: () => Promise.resolve({})
      });

      const result = await authApi.logout();

      expect(result.status).toBe(200);
      // Tokens should be cleared
      expect(tokenManager.getAccessToken()).toBeNull();
      expect(tokenManager.getRefreshToken()).toBeNull();
    });
  });

  describe('Tenant API Methods', () => {
    beforeEach(() => {
      // Set up authentication
      tokenManager.setTokens({
        access: 'mock-access-token',
        refresh: 'mock-refresh-token'
      });
      tenantManager.setTenantId('tenant-123');
    });

    it('should get current user', async () => {
      const mockUser = {
        id: 'user-123',
        email: 'test@example.com',
        first_name: 'Test',
        last_name: 'User'
      };

      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: () => Promise.resolve(mockUser)
      });

      const result = await tenantApiMethods.getCurrentUser();

      expect(result.status).toBe(200);
      expect(result.data).toEqual(mockUser);
      expect(fetch).toHaveBeenCalledWith(
        expect.stringContaining('/accounts/users/me/'),
        expect.objectContaining({
          headers: expect.objectContaining({
            'Authorization': 'Bearer mock-access-token',
            'X-Tenant-ID': 'tenant-123'
          })
        })
      );
    });

    it('should get transactions', async () => {
      const mockTransactions = {
        count: 2,
        results: [
          {
            id: 'txn-1',
            reference_no: 'TXN-001',
            amount: '100.00',
            status: 'unmatched'
          },
          {
            id: 'txn-2',
            reference_no: 'TXN-002',
            amount: '200.00',
            status: 'matched'
          }
        ]
      };

      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: () => Promise.resolve(mockTransactions)
      });

      const result = await tenantApiMethods.getTransactions();

      expect(result.status).toBe(200);
      expect(result.data).toEqual(mockTransactions);
    });

    it('should create transaction', async () => {
      const transactionData = {
        source: 'BANK',
        reference_no: 'TXN-003',
        amount: '150.00',
        currency: 'USD',
        txn_date: '2024-01-01'
      };

      const mockResponse = {
        id: 'txn-3',
        ...transactionData,
        status: 'unmatched'
      };

      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        status: 201,
        json: () => Promise.resolve(mockResponse)
      });

      const result = await tenantApiMethods.createTransaction(transactionData);

      expect(result.status).toBe(201);
      expect(result.data).toEqual(mockResponse);
    });

    it('should run AI reconciliation', async () => {
      const mockResponse = {
        task_id: 'task-123',
        status: 'PENDING',
        message: 'Reconciliation task started'
      };

      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: () => Promise.resolve(mockResponse)
      });

      const result = await tenantApiMethods.runAIReconciliation('txn-1');

      expect(result.status).toBe(200);
      expect(result.data).toEqual(mockResponse);
    });

    it('should get tax rules', async () => {
      const mockTaxRules = {
        count: 1,
        results: [
          {
            id: 'rule-1',
            name: 'Office Supplies',
            tax_rate: 0.10,
            is_active: true
          }
        ]
      };

      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: () => Promise.resolve(mockTaxRules)
      });

      const result = await tenantApiMethods.getTaxRules();

      expect(result.status).toBe(200);
      expect(result.data).toEqual(mockTaxRules);
    });

    it('should get advisory insights', async () => {
      const mockInsights = {
        count: 1,
        results: [
          {
            id: 'insight-1',
            category: 'TAX_OPTIMIZATION',
            title: 'Tax Optimization Opportunity',
            recommendation: 'Consider accelerating expenses',
            ai_confidence: 0.85
          }
        ]
      };

      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: () => Promise.resolve(mockInsights)
      });

      const result = await tenantApiMethods.getInsights();

      expect(result.status).toBe(200);
      expect(result.data).toEqual(mockInsights);
    });
  });

  describe('Token Management', () => {
    it('should store and retrieve tokens', () => {
      const tokens = {
        access: 'access-token',
        refresh: 'refresh-token'
      };

      tokenManager.setTokens(tokens);

      expect(tokenManager.getAccessToken()).toBe('access-token');
      expect(tokenManager.getRefreshToken()).toBe('refresh-token');
    });

    it('should clear tokens', () => {
      tokenManager.setTokens({
        access: 'access-token',
        refresh: 'refresh-token'
      });

      tokenManager.clearTokens();

      expect(tokenManager.getAccessToken()).toBeNull();
      expect(tokenManager.getRefreshToken()).toBeNull();
    });

    it('should check if tokens exist', () => {
      expect(tokenManager.hasTokens()).toBe(false);

      tokenManager.setTokens({
        access: 'access-token',
        refresh: 'refresh-token'
      });

      expect(tokenManager.hasTokens()).toBe(true);
    });
  });

  describe('Tenant Management', () => {
    it('should store and retrieve tenant ID', () => {
      const tenantId = 'tenant-123';

      tenantManager.setTenantId(tenantId);

      expect(tenantManager.getTenantId()).toBe(tenantId);
    });

    it('should clear tenant ID', () => {
      tenantManager.setTenantId('tenant-123');
      tenantManager.clearTenantId();

      expect(tenantManager.getTenantId()).toBeNull();
    });

    it('should check if tenant ID exists', () => {
      expect(tenantManager.hasTenantId()).toBe(false);

      tenantManager.setTenantId('tenant-123');

      expect(tenantManager.hasTenantId()).toBe(true);
    });
  });

  describe('Error Handling', () => {
    it('should handle network errors', async () => {
      (global.fetch as any).mockRejectedValueOnce(new Error('Network error'));

      await expect(authApi.login({
        email: 'test@example.com',
        password: 'password123'
      })).rejects.toThrow('Network error');
    });

    it('should handle HTTP errors', async () => {
      (global.fetch as any).mockResolvedValueOnce({
        ok: false,
        status: 500,
        statusText: 'Internal Server Error'
      });

      await expect(tenantApiMethods.getCurrentUser()).rejects.toThrow();
    });

    it('should handle JSON parsing errors', async () => {
      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: () => Promise.reject(new Error('Invalid JSON'))
      });

      await expect(tenantApiMethods.getTransactions()).rejects.toThrow();
    });
  });

  describe('Request Headers', () => {
    beforeEach(() => {
      tokenManager.setTokens({
        access: 'mock-access-token',
        refresh: 'mock-refresh-token'
      });
      tenantManager.setTenantId('tenant-123');
    });

    it('should include authentication headers', async () => {
      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: () => Promise.resolve({})
      });

      await tenantApiMethods.getCurrentUser();

      expect(fetch).toHaveBeenCalledWith(
        expect.any(String),
        expect.objectContaining({
          headers: expect.objectContaining({
            'Authorization': 'Bearer mock-access-token',
            'X-Tenant-ID': 'tenant-123'
          })
        })
      );
    });

    it('should not include tenant headers for public endpoints', async () => {
      (global.fetch as any).mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: () => Promise.resolve({})
      });

      await authApi.login({
        email: 'test@example.com',
        password: 'password123'
      });

      expect(fetch).toHaveBeenCalledWith(
        expect.any(String),
        expect.objectContaining({
          headers: expect.not.objectContaining({
            'X-Tenant-ID': expect.any(String)
          })
        })
      );
    });
  });
});
