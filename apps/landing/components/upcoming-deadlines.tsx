import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Calendar, Clock } from "lucide-react"

const deadlines = [
  {
    title: "Q3 2024 Tax Filing",
    date: "March 31, 2024",
    daysLeft: 15,
    priority: "High",
    type: "Tax Filing",
    status: "Pending",
  },
  {
    title: "Monthly Reconciliation",
    date: "April 5, 2024",
    daysLeft: 20,
    priority: "Medium",
    type: "Reconciliation",
    status: "In Progress",
  },
  {
    title: "Audit Documentation",
    date: "April 15, 2024",
    daysLeft: 30,
    priority: "Medium",
    type: "Compliance",
    status: "Not Started",
  },
  {
    title: "Annual Report Submission",
    date: "May 1, 2024",
    daysLeft: 46,
    priority: "Low",
    type: "Reporting",
    status: "Scheduled",
  },
]

export function UpcomingDeadlines() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Upcoming Deadlines</CardTitle>
        <CardDescription>Important dates and filing requirements</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {deadlines.map((deadline, index) => (
          <div key={index} className="p-3 rounded-lg border border-border">
            <div className="flex items-start justify-between mb-2">
              <div className="flex items-center space-x-2">
                <Calendar className="h-4 w-4 text-primary" />
                <h4 className="text-sm font-medium text-foreground">{deadline.title}</h4>
              </div>
              <Badge
                variant="secondary"
                className={
                  deadline.priority === "High"
                    ? "bg-red-100 text-red-800"
                    : deadline.priority === "Medium"
                      ? "bg-yellow-100 text-yellow-800"
                      : "bg-blue-100 text-blue-800"
                }
              >
                {deadline.priority}
              </Badge>
            </div>
            <div className="flex items-center justify-between text-xs text-muted-foreground mb-2">
              <span>{deadline.date}</span>
              <div className="flex items-center space-x-1">
                <Clock className="h-3 w-3" />
                <span>{deadline.daysLeft} days left</span>
              </div>
            </div>
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <Badge variant="outline" className="text-xs">
                  {deadline.type}
                </Badge>
                <span className="text-xs text-muted-foreground">{deadline.status}</span>
              </div>
              {deadline.daysLeft <= 20 && (
                <Button variant="outline" size="sm" className="text-xs bg-transparent">
                  Take Action
                </Button>
              )}
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
