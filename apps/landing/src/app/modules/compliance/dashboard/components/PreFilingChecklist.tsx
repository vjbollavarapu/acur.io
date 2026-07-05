"use client"

import { useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Checkbox } from "@/components/ui/checkbox"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { 
  CheckCircle, 
  Clock, 
  AlertTriangle, 
  Info, 
  Zap,
  Target,
  FileText,
  Shield,
  Calendar,
  TrendingUp
} from "lucide-react"
import { complianceService } from '@/services/complianceService'

interface ChecklistItem {
  id: string
  category: string
  title: string
  description: string
  status: 'pending' | 'in_progress' | 'completed' | 'skipped'
  priority: 'low' | 'medium' | 'high' | 'critical'
  dueDate?: string
  aiSuggestion?: {
    title: string
    description: string
    confidence: number
    reasoning: string
    actionItems: string[]
  }
  riskWeight: number
  notes?: string
}

interface PreFilingChecklistProps {
  checklist: ChecklistItem[]
  onUpdate: (itemId: string, status: string) => void
}

export function PreFilingChecklist({ checklist, onUpdate }: PreFilingChecklistProps) {
  const [selectedItem, setSelectedItem] = useState<ChecklistItem | null>(null)
  const [showAISuggestions, setShowAISuggestions] = useState(true)

  const handleStatusUpdate = async (itemId: string, newStatus: string) => {
    try {
      await complianceService.updateChecklistItem(itemId, { status: newStatus })
      onUpdate(itemId, newStatus)
    } catch (error) {
      console.error('Failed to update checklist item:', error)
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-5 w-5 text-green-600" />
      case 'in_progress':
        return <Clock className="h-5 w-5 text-blue-600" />
      case 'skipped':
        return <AlertTriangle className="h-5 w-5 text-gray-600" />
      default:
        return <Clock className="h-5 w-5 text-gray-400" />
    }
  }

  const getPriorityBadge = (priority: string) => {
    const variants = {
      critical: 'destructive',
      high: 'default',
      medium: 'secondary',
      low: 'outline'
    } as const

    return (
      <Badge variant={variants[priority as keyof typeof variants]}>
        {priority}
      </Badge>
    )
  }

  const completedItems = checklist.filter(item => item.status === 'completed').length
  const totalItems = checklist.length
  const completionPercentage = totalItems > 0 ? (completedItems / totalItems) * 100 : 0

  const groupedChecklist = checklist.reduce((acc, item) => {
    if (!acc[item.category]) {
      acc[item.category] = []
    }
    acc[item.category].push(item)
    return acc
  }, {} as Record<string, ChecklistItem[]>)

  return (
    <div className="space-y-6">
      {/* Progress Overview */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Target className="h-5 w-5" />
            <span>Pre-Filing Checklist Progress</span>
          </CardTitle>
          <CardDescription>
            AI-powered checklist with intelligent suggestions and risk scoring
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium">Overall Progress</span>
              <span className="text-sm text-muted-foreground">
                {completedItems} of {totalItems} completed
              </span>
            </div>
            <Progress value={completionPercentage} className="h-2" />
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">
                {completionPercentage.toFixed(1)}% complete
              </span>
              <Badge variant={completionPercentage >= 80 ? 'default' : completionPercentage >= 60 ? 'secondary' : 'destructive'}>
                {completionPercentage >= 80 ? 'On Track' : completionPercentage >= 60 ? 'At Risk' : 'Behind Schedule'}
              </Badge>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* AI Suggestions Toggle */}
      <div className="flex items-center space-x-2">
        <Checkbox 
          id="ai-suggestions" 
          checked={showAISuggestions}
          onCheckedChange={(checked) => setShowAISuggestions(!!checked)}
        />
        <label htmlFor="ai-suggestions" className="text-sm font-medium">
          Show AI Suggestions & Explanations
        </label>
      </div>

      {/* Checklist by Category */}
      {Object.entries(groupedChecklist).map(([category, items]) => (
        <Card key={category}>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <FileText className="h-5 w-5" />
              <span>{category}</span>
              <Badge variant="outline">
                {items.filter(item => item.status === 'completed').length} / {items.length}
              </Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {items.map((item) => (
                <div key={item.id} className="border rounded-lg p-4 space-y-3">
                  <div className="flex items-start justify-between">
                    <div className="flex items-start space-x-3">
                      <Checkbox
                        checked={item.status === 'completed'}
                        onCheckedChange={(checked) => 
                          handleStatusUpdate(item.id, checked ? 'completed' : 'pending')
                        }
                      />
                      <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-1">
                          <h4 className="font-medium">{item.title}</h4>
                          {getPriorityBadge(item.priority)}
                          {getStatusIcon(item.status)}
                        </div>
                        <p className="text-sm text-muted-foreground mb-2">
                          {item.description}
                        </p>
                        {item.dueDate && (
                          <div className="flex items-center space-x-1 text-xs text-muted-foreground">
                            <Calendar className="h-3 w-3" />
                            <span>Due: {new Date(item.dueDate).toLocaleDateString()}</span>
                          </div>
                        )}
                      </div>
                    </div>
                    <div className="flex space-x-2">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => setSelectedItem(item)}
                      >
                        <Info className="h-4 w-4 mr-1" />
                        Details
                      </Button>
                      {item.status !== 'completed' && (
                        <Button
                          variant="default"
                          size="sm"
                          onClick={() => handleStatusUpdate(item.id, 'completed')}
                        >
                          <CheckCircle className="h-4 w-4 mr-1" />
                          Complete
                        </Button>
                      )}
                    </div>
                  </div>

                  {/* AI Suggestions */}
                  {showAISuggestions && item.aiSuggestion && (
                    <Alert className="bg-blue-50 border-blue-200">
                      <Zap className="h-4 w-4 text-blue-600" />
                      <AlertDescription className="text-blue-800">
                        <div className="space-y-2">
                          <div className="flex items-center justify-between">
                            <strong>{item.aiSuggestion.title}</strong>
                            <Badge variant="outline" className="text-blue-600">
                              {item.aiSuggestion.confidence}% confidence
                            </Badge>
                          </div>
                          <p className="text-sm">{item.aiSuggestion.description}</p>
                          <div>
                            <p className="text-xs font-medium mb-1">Reasoning:</p>
                            <p className="text-xs">{item.aiSuggestion.reasoning}</p>
                          </div>
                          {item.aiSuggestion.actionItems.length > 0 && (
                            <div>
                              <p className="text-xs font-medium mb-1">Suggested Actions:</p>
                              <ul className="text-xs list-disc list-inside space-y-1">
                                {item.aiSuggestion.actionItems.map((action, index) => (
                                  <li key={index}>{action}</li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>
                      </AlertDescription>
                    </Alert>
                  )}

                  {/* Risk Indicator */}
                  <div className="flex items-center space-x-2 text-xs">
                    <Shield className="h-3 w-3 text-gray-500" />
                    <span className="text-muted-foreground">Risk Weight:</span>
                    <div className="flex-1 bg-gray-200 rounded-full h-1.5">
                      <div 
                        className="bg-red-500 h-1.5 rounded-full" 
                        style={{ width: `${Math.min(item.riskWeight, 100)}%` }}
                      />
                    </div>
                    <span className="text-muted-foreground">{item.riskWeight}%</span>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      ))}

      {/* Item Detail Modal */}
      {selectedItem && (
        <Card className="fixed inset-4 z-50 overflow-auto bg-white shadow-2xl">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span>{selectedItem.title}</span>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setSelectedItem(null)}
              >
                ×
              </Button>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <h4 className="font-medium mb-2">Description</h4>
              <p className="text-sm text-muted-foreground">{selectedItem.description}</p>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <h4 className="font-medium mb-2">Status</h4>
                <div className="flex items-center space-x-2">
                  {getStatusIcon(selectedItem.status)}
                  <span className="text-sm capitalize">{selectedItem.status}</span>
                </div>
              </div>
              <div>
                <h4 className="font-medium mb-2">Priority</h4>
                {getPriorityBadge(selectedItem.priority)}
              </div>
            </div>

            {selectedItem.aiSuggestion && (
              <div>
                <h4 className="font-medium mb-2 flex items-center space-x-2">
                  <Zap className="h-4 w-4 text-blue-600" />
                  <span>AI Suggestion</span>
                </h4>
                <Alert className="bg-blue-50 border-blue-200">
                  <AlertDescription className="text-blue-800">
                    <div className="space-y-2">
                      <p className="font-medium">{selectedItem.aiSuggestion.title}</p>
                      <p className="text-sm">{selectedItem.aiSuggestion.description}</p>
                      <div>
                        <p className="text-xs font-medium">Reasoning:</p>
                        <p className="text-xs">{selectedItem.aiSuggestion.reasoning}</p>
                      </div>
                    </div>
                  </AlertDescription>
                </Alert>
              </div>
            )}

            <div className="flex justify-end space-x-2">
              <Button
                variant="outline"
                onClick={() => setSelectedItem(null)}
              >
                Close
              </Button>
              {selectedItem.status !== 'completed' && (
                <Button
                  onClick={() => {
                    handleStatusUpdate(selectedItem.id, 'completed')
                    setSelectedItem(null)
                  }}
                >
                  Mark Complete
                </Button>
              )}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
