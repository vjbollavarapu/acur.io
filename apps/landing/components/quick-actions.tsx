import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Upload, FileText, Calendar, BarChart3, Download, RefreshCw } from "lucide-react"

const actions = [
  {
    title: "Upload Documents",
    description: "Add bank statements or receipts",
    icon: Upload,
    action: "Upload",
    variant: "default" as const,
  },
  {
    title: "Generate Report",
    description: "Create reconciliation summary",
    icon: FileText,
    action: "Generate",
    variant: "outline" as const,
  },
  {
    title: "Schedule Filing",
    description: "Set up automatic tax filing",
    icon: Calendar,
    action: "Schedule",
    variant: "outline" as const,
  },
  {
    title: "View Analytics",
    description: "Detailed financial insights",
    icon: BarChart3,
    action: "View",
    variant: "outline" as const,
  },
  {
    title: "Export Data",
    description: "Download transaction data",
    icon: Download,
    action: "Export",
    variant: "outline" as const,
  },
  {
    title: "Refresh Data",
    description: "Sync latest transactions",
    icon: RefreshCw,
    action: "Refresh",
    variant: "outline" as const,
  },
]

export function QuickActions() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Quick Actions</CardTitle>
        <CardDescription>Common tasks and operations</CardDescription>
      </CardHeader>
      <CardContent className="space-y-3">
        {actions.map((action, index) => (
          <div
            key={index}
            className="flex items-center justify-between p-3 rounded-lg border border-border hover:bg-muted/50 transition-colors"
          >
            <div className="flex items-center space-x-3">
              <div className="p-2 rounded-md bg-primary/10">
                <action.icon className="h-4 w-4 text-primary" />
              </div>
              <div>
                <p className="text-sm font-medium text-foreground">{action.title}</p>
                <p className="text-xs text-muted-foreground">{action.description}</p>
              </div>
            </div>
            <Button variant={action.variant} size="sm">
              {action.action}
            </Button>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
