"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { TrendingUp, Lightbulb, Target, AlertTriangle, CheckCircle } from "lucide-react"
import { Badge } from "@/components/ui/badge"

interface AdvisoryInsight {
  id: string
  title: string
  description: string
  category: string
  priority: string
  recommendation: string
  ai_confidence: number
  estimated_impact: string
  confidence_level: string
}

interface AdvisoryCardsProps {
  insights?: AdvisoryInsight[]
}

const getIconForCategory = (category: string) => {
  switch (category) {
    case 'TAX_OPTIMIZATION':
      return Lightbulb
    case 'COMPLIANCE':
      return CheckCircle
    case 'FORECAST':
      return Target
    default:
      return TrendingUp
  }
}

const getPriorityColor = (priority: string) => {
  switch (priority) {
    case 'CRITICAL':
      return 'bg-destructive text-destructive-foreground'
    case 'HIGH':
      return 'bg-orange-500 text-white'
    case 'MEDIUM':
      return 'bg-primary text-primary-foreground'
    case 'LOW':
      return 'bg-accent text-accent-foreground'
    default:
      return 'bg-accent text-accent-foreground'
  }
}

export function AdvisoryCards({ insights = [] }: AdvisoryCardsProps) {
  if (insights.length === 0) {
    return (
      <div className="text-center py-8">
        <p className="text-muted-foreground">No advisory insights available</p>
      </div>
    )
  }

  return (
    <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
      {insights.slice(0, 3).map((insight) => {
        const Icon = getIconForCategory(insight.category)
        return (
          <Card key={insight.id} className="border-border">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div className="space-y-1">
                  <CardTitle className="text-base text-foreground">{insight.title}</CardTitle>
                  <CardDescription className="text-sm">{insight.description}</CardDescription>
                </div>
                <div className="rounded-lg p-2.5 bg-primary/10">
                  <Icon className="h-5 w-5 text-primary" />
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <p className="text-sm leading-relaxed text-foreground">{insight.recommendation}</p>
              <div className="flex items-center justify-between">
                <Badge className={getPriorityColor(insight.priority)}>
                  {insight.priority}
                </Badge>
                <span className="text-xs text-muted-foreground">
                  Confidence: {(insight.ai_confidence * 100).toFixed(1)}%
                </span>
              </div>
            </CardContent>
          </Card>
        )
      })}
    </div>
  )
}
