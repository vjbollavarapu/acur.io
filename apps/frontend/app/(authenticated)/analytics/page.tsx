'use client'

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { AlertTriangle, BarChart3, TrendingUp, Shield, Database, Target } from 'lucide-react'
import Link from 'next/link'

export default function AnalyticsPage() {
  const analyticsModules = [
    {
      title: 'Financial Anomalies',
      description: 'AI-powered detection of outliers and anomalies across financial data',
      href: '/analytics/anomalies',
      icon: AlertTriangle,
      color: 'text-red-500',
      bgColor: 'bg-red-50',
      features: ['Cross-module analysis', 'Statistical detection', 'Risk insights']
    },
    {
      title: 'Performance Metrics',
      description: 'Comprehensive analytics dashboard for business performance',
      href: '/analytics/performance',
      icon: TrendingUp,
      color: 'text-green-500',
      bgColor: 'bg-green-50',
      features: ['KPI tracking', 'Trend analysis', 'Benchmarking'],
      comingSoon: true
    },
    {
      title: 'Risk Assessment',
      description: 'Advanced risk modeling and assessment tools',
      href: '/analytics/risk',
      icon: Shield,
      color: 'text-orange-500',
      bgColor: 'bg-orange-50',
      features: ['Risk scoring', 'Scenario analysis', 'Compliance monitoring'],
      comingSoon: true
    },
    {
      title: 'Data Quality',
      description: 'Monitor and improve data quality across all modules',
      href: '/analytics/quality',
      icon: Database,
      color: 'text-blue-500',
      bgColor: 'bg-blue-50',
      features: ['Data validation', 'Quality metrics', 'Error detection'],
      comingSoon: true
    }
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold">Analytics & Insights</h1>
        <p className="text-muted-foreground">
          Advanced analytics and AI-powered insights for your financial data
        </p>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <AlertTriangle className="h-5 w-5 text-red-500" />
              <div>
                <p className="text-sm font-medium text-muted-foreground">Anomalies Detected</p>
                <p className="text-2xl font-bold">5</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <BarChart3 className="h-5 w-5 text-blue-500" />
              <div>
                <p className="text-sm font-medium text-muted-foreground">Data Sources</p>
                <p className="text-2xl font-bold">5</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <Target className="h-5 w-5 text-green-500" />
              <div>
                <p className="text-sm font-medium text-muted-foreground">Confidence Score</p>
                <p className="text-2xl font-bold">85%</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <Database className="h-5 w-5 text-purple-500" />
              <div>
                <p className="text-sm font-medium text-muted-foreground">Total Data Points</p>
                <p className="text-2xl font-bold">68</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Analytics Modules */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {analyticsModules.map((module) => {
          const Icon = module.icon
          return (
            <Card key={module.title} className="relative">
              <CardHeader>
                <div className="flex items-center space-x-3">
                  <div className={`p-2 rounded-lg ${module.bgColor}`}>
                    <Icon className={`h-6 w-6 ${module.color}`} />
                  </div>
                  <div>
                    <CardTitle className="flex items-center gap-2">
                      {module.title}
                      {module.comingSoon && (
                        <span className="text-xs bg-yellow-100 text-yellow-800 px-2 py-1 rounded-full">
                          Coming Soon
                        </span>
                      )}
                    </CardTitle>
                    <CardDescription>{module.description}</CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div>
                    <h4 className="text-sm font-medium mb-2">Key Features:</h4>
                    <ul className="text-sm text-muted-foreground space-y-1">
                      {module.features.map((feature, index) => (
                        <li key={index} className="flex items-center gap-2">
                          <div className="w-1.5 h-1.5 bg-current rounded-full" />
                          {feature}
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div className="pt-4">
                    {module.comingSoon ? (
                      <Button disabled className="w-full">
                        Coming Soon
                      </Button>
                    ) : (
                      <Button asChild className="w-full">
                        <Link href={module.href}>
                          Open {module.title}
                        </Link>
                      </Button>
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>
          )
        })}
      </div>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
          <CardDescription>
            Common analytics tasks and operations
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Button asChild variant="outline" className="h-auto p-4">
              <Link href="/analytics/anomalies" className="flex flex-col items-center space-y-2">
                <AlertTriangle className="h-6 w-6" />
                <span>Run Anomaly Detection</span>
              </Link>
            </Button>
            <Button variant="outline" className="h-auto p-4" disabled>
              <div className="flex flex-col items-center space-y-2">
                <TrendingUp className="h-6 w-6" />
                <span>Generate Report</span>
              </div>
            </Button>
            <Button variant="outline" className="h-auto p-4" disabled>
              <div className="flex flex-col items-center space-y-2">
                <Database className="h-6 w-6" />
                <span>Export Data</span>
              </div>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
