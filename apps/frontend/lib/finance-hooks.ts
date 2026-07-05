import useSWR from 'swr'
import { apiClient } from './api-client'

const fetcher = (url: string) => apiClient.get(url).then(res => res.data)

// Revenue hooks
export const useRevenue = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/finance/revenue/',
    fetcher,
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

export const useRevenueStats = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/finance/revenue/stats/',
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    stats: data,
    error,
    isLoading,
    mutate,
  }
}

// Invoice hooks
export const useInvoices = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/finance/invoices/',
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    invoices: data,
    error,
    isLoading,
    mutate,
  }
}

export const useInvoiceStats = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/finance/invoices/stats/',
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    stats: data,
    error,
    isLoading,
    mutate,
  }
}

// Receipt hooks
export const useReceipts = (category?: string) => {
  const url = category 
    ? `/api/v1/finance/receipts/?category=${category}`
    : '/api/v1/finance/receipts/'
    
  const { data, error, isLoading, mutate } = useSWR(
    url,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    receipts: data,
    error,
    isLoading,
    mutate,
  }
}

// Financial Metrics hooks
export const useFinancialMetrics = (metricType?: string) => {
  const url = metricType 
    ? `/api/v1/finance/metrics/?type=${metricType}`
    : '/api/v1/finance/metrics/'
    
  const { data, error, isLoading, mutate } = useSWR(
    url,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    metrics: data,
    error,
    isLoading,
    mutate,
  }
}

// Financial Dashboard hook
export const useFinancialDashboard = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/finance/dashboard/dashboard/',
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    dashboard: data,
    error,
    isLoading,
    mutate,
  }
}

// Invoice actions
export const useInvoiceActions = () => {
  const markAsPaid = async (invoiceId: string, paymentMethod: string) => {
    try {
      const response = await apiClient.post(`/api/v1/finance/invoices/${invoiceId}/mark_paid/`, {
        payment_method: paymentMethod
      })
      return response.data
    } catch (error) {
      throw error
    }
  }

  const sendInvoice = async (invoiceId: string) => {
    try {
      const response = await apiClient.post(`/api/v1/finance/invoices/${invoiceId}/send_invoice/`)
      return response.data
    } catch (error) {
      throw error
    }
  }

  return {
    markAsPaid,
    sendInvoice,
  }
}

// Revenue actions
export const useRevenueActions = () => {
  const createRevenue = async (revenueData: any) => {
    try {
      const response = await apiClient.post('/api/v1/finance/revenue/', revenueData)
      return response.data
    } catch (error) {
      throw error
    }
  }

  const updateRevenue = async (revenueId: string, revenueData: any) => {
    try {
      const response = await apiClient.put(`/api/v1/finance/revenue/${revenueId}/`, revenueData)
      return response.data
    } catch (error) {
      throw error
    }
  }

  return {
    createRevenue,
    updateRevenue,
  }
}
