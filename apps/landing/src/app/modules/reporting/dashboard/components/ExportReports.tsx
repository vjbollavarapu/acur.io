'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { 
  Download,
  FileText,
  FileSpreadsheet,
  FileJson,
  File,
  Calendar,
  Filter,
  Search,
  RefreshCw,
  Plus,
  Eye,
  Trash2
} from "lucide-react"
import { reportingService, type GeneratedReport, type ReportExport } from '@/services/reportingService'

export function ExportReports() {
  const [generatedReports, setGeneratedReports] = useState<GeneratedReport[]>([])
  const [exports, setExports] = useState<ReportExport[]>([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [filterFormat, setFilterFormat] = useState<string>('all')
  const [filterStatus, setFilterStatus] = useState<string>('all')
  const [selectedReport, setSelectedReport] = useState<string>('')
  const [exportFormat, setExportFormat] = useState<'pdf' | 'excel' | 'json' | 'csv'>('pdf')
  const [exporting, setExporting] = useState(false)

  useEffect(() => {
    fetchReports()
  }, [])

  const fetchReports = async () => {
    try {
      setLoading(true)
      const reports = await reportingService.getGeneratedReports()
      setGeneratedReports(reports)
    } catch (error) {
      console.error('Failed to fetch reports:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleExport = async () => {
    if (!selectedReport) return

    try {
      setExporting(true)
      const result = await reportingService.exportReport({
        report_id: parseInt(selectedReport),
        export_format: exportFormat
      })
      
      // Download the export
      await reportingService.downloadExport(result.export_id.toString())
      
      // Refresh the exports list
      fetchReports()
    } catch (error) {
      console.error('Failed to export report:', error)
    } finally {
      setExporting(false)
    }
  }

  const handleDownload = async (exportId: string) => {
    try {
      await reportingService.downloadExport(exportId)
    } catch (error) {
      console.error('Failed to download export:', error)
    }
  }

  const getFormatIcon = (format: string) => {
    switch (format.toLowerCase()) {
      case 'pdf':
        return <FileText className="h-4 w-4" />
      case 'excel':
        return <FileSpreadsheet className="h-4 w-4" />
      case 'json':
        return <FileJson className="h-4 w-4" />
      case 'csv':
        return <File className="h-4 w-4" />
      default:
        return <File className="h-4 w-4" />
    }
  }

  const getFormatColor = (format: string) => {
    switch (format.toLowerCase()) {
      case 'pdf':
        return 'bg-red-100 text-red-800'
      case 'excel':
        return 'bg-green-100 text-green-800'
      case 'json':
        return 'bg-blue-100 text-blue-800'
      case 'csv':
        return 'bg-yellow-100 text-yellow-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'completed':
        return 'bg-green-100 text-green-800'
      case 'failed':
        return 'bg-red-100 text-red-800'
      case 'generating':
        return 'bg-yellow-100 text-yellow-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const filteredReports = generatedReports.filter(report => {
    const matchesSearch = report.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         report.report_type.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesStatus = filterStatus === 'all' || report.status === filterStatus
    
    return matchesSearch && matchesStatus
  })

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading reports...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Export New Report */}
      <Card>
        <CardHeader>
          <CardTitle>Export New Report</CardTitle>
          <CardDescription>Generate and export a new report in your preferred format</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="space-y-2">
              <Label htmlFor="report-select">Select Report</Label>
              <Select value={selectedReport} onValueChange={setSelectedReport}>
                <SelectTrigger>
                  <SelectValue placeholder="Choose a report to export" />
                </SelectTrigger>
                <SelectContent>
                  {generatedReports.map((report) => (
                    <SelectItem key={report.id} value={report.id.toString()}>
                      {report.title}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label htmlFor="format-select">Export Format</Label>
              <Select value={exportFormat} onValueChange={(value: any) => setExportFormat(value)}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="pdf">
                    <div className="flex items-center space-x-2">
                      <FileText className="h-4 w-4" />
                      <span>PDF</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="excel">
                    <div className="flex items-center space-x-2">
                      <FileSpreadsheet className="h-4 w-4" />
                      <span>Excel</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="json">
                    <div className="flex items-center space-x-2">
                      <FileJson className="h-4 w-4" />
                      <span>JSON</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="csv">
                    <div className="flex items-center space-x-2">
                      <File className="h-4 w-4" />
                      <span>CSV</span>
                    </div>
                  </SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label>&nbsp;</Label>
              <Button 
                onClick={handleExport} 
                disabled={!selectedReport || exporting}
                className="w-full"
              >
                {exporting ? (
                  <>
                    <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                    Exporting...
                  </>
                ) : (
                  <>
                    <Download className="h-4 w-4 mr-2" />
                    Export Report
                  </>
                )}
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Reports List */}
      <Card>
        <CardHeader>
          <div className="flex justify-between items-center">
            <div>
              <CardTitle>Generated Reports</CardTitle>
              <CardDescription>View and export your generated reports</CardDescription>
            </div>
            <Button variant="outline" onClick={fetchReports}>
              <RefreshCw className="h-4 w-4 mr-2" />
              Refresh
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          {/* Filters */}
          <div className="flex gap-4 mb-6">
            <div className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
                <Input
                  placeholder="Search reports..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            
            <Select value={filterStatus} onValueChange={setFilterStatus}>
              <SelectTrigger className="w-40">
                <SelectValue placeholder="Status" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Status</SelectItem>
                <SelectItem value="completed">Completed</SelectItem>
                <SelectItem value="failed">Failed</SelectItem>
                <SelectItem value="generating">Generating</SelectItem>
              </SelectContent>
            </Select>
          </div>

          {/* Reports Table */}
          {filteredReports.length === 0 ? (
            <div className="text-center py-8">
              <FileText className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
              <h3 className="text-lg font-semibold mb-2">No reports found</h3>
              <p className="text-muted-foreground">
                {searchTerm || filterStatus !== 'all' 
                  ? 'No reports match your current filters.'
                  : 'No reports have been generated yet.'
                }
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              {filteredReports.map((report) => (
                <div key={report.id} className="border rounded-lg p-4 hover:bg-gray-50 transition-colors">
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-3 mb-2">
                        <h3 className="font-semibold text-lg">{report.title}</h3>
                        <Badge className={getStatusColor(report.status)}>
                          {report.status.toUpperCase()}
                        </Badge>
                        <Badge variant="outline">
                          {report.report_type.replace('_', ' ').toUpperCase()}
                        </Badge>
                      </div>
                      
                      <div className="flex items-center space-x-4 text-sm text-muted-foreground mb-3">
                        <span>Generated: {new Date(report.generated_at).toLocaleDateString()}</span>
                        {report.completed_at && (
                          <span>Completed: {new Date(report.completed_at).toLocaleDateString()}</span>
                        )}
                        {report.duration_display && (
                          <span>Duration: {report.duration_display}</span>
                        )}
                        <span>Exports: {report.exports_count}</span>
                      </div>
                      
                      {report.error_message && (
                        <p className="text-sm text-red-600 mb-2">
                          Error: {report.error_message}
                        </p>
                      )}
                    </div>
                    
                    <div className="flex items-center space-x-2">
                      {report.status === 'completed' && (
                        <>
                          <Button size="sm" variant="outline">
                            <Eye className="h-4 w-4 mr-2" />
                            View
                          </Button>
                          <Button size="sm">
                            <Download className="h-4 w-4 mr-2" />
                            Export
                          </Button>
                        </>
                      )}
                      
                      {report.status === 'failed' && (
                        <Button size="sm" variant="destructive">
                          <RefreshCw className="h-4 w-4 mr-2" />
                          Retry
                        </Button>
                      )}
                      
                      {report.status === 'generating' && (
                        <Button size="sm" variant="outline" disabled>
                          <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                          Generating...
                        </Button>
                      )}
                    </div>
                  </div>
                  
                  {/* Export History */}
                  {report.exports_count > 0 && (
                    <div className="mt-4 pt-4 border-t">
                      <h4 className="text-sm font-medium mb-2">Export History</h4>
                      <div className="flex flex-wrap gap-2">
                        {report.exports?.slice(0, 5).map((export_item: any) => (
                          <Badge key={export_item.id} className={getFormatColor(export_item.export_format)}>
                            <div className="flex items-center space-x-1">
                              {getFormatIcon(export_item.export_format)}
                              <span>{export_item.export_format.toUpperCase()}</span>
                              <span className="ml-1">({export_item.download_count})</span>
                            </div>
                          </Badge>
                        ))}
                        {report.exports_count > 5 && (
                          <Badge variant="outline">
                            +{report.exports_count - 5} more
                          </Badge>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
