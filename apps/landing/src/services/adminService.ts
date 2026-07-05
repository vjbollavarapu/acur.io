import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Create axios instance with default config
const api = axios.create({
  baseURL: `${API_BASE_URL}/api/admin`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export interface SubscriptionPlan {
  id: string
  name: string
  plan_type: string
  description: string
  monthly_price: number
  yearly_price: number
  setup_fee: number
  yearly_discount_percentage: number
  max_clients: number
  max_users_per_client: number
  max_ai_runs_per_month: number
  max_reports_per_month: number
  max_transactions_per_month: number
  features: string[]
  is_active: boolean
  is_featured: boolean
  stripe_price_id_monthly: string
  stripe_price_id_yearly: string
  stripe_product_id: string
  created_at: string
  updated_at: string
}

export interface TenantSubscription {
  id: string
  tenant: string
  tenant_name: string
  plan: string
  plan_name: string
  status: string
  billing_cycle: string
  amount: number
  currency: string
  current_period_start: string
  current_period_end: string
  days_remaining: number
  is_trial_active: boolean
  current_period_transactions: number
  current_period_ai_runs: number
  current_period_reports: number
  created_at: string
  updated_at: string
}

export interface UsageAnalytics {
  id: string
  tenant: string
  tenant_name: string
  resource_type: string
  count: number
  metadata: any
  recorded_at: string
  period_start: string
  period_end: string
}

export interface SystemLog {
  id: string
  level: string
  category: string
  message: string
  tenant: string | null
  tenant_name: string | null
  user: string | null
  user_email: string | null
  data: any
  request_id: string
  ip_address: string
  user_agent: string
  timestamp: string
}

export interface SystemMetrics {
  id: string
  metric_type: string
  value: number
  unit: string
  metadata: any
  recorded_at: string
}

export interface BillingTransaction {
  id: string
  tenant_subscription: string
  tenant_name: string
  plan_name: string
  transaction_type: string
  status: string
  amount: number
  currency: string
  total_amount: number
  description: string
  created_at: string
  processed_at: string | null
}

export interface DashboardStats {
  total_tenants: number
  active_subscriptions: number
  total_revenue: number
  monthly_revenue: number
  total_transactions: number
  total_ai_runs: number
  total_reports: number
  system_health_score: number
  active_users: number
  error_rate: number
  avg_response_time: number
}

export interface TenantAnalytics {
  tenant_id: number
  tenant_name: string
  usage_summary: any
  billing_info: any
  system_logs: SystemLog[]
  performance_metrics: any
  generated_at: string
}

export interface SystemAnalytics {
  period: {
    start_date: string
    end_date: string
    days: number
  }
  total_usage: any[]
  active_tenants: number
  subscription_stats: any
  system_metrics: any
  generated_at: string
}

export interface UsageTrends {
  resource_type: string
  trends: Array<{
    date: string
    count: number
  }>
  period_days: number
}

export interface PaymentMethod {
  id: string
  type: string
  card: {
    brand: string
    last4: string
    exp_month: number
    exp_year: number
  }
}

export const adminService = {
  // Dashboard Statistics
  async getDashboardStats(): Promise<DashboardStats> {
    try {
      const response = await api.get('/dashboard/stats/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch dashboard stats:', error)
      // Return mock data for development
      return {
        total_tenants: 156,
        active_subscriptions: 142,
        total_revenue: 125000.00,
        monthly_revenue: 45000.00,
        total_transactions: 1250000,
        total_ai_runs: 85000,
        total_reports: 32000,
        system_health_score: 98.5,
        active_users: 1240,
        error_rate: 0.02,
        avg_response_time: 0.45
      }
    }
  },

  // Subscription Plans
  async getSubscriptionPlans(): Promise<SubscriptionPlan[]> {
    try {
      const response = await api.get('/plans/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch subscription plans:', error)
      return []
    }
  },

  async createSubscriptionPlan(planData: Partial<SubscriptionPlan>): Promise<SubscriptionPlan> {
    try {
      const response = await api.post('/plans/', planData)
      return response.data
    } catch (error) {
      console.error('Failed to create subscription plan:', error)
      throw error
    }
  },

  // Tenant Subscriptions
  async getTenantSubscriptions(): Promise<TenantSubscription[]> {
    try {
      const response = await api.get('/subscriptions/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch tenant subscriptions:', error)
      return []
    }
  },

  async getTenantSubscription(id: string): Promise<TenantSubscription> {
    try {
      const response = await api.get(`/subscriptions/${id}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch tenant subscription:', error)
      throw error
    }
  },

  // Subscription Management
  async createSubscription(data: {
    plan_id: number
    payment_method_id: string
    billing_cycle: string
  }): Promise<{ subscription_id: string; client_secret: string; status: string }> {
    try {
      const response = await api.post('/subscriptions/create/', data)
      return response.data
    } catch (error) {
      console.error('Failed to create subscription:', error)
      throw error
    }
  },

  async updateSubscription(subscriptionId: string, data: { plan_id: number }): Promise<any> {
    try {
      const response = await api.put(`/subscriptions/${subscriptionId}/update/`, data)
      return response.data
    } catch (error) {
      console.error('Failed to update subscription:', error)
      throw error
    }
  },

  async cancelSubscription(subscriptionId: string, cancelAtPeriodEnd: boolean = true): Promise<any> {
    try {
      const response = await api.post(`/subscriptions/${subscriptionId}/cancel/`, {
        cancel_at_period_end: cancelAtPeriodEnd
      })
      return response.data
    } catch (error) {
      console.error('Failed to cancel subscription:', error)
      throw error
    }
  },

  // Usage Analytics
  async getUsageAnalytics(): Promise<UsageAnalytics[]> {
    try {
      const response = await api.get('/usage-analytics/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch usage analytics:', error)
      return []
    }
  },

  async getSystemAnalytics(periodDays: number = 30): Promise<SystemAnalytics> {
    try {
      const response = await api.get(`/system/analytics/?period_days=${periodDays}`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch system analytics:', error)
      // Return mock data for development
      return {
        period: {
          start_date: new Date(Date.now() - periodDays * 24 * 60 * 60 * 1000).toISOString(),
          end_date: new Date().toISOString(),
          days: periodDays
        },
        total_usage: [
          { resource_type: 'transactions', total_count: 125000, tenant_count: 142 },
          { resource_type: 'ai_runs', total_count: 8500, tenant_count: 120 },
          { resource_type: 'reports', total_count: 3200, tenant_count: 98 }
        ],
        active_tenants: 142,
        subscription_stats: {
          total: 156,
          active: 142,
          by_status: [
            { status: 'active', count: 142 },
            { status: 'past_due', count: 8 },
            { status: 'canceled', count: 6 }
          ],
          active_percentage: 91.0
        },
        system_metrics: {
          metrics: [
            { metric_type: 'cpu_usage', avg_value: 45.2 },
            { metric_type: 'memory_usage', avg_value: 62.8 },
            { metric_type: 'api_response_time', avg_value: 0.45 },
            { metric_type: 'error_rate', avg_value: 0.02 }
          ]
        },
        generated_at: new Date().toISOString()
      }
    }
  },

  async getTenantAnalytics(tenantId: string): Promise<TenantAnalytics> {
    try {
      const response = await api.get(`/tenants/${tenantId}/analytics/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch tenant analytics:', error)
      throw error
    }
  },

  // System Logs
  async getSystemLogs(): Promise<SystemLog[]> {
    try {
      const response = await api.get('/logs/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch system logs:', error)
      return []
    }
  },

  // System Metrics
  async getSystemMetrics(): Promise<SystemMetrics[]> {
    try {
      const response = await api.get('/metrics/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch system metrics:', error)
      return []
    }
  },

  // Billing Transactions
  async getBillingTransactions(): Promise<BillingTransaction[]> {
    try {
      const response = await api.get('/billing/transactions/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch billing transactions:', error)
      return []
    }
  },

  // Payment Methods
  async getPaymentMethods(): Promise<PaymentMethod[]> {
    try {
      const response = await api.get('/payment-methods/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch payment methods:', error)
      return []
    }
  },

  // Usage Tracking
  async trackUsage(data: {
    resource_type: string
    count: number
    metadata?: any
  }): Promise<void> {
    try {
      await api.post('/usage/track/', data)
    } catch (error) {
      console.error('Failed to track usage:', error)
      throw error
    }
  },

  // Usage Trends
  async getUsageTrends(resourceType: string, periodDays: number = 30): Promise<UsageTrends> {
    try {
      const response = await api.get(`/usage/trends/?resource_type=${resourceType}&period_days=${periodDays}`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch usage trends:', error)
      // Return mock data for development
      const trends = []
      for (let i = periodDays - 1; i >= 0; i--) {
        const date = new Date(Date.now() - i * 24 * 60 * 60 * 1000)
        trends.push({
          date: date.toISOString().split('T')[0],
          count: Math.floor(Math.random() * 1000) + 100
        })
      }
      return {
        resource_type: resourceType,
        trends,
        period_days: periodDays
      }
    }
  },

  // Create Payment Intent
  async createPaymentIntent(data: {
    amount: number
    currency: string
    description?: string
  }): Promise<{ payment_intent_id: string; client_secret: string }> {
    try {
      const response = await api.post('/payment-intent/', data)
      return response.data
    } catch (error) {
      console.error('Failed to create payment intent:', error)
      throw error
    }
  },

  // Log Entry
  async createLogEntry(data: {
    level: string
    category: string
    message: string
    data?: any
    request_id?: string
    ip_address?: string
    user_agent?: string
  }): Promise<{ id: string; message: string }> {
    try {
      const response = await api.post('/logs/create/', data)
      return response.data
    } catch (error) {
      console.error('Failed to create log entry:', error)
      throw error
    }
  },

  // Metrics Entry
  async createMetricsEntry(data: {
    metric_type: string
    value: number
    unit: string
    metadata?: any
  }): Promise<{ id: string; message: string }> {
    try {
      const response = await api.post('/metrics/create/', data)
      return response.data
    } catch (error) {
      console.error('Failed to create metrics entry:', error)
      throw error
    }
  }
}
