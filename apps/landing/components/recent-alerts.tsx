import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { AlertTriangle, AlertCircle, Info } from "lucide-react"

const alerts = [
  {
    id: 1,
    type: "warning",
    title: "Reconciliation Variance",
    description: "USD account variance exceeds threshold",
    time: "2 hours ago",
    priority: "Medium",
  },
  {
    id: 2,
    type: "error",
    title: "Missing Documentation",
    description: "Q2 audit trail incomplete for Entity-47",
    time: "4 hours ago",
    priority: "High",
  },
  {
    id: 3,
    type: "info",
    title: "Regulatory Update",
    description: "New compliance requirements effective next month",
    time: "1 day ago",
    priority: "Low",
  },
]

export function RecentAlerts() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Recent Alerts</CardTitle>
        <CardDescription>Latest compliance and system notifications</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {alerts.map((alert) => (
          <div key={alert.id} className="flex items-start space-x-3 p-3 rounded-lg border border-border">
            <div className="flex-shrink-0">
              {alert.type === "warning" && <AlertTriangle className="h-5 w-5 text-yellow-600" />}
              {alert.type === "error" && <AlertCircle className="h-5 w-5 text-red-600" />}
              {alert.type === "info" && <Info className="h-5 w-5 text-blue-600" />}
            </div>
            <div className="flex-1 min-w-0">
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-foreground">{alert.title}</p>
                <Badge
                  variant="secondary"
                  className={
                    alert.priority === "High"
                      ? "bg-red-100 text-red-800"
                      : alert.priority === "Medium"
                        ? "bg-yellow-100 text-yellow-800"
                        : "bg-blue-100 text-blue-800"
                  }
                >
                  {alert.priority}
                </Badge>
              </div>
              <p className="text-sm text-muted-foreground">{alert.description}</p>
              <p className="text-xs text-muted-foreground mt-1">{alert.time}</p>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
