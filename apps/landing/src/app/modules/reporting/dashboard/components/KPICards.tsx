'use client'

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { 
  Shield, 
  Target, 
  TrendingUp, 
  BarChart3,
  AlertTriangle,
  CheckCircle,
  Calendar,
  FileText
} from "lucide-react"
import { type KPIMetrics } from '@/services/reportingService'

interface KPICardsProps {
  metrics: KPIMetrics
}

export function KPICards({ metrics }: KPICardsProps) {
  const getScoreColor = (score: number) => {
    if (score >= 90) return 'text-green-600'
    if (score >= 80) return 'text-yellow-600'
    return 'text-red-600'
  }

  const getScoreBgColor = (score: number) => {
    if (score >= 90) return 'bg-green-50'
    if (score >= 80) return 'bg-yellow-50'
    return 'bg-red-50'
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {/* Compliance Percentage */}
      <Card className={`${getScoreBgColor(metrics.compliance_percentage)} border-l-4 border-l-green-500`}>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">Compliance %</CardTitle>
          <Shield className={`h-4 w-4 ${getScoreColor(metrics.compliance_percentage)}`} />
        </CardHeader>
        <CardContent>
          <div className={`text-2xl font-bold ${getScoreColor(metrics.compliance_percentage)}`}>
            {metrics.compliance_percentage}%
          </div>
          <Progress 
            value={metrics.compliance_percentage} 
            className="mt-2 h-2"
          />
          <p className="text-xs text-muted-foreground mt-2">
            Tax compliance rate
          </p>
          <div className="flex items-center mt-2">
            <CheckCircle className="h-3 w-3 text-green-600 mr-1" />
            <span className="text-xs text-green-600">Above target</span>
          </div>
        </CardContent>
      </Card>

      {/* Reconciled Percentage */}
      <Card className={`${getScoreBgColor(metrics.reconciled_percentage)} border-l-4 border-l-blue-500`}>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">Reconciled %</CardTitle>
          <Target className={`h-4 w-4 ${getScoreColor(metrics.reconciled_percentage)}`} />
        </CardHeader>
        <CardContent>
          <div className={`text-2xl font-bold ${getScoreColor(metrics.reconciled_percentage)}`}>
            {metrics.reconciled_percentage}%
          </div>
          <Progress 
            value={metrics.reconciled_percentage} 
            className="mt-2 h-2"
          />
          <p className="text-xs text-muted-foreground mt-2">
            Transaction matching rate
          </p>
          <div className="flex items-center mt-2">
            <FileText className="h-3 w-3 text-blue-600 mr-1" />
            <span className="text-xs text-blue-600">
              {metrics.matched_transactions.toLocaleString()} / {metrics.total_transactions.toLocaleString()} matched
            </span>
          </div>
        </CardContent>
      </Card>

      {/* Tax Health Score */}
      <Card className={`${getScoreBgColor(metrics.tax_health_score)} border-l-4 border-l-purple-500`}>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">Tax Health Score</CardTitle>
          <TrendingUp className={`h-4 w-4 ${getScoreColor(metrics.tax_health_score)}`} />
        </CardHeader>
        <CardContent>
          <div className={`text-2xl font-bold ${getScoreColor(metrics.tax_health_score)}`}>
            {metrics.tax_health_score}
          </div>
          <Progress 
            value={metrics.tax_health_score} 
            className="mt-2 h-2"
          />
          <p className="text-xs text-muted-foreground mt-2">
            AI-powered health assessment
          </p>
          <div className="flex items-center mt-2">
            {metrics.tax_health_score >= 90 ? (
              <>
                <CheckCircle className="h-3 w-3 text-green-600 mr-1" />
                <span className="text-xs text-green-600">Excellent health</span>
              </>
            ) : metrics.tax_health_score >= 80 ? (
              <>
                <AlertTriangle className="h-3 w-3 text-yellow-600 mr-1" />
                <span className="text-xs text-yellow-600">Good health</span>
              </>
            ) : (
              <>
                <AlertTriangle className="h-3 w-3 text-red-600 mr-1" />
                <span className="text-xs text-red-600">Needs attention</span>
              </>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Overall Health Score */}
      <Card className={`${getScoreBgColor(metrics.overall_health_score)} border-l-4 border-l-orange-500`}>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">Overall Health</CardTitle>
          <BarChart3 className={`h-4 w-4 ${getScoreColor(metrics.overall_health_score)}`} />
        </CardHeader>
        <CardContent>
          <div className={`text-2xl font-bold ${getScoreColor(metrics.overall_health_score)}`}>
            {metrics.overall_health_score}
          </div>
          <Progress 
            value={metrics.overall_health_score} 
            className="mt-2 h-2"
          />
          <p className="text-xs text-muted-foreground mt-2">
            Combined system health
          </p>
          <div className="flex items-center mt-2">
            <Calendar className="h-3 w-3 text-orange-600 mr-1" />
            <span className="text-xs text-orange-600">
              {metrics.upcoming_deadlines} deadlines pending
            </span>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
