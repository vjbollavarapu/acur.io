'use client'

import { useState, useEffect, useMemo } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { DataTable } from '@/components/ui/data-table'
import { AlertTriangle, RefreshCw, TrendingUp, Shield, Database, Target } from 'lucide-react'
import { toast } from 'sonner'
import { apiClient } from '@/lib/api-client'

interface Anomaly {
  source: string
  index: number
  value: number
  mean: number
  std: number
  reason: string
}

interface AnomaliesResponse {
  status: string
  message: string
  data_sources: string[]
  total_data_points: number
  anomalies: Anomaly[]
  anomaly_count: number
  confidence_score: number
  aggregated_data: Record<string, number[]>
}

interface ChartData {
  source: string
  count: number
  percentage: number
}

const columns = [
  {
    accessorKey: 'source',
    header: 'Source',
    cell: ({ row }: { row: { getValue: (key: string) => any } }) => {
      const source = row.getValue('source')
      const sourceLabels: Record<string, string> = {
        'bank': 'Bank Transactions',
        'bills': 'Bills',
        'invoices': 'Invoices',
        'trial_balance': 'Trial Balance',
        'forecast': 'Forecast'
      }
      return (
        <Badge variant="outline" className="capitalize">
          {sourceLabels[source] || source}
        </Badge>
      )
    }
  },
  {
    accessorKey: 'value',
    header: 'Value',
    cell: ({ row }: { row: { getValue: (key: string) => any } }) => {
      const value = row.getValue('value')
      return <span className="font-mono">${value.toLocaleString()}</span>
    }
  },
  {
    accessorKey: 'mean',
    header: 'Mean',
    cell: ({ row }: { row: { getValue: (key: string) => any } }) => {
      const mean = row.getValue('mean')
      return <span className="font-mono">${mean.toLocaleString()}</span>
    }
  },
  {
    accessorKey: 'std',
    header: 'Std Dev',
    cell: ({ row }: { row: { getValue: (key: string) => any } }) => {
      const std = row.getValue('std')
      return <span className="font-mono">${std.toLocaleString()}</span>
    }
  },
  {
    accessorKey: 'reason',
    header: 'Reason',
    cell: ({ row }: { row: { getValue: (key: string) => any } }) => {
      const reason = row.getValue('reason')
      return <span className="text-sm text-muted-foreground">{reason}</span>
    }
  }
]

export default function AnomaliesPage() {
  const [data, setData] = useState<AnomaliesResponse | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isRefreshing, setIsRefreshing] = useState(false)
  const [sourceFilter, setSourceFilter] = useState<string>('all')

  // Fetch anomalies data
  const fetchAnomalies = async () => {
    try {
      const response = await apiClient.get('/api/v1/analytics/anomalies/')
      setData(response)
    } catch (error) {
      console.error('Error fetching anomalies:', error)
      toast.error('Failed to fetch anomalies data')
    } finally {
      setIsLoading(false)
    }
  }

  // Re-run detection
  const reRunDetection = async () => {
    setIsRefreshing(true)
    try {
      const response = await apiClient.get('/api/v1/analytics/anomalies/')
      setData(response)
      toast.success('Anomaly detection completed successfully')
    } catch (error) {
      console.error('Error running detection:', error)
      toast.error('Failed to run anomaly detection')
    } finally {
      setIsRefreshing(false)
    }
  }

  // Load data on mount
  useEffect(() => {
    fetchAnomalies()
  }, [])

  // Filter anomalies by source
  const filteredAnomalies = useMemo(() => {
    if (!data?.anomalies) return []
    if (sourceFilter === 'all') return data.anomalies
    return data.anomalies.filter(anomaly => anomaly.source === sourceFilter)
  }, [data?.anomalies, sourceFilter])

  // Prepare chart data
  const chartData = useMemo(() => {
    if (!data?.anomalies) return []
    
    const sourceCounts = data.anomalies.reduce((acc, anomaly) => {
      acc[anomaly.source] = (acc[anomaly.source] || 0) + 1
      return acc
    }, {} as Record<string, number>)

    const total = data.anomaly_count
    return Object.entries(sourceCounts).map(([source, count]) => ({
      source: source.charAt(0).toUpperCase() + source.slice(1).replace('_', ' '),
      count,
      percentage: total > 0 ? (count / total) * 100 : 0
    }))
  }, [data?.anomalies, data?.anomaly_count])

  // Get source options for filter
  const sourceOptions = useMemo(() => {
    if (!data?.data_sources) return []
    return [
      { value: 'all', label: 'All Sources' },
      ...data.data_sources.map(source => ({
        value: source,
        label: source.charAt(0).toUpperCase() + source.slice(1).replace('_', ' ')
      }))
    ]
  }, [data?.data_sources])

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-3xl font-bold">Financial Anomalies & Risk Insights</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {[1, 2, 3].map((i) => (
            <Card key={i}>
              <CardHeader>
                <div className="h-4 bg-gray-200 rounded animate-pulse"></div>
              </CardHeader>
              <CardContent>
                <div className="h-8 bg-gray-200 rounded animate-pulse"></div>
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
          <h1 className="text-3xl font-bold">Financial Anomalies & Risk Insights</h1>
          <p className="text-muted-foreground">
            AI-powered detection of outliers and anomalies across financial data
          </p>
        </div>
        <Button onClick={reRunDetection} disabled={isRefreshing}>
          <RefreshCw className={`h-4 w-4 mr-2 ${isRefreshing ? 'animate-spin' : ''}`} />
          {isRefreshing ? 'Running...' : 'Re-run Detection'}
        </Button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Total Anomalies */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Anomalies</CardTitle>
            <AlertTriangle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {data?.anomaly_count || 0}
            </div>
            <p className="text-xs text-muted-foreground">
              Outliers detected across all sources
            </p>
          </CardContent>
        </Card>

        {/* Sources Affected */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Sources Affected</CardTitle>
            <Database className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {data?.data_sources?.length || 0}
            </div>
            <p className="text-xs text-muted-foreground">
              {data?.data_sources?.join(', ') || 'No sources'}
            </p>
          </CardContent>
        </Card>

        {/* Confidence Score */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Confidence Score</CardTitle>
            <Shield className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {data ? `${(data.confidence_score * 100).toFixed(1)}%` : 'N/A'}
            </div>
            <div className="mt-2">
              {data && (
                <Progress 
                  value={data.confidence_score * 100} 
                  className="h-2"
                />
              )}
            </div>
            <p className="text-xs text-muted-foreground mt-1">
              AI detection confidence
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Chart */}
      {chartData.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TrendingUp className="h-5 w-5" />
              Anomaly Distribution by Source
            </CardTitle>
            <CardDescription>
              Number of anomalies detected in each data source
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-96">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis 
                    dataKey="source" 
                    tick={{ fontSize: 12 }}
                    angle={-45}
                    textAnchor="end"
                    height={80}
                  />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip 
                    formatter={(value: number, name: string) => [
                      name === 'count' ? value : `${value.toFixed(1)}%`,
                      name === 'count' ? 'Anomalies' : 'Percentage'
                    ]}
                    labelFormatter={(label) => `Source: ${label}`}
                  />
                  <Legend />
                  <Bar 
                    dataKey="count" 
                    fill="#ef4444" 
                    name="Anomalies"
                    radius={[4, 4, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Anomalies Table */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Detected Anomalies</CardTitle>
              <CardDescription>
                Detailed view of all detected outliers and anomalies
              </CardDescription>
            </div>
            <div className="flex items-center gap-2">
              <Select value={sourceFilter} onValueChange={setSourceFilter}>
                <SelectTrigger className="w-48">
                  <SelectValue placeholder="Filter by source" />
                </SelectTrigger>
                <SelectContent>
                  {sourceOptions.map(option => (
                    <SelectItem key={option.value} value={option.value}>
                      {option.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {filteredAnomalies.length > 0 ? (
            <DataTable 
              columns={columns} 
              data={filteredAnomalies}
              searchKey="source"
              searchPlaceholder="Search by source..."
            />
          ) : (
            <div className="text-center py-8">
              <Target className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
              <h3 className="text-lg font-semibold mb-2">
                {data?.anomaly_count === 0 ? 'No Anomalies Detected' : 'No Anomalies Match Filter'}
              </h3>
              <p className="text-muted-foreground">
                {data?.anomaly_count === 0 
                  ? 'Your financial data appears to be within normal ranges.'
                  : 'Try adjusting your filter criteria to see more results.'
                }
              </p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Data Summary */}
      {data && (
        <Card>
          <CardHeader>
            <CardTitle>Data Summary</CardTitle>
            <CardDescription>
              Overview of analyzed data sources and points
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="text-center">
                <div className="text-2xl font-bold">{data.total_data_points}</div>
                <div className="text-sm text-muted-foreground">Total Data Points</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold">{data.data_sources.length}</div>
                <div className="text-sm text-muted-foreground">Data Sources</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold">{data.anomaly_count}</div>
                <div className="text-sm text-muted-foreground">Anomalies Found</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold">
                  {data.total_data_points > 0 
                    ? ((data.anomaly_count / data.total_data_points) * 100).toFixed(2)
                    : 0
                  }%
                </div>
                <div className="text-sm text-muted-foreground">Anomaly Rate</div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
