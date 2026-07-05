"use client"

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { 
  TrendingUp, 
  TrendingDown, 
  AlertTriangle, 
  CheckCircle, 
  Clock, 
  FileText,
  Download,
  Eye,
  BarChart3,
  Shield,
  Target,
  Zap
} from "lucide-react"
import { TaxSummaryChart } from './components/TaxSummaryChart'
import { PreFilingChecklist } from './components/PreFilingChecklist'
import { ComplianceRiskScore } from './components/ComplianceRiskScore'
import { ExportOptions } from './components/ExportOptions'
import { complianceService } from '@/services/complianceService'

interface DashboardStats {
  totalGSTCollected: number
  totalGSTPaid: number
  netGSTLiability: number
  complianceRate: number
  riskScore: number
  pendingTasks: number
  overdueItems: number
  nextFilingDate: string
}

interface ComplianceData {
  stats: DashboardStats
  taxSummary: any[]
  checklist: any[]
  riskFactors: any[]
  recommendations: any[]
}

export default function ComplianceDashboard() {
  const [data, setData] = useState<ComplianceData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [selectedPeriod, setSelectedPeriod] = useState('current')

  useEffect(() => {
    fetchDashboardData()
  }, [selectedPeriod])

  const fetchDashboardData = async () => {
    try {
      setLoading(true)
      const response = await complianceService.getDashboardStats(selectedPeriod)
      setData(response.data)
    } catch (err) {
      setError('Failed to load compliance data')
      console.error('Dashboard data error:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleExport = async (format: 'pdf' | 'excel' | 'json') => {
    try {
      const response = await complianceService.exportReport(format, selectedPeriod)
      
      // Create download link
      const blob = new Blob([response.data], { 
        type: format === 'pdf' ? 'application/pdf' : 
              format === 'excel' ? 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' :
              'application/json'
      })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `compliance-report-${selectedPeriod}.${format}`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (err) {
      console.error('Export error:', err)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading compliance dashboard...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <Alert className="m-4">
        <AlertTriangle className="h-4 w-4" />
        <AlertDescription>{error}</AlertDescription>
      </Alert>
    )
  }

  if (!data) return null

  const { stats } = data

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Compliance Dashboard</h1>
          <p className="text-muted-foreground">
            Monitor tax compliance, risk scores, and filing requirements
          </p>
        </div>
        <div className="flex gap-2">
          <select 
            value={selectedPeriod}
            onChange={(e) => setSelectedPeriod(e.target.value)}
            className="px-3 py-2 border rounded-md"
          >
            <option value="current">Current Period</option>
            <option value="last-month">Last Month</option>
            <option value="last-quarter">Last Quarter</option>
            <option value="last-year">Last Year</option>
          </select>
          <Button onClick={() => fetchDashboardData()}>
            <Eye className="h-4 w-4 mr-2" />
            Refresh
          </Button>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">GST Collected</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">${stats.totalGSTCollected.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">
              +12.5% from last period
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">GST Paid</CardTitle>
            <TrendingDown className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">${stats.totalGSTPaid.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">
              -2.3% from last period
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Net GST Liability</CardTitle>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-primary">
              ${stats.netGSTLiability.toLocaleString()}
            </div>
            <p className="text-xs text-muted-foreground">
              {stats.netGSTLiability > 0 ? 'Amount owed' : 'Credit available'}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Compliance Rate</CardTitle>
            <Shield className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.complianceRate}%</div>
            <Progress value={stats.complianceRate} className="mt-2" />
          </CardContent>
        </Card>
      </div>

      {/* Risk Alert */}
      {stats.riskScore > 70 && (
        <Alert className="border-red-200 bg-red-50">
          <AlertTriangle className="h-4 w-4 text-red-600" />
          <AlertDescription className="text-red-800">
            <strong>High Risk Alert:</strong> Your compliance risk score is {stats.riskScore}%. 
            Review the recommendations below to reduce risk.
          </AlertDescription>
        </Alert>
      )}

      {/* Main Dashboard Content */}
      <Tabs defaultValue="overview" className="space-y-4">
        <TabsList>
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="tax-summary">Tax Summary</TabsTrigger>
          <TabsTrigger value="checklist">Pre-Filing Checklist</TabsTrigger>
          <TabsTrigger value="risk-assessment">Risk Assessment</TabsTrigger>
          <TabsTrigger value="reports">Reports & Export</TabsTrigger>
        </TabsList>

        <TabsContent value="overview" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Quick Stats */}
            <Card>
              <CardHeader>
                <CardTitle>Quick Stats</CardTitle>
                <CardDescription>Key compliance metrics at a glance</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <CheckCircle className="h-5 w-5 text-green-600" />
                    <span>Completed Tasks</span>
                  </div>
                  <Badge variant="secondary">{data.checklist.filter(item => item.status === 'completed').length}</Badge>
                </div>
                
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Clock className="h-5 w-5 text-yellow-600" />
                    <span>Pending Tasks</span>
                  </div>
                  <Badge variant="outline">{stats.pendingTasks}</Badge>
                </div>
                
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <AlertTriangle className="h-5 w-5 text-red-600" />
                    <span>Overdue Items</span>
                  </div>
                  <Badge variant="destructive">{stats.overdueItems}</Badge>
                </div>
                
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Calendar className="h-5 w-5 text-blue-600" />
                    <span>Next Filing Date</span>
                  </div>
                  <Badge variant="secondary">{new Date(stats.nextFilingDate).toLocaleDateString()}</Badge>
                </div>
              </CardContent>
            </Card>

            {/* Risk Score */}
            <ComplianceRiskScore 
              riskScore={stats.riskScore}
              riskFactors={data.riskFactors}
              recommendations={data.recommendations}
            />
          </div>
        </TabsContent>

        <TabsContent value="tax-summary" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Tax Summary Visualization</CardTitle>
              <CardDescription>
                GST/VAT collected vs paid over time with detailed breakdowns
              </CardDescription>
            </CardHeader>
            <CardContent>
              <TaxSummaryChart data={data.taxSummary} period={selectedPeriod} />
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="checklist" className="space-y-4">
          <PreFilingChecklist 
            checklist={data.checklist}
            onUpdate={(itemId, status) => {
              // Handle checklist item updates
              console.log('Update item:', itemId, status)
            }}
          />
        </TabsContent>

        <TabsContent value="risk-assessment" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Risk Factors</CardTitle>
                <CardDescription>Identified compliance risks and their impact</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {data.riskFactors.map((factor, index) => (
                    <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                      <div>
                        <p className="font-medium">{factor.title}</p>
                        <p className="text-sm text-muted-foreground">{factor.description}</p>
                      </div>
                      <Badge variant={factor.severity === 'high' ? 'destructive' : factor.severity === 'medium' ? 'default' : 'secondary'}>
                        {factor.severity}
                      </Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>AI Recommendations</CardTitle>
                <CardDescription>AI-powered suggestions to improve compliance</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {data.recommendations.map((rec, index) => (
                    <div key={index} className="flex items-start space-x-3 p-3 border rounded-lg">
                      <Zap className="h-5 w-5 text-blue-600 mt-0.5" />
                      <div>
                        <p className="font-medium">{rec.title}</p>
                        <p className="text-sm text-muted-foreground">{rec.description}</p>
                        <Badge variant="outline" className="mt-2">
                          {rec.priority}
                        </Badge>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="reports" className="space-y-4">
          <ExportOptions 
            onExport={handleExport}
            period={selectedPeriod}
          />
        </TabsContent>
      </Tabs>
    </div>
  )
}
