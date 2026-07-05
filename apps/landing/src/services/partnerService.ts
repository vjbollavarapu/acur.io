import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Create axios instance with default config
const api = axios.create({
  baseURL: `${API_BASE_URL}/api/tenant`,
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

export interface PartnerDashboardStats {
  partner_name: string
  partner_code: string
  status: string
  
  // Monthly stats
  current_month_earnings: number
  current_month_subscriptions: number
  current_month_revenue: number
  
  // Year-to-date stats
  ytd_earnings: number
  ytd_subscriptions: number
  ytd_revenue: number
  
  // All-time stats
  total_earnings: number
  total_subscriptions: number
  total_revenue: number
  
  // Pending amounts
  pending_commissions: number
  next_payment_date: string | null
  
  // Performance metrics
  average_commission_per_subscription: number
  commission_rate: number
  
  // Additional metrics for dashboard
  firms_onboarded: number
  active_subscriptions: number
  inactive_subscriptions: number
  total_firms: number
}

export interface PartnerSubscription {
  id: string
  partner_name: string
  partner_code: string
  tenant_name: string
  subscription_plan: string
  subscription_amount: number
  billing_cycle: string
  commission_amount: number
  commission_percentage: number
  commission_type: string
  status: string
  is_commission_paid: boolean
  commission_paid_at: string | null
  created_at: string
  subscription_start_date: string
  subscription_end_date: string | null
}

export interface PartnerEarning {
  id: string
  partner_name: string
  partner_code: string
  tenant_name: string
  subscription_plan: string
  commission_amount: number
  base_amount: number
  commission_rate: number
  payment_status: 'pending' | 'paid' | 'cancelled' | 'refunded'
  payment_reference: string
  payment_date: string | null
  payment_method: string
  description: string
  created_at: string
  earned_at: string
}

export interface PartnerCommissionReport {
  id: string
  partner_name: string
  partner_code: string
  report_year: number
  report_month: number
  period_display: string
  total_subscriptions: number
  total_revenue: number
  total_commissions: number
  total_commissions_paid: number
  total_commissions_pending: number
  outstanding_amount: number
  status: 'draft' | 'generated' | 'sent' | 'paid'
  generated_at: string | null
  sent_at: string | null
  paid_at: string | null
  pdf_file: string | null
}

export interface FirmOnboardingStats {
  total_firms: number
  active_firms: number
  inactive_firms: number
  firms_this_month: number
  firms_this_year: number
  average_firms_per_month: number
  recent_firms: Array<{
    id: string
    name: string
    type: string
    status: string
    created_at: string
    subscription_plan: string
  }>
}

export const partnerService = {
  // Dashboard Data
  async getDashboardStats(): Promise<PartnerDashboardStats> {
    try {
      // Get partner ID from current user context
      const partnerId = await this.getCurrentPartnerId()
      
      const response = await api.get(`/partners/${partnerId}/dashboard-stats/`)
      
      // Enhance with additional metrics
      const enhancedStats = {
        ...response.data,
        firms_onboarded: response.data.total_subscriptions, // Assuming each subscription is a firm
        active_subscriptions: response.data.current_month_subscriptions,
        inactive_subscriptions: response.data.total_subscriptions - response.data.current_month_subscriptions,
        total_firms: response.data.total_subscriptions
      }
      
      return enhancedStats
    } catch (error) {
      console.error('Failed to fetch partner dashboard stats:', error)
      // Return mock data for development
      return {
        partner_name: 'Demo Partner',
        partner_code: 'PARTNER001',
        status: 'active',
        current_month_earnings: 2500.00,
        current_month_subscriptions: 15,
        current_month_revenue: 15000.00,
        ytd_earnings: 25000.00,
        ytd_subscriptions: 150,
        ytd_revenue: 150000.00,
        total_earnings: 45000.00,
        total_subscriptions: 275,
        total_revenue: 275000.00,
        pending_commissions: 1500.00,
        next_payment_date: '2024-02-15',
        average_commission_per_subscription: 163.64,
        commission_rate: 15.00,
        firms_onboarded: 275,
        active_subscriptions: 15,
        inactive_subscriptions: 260,
        total_firms: 275
      }
    }
  },

  // Get current partner ID (mock implementation)
  async getCurrentPartnerId(): Promise<string> {
    // In a real app, this would come from user context or API
    return 'demo-partner-id'
  },

  // Firm Onboarding Stats
  async getFirmOnboardingStats(): Promise<FirmOnboardingStats> {
    try {
      const partnerId = await this.getCurrentPartnerId()
      
      // Mock data for development
      return {
        total_firms: 275,
        active_firms: 15,
        inactive_firms: 260,
        firms_this_month: 8,
        firms_this_year: 95,
        average_firms_per_month: 12.5,
        recent_firms: [
          {
            id: '1',
            name: 'ABC Accounting Firm',
            type: 'firm',
            status: 'active',
            created_at: '2024-01-15T10:30:00Z',
            subscription_plan: 'professional'
          },
          {
            id: '2',
            name: 'XYZ Tax Services',
            type: 'firm',
            status: 'active',
            created_at: '2024-01-14T14:20:00Z',
            subscription_plan: 'enterprise'
          },
          {
            id: '3',
            name: 'QuickBooks Pro',
            type: 'firm',
            status: 'trial',
            created_at: '2024-01-13T09:15:00Z',
            subscription_plan: 'basic'
          }
        ]
      }
    } catch (error) {
      console.error('Failed to fetch firm onboarding stats:', error)
      throw error
    }
  },

  // Subscriptions
  async getSubscriptions(page: number = 1, limit: number = 20): Promise<{ results: PartnerSubscription[], count: number }> {
    try {
      const partnerId = await this.getCurrentPartnerId()
      const response = await api.get(`/partners/${partnerId}/subscriptions/`, {
        params: { page, limit }
      })
      
      // Mock data for development
      return {
        results: [
          {
            id: '1',
            partner_name: 'Demo Partner',
            partner_code: 'PARTNER001',
            tenant_name: 'ABC Accounting Firm',
            subscription_plan: 'professional',
            subscription_amount: 500.00,
            billing_cycle: 'monthly',
            commission_amount: 75.00,
            commission_percentage: 15.00,
            commission_type: 'percentage',
            status: 'active',
            is_commission_paid: false,
            commission_paid_at: null,
            created_at: '2024-01-15T10:30:00Z',
            subscription_start_date: '2024-01-01T00:00:00Z',
            subscription_end_date: null
          },
          {
            id: '2',
            partner_name: 'Demo Partner',
            partner_code: 'PARTNER001',
            tenant_name: 'XYZ Tax Services',
            subscription_plan: 'enterprise',
            subscription_amount: 1000.00,
            billing_cycle: 'monthly',
            commission_amount: 150.00,
            commission_percentage: 15.00,
            commission_type: 'percentage',
            status: 'active',
            is_commission_paid: true,
            commission_paid_at: '2024-01-10T12:00:00Z',
            created_at: '2024-01-14T14:20:00Z',
            subscription_start_date: '2024-01-01T00:00:00Z',
            subscription_end_date: null
          }
        ],
        count: 2
      }
    } catch (error) {
      console.error('Failed to fetch subscriptions:', error)
      throw error
    }
  },

  // Earnings
  async getEarnings(page: number = 1, limit: number = 20): Promise<{ results: PartnerEarning[], count: number }> {
    try {
      const partnerId = await this.getCurrentPartnerId()
      const response = await api.get(`/partners/${partnerId}/earnings/`, {
        params: { page, limit }
      })
      
      // Mock data for development
      return {
        results: [
          {
            id: '1',
            partner_name: 'Demo Partner',
            partner_code: 'PARTNER001',
            tenant_name: 'ABC Accounting Firm',
            subscription_plan: 'professional',
            commission_amount: 75.00,
            base_amount: 500.00,
            commission_rate: 15.00,
            payment_status: 'pending',
            payment_reference: '',
            payment_date: null,
            payment_method: '',
            description: 'Commission for professional subscription',
            created_at: '2024-01-15T10:30:00Z',
            earned_at: '2024-01-15T10:30:00Z'
          },
          {
            id: '2',
            partner_name: 'Demo Partner',
            partner_code: 'PARTNER001',
            tenant_name: 'XYZ Tax Services',
            subscription_plan: 'enterprise',
            commission_amount: 150.00,
            base_amount: 1000.00,
            commission_rate: 15.00,
            payment_status: 'paid',
            payment_reference: 'PAY-2024-001',
            payment_date: '2024-01-10T12:00:00Z',
            payment_method: 'Bank Transfer',
            description: 'Commission for enterprise subscription',
            created_at: '2024-01-14T14:20:00Z',
            earned_at: '2024-01-14T14:20:00Z'
          }
        ],
        count: 2
      }
    } catch (error) {
      console.error('Failed to fetch earnings:', error)
      throw error
    }
  },

  // Commission Reports
  async getCommissionReports(page: number = 1, limit: number = 20): Promise<{ results: PartnerCommissionReport[], count: number }> {
    try {
      const partnerId = await this.getCurrentPartnerId()
      const response = await api.get(`/partners/${partnerId}/reports/`, {
        params: { page, limit }
      })
      
      // Mock data for development
      return {
        results: [
          {
            id: '1',
            partner_name: 'Demo Partner',
            partner_code: 'PARTNER001',
            report_year: 2024,
            report_month: 1,
            period_display: 'January 2024',
            total_subscriptions: 15,
            total_revenue: 15000.00,
            total_commissions: 2250.00,
            total_commissions_paid: 1500.00,
            total_commissions_pending: 750.00,
            outstanding_amount: 750.00,
            status: 'generated',
            generated_at: '2024-02-01T10:00:00Z',
            sent_at: '2024-02-01T10:30:00Z',
            paid_at: null,
            pdf_file: '/reports/partner-001-2024-01.pdf'
          },
          {
            id: '2',
            partner_name: 'Demo Partner',
            partner_code: 'PARTNER001',
            report_year: 2023,
            report_month: 12,
            period_display: 'December 2023',
            total_subscriptions: 12,
            total_revenue: 12000.00,
            total_commissions: 1800.00,
            total_commissions_paid: 1800.00,
            total_commissions_pending: 0.00,
            outstanding_amount: 0.00,
            status: 'paid',
            generated_at: '2024-01-01T10:00:00Z',
            sent_at: '2024-01-01T10:30:00Z',
            paid_at: '2024-01-15T12:00:00Z',
            pdf_file: '/reports/partner-001-2023-12.pdf'
          }
        ],
        count: 2
      }
    } catch (error) {
      console.error('Failed to fetch commission reports:', error)
      throw error
    }
  },

  // Generate Commission Report
  async generateCommissionReport(year: number, month: number): Promise<PartnerCommissionReport> {
    try {
      const partnerId = await this.getCurrentPartnerId()
      const response = await api.post(`/partners/${partnerId}/reports/`, {
        report_year: year,
        report_month: month
      })
      return response.data
    } catch (error) {
      console.error('Failed to generate commission report:', error)
      throw error
    }
  },

  // Export Commission Report
  async exportCommissionReport(reportId: string, format: 'pdf' | 'excel'): Promise<Blob> {
    try {
      const partnerId = await this.getCurrentPartnerId()
      const response = await api.get(`/partners/${partnerId}/reports/${reportId}/export/`, {
        params: { format },
        responseType: 'blob'
      })
      return response.data
    } catch (error) {
      console.error('Failed to export commission report:', error)
      throw error
    }
  },

  // Download Report File
  async downloadReportFile(reportId: string): Promise<void> {
    try {
      const partnerId = await this.getCurrentPartnerId()
      const response = await api.get(`/partners/${partnerId}/reports/${reportId}/download/`, {
        responseType: 'blob'
      })
      
      // Create download link
      const blob = new Blob([response.data], { type: 'application/pdf' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `commission-report-${reportId}.pdf`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Failed to download report file:', error)
      throw error
    }
  },

  // Payout History
  async getPayoutHistory(page: number = 1, limit: number = 20): Promise<{ results: PartnerEarning[], count: number }> {
    try {
      const partnerId = await this.getCurrentPartnerId()
      const response = await api.get(`/partners/${partnerId}/earnings/`, {
        params: { 
          page, 
          limit,
          payment_status: 'paid'
        }
      })
      
      // Mock data for development
      return {
        results: [
          {
            id: '1',
            partner_name: 'Demo Partner',
            partner_code: 'PARTNER001',
            tenant_name: 'XYZ Tax Services',
            subscription_plan: 'enterprise',
            commission_amount: 150.00,
            base_amount: 1000.00,
            commission_rate: 15.00,
            payment_status: 'paid',
            payment_reference: 'PAY-2024-001',
            payment_date: '2024-01-10T12:00:00Z',
            payment_method: 'Bank Transfer',
            description: 'Commission for enterprise subscription',
            created_at: '2024-01-14T14:20:00Z',
            earned_at: '2024-01-14T14:20:00Z'
          },
          {
            id: '2',
            partner_name: 'Demo Partner',
            partner_code: 'PARTNER001',
            tenant_name: 'ABC Accounting Firm',
            subscription_plan: 'professional',
            commission_amount: 75.00,
            base_amount: 500.00,
            commission_rate: 15.00,
            payment_status: 'paid',
            payment_reference: 'PAY-2023-156',
            payment_date: '2023-12-15T10:30:00Z',
            payment_method: 'Bank Transfer',
            description: 'Commission for professional subscription',
            created_at: '2023-12-10T10:30:00Z',
            earned_at: '2023-12-10T10:30:00Z'
          }
        ],
        count: 2
      }
    } catch (error) {
      console.error('Failed to fetch payout history:', error)
      throw error
    }
  }
}
