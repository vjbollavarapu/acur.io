'use client';

import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { api } from '@/lib/api';
import { toast } from 'sonner';

// Types
export interface Tenant {
  id: string;
  name: string;
  slug: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  settings?: {
    timezone?: string;
    currency?: string;
    date_format?: string;
  };
}

export interface TenantMembership {
  id: string;
  tenant: Tenant;
  user: string;
  role: 'owner' | 'admin' | 'member' | 'viewer';
  is_primary: boolean;
  permissions: string[];
  created_at: string;
  updated_at: string;
}

interface TenantContextType {
  // State
  activeTenant: Tenant | null;
  availableTenants: Tenant[];
  memberships: TenantMembership[];
  isLoading: boolean;
  error: string | null;

  // Actions
  switchTenant: (tenantId: string) => Promise<void>;
  refreshTenants: () => Promise<void>;
  clearError: () => void;
}

// Create Context
const TenantContext = createContext<TenantContextType | undefined>(undefined);

// Provider Component
export function TenantProvider({ children }: { children: React.ReactNode }) {
  const [activeTenant, setActiveTenant] = useState<Tenant | null>(null);
  const [availableTenants, setAvailableTenants] = useState<Tenant[]>([]);
  const [memberships, setMemberships] = useState<TenantMembership[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Load user's memberships and tenants
  const loadTenants = useCallback(async () => {
    try {
      setIsLoading(true);
      setError(null);

      // Get user's memberships
      const membershipsResponse = await api.get<TenantMembership[]>('/accounts/memberships/');
      const userMemberships = membershipsResponse.data;
      setMemberships(userMemberships);

      // Extract available tenants from memberships
      const tenants = userMemberships.map(membership => membership.tenant);
      setAvailableTenants(tenants);

      // Set active tenant (primary or first available)
      const primaryMembership = userMemberships.find(m => m.is_primary);
      const defaultTenant = primaryMembership?.tenant || tenants[0];
      
      if (defaultTenant) {
        setActiveTenant(defaultTenant);
        // Update API client with tenant context
        updateApiTenantContext(defaultTenant.id);
      }
    } catch (error: any) {
      console.error('Failed to load tenants:', error);
      setError(error.message || 'Failed to load tenants');
      toast.error('Failed to load tenant information');
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Update API client tenant context
  const updateApiTenantContext = (tenantId: string) => {
    // Store in localStorage for persistence
    if (typeof window !== 'undefined') {
      localStorage.setItem('active_tenant_id', tenantId);
    }
  };

  // Switch to a different tenant
  const switchTenant = useCallback(async (tenantId: string) => {
    try {
      setIsLoading(true);
      setError(null);

      // Find the tenant
      const tenant = availableTenants.find(t => t.id === tenantId);
      if (!tenant) {
        throw new Error('Tenant not found');
      }

      // Call API to set active tenant
      await api.post('/accounts/active-tenant/', {
        tenant_id: tenantId,
      });

      // Update local state
      setActiveTenant(tenant);
      updateApiTenantContext(tenantId);

      // Show success message
      toast.success(`Switched to ${tenant.name}`);
    } catch (error: any) {
      console.error('Failed to switch tenant:', error);
      const errorMessage = error.message || 'Failed to switch tenant';
      setError(errorMessage);
      toast.error(errorMessage);
    } finally {
      setIsLoading(false);
    }
  }, [availableTenants]);

  // Refresh tenants data
  const refreshTenants = useCallback(async () => {
    await loadTenants();
  }, [loadTenants]);

  // Clear error
  const clearError = useCallback(() => {
    setError(null);
  }, []);

  // Load tenants on mount
  useEffect(() => {
    loadTenants();
  }, [loadTenants]);

  // Restore active tenant from localStorage on mount
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const storedTenantId = localStorage.getItem('active_tenant_id');
      if (storedTenantId && availableTenants.length > 0) {
        const storedTenant = availableTenants.find(t => t.id === storedTenantId);
        if (storedTenant) {
          setActiveTenant(storedTenant);
        }
      }
    }
  }, [availableTenants]);

  const value: TenantContextType = {
    // State
    activeTenant,
    availableTenants,
    memberships,
    isLoading,
    error,

    // Actions
    switchTenant,
    refreshTenants,
    clearError,
  };

  return (
    <TenantContext.Provider value={value}>
      {children}
    </TenantContext.Provider>
  );
}

// Hook to use tenant context
export function useTenant() {
  const context = useContext(TenantContext);
  if (context === undefined) {
    throw new Error('useTenant must be used within a TenantProvider');
  }
  return context;
}

// Hook for tenant-specific operations
export function useTenantOperations() {
  const { activeTenant, switchTenant, isLoading } = useTenant();

  const createTenant = useCallback(async (tenantData: Partial<Tenant>) => {
    try {
      const response = await api.post<Tenant>('/accounts/tenants/', tenantData);
      toast.success('Tenant created successfully');
      return response.data;
    } catch (error: any) {
      console.error('Failed to create tenant:', error);
      toast.error(error.message || 'Failed to create tenant');
      throw error;
    }
  }, []);

  const updateTenant = useCallback(async (tenantId: string, updates: Partial<Tenant>) => {
    try {
      const response = await api.patch<Tenant>(`/accounts/tenants/${tenantId}/`, updates);
      toast.success('Tenant updated successfully');
      return response.data;
    } catch (error: any) {
      console.error('Failed to update tenant:', error);
      toast.error(error.message || 'Failed to update tenant');
      throw error;
    }
  }, []);

  const inviteMember = useCallback(async (tenantId: string, email: string, role: string) => {
    try {
      const response = await api.post(`/accounts/tenants/${tenantId}/invite_member/`, {
        email,
        role,
      });
      toast.success('Member invitation sent');
      return response.data;
    } catch (error: any) {
      console.error('Failed to invite member:', error);
      toast.error(error.message || 'Failed to invite member');
      throw error;
    }
  }, []);

  return {
    activeTenant,
    switchTenant,
    createTenant,
    updateTenant,
    inviteMember,
    isLoading,
  };
}
