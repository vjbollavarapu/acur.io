"use client"

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import { useUserProfile, useWhoami } from './hooks'
import { apiClient } from './api-client'

interface Membership {
  id: string
  tenant: {
    id: string
    name: string
    domain: string
    slug: string
  }
  role: string
  is_active: boolean
  is_primary: boolean
  plan: string
  created_at: string
}

interface Tenant {
  id: string
  name: string
  domain: string
  role: string
  is_active: boolean
  is_primary: boolean
  plan: string
  created_at: string
}

interface TenantContextType {
  activeTenant: Tenant | null
  tenants: Tenant[]
  isLoading: boolean
  setActiveTenant: (tenant: Tenant) => void
  switchTenant: (tenantId: string) => void
  refreshTenants: () => void
}

const TenantContext = createContext<TenantContextType | undefined>(undefined)

export const useTenant = () => {
  const context = useContext(TenantContext)
  if (context === undefined) {
    throw new Error('useTenant must be used within a TenantProvider')
  }
  return context
}

interface TenantProviderProps {
  children: ReactNode
}

export const TenantProvider: React.FC<TenantProviderProps> = ({ children }) => {
  const [activeTenant, setActiveTenantState] = useState<Tenant | null>(null)
  const [tenants, setTenants] = useState<Tenant[]>([])
  const { user, mutate: mutateUser } = useUserProfile()
  const { user: whoamiUser, error, isLoading, mutate: mutateWhoami } = useWhoami()

  // Process user data from whoami endpoint
  useEffect(() => {
    if (whoamiUser && whoamiUser.memberships && whoamiUser.memberships.length > 0) {
      // Transform memberships to tenants format
      const transformedTenants: Tenant[] = whoamiUser.memberships.map((membership: Membership) => ({
        id: membership.tenant.id,
        name: membership.tenant.name,
        domain: membership.tenant.domain,
        role: membership.role,
        is_active: membership.is_active,
        is_primary: membership.is_primary,
        plan: membership.plan || 'Standard',
        created_at: membership.created_at
      }))
      
      setTenants(transformedTenants)
      
      // Set active tenant from localStorage or default to primary
      const storedTenantId = localStorage.getItem('active_tenant_id')
      let tenantToSet = null
      
      if (storedTenantId) {
        tenantToSet = transformedTenants.find(t => t.id === storedTenantId)
      }
      
      // Fallback to primary tenant or first tenant
      if (!tenantToSet) {
        tenantToSet = transformedTenants.find(t => t.is_primary) || transformedTenants[0]
      }
      
      if (tenantToSet) {
        setActiveTenantState(tenantToSet)
        localStorage.setItem('active_tenant_id', tenantToSet.id)
        // Set X-Tenant-ID header for API requests
        apiClient.setTenantId(tenantToSet.id)
      }
    } else if (whoamiUser && (!whoamiUser.memberships || whoamiUser.memberships.length === 0)) {
      // No memberships - user needs to join an organization
      setTenants([])
      setActiveTenantState(null)
    } else if (error) {
      console.error('Error fetching user data:', error)
      // Fallback to mock data for development
      const mockTenants = [
        {
          id: 'mock-tenant-1',
          name: 'Demo Company',
          domain: 'demo.com',
          role: 'admin',
          is_active: true,
          is_primary: true,
          plan: 'Standard',
          created_at: new Date().toISOString()
        }
      ]
      setTenants(mockTenants)
      setActiveTenantState(mockTenants[0])
    }
  }, [whoamiUser, error])

  const setActiveTenant = (tenant: Tenant) => {
    setActiveTenantState(tenant)
    localStorage.setItem('active_tenant_id', tenant.id)
    // Set X-Tenant-ID header for API requests
    apiClient.setTenantId(tenant.id)
  }

  const switchTenant = (tenantId: string) => {
    const tenant = tenants.find(t => t.id === tenantId)
    if (tenant) {
      setActiveTenant(tenant)
    }
  }

  const refreshTenants = async () => {
    await mutateWhoami()
  }

  const value: TenantContextType = {
    activeTenant,
    tenants,
    isLoading,
    setActiveTenant,
    switchTenant,
    refreshTenants
  }

  return (
    <TenantContext.Provider value={value}>
      {children}
    </TenantContext.Provider>
  )
}
