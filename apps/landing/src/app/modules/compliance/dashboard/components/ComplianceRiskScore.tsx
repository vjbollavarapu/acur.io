"use client"

import { useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { 
  Shield, 
  AlertTriangle, 
  CheckCircle, 
  TrendingUp,
  TrendingDown,
  Target,
  Zap,
  Info,
  ExternalLink
} from "lucide-react"

interface RiskFactor {
  id: string
  category: string
  title: string
  description: string
  impact: 'low' | 'medium' | 'high' | 'critical'
  probability: number
  riskScore: number
  mitigation: string[]
  status: 'identified' | 'mitigating' | 'resolved'
}

interface Recommendation {
  id: string
  title: string
  description: string
  priority: 'low' | 'medium' | 'high' | 'critical'
  impact: string
  effort: 'low' | 'medium' | 'high'
  timeline: string
  category: string
}

interface ComplianceRiskScoreProps {
  riskScore: number
  riskFactors: RiskFactor[]
  recommendations: Recommendation[]
}

export function ComplianceRiskScore({ riskScore, riskFactors, recommendations }: ComplianceRiskScoreProps) {
  const [selectedTab, setSelectedTab] = useState<'overview' | 'factors' | 'recommendations'>('overview')

  const getRiskLevel = (score: number) => {
    if (score >= 80) return { level: 'Critical', color: 'text-red-600', bgColor: 'bg-red-50', borderColor: 'border-red-200' }
    if (score >= 60) return { level: 'High', color: 'text-orange-600', bgColor: 'bg-orange-50', borderColor: 'border-orange-200' }
    if (score >= 40) return { level: 'Medium', color: 'text-yellow-600', bgColor: 'bg-yellow-50', borderColor: 'border-yellow-200' }
    return { level: 'Low', color: 'text-green-600', bgColor: 'bg-green-50', borderColor: 'border-green-200' }
  }

  const getImpactIcon = (impact: string) => {
    switch (impact) {
      case 'critical':
        return <AlertTriangle className="h-4 w-4 text-red-600" />
      case 'high':
        return <AlertTriangle className="h-4 w-4 text-orange-600" />
      case 'medium':
        return <Target className="h-4 w-4 text-yellow-600" />
      default:
        return <CheckCircle className="h-4 w-4 text-green-600" />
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

  const riskLevel = getRiskLevel(riskScore)
  const criticalFactors = riskFactors.filter(factor => factor.impact === 'critical').length
  const highFactors = riskFactors.filter(factor => factor.impact === 'high').length
  const totalRiskFactors = riskFactors.length

  return (
    <Card className={`${riskLevel.bgColor} ${riskLevel.borderColor} border-2`}>
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <Shield className="h-5 w-5" />
          <span>Compliance Risk Assessment</span>
        </CardTitle>
        <CardDescription>
          AI-powered risk analysis with mitigation recommendations
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Risk Score Overview */}
        <div className="text-center space-y-2">
          <div className={`text-4xl font-bold ${riskLevel.color}`}>
            {riskScore}%
          </div>
          <div className={`text-lg font-medium ${riskLevel.color}`}>
            {riskLevel.level} Risk
          </div>
          <Progress value={riskScore} className="h-3" />
        </div>

        {/* Risk Summary Stats */}
        <div className="grid grid-cols-3 gap-4 text-center">
          <div>
            <div className="text-2xl font-bold text-red-600">{criticalFactors}</div>
            <div className="text-xs text-muted-foreground">Critical</div>
          </div>
          <div>
            <div className="text-2xl font-bold text-orange-600">{highFactors}</div>
            <div className="text-xs text-muted-foreground">High</div>
          </div>
          <div>
            <div className="text-2xl font-bold text-blue-600">{totalRiskFactors}</div>
            <div className="text-xs text-muted-foreground">Total</div>
          </div>
        </div>

        {/* Risk Alert */}
        {riskScore >= 60 && (
          <Alert className="border-red-200 bg-red-50">
            <AlertTriangle className="h-4 w-4 text-red-600" />
            <AlertDescription className="text-red-800">
              <strong>Risk Alert:</strong> Your compliance risk score is above the recommended threshold. 
              Review the risk factors and implement mitigation strategies.
            </AlertDescription>
          </Alert>
        )}

        {/* Tabs for Detailed View */}
        <div className="border-t pt-4">
          <div className="flex space-x-1 mb-4">
            <Button
              variant={selectedTab === 'overview' ? 'default' : 'ghost'}
              size="sm"
              onClick={() => setSelectedTab('overview')}
            >
              Overview
            </Button>
            <Button
              variant={selectedTab === 'factors' ? 'default' : 'ghost'}
              size="sm"
              onClick={() => setSelectedTab('factors')}
            >
              Risk Factors ({totalRiskFactors})
            </Button>
            <Button
              variant={selectedTab === 'recommendations' ? 'default' : 'ghost'}
              size="sm"
              onClick={() => setSelectedTab('recommendations')}
            >
              Recommendations ({recommendations.length})
            </Button>
          </div>

          {/* Tab Content */}
          {selectedTab === 'overview' && (
            <div className="space-y-3">
              <div className="text-sm">
                <div className="flex justify-between items-center mb-2">
                  <span className="font-medium">Risk Trend</span>
                  <div className="flex items-center space-x-1">
                    <TrendingUp className="h-4 w-4 text-red-600" />
                    <span className="text-red-600 text-sm">+5% this month</span>
                  </div>
                </div>
                <Progress value={riskScore} className="h-2" />
              </div>

              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <div className="font-medium">Top Risk Category</div>
                  <div className="text-muted-foreground">
                    {riskFactors.length > 0 ? riskFactors[0].category : 'None identified'}
                  </div>
                </div>
                <div>
                  <div className="font-medium">Mitigation Progress</div>
                  <div className="text-muted-foreground">
                    {riskFactors.filter(f => f.status === 'resolved').length} of {totalRiskFactors} resolved
                  </div>
                </div>
              </div>
            </div>
          )}

          {selectedTab === 'factors' && (
            <div className="space-y-3 max-h-64 overflow-y-auto">
              {riskFactors.map((factor) => (
                <div key={factor.id} className="border rounded-lg p-3 space-y-2">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      {getImpactIcon(factor.impact)}
                      <span className="font-medium text-sm">{factor.title}</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Badge variant="outline" className="text-xs">
                        {factor.riskScore}%
                      </Badge>
                      <Badge variant="secondary" className="text-xs">
                        {factor.status}
                      </Badge>
                    </div>
                  </div>
                  <p className="text-xs text-muted-foreground">{factor.description}</p>
                  {factor.mitigation.length > 0 && (
                    <div>
                      <p className="text-xs font-medium mb-1">Mitigation:</p>
                      <ul className="text-xs text-muted-foreground list-disc list-inside space-y-1">
                        {factor.mitigation.map((item, index) => (
                          <li key={index}>{item}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}

          {selectedTab === 'recommendations' && (
            <div className="space-y-3 max-h-64 overflow-y-auto">
              {recommendations.map((rec) => (
                <div key={rec.id} className="border rounded-lg p-3 space-y-2">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-1">
                        <Zap className="h-4 w-4 text-blue-600" />
                        <span className="font-medium text-sm">{rec.title}</span>
                        {getPriorityBadge(rec.priority)}
                      </div>
                      <p className="text-xs text-muted-foreground mb-2">{rec.description}</p>
                    </div>
                  </div>
                  
                  <div className="grid grid-cols-3 gap-2 text-xs">
                    <div>
                      <span className="font-medium">Impact:</span>
                      <div className="text-muted-foreground">{rec.impact}</div>
                    </div>
                    <div>
                      <span className="font-medium">Effort:</span>
                      <div className="text-muted-foreground capitalize">{rec.effort}</div>
                    </div>
                    <div>
                      <span className="font-medium">Timeline:</span>
                      <div className="text-muted-foreground">{rec.timeline}</div>
                    </div>
                  </div>

                  <div className="flex justify-end">
                    <Button size="sm" variant="outline">
                      <ExternalLink className="h-3 w-3 mr-1" />
                      Implement
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Action Buttons */}
        <div className="flex justify-between pt-4 border-t">
          <Button variant="outline" size="sm">
            <Info className="h-4 w-4 mr-2" />
            View Details
          </Button>
          <Button size="sm">
            <Target className="h-4 w-4 mr-2" />
            Create Action Plan
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}
