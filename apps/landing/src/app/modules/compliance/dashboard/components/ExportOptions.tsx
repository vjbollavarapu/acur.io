"use client"

import { useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Checkbox } from "@/components/ui/checkbox"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { 
  Download, 
  FileText, 
  FileSpreadsheet, 
  FileJson,
  Calendar,
  Settings,
  CheckCircle,
  Clock,
  AlertTriangle
} from "lucide-react"

interface ExportOptionsProps {
  onExport: (format: 'pdf' | 'excel' | 'json') => void
  period: string
}

interface ExportTemplate {
  id: string
  name: string
  description: string
  sections: string[]
  defaultFormat: 'pdf' | 'excel' | 'json'
}

export function ExportOptions({ onExport, period }: ExportOptionsProps) {
  const [selectedTemplate, setSelectedTemplate] = useState<string>('comprehensive')
  const [selectedFormats, setSelectedFormats] = useState<('pdf' | 'excel' | 'json')[]>(['pdf'])
  const [exporting, setExporting] = useState(false)
  const [exportProgress, setExportProgress] = useState(0)

  const templates: ExportTemplate[] = [
    {
      id: 'comprehensive',
      name: 'Comprehensive Report',
      description: 'Complete compliance report with all sections',
      sections: ['Tax Summary', 'Risk Assessment', 'Checklist', 'Recommendations', 'Charts'],
      defaultFormat: 'pdf'
    },
    {
      id: 'executive',
      name: 'Executive Summary',
      description: 'High-level overview for management',
      sections: ['Key Metrics', 'Risk Score', 'Critical Issues', 'Action Items'],
      defaultFormat: 'pdf'
    },
    {
      id: 'detailed',
      name: 'Detailed Analysis',
      description: 'In-depth technical analysis',
      sections: ['Full Tax Breakdown', 'All Risk Factors', 'Complete Checklist', 'Detailed Recommendations'],
      defaultFormat: 'excel'
    },
    {
      id: 'audit',
      name: 'Audit Package',
      description: 'Complete audit trail and documentation',
      sections: ['All Data', 'Change Logs', 'Approval Records', 'Supporting Documents'],
      defaultFormat: 'json'
    }
  ]

  const formatOptions = [
    {
      id: 'pdf' as const,
      name: 'PDF',
      icon: FileText,
      description: 'Professional formatted report',
      color: 'text-red-600'
    },
    {
      id: 'excel' as const,
      name: 'Excel',
      icon: FileSpreadsheet,
      description: 'Data tables and charts',
      color: 'text-green-600'
    },
    {
      id: 'json' as const,
      name: 'JSON',
      icon: FileJson,
      description: 'Machine-readable data',
      color: 'text-blue-600'
    }
  ]

  const handleFormatToggle = (format: 'pdf' | 'excel' | 'json') => {
    setSelectedFormats(prev => 
      prev.includes(format) 
        ? prev.filter(f => f !== format)
        : [...prev, format]
    )
  }

  const handleExport = async () => {
    if (selectedFormats.length === 0) return

    setExporting(true)
    setExportProgress(0)

    try {
      for (let i = 0; i < selectedFormats.length; i++) {
        const format = selectedFormats[i]
        setExportProgress((i / selectedFormats.length) * 100)
        
        // Simulate export progress
        await new Promise(resolve => setTimeout(resolve, 1000))
        
        onExport(format)
      }
      setExportProgress(100)
    } catch (error) {
      console.error('Export failed:', error)
    } finally {
      setExporting(false)
      setTimeout(() => setExportProgress(0), 2000)
    }
  }

  const selectedTemplateData = templates.find(t => t.id === selectedTemplate)

  return (
    <div className="space-y-6">
      {/* Export Progress */}
      {exporting && (
        <Card>
          <CardContent className="pt-6">
            <div className="space-y-4">
              <div className="flex items-center space-x-2">
                <Clock className="h-5 w-5 text-blue-600" />
                <span className="font-medium">Exporting Reports...</span>
              </div>
              <Progress value={exportProgress} className="h-2" />
              <div className="text-sm text-muted-foreground">
                {exportProgress < 100 ? 'Generating reports...' : 'Export complete!'}
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Report Templates */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Settings className="h-5 w-5" />
            <span>Report Templates</span>
          </CardTitle>
          <CardDescription>
            Choose a pre-configured report template
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {templates.map((template) => (
              <div
                key={template.id}
                className={`border rounded-lg p-4 cursor-pointer transition-colors ${
                  selectedTemplate === template.id 
                    ? 'border-primary bg-primary/5' 
                    : 'border-gray-200 hover:border-gray-300'
                }`}
                onClick={() => setSelectedTemplate(template.id)}
              >
                <div className="flex items-start justify-between mb-2">
                  <h4 className="font-medium">{template.name}</h4>
                  {selectedTemplate === template.id && (
                    <CheckCircle className="h-5 w-5 text-primary" />
                  )}
                </div>
                <p className="text-sm text-muted-foreground mb-3">
                  {template.description}
                </p>
                <div className="space-y-1">
                  <p className="text-xs font-medium">Includes:</p>
                  <div className="flex flex-wrap gap-1">
                    {template.sections.map((section) => (
                      <Badge key={section} variant="secondary" className="text-xs">
                        {section}
                      </Badge>
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Export Formats */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Download className="h-5 w-5" />
            <span>Export Formats</span>
          </CardTitle>
          <CardDescription>
            Select one or more export formats
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {formatOptions.map((format) => {
              const Icon = format.icon
              return (
                <div
                  key={format.id}
                  className="flex items-center space-x-3 p-3 border rounded-lg hover:bg-gray-50 cursor-pointer"
                  onClick={() => handleFormatToggle(format.id)}
                >
                  <Checkbox
                    checked={selectedFormats.includes(format.id)}
                    onCheckedChange={() => handleFormatToggle(format.id)}
                  />
                  <Icon className={`h-6 w-6 ${format.color}`} />
                  <div className="flex-1">
                    <div className="flex items-center space-x-2">
                      <h4 className="font-medium">{format.name}</h4>
                      {selectedTemplateData?.defaultFormat === format.id && (
                        <Badge variant="outline" className="text-xs">Default</Badge>
                      )}
                    </div>
                    <p className="text-sm text-muted-foreground">
                      {format.description}
                    </p>
                  </div>
                </div>
              )
            })}
          </div>
        </CardContent>
      </Card>

      {/* Export Settings */}
      <Card>
        <CardHeader>
          <CardTitle>Export Settings</CardTitle>
          <CardDescription>
            Configure additional export options
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="text-sm font-medium">Period</label>
              <div className="flex items-center space-x-2 mt-1">
                <Calendar className="h-4 w-4 text-muted-foreground" />
                <span className="text-sm">{period}</span>
              </div>
            </div>
            <div>
              <label className="text-sm font-medium">Template</label>
              <div className="text-sm text-muted-foreground mt-1">
                {selectedTemplateData?.name}
              </div>
            </div>
          </div>

          <div className="space-y-2">
            <Checkbox id="include-charts" defaultChecked />
            <label htmlFor="include-charts" className="text-sm">
              Include charts and visualizations
            </label>
          </div>

          <div className="space-y-2">
            <Checkbox id="include-ai-insights" defaultChecked />
            <label htmlFor="include-ai-insights" className="text-sm">
              Include AI insights and recommendations
            </label>
          </div>

          <div className="space-y-2">
            <Checkbox id="include-audit-trail" />
            <label htmlFor="include-audit-trail" className="text-sm">
              Include audit trail and change logs
            </label>
          </div>
        </CardContent>
      </Card>

      {/* Export Summary */}
      <Card>
        <CardHeader>
          <CardTitle>Export Summary</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span>Template:</span>
              <span className="font-medium">{selectedTemplateData?.name}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span>Period:</span>
              <span className="font-medium">{period}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span>Formats:</span>
              <span className="font-medium">{selectedFormats.length} selected</span>
            </div>
          </div>

          {selectedFormats.length === 0 && (
            <Alert>
              <AlertTriangle className="h-4 w-4" />
              <AlertDescription>
                Please select at least one export format.
              </AlertDescription>
            </Alert>
          )}

          <Button 
            onClick={handleExport}
            disabled={exporting || selectedFormats.length === 0}
            className="w-full"
          >
            {exporting ? (
              <>
                <Clock className="h-4 w-4 mr-2 animate-spin" />
                Exporting...
              </>
            ) : (
              <>
                <Download className="h-4 w-4 mr-2" />
                Export Reports ({selectedFormats.length})
              </>
            )}
          </Button>
        </CardContent>
      </Card>
    </div>
  )
}
