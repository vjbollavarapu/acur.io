'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { 
  FileText, 
  Download, 
  Calendar,
  DollarSign,
  TrendingUp,
  RefreshCw,
  Plus,
  Eye,
  CheckCircle,
  Clock,
  AlertTriangle
} from "lucide-react"
import { partnerService, type PartnerCommissionReport } from '@/services/partnerService'

export default function CommissionReports() {
  const [reports, setReports] = useState<PartnerCommissionReport[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [generating, setGenerating] = useState(false)

  useEffect(() => {
    fetchReports()
  }, [])

  const fetchReports = async () => {
    try {
      setLoading(true)
      setError(null)
      const response = await partnerService.getCommissionReports()
      setReports(response.results)
    } catch (err) {
      setError('Failed to load commission reports')
      console.error('Reports fetch error:', err)
    } finally {
      setLoading(false)
    }
  }

  const generateNewReport = async () => {
    try {
      setGenerating(true)
      const currentDate = new Date()
      const year = currentDate.getFullYear()
      const month = currentDate.getMonth() // 0-based, so January = 0
      
      const newReport = await partnerService.generateCommissionReport(year, month + 1)
      setReports([newReport, ...reports])
    } catch (err) {
      console.error('Failed to generate report:', err)
      setError('Failed to generate commission report')
    } finally {
      setGenerating(false)
    }
  }

  const exportReport = async (reportId: string, format: 'pdf' | 'excel') => {
    try {
      const blob = await partnerService.exportCommissionReport(reportId, format)
      
      // Create download link
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `commission-report-${reportId}.${format === 'pdf' ? 'pdf' : 'xlsx'}`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (err) {
      console.error('Failed to export report:', err)
      setError('Failed to export report')
    }
  }

  const downloadReport = async (reportId: string) => {
    try {
      await partnerService.downloadReportFile(reportId)
    } catch (err) {
      console.error('Failed to download report:', err)
      setError('Failed to download report')
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'paid':
        return <CheckCircle className="h-4 w-4 text-green-600" />
      case 'generated':
      case 'sent':
        return <Clock className="h-4 w-4 text-yellow-600" />
      case 'draft':
        return <AlertTriangle className="h-4 w-4 text-gray-600" />
      default:
        return <Clock className="h-4 w-4 text-gray-600" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'paid':
        return 'bg-green-100 text-green-800'
      case 'generated':
      case 'sent':
        return 'bg-yellow-100 text-yellow-800'
      case 'draft':
        return 'bg-gray-100 text-gray-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading commission reports...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <Alert className="m-4">
        <AlertTriangle className="h-4 w-4" />
        <AlertTitle>Error</AlertTitle>
        <AlertDescription>{error}</AlertDescription>
      </Alert>
    )
  }

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Commission Reports</h1>
          <p className="text-muted-foreground">
            Generate and download your commission reports
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={fetchReports}>
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </Button>
          <Button onClick={generateNewReport} disabled={generating}>
            <Plus className="h-4 w-4 mr-2" />
            {generating ? 'Generating...' : 'Generate Report'}
          </Button>
        </div>
      </div>

      {/* Reports Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Reports</CardTitle>
            <FileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{reports.length}</div>
            <p className="text-xs text-muted-foreground">
              Commission reports generated
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Paid Reports</CardTitle>
            <CheckCircle className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">
              {reports.filter(r => r.status === 'paid').length}
            </div>
            <p className="text-xs text-muted-foreground">
              Commissions fully paid
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Pending Reports</CardTitle>
            <Clock className="h-4 w-4 text-yellow-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-yellow-600">
              {reports.filter(r => r.status !== 'paid').length}
            </div>
            <p className="text-xs text-muted-foreground">
              Awaiting payment
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Outstanding</CardTitle>
            <DollarSign className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              ${reports.reduce((sum, r) => sum + r.outstanding_amount, 0).toLocaleString()}
            </div>
            <p className="text-xs text-muted-foreground">
              Unpaid commissions
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Reports List */}
      <Card>
        <CardHeader>
          <CardTitle>Commission Reports</CardTitle>
          <CardDescription>
            View, download, and export your commission reports
          </CardDescription>
        </CardHeader>
        <CardContent>
          {reports.length === 0 ? (
            <div className="text-center py-8">
              <FileText className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
              <h3 className="text-lg font-semibold mb-2">No reports yet</h3>
              <p className="text-muted-foreground mb-4">
                Generate your first commission report to get started.
              </p>
              <Button onClick={generateNewReport} disabled={generating}>
                <Plus className="h-4 w-4 mr-2" />
                {generating ? 'Generating...' : 'Generate Report'}
              </Button>
            </div>
          ) : (
            <div className="space-y-4">
              {reports.map((report) => (
                <div key={report.id} className="border rounded-lg p-6 space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      {getStatusIcon(report.status)}
                      <div>
                        <h3 className="font-semibold">{report.period_display}</h3>
                        <p className="text-sm text-muted-foreground">
                          Report ID: {report.id.slice(0, 8)}...
                        </p>
                      </div>
                    </div>
                    <Badge className={getStatusColor(report.status)}>
                      {report.status.charAt(0).toUpperCase() + report.status.slice(1)}
                    </Badge>
                  </div>

                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div className="text-center">
                      <div className="text-2xl font-bold">{report.total_subscriptions}</div>
                      <div className="text-sm text-muted-foreground">Subscriptions</div>
                    </div>
                    <div className="text-center">
                      <div className="text-2xl font-bold">${report.total_revenue.toLocaleString()}</div>
                      <div className="text-sm text-muted-foreground">Revenue</div>
                    </div>
                    <div className="text-center">
                      <div className="text-2xl font-bold">${report.total_commissions.toLocaleString()}</div>
                      <div className="text-sm text-muted-foreground">Commissions</div>
                    </div>
                    <div className="text-center">
                      <div className="text-2xl font-bold text-yellow-600">
                        ${report.outstanding_amount.toLocaleString()}
                      </div>
                      <div className="text-sm text-muted-foreground">Outstanding</div>
                    </div>
                  </div>

                  <div className="flex items-center justify-between pt-4 border-t">
                    <div className="flex items-center space-x-4 text-sm text-muted-foreground">
                      {report.generated_at && (
                        <div className="flex items-center space-x-1">
                          <Calendar className="h-4 w-4" />
                          <span>Generated: {new Date(report.generated_at).toLocaleDateString()}</span>
                        </div>
                      )}
                      {report.paid_at && (
                        <div className="flex items-center space-x-1">
                          <CheckCircle className="h-4 w-4" />
                          <span>Paid: {new Date(report.paid_at).toLocaleDateString()}</span>
                        </div>
                      )}
                    </div>
                    
                    <div className="flex items-center space-x-2">
                      <Button variant="outline" size="sm">
                        <Eye className="h-4 w-4 mr-2" />
                        View
                      </Button>
                      
                      {report.pdf_file && (
                        <Button variant="outline" size="sm" onClick={() => downloadReport(report.id)}>
                          <Download className="h-4 w-4 mr-2" />
                          PDF
                        </Button>
                      )}
                      
                      <Button variant="outline" size="sm" onClick={() => exportReport(report.id, 'pdf')}>
                        <Download className="h-4 w-4 mr-2" />
                        Export PDF
                      </Button>
                      
                      <Button variant="outline" size="sm" onClick={() => exportReport(report.id, 'excel')}>
                        <Download className="h-4 w-4 mr-2" />
                        Export Excel
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Report Generation Info */}
      <Card>
        <CardHeader>
          <CardTitle>About Commission Reports</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-semibold mb-2">Report Contents</h4>
              <ul className="text-sm text-muted-foreground space-y-1">
                <li>• Monthly subscription details</li>
                <li>• Commission calculations</li>
                <li>• Payment status tracking</li>
                <li>• Revenue breakdown</li>
                <li>• Outstanding amounts</li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-2">Export Formats</h4>
              <ul className="text-sm text-muted-foreground space-y-1">
                <li>• PDF: Complete formatted report</li>
                <li>• Excel: Data for further analysis</li>
                <li>• JSON: Raw data for integration</li>
                <li>• CSV: Simple data export</li>
              </ul>
            </div>
          </div>
          
          <Alert>
            <AlertTriangle className="h-4 w-4" />
            <AlertTitle>Payment Schedule</AlertTitle>
            <AlertDescription>
              Commission payments are typically processed on the 15th of each month for the previous month's reports.
              Reports marked as "Paid" indicate that commissions have been transferred to your account.
            </AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    </div>
  )
}
