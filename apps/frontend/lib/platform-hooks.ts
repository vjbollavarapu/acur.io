import useSWR from 'swr'
import { apiClient, ApiError } from './api-client'

// Platform-specific API client with separate base URL
const PLATFORM_API_BASE_URL = process.env.NEXT_PUBLIC_PLATFORM_API_URL || 'http://localhost:8000'

class PlatformApiClient {
  private baseURL: string
  private token: string | null = null

  constructor(baseURL: string) {
    this.baseURL = baseURL
    if (typeof window !== 'undefined') {
      this.token = localStorage.getItem('platform_access_token')
    }
  }

  setToken(token: string | null) {
    this.token = token
    if (typeof window !== 'undefined') {
      if (token) {
        localStorage.setItem('platform_access_token', token)
        // Set cookie for server-side access
        document.cookie = `platform_access_token=${token}; path=/; max-age=${7 * 24 * 60 * 60}; secure; samesite=strict`
      } else {
        localStorage.removeItem('platform_access_token')
        // Remove cookie
        document.cookie = 'platform_access_token=; path=/; max-age=0'
      }
    }
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<{ data: T; status: number }> {
    const url = `${this.baseURL}${endpoint}`
    
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options.headers,
    }

    if (this.token) {
      headers.Authorization = `Bearer ${this.token}`
    }

    try {
      const response = await fetch(url, {
        ...options,
        headers,
      })

      const data = await response.json()

      if (!response.ok) {
        throw new ApiError(
          data.message || 'An error occurred',
          response.status,
          data
        )
      }

      return {
        data,
        status: response.status,
      }
    } catch (error) {
      if (error instanceof ApiError) {
        throw error
      }
      throw new ApiError(
        'Network error occurred',
        0,
        error
      )
    }
  }

  async get<T>(endpoint: string, options?: RequestInit) {
    return this.request<T>(endpoint, { method: 'GET', ...options })
  }

  async post<T>(endpoint: string, data?: any, options?: RequestInit) {
    return this.request<T>(endpoint, {
      method: 'POST',
      body: data ? JSON.stringify(data) : undefined,
      ...options,
    })
  }

  async put<T>(endpoint: string, data?: any, options?: RequestInit) {
    return this.request<T>(endpoint, {
      method: 'PUT',
      body: data ? JSON.stringify(data) : undefined,
      ...options,
    })
  }

  async delete<T>(endpoint: string, options?: RequestInit) {
    return this.request<T>(endpoint, { method: 'DELETE', ...options })
  }
}

export const platformApiClient = new PlatformApiClient(PLATFORM_API_BASE_URL)

// SWR fetcher function for platform APIs
const platformFetcher = async (url: string) => {
  try {
    const response = await platformApiClient.get(url)
    return response.data
  } catch (error) {
    if (error instanceof ApiError) {
      throw error
    }
    throw new ApiError('Failed to fetch platform data', 0, error)
  }
}

// Platform Tenants hooks
export const usePlatformTenants = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/platform/tenants/',
    platformFetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    tenants: data,
    error,
    isLoading,
    mutate,
  }
}

export const usePlatformTenant = (tenantId: string) => {
  const { data, error, isLoading, mutate } = useSWR(
    tenantId ? `/api/v1/platform/tenants/${tenantId}/` : null,
    platformFetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    tenant: data,
    error,
    isLoading,
    mutate,
  }
}

// Platform Finance hooks
export const usePlatformFinance = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/platform/finance/',
    platformFetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    finance: data,
    error,
    isLoading,
    mutate,
  }
}

export const usePlatformRevenue = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/platform/finance/revenue/',
    platformFetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    revenue: data,
    error,
    isLoading,
    mutate,
  }
}

// Platform AI Operations hooks
export const usePlatformAIOps = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/platform/ai-ops/',
    platformFetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    aiOps: data,
    error,
    isLoading,
    mutate,
  }
}

export const usePlatformAIInsights = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/platform/ai-ops/insights/',
    platformFetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    insights: data,
    error,
    isLoading,
    mutate,
  }
}

// Platform Analytics hooks
export const usePlatformAnalytics = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/platform/analytics/',
    platformFetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    analytics: data,
    error,
    isLoading,
    mutate,
  }
}

// Generic platform hook for custom endpoints
export const usePlatformData = (endpoint: string | null) => {
  const { data, error, isLoading, mutate } = useSWR(
    endpoint,
    endpoint ? platformFetcher : null,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    data,
    error,
    isLoading,
    mutate,
  }
}
