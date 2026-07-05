"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { TrendingUp, TrendingDown, Target, Clock } from "lucide-react"

const metrics = [
  {
    title: "Avg Resolution Time",
    value: "2.3 hrs",
    change: "-15%",
    trend: "up",
    icon: Clock,
    description: "Exception handling speed",
  },
  {
    title: "Client Satisfaction",
    value: "4.8/5",
    change: "+0.2",
    trend: "up",
    icon: Target,
    description: "Monthly average rating",
  },
  {
    title: "Accuracy Rate",
    value: "99.2%",
    change: "+0.5%",
    trend: "up",
    icon: TrendingUp,
    description: "Reconciliation accuracy",
  },
  {
    title: "Efficiency Score",
    value: "94%",
    change: "+3%",
    trend: "up",
    icon: TrendingUp,
    description: "Process optimization",
  },
]

export function PerformanceMetrics() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Performance Metrics</CardTitle>
        <CardDescription>Your professional performance indicators</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {metrics.map((metric, index) => (
          <div key={index} className="flex items-center justify-between p-3 rounded-lg border border-border">
            <div className="flex items-center space-x-3">
              <div className="p-2 rounded-md bg-primary/10">
                <metric.icon className="h-4 w-4 text-primary" />
              </div>
              <div>
                <p className="text-sm font-medium text-foreground">{metric.title}</p>
                <p className="text-xs text-muted-foreground">{metric.description}</p>
              </div>
            </div>
            <div className="text-right">
              <div className="text-lg font-bold">{metric.value}</div>
              <div className="flex items-center space-x-1 text-xs">
                {metric.trend === "up" ? (
                  <TrendingUp className="h-3 w-3 text-green-600" />
                ) : (
                  <TrendingDown className="h-3 w-3 text-red-600" />
                )}
                <span className={metric.trend === "up" ? "text-green-600" : "text-red-600"}>{metric.change}</span>
              </div>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
