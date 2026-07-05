"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Brain, Info } from "lucide-react"
import { Tooltip, TooltipContent, TooltipTrigger, TooltipProvider } from "@/components/ui/tooltip"

interface AIInsight {
  id: string
  title: string
  description: string
  ai_reasoning: string
  category: string
  priority: string
  ai_confidence: number
}

interface AIInsightsSectionProps {
  insights?: AIInsight[]
}

export function AIInsightsSection({ insights = [] }: AIInsightsSectionProps) {
  if (insights.length === 0) {
    return (
      <Card className="border-border">
        <CardHeader>
          <div className="flex items-center gap-2">
            <div className="rounded-lg bg-primary/10 p-2">
              <Brain className="h-5 w-5 text-primary" />
            </div>
            <CardTitle className="text-foreground">AI Insights</CardTitle>
          </div>
        </CardHeader>
        <CardContent>
          <p className="text-center text-muted-foreground py-8">
            No AI insights available
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <TooltipProvider>
      <Card className="border-border">
        <CardHeader>
          <div className="flex items-center gap-2">
            <div className="rounded-lg bg-primary/10 p-2">
              <Brain className="h-5 w-5 text-primary" />
            </div>
            <CardTitle className="text-foreground">AI Insights</CardTitle>
          </div>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-2">
            {insights.slice(0, 4).map((insight) => (
              <div
                key={insight.id}
                className="rounded-lg border border-border bg-card p-4 space-y-2 hover:border-primary/50 transition-colors"
              >
                <div className="flex items-start justify-between gap-2">
                  <h3 className="font-semibold text-sm text-foreground leading-tight">{insight.title}</h3>
                  <Tooltip>
                    <TooltipTrigger asChild>
                      <button className="shrink-0 rounded-full hover:bg-muted p-1 transition-colors">
                        <Info className="h-4 w-4 text-muted-foreground" />
                      </button>
                    </TooltipTrigger>
                    <TooltipContent className="max-w-xs">
                      <p className="text-sm">{insight.ai_reasoning}</p>
                    </TooltipContent>
                  </Tooltip>
                </div>
                <p className="text-sm text-muted-foreground leading-relaxed">{insight.description}</p>
                <div className="flex items-center gap-2 text-xs text-muted-foreground">
                  <span className="capitalize">{insight.category.toLowerCase()}</span>
                  <span>•</span>
                  <span>Confidence: {(insight.ai_confidence * 100).toFixed(1)}%</span>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </TooltipProvider>
  )
}
