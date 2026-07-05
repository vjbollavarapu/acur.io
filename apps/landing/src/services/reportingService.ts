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

export interface ReportTemplate {
  id: string
  name: string
  description: string
  report_type: string
  template_config: any
  is_active: boolean
  created_by_email: string
  created_at: string
  updated_at: string
}

export interface ScheduledReport {
  id: string
  name: string
  description: string
  template: number
  template_name: string
  frequency: string
  frequency_display: string
  day_of_week: number | null
  day_of_month: number | null
  time_of_day: string
  next_run_at: string
  next_run_display: string
  last_run_at: string | null
  last_run_display: string | null
  status: string
  status_display: string
  recipients: string[]
  recipients_count: number
  report_config: any
  is_active: boolean
  created_by_email: string
  created_at: string
  updated_at: string
}

export interface GeneratedReport {
  id: string
  title: string
  description: string
  template: number
  template_name: string
  scheduled_report: number | null
  scheduled_report_name: string | null
  report_type: string
  status: string
  status_display: string
  generated_by_email: string
  generated_at: string
  completed_at: string | null
  duration_display: string | null
  report_data: any
  report_metadata: any
  file_path: string
  file_size: number
  file_size_display: string | null
  error_message: string
  is_archived: boolean
  archived_at: string | null
  ai_metrics?: AIReportMetrics
  exports_count: number
}

export interface AIReportMetrics {
  id: string
  tax_health_score: number | null
  tax_health_factors: any[]
  tax_health_recommendations: any[]
  reconciliation_completeness_percentage: number | null
  total_transactions: number | null
  matched_transactions: number | null
  unmatched_transactions: number | null
  reconciliation_anomalies: any[]
  compliance_anomalies_count: number
  compliance_anomalies: any[]
  compliance_risk_score: number | null
  compliance_recommendations: any[]
  overall_health_score: number | null
  ai_insights: any[]
  risk_factors: any[]
  improvement_suggestions: any[]
  created_at: string
  updated_at: string
}

export interface ReportExport {
  id: string
  generated_report: number
  generated_report_title: string
  export_format: string
  export_format_display: string
  file_path: string
  file_size: number
  file_size_display: string
  exported_by_email: string
  exported_at: string
  download_count: number
  last_downloaded_at: string | null
}

export interface ReportDashboardStats {
  total_reports: number
  scheduled_reports: number
  completed_reports: number
  failed_reports: number
  pending_reports: number
  total_exports: number
  avg_generation_time: string | null
  last_report_date: string | null
  next_scheduled_report: string | null
}

export interface AIInsights {
  overall_health_score: number
  tax_health_score: number
  reconciliation_completeness: number
  compliance_risk_score: number
  total_anomalies: number
  total_recommendations: number
  ai_insights: string[]
  risk_factors: any[]
  improvement_suggestions: any[]
}

export interface KPIMetrics {
  compliance_percentage: number
  reconciled_percentage: number
  tax_health_score: number
  overall_health_score: number
  total_transactions: number
  matched_transactions: number
  compliance_anomalies: number
  upcoming_deadlines: number
}

export interface ChartData {
  monthly_tax_filings: Array<{
    month: string
    filings: number
    compliance_rate: number
  }>
  reconciliation_trends: Array<{
    date: string
    completeness: number
    total_transactions: number
    matched_transactions: number
  }>
  partner_revenue_analytics: Array<{
    partner: string
    revenue: number
    commissions: number
    firms_onboarded: number
  }>
}

export interface FilingDeadline {
  id: string
  title: string
  deadline_date: string
  days_remaining: number
  priority: 'high' | 'medium' | 'low'
  status: 'pending' | 'submitted' | 'overdue'
  description: string
}

export const reportingService = {
  // Dashboard Data
  async getDashboardStats(): Promise<ReportDashboardStats> {
    try {
      const response = await api.get('/reporting/dashboard-stats/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch dashboard stats:', error)
      // Return mock data for development
      return {
        total_reports: 45,
        scheduled_reports: 8,
        completed_reports: 42,
        failed_reports: 2,
        pending_reports: 1,
        total_exports: 156,
        avg_generation_time: '00:02:15',
        last_report_date: '2024-01-15T10:30:00Z',
        next_scheduled_report: '2024-01-20T09:00:00Z'
      }
    }
  },

  async getKPIMetrics(): Promise<KPIMetrics> {
    try {
      const response = await api.get('/reporting/kpi-metrics/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch KPI metrics:', error)
      // Return mock data for development
      return {
        compliance_percentage: 94.5,
        reconciled_percentage: 87.2,
        tax_health_score: 91.8,
        overall_health_score: 89.7,
        total_transactions: 15420,
        matched_transactions: 13446,
        compliance_anomalies: 3,
        upcoming_deadlines: 2
      }
    }
  },

  async getChartData(): Promise<ChartData> {
    try {
      const response = await api.get('/reporting/chart-data/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch chart data:', error)
      // Return mock data for development
      return {
        monthly_tax_filings: [
          { month: 'Jul 2023', filings: 12, compliance_rate: 95.2 },
          { month: 'Aug 2023', filings: 15, compliance_rate: 96.8 },
          { month: 'Sep 2023', filings: 18, compliance_rate: 94.1 },
          { month: 'Oct 2023', filings: 14, compliance_rate: 97.3 },
          { month: 'Nov 2023', filings: 16, compliance_rate: 93.7 },
          { month: 'Dec 2023', filings: 20, compliance_rate: 98.1 },
          { month: 'Jan 2024', filings: 22, compliance_rate: 94.5 }
        ],
        reconciliation_trends: [
          { date: '2024-01-01', completeness: 85.2, total_transactions: 1200, matched_transactions: 1022 },
          { date: '2024-01-02', completeness: 87.1, total_transactions: 1350, matched_transactions: 1176 },
          { date: '2024-01-03', completeness: 89.3, total_transactions: 1180, matched_transactions: 1054 },
          { date: '2024-01-04', completeness: 86.7, total_transactions: 1420, matched_transactions: 1231 },
          { date: '2024-01-05', completeness: 91.2, total_transactions: 1290, matched_transactions: 1176 },
          { date: '2024-01-06', completeness: 88.9, total_transactions: 1150, matched_transactions: 1022 },
          { date: '2024-01-07', completeness: 92.4, total_transactions: 1380, matched_transactions: 1275 }
        ],
        partner_revenue_analytics: [
          { partner: 'ABC Partners', revenue: 45000, commissions: 6750, firms_onboarded: 25 },
          { partner: 'XYZ Associates', revenue: 32000, commissions: 4800, firms_onboarded: 18 },
          { partner: 'Global Tax Co', revenue: 28000, commissions: 4200, firms_onboarded: 15 },
          { partner: 'Finance Solutions', revenue: 19000, commissions: 2850, firms_onboarded: 12 },
          { partner: 'Tax Experts Ltd', revenue: 15000, commissions: 2250, firms_onboarded: 8 }
        ]
      }
    }
  },

  async getFilingDeadlines(): Promise<FilingDeadline[]> {
    try {
      const response = await api.get('/reporting/filing-deadlines/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch filing deadlines:', error)
      // Return mock data for development
      return [
        {
          id: '1',
          title: 'GST Return Filing',
          deadline_date: '2024-01-20T23:59:59Z',
          days_remaining: 7,
          priority: 'high',
          status: 'pending',
          description: 'Monthly GST return for December 2023'
        },
        {
          id: '2',
          title: 'Income Tax Return',
          deadline_date: '2024-01-31T23:59:59Z',
          days_remaining: 18,
          priority: 'medium',
          status: 'pending',
          description: 'Annual income tax return for FY 2023-24'
        },
        {
          id: '3',
          title: 'TDS Return',
          deadline_date: '2024-02-07T23:59:59Z',
          days_remaining: 25,
          priority: 'medium',
          status: 'pending',
          description: 'Quarterly TDS return for Q3 FY 2023-24'
        },
        {
          id: '4',
          title: 'Professional Tax',
          deadline_date: '2024-01-15T23:59:59Z',
          days_remaining: 2,
          priority: 'high',
          status: 'overdue',
          description: 'Monthly professional tax payment'
        }
      ]
    }
  },

  // Report Templates
  async getReportTemplates(): Promise<ReportTemplate[]> {
    try {
      const response = await api.get('/reporting/templates/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch report templates:', error)
      return []
    }
  },

  async createReportTemplate(templateData: Partial<ReportTemplate>): Promise<ReportTemplate> {
    try {
      const response = await api.post('/reporting/templates/', templateData)
      return response.data
    } catch (error) {
      console.error('Failed to create report template:', error)
      throw error
    }
  },

  // Scheduled Reports
  async getScheduledReports(): Promise<ScheduledReport[]> {
    try {
      const response = await api.get('/reporting/scheduled/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch scheduled reports:', error)
      return []
    }
  },

  async createScheduledReport(reportData: Partial<ScheduledReport>): Promise<ScheduledReport> {
    try {
      const response = await api.post('/reporting/scheduled/', reportData)
      return response.data
    } catch (error) {
      console.error('Failed to create scheduled report:', error)
      throw error
    }
  },

  async updateScheduledReport(id: string, reportData: Partial<ScheduledReport>): Promise<ScheduledReport> {
    try {
      const response = await api.put(`/reporting/scheduled/${id}/`, reportData)
      return response.data
    } catch (error) {
      console.error('Failed to update scheduled report:', error)
      throw error
    }
  },

  async deleteScheduledReport(id: string): Promise<void> {
    try {
      await api.delete(`/reporting/scheduled/${id}/`)
    } catch (error) {
      console.error('Failed to delete scheduled report:', error)
      throw error
    }
  },

  // Generated Reports
  async getGeneratedReports(): Promise<GeneratedReport[]> {
    try {
      const response = await api.get('/reporting/generated/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch generated reports:', error)
      return []
    }
  },

  async getGeneratedReport(id: string): Promise<GeneratedReport> {
    try {
      const response = await api.get(`/reporting/generated/${id}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch generated report:', error)
      throw error
    }
  },

  // Report Generation
  async generateReport(reportData: {
    report_type: string
    period_start: string
    period_end: string
    template_id?: number
    report_config?: any
  }): Promise<{ message: string; task_id: string }> {
    try {
      const response = await api.post('/reporting/generate/', reportData)
      return response.data
    } catch (error) {
      console.error('Failed to generate report:', error)
      throw error
    }
  },

  // Report Export
  async exportReport(exportData: {
    report_id: number
    export_format: 'pdf' | 'excel' | 'json' | 'csv'
  }): Promise<{ message: string; export_id: number; file_path: string }> {
    try {
      const response = await api.post('/reporting/export/', exportData)
      return response.data
    } catch (error) {
      console.error('Failed to export report:', error)
      throw error
    }
  },

  async downloadExport(exportId: string): Promise<void> {
    try {
      const response = await api.get(`/reporting/exports/${exportId}/download/`, {
        responseType: 'blob'
      })
      
      // Create download link
      const blob = new Blob([response.data])
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `report-export-${exportId}`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Failed to download export:', error)
      throw error
    }
  },

  // AI Insights
  async getAIInsights(reportId: string): Promise<AIInsights> {
    try {
      const response = await api.get(`/reporting/generated/${reportId}/ai-insights/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch AI insights:', error)
      throw error
    }
  },

  // Subscriptions
  async getMySubscriptions(): Promise<any[]> {
    try {
      const response = await api.get('/reporting/subscriptions/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch subscriptions:', error)
      return []
    }
  },

  async subscribeToReport(scheduledReportId: string): Promise<void> {
    try {
      await api.post(`/reporting/scheduled/${scheduledReportId}/subscribe/`)
    } catch (error) {
      console.error('Failed to subscribe to report:', error)
      throw error
    }
  },

  async unsubscribeFromReport(scheduledReportId: string): Promise<void> {
    try {
      await api.post(`/reporting/scheduled/${scheduledReportId}/unsubscribe/`)
    } catch (error) {
      console.error('Failed to unsubscribe from report:', error)
      throw error
    }
  }
}
