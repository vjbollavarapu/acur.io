import { CheckCircle2, FileText, TrendingUp, AlertTriangle } from "lucide-react"
import { Card, CardContent } from "@/components/ui/card"

interface KpiCardsProps {
  data?: {
    active_filings?: number
    filings_change?: string
    pending_reviews?: number
    reviews_change?: string
    compliance_score?: number
    score_change?: string
    alerts?: number
    alerts_change?: string
  }
}

export function KpiCards({ data }: KpiCardsProps) {
  const kpis = [
    {
      title: "Active Filings",
      value: data?.active_filings?.toString() || "0",
      change: data?.filings_change || "+0",
      trend: "up",
      icon: CheckCircle2,
      iconColor: "text-accent",
      bgColor: "bg-accent/10",
    },
    {
      title: "Pending Reviews",
      value: data?.pending_reviews?.toString() || "0",
      change: data?.reviews_change || "+0",
      trend: "up",
      icon: FileText,
      iconColor: "text-primary",
      bgColor: "bg-primary/10",
    },
    {
      title: "Compliance Score",
      value: `${data?.compliance_score || 0}%`,
      change: data?.score_change || "+0%",
      trend: "up",
      icon: TrendingUp,
      iconColor: "text-primary",
      bgColor: "bg-primary/10",
    },
    {
      title: "Active Alerts",
      value: data?.alerts?.toString() || "0",
      change: data?.alerts_change || "+0",
      trend: "up",
      icon: AlertTriangle,
      iconColor: "text-destructive",
      bgColor: "bg-destructive/10",
    },
  ]
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {kpis.map((kpi) => {
        const Icon = kpi.icon
        return (
          <Card key={kpi.title} className="border-border">
            <CardContent className="p-6">
              <div className="flex items-start justify-between">
                <div className="space-y-2">
                  <p className="text-sm font-medium text-muted-foreground">{kpi.title}</p>
                  <p className="text-2xl font-bold text-foreground">{kpi.value}</p>
                  <p className={`text-sm font-medium ${kpi.trend === "up" ? "text-accent" : "text-muted-foreground"}`}>
                    {kpi.change} from last month
                  </p>
                </div>
                <div className={`rounded-lg p-3 ${kpi.bgColor}`}>
                  <Icon className={`h-5 w-5 ${kpi.iconColor}`} />
                </div>
              </div>
            </CardContent>
          </Card>
        )
      })}
    </div>
  )
}
