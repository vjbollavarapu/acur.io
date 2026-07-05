'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Progress } from "@/components/ui/progress"
import { 
  BarChart3, 
  TrendingUp, 
  TrendingDown, 
  AlertTriangle,
  Clock,
  CheckCircle,
  FileText,
  Download,
  RefreshCw,
  Calendar,
  Target,
  Shield,
  DollarSign,
  Users,
  Bell
} from "lucide-react"
import { reportingService, type KPIMetrics, type ChartData, type FilingDeadline } from '@/services/reportingService'
import { KPICards } from './components/KPICards'
import { TaxFilingChart } from './components/TaxFilingChart'
import { ReconciliationTrendsChart } from './components/ReconciliationTrendsChart'
import { PartnerRevenueChart } from './components/PartnerRevenueChart'
import { FilingDeadlines } from './components/FilingDeadlines'
import { ExportReports } from './components/ExportReports'

export default function ReportingDashboard() {
  const [kpiMetrics, setKpiMetrics] = useState<KPIMetrics | null>(null)
  const [chartData, setChartData] = useState<ChartData | null>(null)
  const [filingDeadlines, setFilingDeadlines] = useState<FilingDeadline[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      setLoading(true)
      setError(null)
      
      const [kpiData, chartDataResult, deadlinesData] = await Promise.all([
        reportingService.getKPIMetrics(),
        reportingService.getChartData(),
        reportingService.getFilingDeadlines()
      ])
      
      setKpiMetrics(kpiData)
      setChartData(chartDataResult)
      setFilingDeadlines(deadlinesData)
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
          <p className="text-muted-foreground">Loading reporting dashboard...</p>
        </div>
      </div>
    )
  }

  if (error || !kpiMetrics || !chartData) {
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
          <h1 className="text-3xl font-bold tracking-tight">Reporting Dashboard</h1>
          <p className="text-muted-foreground">
            AI-powered insights and comprehensive reporting analytics
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={fetchDashboardData}>
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </Button>
          <Button>
            <FileText className="h-4 w-4 mr-2" />
            Generate Report
          </Button>
        </div>
      </div>

      {/* KPI Cards */}
      <KPICards metrics={kpiMetrics} />

      {/* Filing Deadlines Alert */}
      {filingDeadlines.filter(d => d.days_remaining <= 7 && d.status !== 'submitted').length > 0 && (
        <Alert className="border-orange-200 bg-orange-50">
          <Bell className="h-4 w-4 text-orange-600" />
          <AlertTitle className="text-orange-800">Upcoming Filing Deadlines</AlertTitle>
          <AlertDescription className="text-orange-700">
            You have {filingDeadlines.filter(d => d.days_remaining <= 7 && d.status !== 'submitted').length} filing deadline(s) 
            due within the next 7 days. Please review and take action.
          </AlertDescription>
        </Alert>
      )}

      {/* Main Dashboard Content */}
      <Tabs defaultValue="overview" className="space-y-4">
        <TabsList>
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="charts">Analytics</TabsTrigger>
          <TabsTrigger value="deadlines">Deadlines</TabsTrigger>
          <TabsTrigger value="exports">Export Reports</TabsTrigger>
        </TabsList>

        <TabsContent value="overview" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Quick Stats */}
            <Card>
              <CardHeader>
                <CardTitle>Quick Stats</CardTitle>
                <CardDescription>Key performance indicators at a glance</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Shield className="h-5 w-5 text-green-600" />
                    <span>Compliance Rate</span>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-green-600">{kpiMetrics.compliance_percentage}%</div>
                    <Progress value={kpiMetrics.compliance_percentage} className="w-24 mt-1" />
                  </div>
                </div>

                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Target className="h-5 w-5 text-blue-600" />
                    <span>Reconciliation Rate</span>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-blue-600">{kpiMetrics.reconciled_percentage}%</div>
                    <Progress value={kpiMetrics.reconciled_percentage} className="w-24 mt-1" />
                  </div>
                </div>

                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <TrendingUp className="h-5 w-5 text-purple-600" />
                    <span>Tax Health Score</span>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-purple-600">{kpiMetrics.tax_health_score}</div>
                    <Progress value={kpiMetrics.tax_health_score} className="w-24 mt-1" />
                  </div>
                </div>

                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <BarChart3 className="h-5 w-5 text-orange-600" />
                    <span>Overall Health</span>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-orange-600">{kpiMetrics.overall_health_score}</div>
                    <Progress value={kpiMetrics.overall_health_score} className="w-24 mt-1" />
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Transaction Summary */}
            <Card>
              <CardHeader>
                <CardTitle>Transaction Summary</CardTitle>
                <CardDescription>Reconciliation performance metrics</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <FileText className="h-5 w-5 text-gray-600" />
                    <span>Total Transactions</span>
                  </div>
                  <div className="text-2xl font-bold">{kpiMetrics.total_transactions.toLocaleString()}</div>
                </div>

                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <CheckCircle className="h-5 w-5 text-green-600" />
                    <span>Matched Transactions</span>
                  </div>
                  <div className="text-2xl font-bold text-green-600">{kpiMetrics.matched_transactions.toLocaleString()}</div>
                </div>

                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <AlertTriangle className="h-5 w-5 text-yellow-600" />
                    <span>Compliance Anomalies</span>
                  </div>
                  <div className="text-2xl font-bold text-yellow-600">{kpiMetrics.compliance_anomalies}</div>
                </div>

                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Calendar className="h-5 w-5 text-red-600" />
                    <span>Upcoming Deadlines</span>
                  </div>
                  <div className="text-2xl font-bold text-red-600">{kpiMetrics.upcoming_deadlines}</div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Recent Activity */}
          <Card>
            <CardHeader>
              <CardTitle>Recent Activity</CardTitle>
              <CardDescription>Latest reporting activities and updates</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center space-x-3">
                    <CheckCircle className="h-5 w-5 text-green-600" />
                    <div>
                      <p className="font-medium">Monthly Compliance Report Generated</p>
                      <p className="text-sm text-muted-foreground">January 2024 report completed successfully</p>
                    </div>
                  </div>
                  <Badge variant="default">Completed</Badge>
                </div>

                <div className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center space-x-3">
                    <Download className="h-5 w-5 text-blue-600" />
                    <div>
                      <p className="font-medium">Tax Health Report Exported</p>
                      <p className="text-sm text-muted-foreground">PDF export downloaded by admin user</p>
                    </div>
                  </div>
                  <Badge variant="secondary">Export</Badge>
                </div>

                <div className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center space-x-3">
                    <AlertTriangle className="h-5 w-5 text-orange-600" />
                    <div>
                      <p className="font-medium">Compliance Anomaly Detected</p>
                      <p className="text-sm text-muted-foreground">3 new anomalies identified in reconciliation data</p>
                    </div>
                  </div>
                  <Badge variant="destructive">Alert</Badge>
                </div>

                <div className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center space-x-3">
                    <Clock className="h-5 w-5 text-purple-600" />
                    <div>
                      <p className="font-medium">Scheduled Report Pending</p>
                      <p className="text-sm text-muted-foreground">Weekly reconciliation report scheduled for tomorrow</p>
                    </div>
                  </div>
                  <Badge variant="outline">Scheduled</Badge>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="charts" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Monthly Tax Filings</CardTitle>
                <CardDescription>Tax filing compliance trends over time</CardDescription>
              </CardHeader>
              <CardContent>
                <TaxFilingChart data={chartData.monthly_tax_filings} />
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Reconciliation Trends</CardTitle>
                <CardDescription>Transaction reconciliation performance</CardDescription>
              </CardHeader>
              <CardContent>
                <ReconciliationTrendsChart data={chartData.reconciliation_trends} />
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Partner Revenue Analytics</CardTitle>
              <CardDescription>Revenue and commission tracking by partner</CardDescription>
            </CardHeader>
            <CardContent>
              <PartnerRevenueChart data={chartData.partner_revenue_analytics} />
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="deadlines" className="space-y-4">
          <FilingDeadlines deadlines={filingDeadlines} />
        </TabsContent>

        <TabsContent value="exports" className="space-y-4">
          <ExportReports />
        </TabsContent>
      </Tabs>
    </div>
  )
}
