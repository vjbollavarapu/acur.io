import { Building2, Users, DollarSign, UserCheck } from "lucide-react"
import { Card, CardContent } from "@/components/ui/card"

const kpis = [
  {
    title: "Active Tenants",
    value: "142",
    change: "+12",
    trend: "up",
    icon: Building2,
    iconColor: "text-primary",
    bgColor: "bg-primary/10",
    subtitle: "from last month",
  },
  {
    title: "Trial Tenants",
    value: "28",
    change: "+5",
    trend: "up",
    icon: UserCheck,
    iconColor: "text-accent",
    bgColor: "bg-accent/10",
    subtitle: "active trials",
  },
  {
    title: "Total Revenue",
    value: "$284,500",
    change: "+18.2%",
    trend: "up",
    icon: DollarSign,
    iconColor: "text-accent",
    bgColor: "bg-accent/10",
    subtitle: "monthly recurring",
  },
  {
    title: "Active Users",
    value: "1,847",
    change: "+156",
    trend: "up",
    icon: Users,
    iconColor: "text-primary",
    bgColor: "bg-primary/10",
    subtitle: "across all tenants",
  },
]

export function AdminKpiCards() {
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
