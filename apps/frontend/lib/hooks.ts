import useSWR from 'swr'
import { apiClient, ApiError } from './api-client'

// SWR fetcher function
const fetcher = async (url: string) => {
  try {
    const response = await apiClient.get(url)
    return response.data
  } catch (error) {
    if (error instanceof ApiError) {
      throw error
    }
    throw new ApiError('Failed to fetch data', 0, error)
  }
}

// Dashboard hooks
export const useAdvisoryInsights = () => {
  // Only make the API call if we have a token
  const hasToken = typeof window !== 'undefined' && localStorage.getItem('access_token')
  
  const { data, error, isLoading, mutate } = useSWR(
    hasToken ? '/api/v1/advisory/insights/' : null,
    fetcher,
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

// Reconciliation hooks
export const useReconciliationTransactions = () => {
  // Only make the API call if we have a token
  const hasToken = typeof window !== 'undefined' && localStorage.getItem('access_token')
  
  const { data, error, isLoading, mutate } = useSWR(
    hasToken ? '/api/v1/reconciliation/transactions/' : null,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    transactions: data,
    error,
    isLoading,
    mutate,
  }
}

// Compliance hooks
export const useComplianceFilings = () => {
  // Only make the API call if we have a token
  const hasToken = typeof window !== 'undefined' && localStorage.getItem('access_token')
  
  const { data, error, isLoading, mutate } = useSWR(
    hasToken ? '/api/v1/compliance/tax/filings/' : null,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    filings: data,
    error,
    isLoading,
    mutate,
  }
}

export const useComplianceRules = () => {
  // Only make the API call if we have a token
  const hasToken = typeof window !== 'undefined' && localStorage.getItem('access_token')
  
  const { data, error, isLoading, mutate } = useSWR(
    hasToken ? '/api/v1/compliance/tax/rules/' : null,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    rules: data,
    error,
    isLoading,
    mutate,
  }
}

export const useComplianceResults = () => {
  // Only make the API call if we have a token
  const hasToken = typeof window !== 'undefined' && localStorage.getItem('access_token')
  
  const { data, error, isLoading, mutate } = useSWR(
    hasToken ? '/api/v1/compliance/compliance/results/' : null,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    results: data,
    error,
    isLoading,
    mutate,
  }
}

export const useTrialBalance = () => {
  // Only make the API call if we have a token
  const hasToken = typeof window !== 'undefined' && localStorage.getItem('access_token')
  
  const { data, error, isLoading, mutate } = useSWR(
    hasToken ? '/api/v1/compliance/trial-balance/' : null,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    results: data,
    error,
    isLoading,
    mutate,
  }
}

export const useFinancialReports = () => {
  // Only make the API call if we have a token
  const hasToken = typeof window !== 'undefined' && localStorage.getItem('access_token')
  
  const { data, error, isLoading, mutate } = useSWR(
    hasToken ? '/api/v1/compliance/financial-reports/' : null,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    results: data,
    error,
    isLoading,
    mutate,
  }
}

// Settings hooks
export const useUserProfile = () => {
  // Only make the API call if we have a token
  const hasToken = typeof window !== 'undefined' && localStorage.getItem('access_token')
  
  const { data, error, isLoading, mutate } = useSWR(
    hasToken ? '/api/v1/accounts/users/me/' : null,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    user: data,
    error,
    isLoading,
    mutate,
  }
}

// User whoami hook
export const useWhoami = () => {
  // Only make the API call if we have a token
  const hasToken = typeof window !== 'undefined' && localStorage.getItem('access_token')
  
  const { data, error, isLoading, mutate } = useSWR(
    hasToken ? '/api/v1/accounts/whoami/' : null,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    user: data,
    error,
    isLoading,
    mutate,
  }
}

// Tenant hooks
export const useTenantInfo = () => {
  // Only make the API call if we have a token
  const hasToken = typeof window !== 'undefined' && localStorage.getItem('access_token')
  
  const { data, error, isLoading, mutate } = useSWR(
    hasToken ? '/api/v1/accounts/tenants/' : null,
    fetcher,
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

// Subscription hooks
export const useSubscriptionPlans = () => {
  // Only make the API call if we have a token
  const hasToken = typeof window !== 'undefined' && localStorage.getItem('access_token')
  
  const { data, error, isLoading, mutate } = useSWR(
    hasToken ? '/api/v1/accounts/tenants/' : null,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    plans: data,
    error,
    isLoading,
    mutate,
  }
}

// Forecast hooks
export const useForecastResults = () => {
  const hasToken = typeof window !== 'undefined' && localStorage.getItem('access_token')
  const { data, error, isLoading, mutate } = useSWR(
    hasToken ? '/api/v1/compliance/forecast-results/' : null,
    fetcher,
    { revalidateOnFocus: false, revalidateOnReconnect: true }
  )
  return { results: data, error, isLoading, mutate }
}

// Generic hook for custom endpoints
export const useApiData = (endpoint: string | null) => {
  const { data, error, isLoading, mutate } = useSWR(
    endpoint,
    endpoint ? fetcher : null,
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
