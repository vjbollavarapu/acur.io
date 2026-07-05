import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Create axios instance with default config
const api = axios.create({
  baseURL: `${API_BASE_URL}/api/tenant/monitoring`,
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

export interface SystemMetric {
  id: number
  metric_name: string
  metric_value: number
  metric_unit: string
  timestamp: string
  category: 'cpu' | 'memory' | 'disk' | 'network'
  instance_id: string
}

export interface PerformanceMetric {
  id: number
  endpoint: string
  response_time: number
  status_code: number
  timestamp: string
  user_id?: number
  tenant_id?: number
  request_size: number
  response_size: number
}

export interface HealthCheck {
  id: number
  service_name: string
  status: 'healthy' | 'degraded' | 'unhealthy'
  response_time: number
  timestamp: string
  details: Record<string, any>
  error_message?: string
}

export interface BusinessMetric {
  id: number
  metric_name: string
  metric_value: number
  metric_unit: string
  timestamp: string
  tenant_id: number
  category: 'usage' | 'revenue' | 'compliance' | 'performance'
  period: 'daily' | 'weekly' | 'monthly' | 'yearly'
}

export interface Alert {
  id: number
  alert_name: string
  severity: 'low' | 'medium' | 'high' | 'critical'
  status: 'active' | 'resolved' | 'acknowledged'
  message: string
  timestamp: string
  resolved_at?: string
  acknowledged_by?: string
  metadata: Record<string, any>
}

export const monitoringService = {
  // System Metrics
  async getSystemMetrics(timeRange: string = '1h'): Promise<SystemMetric[]> {
    try {
      const response = await api.get('/metrics/system/', {
        params: { time_range: timeRange }
      })
      return response.data
    } catch (error) {
      console.error('Failed to fetch system metrics:', error)
      throw error
    }
  },

  async getSystemMetric(metricName: string, timeRange: string = '1h'): Promise<SystemMetric[]> {
    try {
      const response = await api.get(`/metrics/system/${metricName}/`, {
        params: { time_range: timeRange }
      })
      return response.data
    } catch (error) {
      console.error('Failed to fetch system metric:', error)
      throw error
    }
  },

  // Performance Metrics
  async getPerformanceMetrics(timeRange: string = '1h'): Promise<PerformanceMetric[]> {
    try {
      const response = await api.get('/metrics/performance/', {
        params: { time_range: timeRange }
      })
      return response.data
    } catch (error) {
      console.error('Failed to fetch performance metrics:', error)
      throw error
    }
  },

  async getPerformanceMetric(endpoint: string, timeRange: string = '1h'): Promise<PerformanceMetric[]> {
    try {
      const response = await api.get(`/metrics/performance/${endpoint}/`, {
        params: { time_range: timeRange }
      })
      return response.data
    } catch (error) {
      console.error('Failed to fetch performance metric:', error)
      throw error
    }
  },

  // Health Checks
  async getHealthChecks(): Promise<HealthCheck[]> {
    try {
      const response = await api.get('/health/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch health checks:', error)
      throw error
    }
  },

  async getHealthCheck(serviceName: string): Promise<HealthCheck> {
    try {
      const response = await api.get(`/health/${serviceName}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch health check:', error)
      throw error
    }
  },

  // Business Metrics
  async getBusinessMetrics(timeRange: string = '1h'): Promise<BusinessMetric[]> {
    try {
      const response = await api.get('/metrics/business/', {
        params: { time_range: timeRange }
      })
      return response.data
    } catch (error) {
      console.error('Failed to fetch business metrics:', error)
      throw error
    }
  },

  async getBusinessMetric(metricName: string, timeRange: string = '1h'): Promise<BusinessMetric[]> {
    try {
      const response = await api.get(`/metrics/business/${metricName}/`, {
        params: { time_range: timeRange }
      })
      return response.data
    } catch (error) {
      console.error('Failed to fetch business metric:', error)
      throw error
    }
  },

  // Alerts
  async getAlerts(): Promise<Alert[]> {
    try {
      const response = await api.get('/alerts/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch alerts:', error)
      throw error
    }
  },

  async getAlert(alertId: number): Promise<Alert> {
    try {
      const response = await api.get(`/alerts/${alertId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch alert:', error)
      throw error
    }
  },

  async acknowledgeAlert(alertId: number): Promise<{ message: string }> {
    try {
      const response = await api.post(`/alerts/${alertId}/acknowledge/`)
      return response.data
    } catch (error) {
      console.error('Failed to acknowledge alert:', error)
      throw error
    }
  },

  async resolveAlert(alertId: number): Promise<{ message: string }> {
    try {
      const response = await api.post(`/alerts/${alertId}/resolve/`)
      return response.data
    } catch (error) {
      console.error('Failed to resolve alert:', error)
      throw error
    }
  },

  // Dashboard Data
  async getDashboardData(): Promise<{
    system_metrics: SystemMetric[]
    performance_metrics: PerformanceMetric[]
    health_checks: HealthCheck[]
    business_metrics: BusinessMetric[]
    alerts: Alert[]
  }> {
    try {
      const response = await api.get('/dashboard/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error)
      throw error
    }
  },

  // Prometheus Metrics
  async getPrometheusMetrics(): Promise<string> {
    try {
      const response = await api.get('/prometheus/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch Prometheus metrics:', error)
      throw error
    }
  }
}
