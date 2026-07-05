import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { CheckCircle, FileText, Users, Settings } from "lucide-react"

const activities = [
  {
    id: 1,
    user: "System AI",
    action: "Completed reconciliation for Q2 2024",
    time: "15 minutes ago",
    icon: CheckCircle,
    iconColor: "text-green-600",
  },
  {
    id: 2,
    user: "Sarah Chen",
    action: "Generated compliance report for Entity-23",
    time: "1 hour ago",
    icon: FileText,
    iconColor: "text-blue-600",
  },
  {
    id: 3,
    user: "Michael Rodriguez",
    action: "Added new client entity to monitoring",
    time: "3 hours ago",
    icon: Users,
    iconColor: "text-purple-600",
  },
  {
    id: 4,
    user: "System AI",
    action: "Updated compliance thresholds",
    time: "6 hours ago",
    icon: Settings,
    iconColor: "text-gray-600",
  },
]

export function ActivityFeed() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Activity Feed</CardTitle>
        <CardDescription>Recent system and user activities</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {activities.map((activity) => (
          <div key={activity.id} className="flex items-start space-x-3">
            <Avatar className="h-8 w-8">
              <AvatarFallback className="text-xs">
                {activity.user
                  .split(" ")
                  .map((n) => n[0])
                  .join("")}
              </AvatarFallback>
            </Avatar>
            <div className="flex-1 min-w-0">
              <div className="flex items-center space-x-2">
                <activity.icon className={`h-4 w-4 ${activity.iconColor}`} />
                <p className="text-sm font-medium text-foreground">{activity.user}</p>
              </div>
              <p className="text-sm text-muted-foreground">{activity.action}</p>
              <p className="text-xs text-muted-foreground">{activity.time}</p>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
