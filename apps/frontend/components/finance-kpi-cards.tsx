import { CreditCard, UserCheck, DollarSign, AlertCircle } from "lucide-react"
import { Card, CardContent } from "@/components/ui/card"

const kpis = [
  {
    title: "Total Subscriptions",
    value: "156",
    change: "+14",
    trend: "up",
    icon: CreditCard,
    iconColor: "text-primary",
    bgColor: "bg-primary/10",
    subtitle: "active subscriptions",
  },
  {
    title: "Active Trials",
    value: "32",
    change: "+8",
    trend: "up",
    icon: UserCheck,
    iconColor: "text-accent",
    bgColor: "bg-accent/10",
    subtitle: "trial accounts",
  },
  {
    title: "Monthly Revenue",
    value: "$312,450",
    change: "+22.5%",
    trend: "up",
    icon: DollarSign,
    iconColor: "text-accent",
    bgColor: "bg-accent/10",
    subtitle: "recurring revenue",
  },
  {
    title: "Expiring Subscriptions",
    value: "18",
    change: "next 30 days",
    trend: "neutral",
    icon: AlertCircle,
    iconColor: "text-warning",
    bgColor: "bg-warning/10",
    subtitle: "require attention",
  },
]

export function FinanceKpiCards() {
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
                  <p
                    className={`text-sm font-medium ${
                      kpi.trend === "up"
                        ? "text-accent"
                        : kpi.trend === "neutral"
                          ? "text-warning"
                          : "text-muted-foreground"
                    }`}
                  >
                    {kpi.change} {kpi.subtitle}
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
