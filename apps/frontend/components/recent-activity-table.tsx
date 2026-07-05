import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

const activities = [
  {
    id: 1,
    action: "Tax Filing Submitted",
    entity: "Q1 2025 Federal",
    timestamp: "2 hours ago",
    status: "completed",
  },
  {
    id: 2,
    action: "Reconciliation Complete",
    entity: "March Transactions",
    timestamp: "5 hours ago",
    status: "completed",
  },
  {
    id: 3,
    action: "Alert Generated",
    entity: "Missing Documentation",
    timestamp: "1 day ago",
    status: "pending",
  },
  {
    id: 4,
    action: "Report Generated",
    entity: "Compliance Summary",
    timestamp: "2 days ago",
    status: "completed",
  },
  {
    id: 5,
    action: "Data Import",
    entity: "Bank Statements",
    timestamp: "3 days ago",
    status: "completed",
  },
]

export function RecentActivityTable() {
  return (
    <Card className="border-border">
      <CardHeader>
        <CardTitle className="text-foreground">Recent Activity</CardTitle>
        <CardDescription className="text-muted-foreground">
          Latest compliance and transaction activities
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {activities.map((activity) => (
            <div
              key={activity.id}
              className="flex items-center justify-between border-b border-border pb-4 last:border-0 last:pb-0"
            >
              <div className="space-y-1">
                <p className="text-sm font-medium text-foreground">{activity.action}</p>
                <p className="text-sm text-muted-foreground">{activity.entity}</p>
              </div>
              <div className="flex items-center gap-3">
                <span className="text-xs text-muted-foreground">{activity.timestamp}</span>
                <Badge
                  variant={activity.status === "completed" ? "default" : "secondary"}
                  className={
                    activity.status === "completed"
                      ? "bg-accent text-accent-foreground"
                      : "bg-secondary text-secondary-foreground"
                  }
                >
                  {activity.status}
                </Badge>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
