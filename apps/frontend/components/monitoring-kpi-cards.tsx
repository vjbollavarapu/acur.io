import { TrendingUp, MessageSquare, Cpu, RefreshCw } from "lucide-react"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"

const kpis = [
  {
    title: "Avg Confidence Score",
    value: "87.3%",
    change: "+2.4%",
    trend: "up",
    icon: TrendingUp,
    iconColor: "text-emerald-400",
    bgColor: "bg-emerald-500/10",
    borderColor: "border-emerald-500/20",
  },
  {
    title: "Total Feedback Logs",
    value: "1,247",
    change: "+156",
    trend: "up",
    icon: MessageSquare,
    iconColor: "text-blue-400",
    bgColor: "bg-blue-500/10",
    borderColor: "border-blue-500/20",
  },
  {
    title: "Model Version",
    value: "v2.4.1",
    change: "Updated 3d ago",
    trend: "neutral",
    icon: Cpu,
    iconColor: "text-purple-400",
    bgColor: "bg-purple-500/10",
    borderColor: "border-purple-500/20",
  },
]

export function MonitoringKpiCards() {
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {kpis.map((kpi) => {
        const Icon = kpi.icon
        return (
          <Card key={kpi.title} className="border-slate-800 bg-slate-900">
            <CardContent className="p-6">
              <div className="flex items-start justify-between">
                <div className="space-y-2">
                  <p className="text-sm font-medium text-slate-400">{kpi.title}</p>
                  <p className="text-2xl font-bold text-white">{kpi.value}</p>
                  <p
                    className={`text-sm font-medium ${
                      kpi.trend === "up"
                        ? "text-emerald-400"
                        : kpi.trend === "neutral"
                          ? "text-slate-400"
                          : "text-slate-400"
                    }`}
                  >
                    {kpi.change}
                  </p>
                </div>
                <div className={`rounded-lg p-3 border ${kpi.bgColor} ${kpi.borderColor}`}>
                  <Icon className={`h-5 w-5 ${kpi.iconColor}`} />
                </div>
              </div>
            </CardContent>
          </Card>
        )
      })}

      {/* Retrain Button Card */}
      <Card className="border-slate-800 bg-slate-900">
        <CardContent className="p-6">
          <div className="flex flex-col h-full justify-between">
            <div className="space-y-2">
              <p className="text-sm font-medium text-slate-400">Model Training</p>
              <p className="text-sm text-slate-500">Last trained 3 days ago</p>
            </div>
            <Button className="w-full mt-4 bg-primary hover:bg-primary/90 text-white gap-2">
              <RefreshCw className="h-4 w-4" />
              Retrain Model
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
