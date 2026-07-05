'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Progress } from "@/components/ui/progress"
import { 
  Users, 
  DollarSign, 
  TrendingUp, 
  TrendingDown,
  Activity,
  AlertTriangle,
  CheckCircle,
  Clock,
  BarChart3,
  PieChart,
  LineChart,
  Settings,
  RefreshCw,
  Download,
  Eye,
  MoreHorizontal
} from "lucide-react"
import { adminService, type DashboardStats, type TenantSubscription, type SystemAnalytics } from '@/services/adminService'
import { SubscriptionDashboard } from './components/SubscriptionDashboard'
import { UsageAnalytics } from './components/UsageAnalytics'
import { SystemMonitoring } from './components/SystemMonitoring'
import { BillingOverview } from './components/BillingOverview'

export default function AdminDashboard() {
  const [dashboardStats, setDashboardStats] = useState<DashboardStats | null>(null)
  const [tenantSubscriptions, setTenantSubscriptions] = useState<TenantSubscription[]>([])
  const [systemAnalytics, setSystemAnalytics] = useState<SystemAnalytics | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      setLoading(true)
      setError(null)
      
      const [stats, subscriptions, analytics] = await Promise.all([
        adminService.getDashboardStats(),
        adminService.getTenantSubscriptions(),
        adminService.getSystemAnalytics()
      ])
      
      setDashboardStats(stats)
      setTenantSubscriptions(subscriptions)
      setSystemAnalytics(analytics)
    } catch (err) {
      setError('Failed to load dashboard data')
      console.error('Dashboard data fetch error:', err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading admin dashboard...</p>
        </div>
      </div>
    )
  }

  if (error || !dashboardStats) {
    return (
      <Alert className="m-4">
        <AlertTriangle className="h-4 w-4" />
        <AlertTitle>Error</AlertTitle>
        <AlertDescription>{error || 'Failed to load dashboard data'}</AlertDescription>
      </Alert>
    )
  }

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Admin Dashboard</h1>
          <p className="text-muted-foreground">
            Comprehensive platform management and monitoring
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={fetchDashboardData}>
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </Button>
          <Button>
            <Download className="h-4 w-4 mr-2" />
            Export Report
          </Button>
        </div>
      </div>

      {/* Key Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {/* Total Tenants */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Tenants</CardTitle>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{dashboardStats.total_tenants}</div>
            <p className="text-xs text-muted-foreground">
              {dashboardStats.active_subscriptions} active subscriptions
            </p>
            <div className="flex items-center mt-2">
              <TrendingUp className="h-3 w-3 text-green-600 mr-1" />
              <span className="text-xs text-green-600">+12% from last month</span>
            </div>
          </CardContent>
        </Card>

        {/* Total Revenue */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Revenue</CardTitle>
            <DollarSign className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">${dashboardStats.total_revenue.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">
              ${dashboardStats.monthly_revenue.toLocaleString()} this month
            </p>
            <div className="flex items-center mt-2">
              <TrendingUp className="h-3 w-3 text-green-600 mr-1" />
              <span className="text-xs text-green-600">+8.2% from last month</span>
            </div>
          </CardContent>
        </Card>

        {/* System Health */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">System Health</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{dashboardStats.system_health_score}%</div>
            <Progress value={dashboardStats.system_health_score} className="mt-2 h-2" />
            <p className="text-xs text-muted-foreground mt-2">
              {dashboardStats.error_rate}% error rate
            </p>
          </CardContent>
        </Card>

        {/* Active Users */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Users</CardTitle>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{dashboardStats.active_users.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">
              {dashboardStats.avg_response_time}s avg response time
            </p>
            <div className="flex items-center mt-2">
              <CheckCircle className="h-3 w-3 text-green-600 mr-1" />
              <span className="text-xs text-green-600">All systems operational</span>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Usage Overview */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Transactions</CardTitle>
            <CardDescription>Total transactions processed</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{dashboardStats.total_transactions.toLocaleString()}</div>
            <div className="flex items-center mt-2">
              <TrendingUp className="h-4 w-4 text-green-600 mr-2" />
              <span className="text-sm text-green-600">+15% from last month</span>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>AI Runs</CardTitle>
            <CardDescription>AI-powered operations</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{dashboardStats.total_ai_runs.toLocaleString()}</div>
            <div className="flex items-center mt-2">
              <TrendingUp className="h-4 w-4 text-green-600 mr-2" />
              <span className="text-sm text-green-600">+22% from last month</span>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Reports Generated</CardTitle>
            <CardDescription>Total reports created</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{dashboardStats.total_reports.toLocaleString()}</div>
            <div className="flex items-center mt-2">
              <TrendingUp className="h-4 w-4 text-green-600 mr-2" />
              <span className="text-sm text-green-600">+18% from last month</span>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Main Dashboard Content */}
      <Tabs defaultValue="subscriptions" className="space-y-4">
        <TabsList>
          <TabsTrigger value="subscriptions">Subscriptions & Billing</TabsTrigger>
          <TabsTrigger value="usage">Usage Analytics</TabsTrigger>
          <TabsTrigger value="monitoring">System Monitoring</TabsTrigger>
          <TabsTrigger value="billing">Billing Overview</TabsTrigger>
        </TabsList>

        <TabsContent value="subscriptions" className="space-y-4">
          <SubscriptionDashboard subscriptions={tenantSubscriptions} />
        </TabsContent>

        <TabsContent value="usage" className="space-y-4">
          <UsageAnalytics systemAnalytics={systemAnalytics} />
        </TabsContent>

        <TabsContent value="monitoring" className="space-y-4">
          <SystemMonitoring dashboardStats={dashboardStats} />
        </TabsContent>

        <TabsContent value="billing" className="space-y-4">
          <BillingOverview dashboardStats={dashboardStats} />
        </TabsContent>
      </Tabs>
    </div>
  )
}
