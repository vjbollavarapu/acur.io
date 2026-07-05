"use client"

import { useState, useEffect } from "react"
import { useToast } from "@/components/ui/use-toast"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import { 
  Upload, 
  Play, 
  CheckCircle, 
  XCircle, 
  TrendingUp,
  FileText,
  CreditCard,
  Receipt,
  BarChart3
} from "lucide-react"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts"

interface ReconciliationRun {
  id: string
  run_date: string
  summary: {
    total_bank_transactions: number
    total_invoices: number
    total_bills: number
    matches_found: number
    match_rate: number
    processing_time_seconds: number
    unmatched_bank_count: number
  }
  matches: Array<{
    bank_ref: string
    amount: number
    score: number
    reason: string
    bill_no?: string
    vendor?: string
    invoice_no?: string
    customer?: string
  }>
  unmatched_bank: Array<{
    reference_no: string
    amount: number
    description: string
  }>
}

interface ReconciliationStats {
  total_runs: number
  avg_match_rate: number
  total_matches: number
  recent_runs: ReconciliationRun[]
  chart_data: Array<{
    date: string
    match_rate: number
    matches: number
  }>
}

export default function ReconciliationPage() {
  const { toast } = useToast()
  const [isRunning, setIsRunning] = useState(false)
  const [isLoading, setIsLoading] = useState(true)
  const [stats, setStats] = useState<ReconciliationStats | null>(null)
  const [latestRun, setLatestRun] = useState<ReconciliationRun | null>(null)
  const [uploadProgress, setUploadProgress] = useState({
    bank: 0,
    bills: 0,
    invoices: 0
  })

  // Fetch reconciliation runs and stats
  const fetchReconciliationData = async () => {
    try {
      setIsLoading(true)
      const response = await fetch('/api/v1/reconciliation/runs/', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json',
        },
      })

      if (!response.ok) {
        throw new Error('Failed to fetch reconciliation data')
      }

      const data = await response.json()
      const runs = data.results || []

      if (runs.length > 0) {
        setLatestRun(runs[0])
        
        // Calculate stats
        const totalRuns = runs.length
        const avgMatchRate = runs.reduce((sum: number, run: ReconciliationRun) => 
          sum + run.summary.match_rate, 0) / totalRuns
        const totalMatches = runs.reduce((sum: number, run: ReconciliationRun) => 
          sum + run.summary.matches_found, 0)

        // Prepare chart data (last 10 runs)
        const chartData = runs.slice(0, 10).map((run: ReconciliationRun) => ({
          date: new Date(run.run_date).toLocaleDateString(),
          match_rate: run.summary.match_rate,
          matches: run.summary.matches_found
        })).reverse()

        setStats({
          total_runs: totalRuns,
          avg_match_rate: avgMatchRate,
          total_matches: totalMatches,
          recent_runs: runs,
          chart_data: chartData
        })
      }
    } catch (error) {
      console.error('Error fetching reconciliation data:', error)
      toast({
        title: "Error",
        description: "Failed to load reconciliation data",
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    fetchReconciliationData()
  }, [])

  // File upload handler
  const handleFileUpload = async (file: File, type: 'bank' | 'bills' | 'invoices') => {
    try {
      const formData = new FormData()
      formData.append('file', file)

      setUploadProgress(prev => ({ ...prev, [type]: 0 }))

      const response = await fetch(`/api/v1/reconciliation/upload/${type}/`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || 'Upload failed')
      }

      const result = await response.json()
      setUploadProgress(prev => ({ ...prev, [type]: 100 }))

      toast({
        title: "Upload Successful",
        description: result.message || `Successfully uploaded ${type} data`,
      })

      // Refresh data after upload
      setTimeout(() => {
        fetchReconciliationData()
        setUploadProgress(prev => ({ ...prev, [type]: 0 }))
      }, 1000)

    } catch (error) {
      console.error(`Error uploading ${type} file:`, error)
      toast({
        title: "Upload Failed",
        description: error instanceof Error ? error.message : `Failed to upload ${type} file`,
        variant: "destructive",
      })
      setUploadProgress(prev => ({ ...prev, [type]: 0 }))
    }
  }

  // Run reconciliation
  const handleRunReconciliation = async () => {
    try {
    setIsRunning(true)
      
      const response = await fetch('/api/v1/reconciliation/runs/run_reconciliation/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ threshold: 0.8 }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || 'Reconciliation failed')
      }

      const result = await response.json()
      
      toast({
        title: "Reconciliation Complete",
        description: `Found ${result.summary.matches_found} matches with ${result.summary.match_rate.toFixed(1)}% match rate`,
      })

      // Refresh data
      await fetchReconciliationData()

    } catch (error) {
      console.error('Error running reconciliation:', error)
      toast({
        title: "Reconciliation Failed",
        description: error instanceof Error ? error.message : 'Failed to run reconciliation',
        variant: "destructive",
      })
    } finally {
      setIsRunning(false)
    }
  }

  // File input component
  const FileUploadCard = ({ 
    type, 
    title, 
    description, 
    icon: Icon 
  }: { 
    type: 'bank' | 'bills' | 'invoices'
    title: string
    description: string
    icon: any
  }) => (
    <Card>
      <CardHeader className="pb-3">
        <div className="flex items-center space-x-2">
          <Icon className="h-5 w-5 text-blue-600" />
          <CardTitle className="text-lg">{title}</CardTitle>
        </div>
        <p className="text-sm text-muted-foreground">{description}</p>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          <input
            type="file"
            accept=".csv,.xlsx,.xls"
            onChange={(e) => {
              const file = e.target.files?.[0]
              if (file) handleFileUpload(file, type)
            }}
            className="hidden"
            id={`upload-${type}`}
          />
          <label
            htmlFor={`upload-${type}`}
            className="flex items-center justify-center w-full h-20 border-2 border-dashed border-gray-300 rounded-lg cursor-pointer hover:border-gray-400 transition-colors"
          >
            <div className="text-center">
              <Upload className="h-6 w-6 mx-auto mb-2 text-gray-400" />
              <p className="text-sm text-gray-600">Click to upload or drag and drop</p>
              <p className="text-xs text-gray-400">CSV, XLSX files</p>
            </div>
          </label>
          {uploadProgress[type] > 0 && (
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>Uploading...</span>
                <span>{uploadProgress[type]}%</span>
              </div>
              <Progress value={uploadProgress[type]} className="h-2" />
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  )

  return (
        <div className="space-y-6">
          {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-foreground">Reconciliation</h1>
        <p className="text-sm text-muted-foreground mt-1">
          Upload financial data and run AI-powered reconciliation
        </p>
      </div>

      {/* Upload Panels */}
      <div className="grid gap-6 md:grid-cols-3">
        <FileUploadCard
          type="bank"
          title="Bank Transactions"
          description="Upload bank statement CSV/Excel files"
          icon={CreditCard}
        />
        <FileUploadCard
          type="bills"
          title="Bills & Expenses"
          description="Upload vendor bills and expense data"
          icon={Receipt}
        />
        <FileUploadCard
          type="invoices"
          title="Invoices & Sales"
          description="Upload customer invoices and sales data"
          icon={FileText}
        />
      </div>

      {/* Run Reconciliation Button */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold">Run Reconciliation</h3>
              <p className="text-sm text-muted-foreground">
                Process uploaded data with AI-powered matching
              </p>
            </div>
            <Button 
              onClick={handleRunReconciliation}
              disabled={isRunning}
              className="flex items-center space-x-2"
            >
              <Play className="h-4 w-4" />
              <span>{isRunning ? "Processing..." : "Run Reconciliation"}</span>
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Match Summary */}
      {latestRun && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <BarChart3 className="h-5 w-5" />
              <span>Match Summary</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid gap-4 md:grid-cols-4">
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">
                  {latestRun.summary.match_rate.toFixed(1)}%
                </div>
                <div className="text-sm text-muted-foreground">Match Rate</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-blue-600">
                  {latestRun.summary.matches_found}
                </div>
                <div className="text-sm text-muted-foreground">Matches Found</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-orange-600">
                  {latestRun.summary.unmatched_bank_count}
                </div>
                <div className="text-sm text-muted-foreground">Unmatched</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-purple-600">
                  {latestRun.summary.processing_time_seconds.toFixed(2)}s
                </div>
                <div className="text-sm text-muted-foreground">Processing Time</div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Reconciliation Results Tabs */}
      {latestRun && (
        <Tabs defaultValue="matches" className="space-y-4">
          <TabsList>
            <TabsTrigger value="matches">Matches ({latestRun.matches.length})</TabsTrigger>
            <TabsTrigger value="unmatched-bank">Unmatched Bank ({latestRun.unmatched_bank.length})</TabsTrigger>
            <TabsTrigger value="unmatched-invoices">Unmatched Invoices (0)</TabsTrigger>
            <TabsTrigger value="unmatched-bills">Unmatched Bills (0)</TabsTrigger>
          </TabsList>

          <TabsContent value="matches" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Matched Transactions</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {latestRun.matches.map((match, index) => (
                    <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex-1">
                        <div className="flex items-center space-x-2">
                          <CheckCircle className="h-4 w-4 text-green-600" />
                          <span className="font-medium">{match.bank_ref}</span>
                          <Badge variant="secondary">${match.amount}</Badge>
                        </div>
                        <div className="text-sm text-muted-foreground mt-1">
                          {match.bill_no && `Bill: ${match.bill_no} - ${match.vendor}`}
                          {match.invoice_no && `Invoice: ${match.invoice_no} - ${match.customer}`}
                        </div>
                        <div className="text-xs text-muted-foreground mt-1">
                          {match.reason}
                        </div>
                      </div>
                      <div className="text-right">
                        <div className="text-sm font-medium">
                          {(match.score * 100).toFixed(0)}% confidence
                        </div>
                        <div className="w-20 bg-gray-200 rounded-full h-2 mt-1">
                          <div 
                            className="bg-green-600 h-2 rounded-full" 
                            style={{ width: `${match.score * 100}%` }}
                          />
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="unmatched-bank" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Unmatched Bank Transactions</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {latestRun.unmatched_bank.map((transaction, index) => (
                    <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-2">
                        <XCircle className="h-4 w-4 text-red-600" />
                        <span className="font-medium">{transaction.reference_no}</span>
                        <Badge variant="outline">${transaction.amount}</Badge>
                      </div>
                      <div className="text-sm text-muted-foreground">
                        {transaction.description}
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="unmatched-invoices">
            <Card>
              <CardHeader>
                <CardTitle>Unmatched Invoices</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-center py-8 text-muted-foreground">
                  No unmatched invoices found
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="unmatched-bills">
            <Card>
              <CardHeader>
                <CardTitle>Unmatched Bills</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-center py-8 text-muted-foreground">
                  No unmatched bills found
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      )}

      {/* Reconciliation Rate Chart */}
      {stats && stats.chart_data.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <TrendingUp className="h-5 w-5" />
              <span>Reconciliation Rate Over Time</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={stats.chart_data}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <Tooltip 
                    formatter={(value, name) => [
                      name === 'match_rate' ? `${value}%` : value,
                      name === 'match_rate' ? 'Match Rate' : 'Matches'
                    ]}
                  />
                  <Line 
                    type="monotone" 
                    dataKey="match_rate" 
                    stroke="#10b981" 
                    strokeWidth={2}
                    dot={{ fill: '#10b981' }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Loading State */}
      {isLoading && (
        <div className="space-y-4">
          {Array.from({ length: 3 }).map((_, i) => (
            <Card key={i}>
              <CardContent className="pt-6">
                <div className="space-y-2">
                  <Skeleton className="h-4 w-3/4" />
                  <Skeleton className="h-4 w-1/2" />
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}