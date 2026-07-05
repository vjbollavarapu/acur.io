import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { AlertTriangle, Clock, Shield, FileX } from "lucide-react"

const alerts = [
  {
    id: "ALT-2024-001",
    type: "Compliance Violation",
    entity: "Financial Services Corp.",
    jurisdiction: "New York, USA",
    severity: "High",
    description: "Late filing detected - Q4 2023 report overdue by 15 days",
    timestamp: "2 hours ago",
    icon: AlertTriangle,
  },
  {
    id: "ALT-2024-002",
    type: "Missing Documentation",
    entity: "Retail Dynamics Inc.",
    jurisdiction: "Texas, USA",
    severity: "Medium",
    description: "Required audit documentation not submitted",
    timestamp: "4 hours ago",
    icon: FileX,
  },
  {
    id: "ALT-2024-003",
    type: "Regulatory Change",
    entity: "All EU Entities",
    jurisdiction: "European Union",
    severity: "Low",
    description: "New compliance requirements effective April 1, 2024",
    timestamp: "1 day ago",
    icon: Shield,
  },
  {
    id: "ALT-2024-004",
    type: "Filing Deadline",
    entity: "Healthcare Partners LLC",
    jurisdiction: "California, USA",
    severity: "Medium",
    description: "Quarterly filing due in 7 days",
    timestamp: "2 days ago",
    icon: Clock,
  },
]

export function AlertsMonitoring() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Regulatory Alerts</CardTitle>
        <CardDescription>Real-time compliance alerts and notifications</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {alerts.map((alert) => (
          <div key={alert.id} className="flex items-start space-x-3 p-3 rounded-lg border border-border">
            <div className="flex-shrink-0">
              <alert.icon
                className={`h-5 w-5 ${
                  alert.severity === "High"
                    ? "text-red-600"
                    : alert.severity === "Medium"
                      ? "text-yellow-600"
                      : "text-blue-600"
                }`}
              />
            </div>
            <div className="flex-1 min-w-0">
              <div className="flex items-center justify-between mb-1">
                <p className="text-sm font-medium text-foreground">{alert.type}</p>
                <Badge
                  variant="secondary"
                  className={
                    alert.severity === "High"
                      ? "bg-red-100 text-red-800"
                      : alert.severity === "Medium"
                        ? "bg-yellow-100 text-yellow-800"
                        : "bg-blue-100 text-blue-800"
                  }
                >
                  {alert.severity}
                </Badge>
              </div>
              <p className="text-sm text-muted-foreground mb-1">{alert.entity}</p>
              <p className="text-xs text-muted-foreground mb-2">{alert.jurisdiction}</p>
              <p className="text-sm text-foreground">{alert.description}</p>
              <p className="text-xs text-muted-foreground mt-2">{alert.timestamp}</p>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
