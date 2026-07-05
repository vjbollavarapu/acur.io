'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { Download, TrendingUp, Brain, Target, BarChart3 } from 'lucide-react'
import { toast } from 'sonner'
import { apiClient } from '@/lib/api-client'

interface ForecastResult {
  id: string
  report_date: string
  forecast_amount: string
  ma3: string
  ma6: string
  confidence_score: number
  reasoning: string
  confidence_level: string
  is_high_confidence: boolean
  is_medium_confidence: boolean
  is_low_confidence: boolean
  created_at: string
  updated_at: string
}

interface ComplianceResult {
  id: string
  report_date: string
  estimated_gst: number
  confidence_score: number
  created_at: string
}

interface ChartData {
  date: string
  historical: number
  forecasted?: number
  ma3?: number
  ma6?: number
}

export default function TaxForecastPage() {
  const [forecastData, setForecastData] = useState<ForecastResult[]>([])
  const [complianceData, setComplianceData] = useState<ComplianceResult[]>([])
  const [chartData, setChartData] = useState<ChartData[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [isRunningForecast, setIsRunningForecast] = useState(false)

  // Fetch forecast results
  const fetchForecastData = async () => {
    try {
      const response = await apiClient.get('/api/v1/compliance/forecast-results/')
      setForecastData(response.results || [])
    } catch (error) {
      console.error('Error fetching forecast data:', error)
      toast.error('Failed to fetch forecast data')
    }
  }

  // Fetch compliance results for historical data
  const fetchComplianceData = async () => {
    try {
      const response = await apiClient.get('/api/v1/compliance/compliance/results/?analysis_type=scheduled_tax_compliance')
      setComplianceData(response.results || [])
    } catch (error) {
      console.error('Error fetching compliance data:', error)
      toast.error('Failed to fetch historical data')
    }
  }

  // Run new forecast
  const runForecast = async () => {
    setIsRunningForecast(true)
    try {
      const response = await apiClient.post('/api/v1/compliance/run_tax_forecast/')
      
      toast.success('Tax forecast generated successfully')
      
      // Refresh data
      await fetchForecastData()
      await fetchComplianceData()
    } catch (error) {
      console.error('Error running forecast:', error)
      toast.error('Failed to generate forecast')
    } finally {
      setIsRunningForecast(false)
    }
  }

  // Prepare chart data
  useEffect(() => {
    const prepareChartData = () => {
      const data: ChartData[] = []
      
      // Add historical data
      complianceData.forEach(result => {
        data.push({
          date: new Date(result.report_date).toLocaleDateString('en-US', { month: 'short', year: 'numeric' }),
          historical: result.estimated_gst,
        })
      })
      
      // Add forecast data if available
      if (forecastData.length > 0) {
        const latestForecast = forecastData[0] // Most recent forecast
        data.push({
          date: 'Next Month',
          forecasted: parseFloat(latestForecast.forecast_amount),
          ma3: parseFloat(latestForecast.ma3),
          ma6: parseFloat(latestForecast.ma6),
        })
      }
      
      setChartData(data.sort((a, b) => {
        if (a.date === 'Next Month') return 1
        if (b.date === 'Next Month') return -1
        return new Date(a.date).getTime() - new Date(b.date).getTime()
      }))
    }
    
    prepareChartData()
  }, [forecastData, complianceData])

  // Load data on mount
  useEffect(() => {
    const loadData = async () => {
      setIsLoading(true)
      await Promise.all([
        fetchForecastData(),
        fetchComplianceData(),
      ])
      setIsLoading(false)
    }
    
    loadData()
  }, [])

  // Export functions
  const exportToCSV = () => {
    const csvContent = [
      ['Date', 'Historical GST', 'Forecasted GST', 'MA3', 'MA6'],
      ...chartData.map(row => [
        row.date,
        row.historical?.toString() || '',
        row.forecasted?.toString() || '',
        row.ma3?.toString() || '',
        row.ma6?.toString() || '',
      ])
    ].map(row => row.join(',')).join('\n')
    
    const blob = new Blob([csvContent], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `tax-forecast-${new Date().toISOString().split('T')[0]}.csv`
    a.click()
    window.URL.revokeObjectURL(url)
  }

  const exportToPDF = () => {
    // Simple PDF generation using browser print
    const printWindow = window.open('', '_blank')
    if (printWindow) {
      printWindow.document.write(`
        <html>
          <head>
            <title>Tax Forecast Report</title>
            <style>
              body { font-family: Arial, sans-serif; margin: 20px; }
              .header { text-align: center; margin-bottom: 30px; }
              .card { border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 5px; }
              .chart-placeholder { height: 300px; border: 1px solid #ddd; display: flex; align-items: center; justify-content: center; }
            </style>
          </head>
          <body>
            <div class="header">
              <h1>Tax Forecast Report</h1>
              <p>Generated on ${new Date().toLocaleDateString()}</p>
            </div>
            <div class="card">
              <h3>Forecast Summary</h3>
              ${forecastData.length > 0 ? `
                <p><strong>Predicted Next Month:</strong> $${parseFloat(forecastData[0].forecast_amount).toLocaleString()}</p>
                <p><strong>Confidence:</strong> ${(forecastData[0].confidence_score * 100).toFixed(1)}%</p>
                <p><strong>Reasoning:</strong> ${forecastData[0].reasoning}</p>
              ` : '<p>No forecast data available</p>'}
            </div>
            <div class="chart-placeholder">
              <p>Chart visualization would appear here</p>
            </div>
          </body>
        </html>
      `)
      printWindow.document.close()
      printWindow.print()
    }
  }

  const latestForecast = forecastData.length > 0 ? forecastData[0] : null

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-3xl font-bold">Tax Forecast</h1>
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
          <h1 className="text-3xl font-bold">Tax Forecast</h1>
          <p className="text-muted-foreground">
            AI-powered tax liability predictions based on historical data
          </p>
        </div>
        <div className="flex gap-2">
          <Button onClick={exportToCSV} variant="outline" size="sm">
            <Download className="h-4 w-4 mr-2" />
            CSV
          </Button>
          <Button onClick={exportToPDF} variant="outline" size="sm">
            <Download className="h-4 w-4 mr-2" />
            PDF
          </Button>
          <Button onClick={runForecast} disabled={isRunningForecast}>
            <Brain className="h-4 w-4 mr-2" />
            {isRunningForecast ? 'Running...' : 'Run Forecast'}
          </Button>
        </div>
      </div>

      {/* Info Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Predicted Next Month */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Predicted Next Month</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {latestForecast ? `$${parseFloat(latestForecast.forecast_amount).toLocaleString()}` : 'N/A'}
            </div>
            <p className="text-xs text-muted-foreground">
              GST/VAT Liability
            </p>
          </CardContent>
        </Card>

        {/* Confidence Score */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Confidence Score</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {latestForecast ? `${(latestForecast.confidence_score * 100).toFixed(1)}%` : 'N/A'}
            </div>
            <div className="mt-2">
              {latestForecast && (
                <Progress 
                  value={latestForecast.confidence_score * 100} 
                  className="h-2"
                />
              )}
            </div>
            <div className="mt-2">
              {latestForecast && (
                <Badge 
                  variant={latestForecast.is_high_confidence ? 'default' : 
                          latestForecast.is_medium_confidence ? 'secondary' : 'destructive'}
                >
                  {latestForecast.confidence_level}
                </Badge>
              )}
            </div>
          </CardContent>
        </Card>

        {/* AI Reasoning */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">AI Reasoning</CardTitle>
            <Brain className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground">
              {latestForecast ? latestForecast.reasoning : 'No forecast available'}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Chart */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BarChart3 className="h-5 w-5" />
            Historical vs Forecasted Tax Liabilities
          </CardTitle>
          <CardDescription>
            Historical GST/VAT data and AI-powered forecasts
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="h-96">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="date" 
                  tick={{ fontSize: 12 }}
                />
                <YAxis 
                  tick={{ fontSize: 12 }}
                  tickFormatter={(value) => `$${value.toLocaleString()}`}
                />
                <Tooltip 
                  formatter={(value: number, name: string) => [
                    `$${value.toLocaleString()}`, 
                    name === 'historical' ? 'Historical' :
                    name === 'forecasted' ? 'Forecasted' :
                    name === 'ma3' ? '3-Month MA' : '6-Month MA'
                  ]}
                  labelFormatter={(label) => `Date: ${label}`}
                />
                <Legend />
                <Line 
                  type="monotone" 
                  dataKey="historical" 
                  stroke="#8884d8" 
                  strokeWidth={2}
                  name="Historical"
                  dot={{ r: 4 }}
                />
                <Line 
                  type="monotone" 
                  dataKey="forecasted" 
                  stroke="#82ca9d" 
                  strokeWidth={3}
                  strokeDasharray="5 5"
                  name="Forecasted"
                  dot={{ r: 6 }}
                />
                <Line 
                  type="monotone" 
                  dataKey="ma3" 
                  stroke="#ffc658" 
                  strokeWidth={1}
                  strokeDasharray="2 2"
                  name="3-Month MA"
                />
                <Line 
                  type="monotone" 
                  dataKey="ma6" 
                  stroke="#ff7300" 
                  strokeWidth={1}
                  strokeDasharray="2 2"
                  name="6-Month MA"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>

      {/* Trend Comparison */}
      {latestForecast && (
        <Card>
          <CardHeader>
            <CardTitle>Moving Average Comparison</CardTitle>
            <CardDescription>
              Comparison of 3-month and 6-month moving averages
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-2">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium">3-Month Moving Average</span>
                  <Badge variant="outline">
                    ${parseFloat(latestForecast.ma3).toLocaleString()}
                  </Badge>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-blue-600 h-2 rounded-full" 
                    style={{ 
                      width: `${(parseFloat(latestForecast.ma3) / Math.max(parseFloat(latestForecast.ma3), parseFloat(latestForecast.ma6))) * 100}%` 
                    }}
                  ></div>
                </div>
              </div>
              
              <div className="space-y-2">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium">6-Month Moving Average</span>
                  <Badge variant="outline">
                    ${parseFloat(latestForecast.ma6).toLocaleString()}
                  </Badge>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-orange-600 h-2 rounded-full" 
                    style={{ 
                      width: `${(parseFloat(latestForecast.ma6) / Math.max(parseFloat(latestForecast.ma3), parseFloat(latestForecast.ma6))) * 100}%` 
                    }}
                  ></div>
                </div>
              </div>
            </div>
            
            <div className="mt-4 p-4 bg-muted rounded-lg">
              <p className="text-sm">
                <strong>Analysis:</strong> The forecast combines both moving averages to provide a balanced prediction. 
                {parseFloat(latestForecast.ma3) > parseFloat(latestForecast.ma6) 
                  ? ' The 3-month average is higher, indicating recent upward trend.'
                  : ' The 6-month average is higher, indicating longer-term stability.'
                }
              </p>
            </div>
          </CardContent>
        </Card>
      )}

      {/* No Data State */}
      {!latestForecast && (
        <Card>
          <CardContent className="flex flex-col items-center justify-center py-12">
            <Brain className="h-12 w-12 text-muted-foreground mb-4" />
            <h3 className="text-lg font-semibold mb-2">No Forecast Data</h3>
            <p className="text-muted-foreground text-center mb-4">
              Generate your first tax forecast to see predictions and trends
            </p>
            <Button onClick={runForecast} disabled={isRunningForecast}>
              <Brain className="h-4 w-4 mr-2" />
              {isRunningForecast ? 'Running...' : 'Generate Forecast'}
            </Button>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
