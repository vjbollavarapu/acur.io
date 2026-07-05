import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { AlertTriangle, Clock, User, DollarSign } from "lucide-react"

const exceptions = [
  {
    id: "EXC-2024-001",
    client: "Retail Dynamics LLC",
    type: "Reconciliation Variance",
    description: "Bank statement variance of $2,450 in operating account",
    amount: "$2,450",
    priority: "High",
    assignedTo: "Sarah Chen",
    created: "2 hours ago",
    dueDate: "Today",
  },
  {
    id: "EXC-2024-002",
    client: "Global Manufacturing Inc",
    type: "Missing Documentation",
    description: "Invoice #INV-2024-789 missing supporting documentation",
    amount: "$8,750",
    priority: "Medium",
    assignedTo: "Michael Rodriguez",
    created: "1 day ago",
    dueDate: "Tomorrow",
  },
  {
    id: "EXC-2024-003",
    client: "Financial Services Co",
    type: "Compliance Alert",
    description: "Regulatory filing deadline approaching - Q3 2024",
    amount: "N/A",
    priority: "High",
    assignedTo: "Emily Watson",
    created: "3 hours ago",
    dueDate: "March 31",
  },
  {
    id: "EXC-2024-004",
    client: "Healthcare Partners",
    type: "Data Inconsistency",
    description: "Payroll account showing duplicate transactions",
    amount: "$1,200",
    priority: "Low",
    assignedTo: "David Kim",
    created: "2 days ago",
    dueDate: "Next Week",
  },
]

export function ExceptionHandling() {
  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle>Exception Management</CardTitle>
            <CardDescription>Handle and resolve client exceptions and alerts</CardDescription>
          </div>
          <Button variant="outline">View All</Button>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {exceptions.map((exception) => (
          <div key={exception.id} className="p-4 rounded-lg border border-border hover:bg-muted/50 transition-colors">
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center space-x-3">
                <AlertTriangle
                  className={`h-5 w-5 ${
                    exception.priority === "High"
                      ? "text-red-600"
                      : exception.priority === "Medium"
                        ? "text-yellow-600"
                        : "text-blue-600"
                  }`}
                />
                <div>
                  <h4 className="font-medium text-foreground">{exception.type}</h4>
                  <p className="text-sm text-muted-foreground">{exception.client}</p>
                </div>
              </div>
              <Badge
                variant="secondary"
                className={
                  exception.priority === "High"
                    ? "bg-red-100 text-red-800"
                    : exception.priority === "Medium"
                      ? "bg-yellow-100 text-yellow-800"
                      : "bg-blue-100 text-blue-800"
                }
              >
                {exception.priority}
              </Badge>
            </div>

            <p className="text-sm text-foreground mb-3">{exception.description}</p>

            <div className="flex items-center justify-between text-xs text-muted-foreground mb-3">
              <div className="flex items-center space-x-4">
                <div className="flex items-center space-x-1">
                  <DollarSign className="h-3 w-3" />
                  <span>{exception.amount}</span>
                </div>
                <div className="flex items-center space-x-1">
                  <User className="h-3 w-3" />
                  <span>{exception.assignedTo}</span>
                </div>
                <div className="flex items-center space-x-1">
                  <Clock className="h-3 w-3" />
                  <span>Created {exception.created}</span>
                </div>
              </div>
              <span className="font-medium">Due: {exception.dueDate}</span>
            </div>

            <div className="flex items-center space-x-2">
              <Button size="sm" variant="default">
                Resolve
              </Button>
              <Button size="sm" variant="outline">
                Assign
              </Button>
              <Button size="sm" variant="ghost">
                View Details
              </Button>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
