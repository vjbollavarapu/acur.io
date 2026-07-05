"use client"

import { useState, useEffect, useMemo } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts'
import { RefreshCw, Brain, TrendingUp, DollarSign, AlertTriangle, CheckCircle, Eye, MoreHorizontal, Download, Calendar, HelpCircle, Plus, History, ThumbsUp, ThumbsDown } from 'lucide-react'
import { toast } from 'sonner'
import { apiClient } from '@/lib/api-client'
import { useAdvisoryInsights } from '@/lib/hooks'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet"
import { Switch } from "@/components/ui/switch"
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

interface AdvisoryInsight {
  id: string
  category: string
  title: string
  recommendation: string
  confidence: number
  impact: string
  meta: any
  created_at: string
  is_high_impact: boolean
  confidence_level: string
}

interface DecisionLog {
  id: string
  insight_id: string
  category: string
  action_taken: string
  result: string
  acted_by: string
  acted_by_name: string
  acted_by_email: string
  created_at: string
}

interface DataSummary {
  reconciliation: {
    match_rate: number
    unmatched_bank: number
  }
  compliance: {
    estimated_gst: number
    has_anomalies: boolean
  }
  forecast: {
    next_month_prediction: number
    historical_liabilities: number[]
  }
  financial_kpis: {
    cash_in: number
    cash_out: number
    net_cash_flow: number
  }
}

const categoryColors = {
  'CASHFLOW': 'bg-teal-100 text-teal-800',
  'COMPLIANCE': 'bg-blue-100 text-blue-800',
  'OPS': 'bg-gray-100 text-gray-800',
  'Cashflow': 'bg-teal-100 text-teal-800',
  'Compliance': 'bg-blue-100 text-blue-800',
  'Ops': 'bg-gray-100 text-gray-800',
}

const impactColors = {
  'HIGH': 'bg-red-100 text-red-800',
  'MEDIUM': 'bg-yellow-100 text-yellow-800',
  'LOW': 'bg-green-100 text-green-800',
}

const formatCurrency = (amount: number) => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(amount)
}

const formatPercentage = (value: number) => {
  return `${(value * 100).toFixed(1)}%`
}

export default function AdvisoryPage() {
  const [insights, setInsights] = useState<AdvisoryInsight[]>([])
  const [dataSummary, setDataSummary] = useState<DataSummary | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isRefreshing, setIsRefreshing] = useState(false)
  const [categoryFilter, setCategoryFilter] = useState<string>('all')
  const [impactFilter, setImpactFilter] = useState<string>('all')
  const [selectedInsight, setSelectedInsight] = useState<AdvisoryInsight | null>(null)
  const [completedInsights, setCompletedInsights] = useState<Set<string>>(new Set())
  const [weeklyRefreshEnabled, setWeeklyRefreshEnabled] = useState(false)
  const [isExporting, setIsExporting] = useState(false)
  const [decisionLogs, setDecisionLogs] = useState<DecisionLog[]>([])
  const [isLoadingDecisions, setIsLoadingDecisions] = useState(false)
  const [logActionOpen, setLogActionOpen] = useState(false)
  const [actionTaken, setActionTaken] = useState('')
  const [actionResult, setActionResult] = useState('')
  const [isLoggingAction, setIsLoggingAction] = useState(false)
  const [feedbackLoading, setFeedbackLoading] = useState<Record<string, boolean>>({})
  const [insightFeedback, setInsightFeedback] = useState<Record<string, { helpful: boolean; notes?: string }>>({})

  const { data: insightsData, error, mutate } = useAdvisoryInsights()

  useEffect(() => {
    if (insightsData) {
      setInsights(insightsData.results || [])
      setIsLoading(false)
    }
  }, [insightsData])

  useEffect(() => {
    loadDecisionHistory()
  }, [])

  const refreshInsights = async () => {
    setIsRefreshing(true)
    try {
      const response = await apiClient.post('/api/v1/advisory/refresh/')
      setInsights(response.insights || [])
      setDataSummary(response.data_summary)
      toast.success(`Generated ${response.insights?.length || 0} new insights!`)
      mutate() // Refresh the SWR cache
    } catch (error) {
      console.error('Error refreshing insights:', error)
      toast.error('Failed to refresh insights.')
    } finally {
      setIsRefreshing(false)
    }
  }

  const markAsDone = (insightId: string) => {
    setCompletedInsights(prev => new Set([...prev, insightId]))
    toast.success('Insight marked as done!')
  }

  const exportCSV = async () => {
    setIsExporting(true)
    try {
      const response = await apiClient.get('/api/v1/advisory/export.csv', {
        responseType: 'blob'
      })
      
      // Create blob and download
      const blob = new Blob([response], { type: 'text/csv' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `advisory_insights_${new Date().toISOString().split('T')[0]}.csv`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      
      toast.success('CSV exported successfully!')
    } catch (error) {
      console.error('Error exporting CSV:', error)
      toast.error('Failed to export CSV.')
    } finally {
      setIsExporting(false)
    }
  }

  const exportPDF = async () => {
    setIsExporting(true)
    try {
      const response = await apiClient.get('/api/v1/advisory/export.pdf', {
        responseType: 'blob'
      })
      
      // Create blob and download
      const blob = new Blob([response], { type: 'application/pdf' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `advisory_insights_${new Date().toISOString().split('T')[0]}.pdf`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      
      toast.success('PDF exported successfully!')
    } catch (error) {
      console.error('Error exporting PDF:', error)
      toast.error('Failed to export PDF.')
    } finally {
      setIsExporting(false)
    }
  }

  const exportDecisionsCSV = async () => {
    setIsExporting(true)
    try {
      const response = await apiClient.get('/api/v1/decisionlog/export.csv', {
        responseType: 'blob'
      })
      
      // Create blob and download
      const blob = new Blob([response], { type: 'text/csv' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `decision_logs_${new Date().toISOString().split('T')[0]}.csv`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      
      toast.success('Decision logs CSV exported successfully!')
    } catch (error) {
      console.error('Error exporting decision logs CSV:', error)
      toast.error('Failed to export decision logs CSV.')
    } finally {
      setIsExporting(false)
    }
  }

  const exportDecisionsPDF = async () => {
    setIsExporting(true)
    try {
      const response = await apiClient.get('/api/v1/decisionlog/export.pdf', {
        responseType: 'blob'
      })
      
      // Create blob and download
      const blob = new Blob([response], { type: 'application/pdf' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `decision_logs_${new Date().toISOString().split('T')[0]}.pdf`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      
      toast.success('Decision logs PDF exported successfully!')
    } catch (error) {
      console.error('Error exporting decision logs PDF:', error)
      toast.error('Failed to export decision logs PDF.')
    } finally {
      setIsExporting(false)
    }
  }

  const loadDecisionHistory = async () => {
    setIsLoadingDecisions(true)
    try {
      const response = await apiClient.get('/api/v1/decisionlog/decisionlog/history/')
      setDecisionLogs(response.decisions || [])
    } catch (error) {
      console.error('Error loading decision history:', error)
      toast.error('Failed to load decision history.')
    } finally {
      setIsLoadingDecisions(false)
    }
  }

  const submitFeedback = async (insightId: string, helpful: boolean, notes?: string) => {
    setFeedbackLoading(prev => ({ ...prev, [insightId]: true }))
    try {
      await apiClient.post('/api/v1/advisory/feedback/', {
        insight: insightId,
        helpful,
        notes: notes || ''
      })
      
      setInsightFeedback(prev => ({ ...prev, [insightId]: { helpful, notes } }))
      toast.success(helpful ? 'Thank you for your positive feedback!' : 'Thank you for your feedback!')
    } catch (error) {
      console.error('Error submitting feedback:', error)
      toast.error('Failed to submit feedback.')
    } finally {
      setFeedbackLoading(prev => ({ ...prev, [insightId]: false }))
    }
  }

  const logAction = async () => {
    if (!selectedInsight || !actionTaken.trim()) {
      toast.error('Please fill in the action taken.')
      return
    }

    setIsLoggingAction(true)
    try {
      const response = await apiClient.post('/api/v1/decisionlog/decisionlog/record/', {
        insight_id: selectedInsight.id,
        category: selectedInsight.category,
        action_taken: actionTaken,
        result: actionResult
      })

      // Add to local state
      setDecisionLogs(prev => [response, ...prev])
      
      // Close modal and reset form
      setLogActionOpen(false)
      setActionTaken('')
      setActionResult('')
      setSelectedInsight(null)
      
      toast.success('Action logged successfully!')
    } catch (error) {
      console.error('Error logging action:', error)
      toast.error('Failed to log action.')
    } finally {
      setIsLoggingAction(false)
    }
  }

  const openLogActionModal = (insight: AdvisoryInsight) => {
    setSelectedInsight(insight)
    setActionTaken('')
    setActionResult('')
    setLogActionOpen(true)
  }

  const filteredInsights = useMemo(() => {
    return insights.filter(insight => {
      const categoryMatch = categoryFilter === 'all' || insight.category === categoryFilter
      const impactMatch = impactFilter === 'all' || insight.impact === impactFilter
      const notCompleted = !completedInsights.has(insight.id)
      return categoryMatch && impactMatch && notCompleted
    })
  }, [insights, categoryFilter, impactFilter, completedInsights])

  const chartData = useMemo(() => {
    if (!dataSummary?.forecast?.historical_liabilities) return []
    
    const history = dataSummary.forecast.historical_liabilities
    const nextMonth = dataSummary.forecast.next_month_prediction
    
    return [
      ...history.map((value, index) => ({
        month: `Month ${index + 1}`,
        liability: value,
        type: 'Historical'
      })),
      {
        month: 'Next Month',
        liability: nextMonth,
        type: 'Forecast'
      }
    ]
  }, [dataSummary])

  const kpiData = useMemo(() => {
    if (!dataSummary) return null
    
    return {
      matchRate: dataSummary.reconciliation?.match_rate || 0,
      estimatedGST: dataSummary.forecast?.next_month_prediction || 0,
      netCash: dataSummary.financial_kpis?.net_cash_flow || 0,
    }
  }, [dataSummary])

  if (isLoading) {
  return (
        <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight">AI-CFO Advisory</h1>
            <p className="text-muted-foreground">Loading insights...</p>
          </div>
        </div>
        <div className="grid gap-4 md:grid-cols-3">
          {[1, 2, 3].map((i) => (
            <Card key={i}>
              <CardHeader>
                <div className="h-4 w-3/4 bg-gray-200 rounded animate-pulse" />
                <div className="h-3 w-1/2 bg-gray-200 rounded animate-pulse" />
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  <div className="h-3 w-full bg-gray-200 rounded animate-pulse" />
                  <div className="h-3 w-5/6 bg-gray-200 rounded animate-pulse" />
                  <div className="h-3 w-4/6 bg-gray-200 rounded animate-pulse" />
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">AI-CFO Advisory</h1>
          <p className="text-muted-foreground">
            AI-powered financial insights and recommendations
          </p>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <Switch
              id="weekly-refresh"
              checked={weeklyRefreshEnabled}
              onCheckedChange={setWeeklyRefreshEnabled}
            />
            <label htmlFor="weekly-refresh" className="text-sm font-medium">
              Schedule Weekly Refresh
            </label>
            <TooltipProvider>
              <Tooltip>
                <TooltipTrigger asChild>
                  <HelpCircle className="h-4 w-4 text-muted-foreground" />
                </TooltipTrigger>
                <TooltipContent>
                  <p>Server schedules weekly refresh every Monday at 08:00</p>
                </TooltipContent>
              </Tooltip>
            </TooltipProvider>
          </div>
          <Button variant="outline" onClick={exportCSV} disabled={isExporting}>
            <Download className={`mr-2 h-4 w-4 ${isExporting ? 'animate-spin' : ''}`} />
            {isExporting ? 'Exporting...' : 'Export CSV'}
          </Button>
          <Button variant="outline" onClick={exportPDF} disabled={isExporting}>
            <Download className={`mr-2 h-4 w-4 ${isExporting ? 'animate-spin' : ''}`} />
            {isExporting ? 'Exporting...' : 'Export PDF'}
          </Button>
          <Button onClick={refreshInsights} disabled={isRefreshing}>
            <RefreshCw className={`mr-2 h-4 w-4 ${isRefreshing ? 'animate-spin' : ''}`} />
            {isRefreshing ? 'Refreshing...' : 'Refresh Insights'}
          </Button>
        </div>
      </div>

      {/* KPI Strip */}
      {kpiData && (
        <div className="grid gap-4 md:grid-cols-3">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Match Rate</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatPercentage(kpiData.matchRate)}</div>
              <p className="text-xs text-muted-foreground">
                Reconciliation accuracy
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Estimated GST/VAT</CardTitle>
              <DollarSign className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatCurrency(kpiData.estimatedGST)}</div>
              <p className="text-xs text-muted-foreground">
                Next month liability
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Net Cash Flow</CardTitle>
              <DollarSign className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className={`text-2xl font-bold ${kpiData.netCash >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {formatCurrency(kpiData.netCash)}
              </div>
              <p className="text-xs text-muted-foreground">
                Last 30 days
              </p>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Charts */}
      <div className="grid gap-6 md:grid-cols-2">
        {/* Forecast Chart */}
        <Card>
          <CardHeader>
            <CardTitle>Tax Liability Forecast</CardTitle>
            <CardDescription>Historical and predicted GST/VAT liabilities</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <RechartsTooltip formatter={(value: number) => formatCurrency(value)} />
                  <Legend />
                  <Line 
                    type="monotone" 
                    dataKey="liability" 
                    stroke="#8884d8" 
                    strokeWidth={2}
                    dot={{ fill: '#8884d8', strokeWidth: 2, r: 4 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        {/* Impact Distribution Chart */}
        <Card>
          <CardHeader>
            <CardTitle>Insights by Impact</CardTitle>
            <CardDescription>Distribution of insights by impact level</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={[
                  { impact: 'HIGH', count: filteredInsights.filter(i => i.impact === 'HIGH').length },
                  { impact: 'MEDIUM', count: filteredInsights.filter(i => i.impact === 'MEDIUM').length },
                  { impact: 'LOW', count: filteredInsights.filter(i => i.impact === 'LOW').length },
                ]}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="impact" />
                  <YAxis />
                        <RechartsTooltip />
                  <Bar dataKey="count" fill="#8884d8" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filters and Legend */}
      <div className="flex flex-col gap-4">
        <div className="flex gap-4">
          <Select value={categoryFilter} onValueChange={setCategoryFilter}>
            <SelectTrigger className="w-[180px]">
              <SelectValue placeholder="Filter by Category" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Categories</SelectItem>
              <SelectItem value="CASHFLOW">Cashflow</SelectItem>
              <SelectItem value="COMPLIANCE">Compliance</SelectItem>
              <SelectItem value="OPS">Operations</SelectItem>
            </SelectContent>
          </Select>
          <Select value={impactFilter} onValueChange={setImpactFilter}>
            <SelectTrigger className="w-[180px]">
              <SelectValue placeholder="Filter by Impact" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Impact Levels</SelectItem>
              <SelectItem value="HIGH">High Impact</SelectItem>
              <SelectItem value="MEDIUM">Medium Impact</SelectItem>
              <SelectItem value="LOW">Low Impact</SelectItem>
            </SelectContent>
          </Select>
          </div>

        {/* Badge Legend */}
        <div className="flex items-center gap-4 text-sm text-muted-foreground">
          <span className="font-medium">Categories:</span>
          <div className="flex items-center gap-2">
            <Badge className="bg-teal-100 text-teal-800">Cashflow</Badge>
            <Badge className="bg-blue-100 text-blue-800">Compliance</Badge>
            <Badge className="bg-gray-100 text-gray-800">Ops</Badge>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <Tabs defaultValue="insights" className="space-y-4">
        <TabsList>
          <TabsTrigger value="insights">Insights</TabsTrigger>
          <TabsTrigger value="history">Decision History</TabsTrigger>
        </TabsList>

        <TabsContent value="insights" className="space-y-6">
          {/* Insights Grid */}
          {filteredInsights.length === 0 ? (
        <Card>
          <CardContent className="flex flex-col items-center justify-center py-12">
            <Brain className="h-12 w-12 text-muted-foreground mb-4" />
            <h3 className="text-lg font-semibold mb-2">No insights yet</h3>
            <p className="text-muted-foreground text-center mb-4">
              Click "Refresh Insights" to generate AI-powered recommendations based on your financial data.
            </p>
            <Button onClick={refreshInsights} disabled={isRefreshing}>
              <RefreshCw className={`mr-2 h-4 w-4 ${isRefreshing ? 'animate-spin' : ''}`} />
              Generate Insights
            </Button>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {filteredInsights.map((insight) => (
            <Card key={insight.id} className="relative">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <Badge 
                        variant="secondary" 
                        className={categoryColors[insight.category as keyof typeof categoryColors] || 'bg-gray-100 text-gray-800'}
                      >
                        {insight.category}
                      </Badge>
                      <TooltipProvider>
                        <Tooltip>
                          <TooltipTrigger asChild>
                            <HelpCircle className="h-4 w-4 text-muted-foreground cursor-help" />
                          </TooltipTrigger>
                          <TooltipContent className="max-w-md">
                            <div className="space-y-2">
                              <p className="font-medium">AI Reasoning:</p>
                              <pre className="text-xs bg-gray-100 p-2 rounded overflow-auto">
                                {JSON.stringify(insight.meta, null, 2)}
                              </pre>
                            </div>
                          </TooltipContent>
                        </Tooltip>
                      </TooltipProvider>
                    </div>
                    <CardTitle className="text-lg">{insight.title}</CardTitle>
                  </div>
                  <DropdownMenu>
                    <DropdownMenuTrigger asChild>
                      <Button variant="ghost" size="sm">
                        <MoreHorizontal className="h-4 w-4" />
                      </Button>
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="end">
                      <DropdownMenuItem onClick={() => setSelectedInsight(insight)}>
                        <Eye className="mr-2 h-4 w-4" />
                        View Details
                      </DropdownMenuItem>
                      <DropdownMenuItem onClick={() => openLogActionModal(insight)}>
                        <Plus className="mr-2 h-4 w-4" />
                        Log Action
                      </DropdownMenuItem>
                      <DropdownMenuItem onClick={() => markAsDone(insight.id)}>
                        <CheckCircle className="mr-2 h-4 w-4" />
                        Mark as Done
                      </DropdownMenuItem>
                    </DropdownMenuContent>
                  </DropdownMenu>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                <p className="text-sm text-muted-foreground line-clamp-3">
                  {insight.recommendation}
                </p>
                
                <div className="flex items-center justify-between">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-muted-foreground">Confidence:</span>
                      <Progress value={insight.confidence * 100} className="w-16 h-2" />
                      <span className="text-xs font-medium">{formatPercentage(insight.confidence)}</span>
                    </div>
                    <Badge 
                      variant="secondary" 
                      className={impactColors[insight.impact as keyof typeof impactColors] || 'bg-gray-100 text-gray-800'}
                    >
                      {insight.impact} Impact
                    </Badge>
                  </div>
                  
                  {/* Feedback Buttons */}
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-muted-foreground">Was this helpful?</span>
                    <div className="flex items-center gap-1">
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => submitFeedback(insight.id, true)}
                        disabled={feedbackLoading[insight.id]}
                        className={`h-8 w-8 p-0 ${
                          insightFeedback[insight.id]?.helpful === true 
                            ? 'text-green-600 bg-green-50' 
                            : 'text-gray-400 hover:text-green-600'
                        }`}
                      >
                        <ThumbsUp className="h-4 w-4" />
                      </Button>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => submitFeedback(insight.id, false)}
                        disabled={feedbackLoading[insight.id]}
                        className={`h-8 w-8 p-0 ${
                          insightFeedback[insight.id]?.helpful === false 
                            ? 'text-red-600 bg-red-50' 
                            : 'text-gray-400 hover:text-red-600'
                        }`}
                      >
                        <ThumbsDown className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
        </TabsContent>

        <TabsContent value="history" className="space-y-6">
          {/* Decision History */}
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold">Decision History</h3>
              <div className="flex items-center gap-2">
                <Button 
                  onClick={exportDecisionsCSV} 
                  disabled={isExporting}
                  variant="outline"
                  size="sm"
                >
                  <Download className={`mr-2 h-4 w-4 ${isExporting ? 'animate-spin' : ''}`} />
                  CSV
                </Button>
                <Button 
                  onClick={exportDecisionsPDF} 
                  disabled={isExporting}
                  variant="outline"
                  size="sm"
                >
                  <Download className={`mr-2 h-4 w-4 ${isExporting ? 'animate-spin' : ''}`} />
                  PDF
                </Button>
                <Button 
                  onClick={loadDecisionHistory} 
                  disabled={isLoadingDecisions}
                  variant="outline"
                  size="sm"
                >
                  <RefreshCw className={`mr-2 h-4 w-4 ${isLoadingDecisions ? 'animate-spin' : ''}`} />
                  Refresh
                </Button>
              </div>
            </div>
            
            {isLoadingDecisions ? (
              <div className="space-y-4">
                {[1, 2, 3].map((i) => (
                  <Card key={i}>
                    <CardContent className="p-4">
                      <div className="space-y-2">
                        <div className="h-4 w-3/4 bg-gray-200 rounded animate-pulse" />
                        <div className="h-3 w-1/2 bg-gray-200 rounded animate-pulse" />
                        <div className="h-3 w-5/6 bg-gray-200 rounded animate-pulse" />
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            ) : decisionLogs.length === 0 ? (
              <Card>
                <CardContent className="flex flex-col items-center justify-center py-12">
                  <History className="h-12 w-12 text-muted-foreground mb-4" />
                  <h3 className="text-lg font-semibold mb-2">No decisions logged yet</h3>
                  <p className="text-muted-foreground text-center">
                    Log actions on insights to track your decision history.
                  </p>
                </CardContent>
              </Card>
            ) : (
              <div className="space-y-4">
                {decisionLogs.map((decision) => (
                  <Card key={decision.id}>
                    <CardContent className="p-4">
                      <div className="space-y-2">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-2">
                            <Badge variant="secondary">
                              {decision.category}
                            </Badge>
                            <span className="text-sm text-muted-foreground">
                              by {decision.acted_by_name}
                            </span>
                          </div>
                          <span className="text-sm text-muted-foreground">
                            {new Date(decision.created_at).toLocaleDateString()}
                          </span>
                        </div>
                        <h4 className="font-medium">{decision.action_taken}</h4>
                        {decision.result && (
                          <p className="text-sm text-muted-foreground">{decision.result}</p>
                        )}
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </div>
        </TabsContent>
      </Tabs>

      {/* Insight Details Sheet */}
      <Sheet open={!!selectedInsight} onOpenChange={() => setSelectedInsight(null)}>
        <SheetContent className="w-[400px] sm:w-[540px]">
          <SheetHeader>
            <SheetTitle>{selectedInsight?.title}</SheetTitle>
            <SheetDescription>
              Detailed view of the AI recommendation and metadata
            </SheetDescription>
          </SheetHeader>
          <div className="mt-6 space-y-4">
            <div>
              <h4 className="font-medium mb-2">Recommendation</h4>
              <p className="text-sm text-muted-foreground">{selectedInsight?.recommendation}</p>
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div>
                <h4 className="font-medium mb-2">Confidence</h4>
                <div className="flex items-center gap-2">
                  <Progress value={selectedInsight?.confidence ? selectedInsight.confidence * 100 : 0} className="flex-1" />
                  <span className="text-sm font-medium">{formatPercentage(selectedInsight?.confidence || 0)}</span>
                </div>
              </div>
              <div>
                <h4 className="font-medium mb-2">Impact</h4>
                <Badge 
                  variant="secondary" 
                  className={impactColors[selectedInsight?.impact as keyof typeof impactColors] || 'bg-gray-100 text-gray-800'}
                >
                  {selectedInsight?.impact}
                </Badge>
              </div>
            </div>

            <div>
              <h4 className="font-medium mb-2">Metadata</h4>
              <pre className="text-xs bg-gray-100 p-3 rounded-md overflow-auto max-h-40">
                {JSON.stringify(selectedInsight?.meta, null, 2)}
              </pre>
            </div>

            <div className="flex gap-2 pt-4">
              <Button 
                onClick={() => selectedInsight && markAsDone(selectedInsight.id)}
                className="flex-1"
              >
                <CheckCircle className="mr-2 h-4 w-4" />
                Mark as Done
              </Button>
              <Button variant="outline" onClick={() => setSelectedInsight(null)}>
                Close
              </Button>
            </div>
          </div>
        </SheetContent>
      </Sheet>

      {/* Log Action Modal */}
      <Dialog open={logActionOpen} onOpenChange={setLogActionOpen}>
        <DialogContent className="sm:max-w-[425px]">
          <DialogHeader>
            <DialogTitle>Log Action</DialogTitle>
            <DialogDescription>
              Record the action you took based on this insight.
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="insight-title">Insight</Label>
              <div className="p-3 bg-gray-50 rounded-md">
                <p className="font-medium">{selectedInsight?.title}</p>
                <p className="text-sm text-muted-foreground">{selectedInsight?.recommendation}</p>
              </div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="action-taken">Action Taken *</Label>
              <Input
                id="action-taken"
                placeholder="Describe what you did..."
                value={actionTaken}
                onChange={(e) => setActionTaken(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="action-result">Result (Optional)</Label>
              <Textarea
                id="action-result"
                placeholder="Describe the outcome or result..."
                value={actionResult}
                onChange={(e) => setActionResult(e.target.value)}
                rows={3}
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setLogActionOpen(false)}>
              Cancel
            </Button>
            <Button onClick={logAction} disabled={isLoggingAction || !actionTaken.trim()}>
              {isLoggingAction ? (
                <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
              ) : (
                <Plus className="mr-2 h-4 w-4" />
              )}
              {isLoggingAction ? 'Logging...' : 'Log Action'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}