import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { TrendingUp, TrendingDown, DollarSign, FileCheck, Users, Clock } from "lucide-react"

const kpis = [
  {
    title: "Reconciliation Accuracy",
    value: "99.94%",
    change: "+0.12%",
    trend: "up",
    icon: FileCheck,
    description: "Automated matching accuracy",
  },
  {
    title: "Processing Time",
    value: "2.3 hrs",
    change: "-45 min",
    trend: "up",
    icon: Clock,
    description: "Average reconciliation time",
  },
  {
    title: "Cost Savings",
    value: "$127K",
    change: "+$23K",
    trend: "up",
    icon: DollarSign,
    description: "Monthly operational savings",
  },
  {
    title: "Active Entities",
    value: "47",
    change: "+3",
    trend: "up",
    icon: Users,
    description: "Entities under management",
  },
]

export function KPICards() {
  return (
    <div className="space-y-4">
      <h2 className="text-xl font-semibold text-foreground">Key Performance Indicators</h2>
      <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
        {kpis.map((kpi, index) => (
          <Card key={index}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">{kpi.title}</CardTitle>
              <kpi.icon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{kpi.value}</div>
              <div className="flex items-center space-x-2 text-xs text-muted-foreground">
                {kpi.trend === "up" ? (
                  <TrendingUp className="h-3 w-3 text-green-600" />
                ) : (
                  <TrendingDown className="h-3 w-3 text-red-600" />
                )}
                <span className={kpi.trend === "up" ? "text-green-600" : "text-red-600"}>{kpi.change}</span>
                <span>vs last month</span>
              </div>
              <p className="text-xs text-muted-foreground mt-1">{kpi.description}</p>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  )
}
