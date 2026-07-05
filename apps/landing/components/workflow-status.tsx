import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { CheckCircle, Clock, Play } from "lucide-react"

const workflows = [
  {
    name: "Monthly Reconciliation",
    client: "TechCorp Solutions",
    progress: 100,
    status: "Completed",
    timeRemaining: "Completed",
    nextStep: "Generate Report",
  },
  {
    name: "Tax Filing Preparation",
    client: "Global Manufacturing Inc",
    progress: 75,
    status: "In Progress",
    timeRemaining: "2 days",
    nextStep: "Document Review",
  },
  {
    name: "Audit Trail Generation",
    client: "Healthcare Partners",
    progress: 45,
    status: "In Progress",
    timeRemaining: "5 days",
    nextStep: "Data Validation",
  },
  {
    name: "Compliance Check",
    client: "Retail Dynamics LLC",
    progress: 20,
    status: "Pending",
    timeRemaining: "7 days",
    nextStep: "Exception Resolution",
  },
]

export function WorkflowStatus() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Workflow Monitor</CardTitle>
        <CardDescription>Track progress of ongoing processes</CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {workflows.map((workflow, index) => (
          <div key={index} className="space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <h4 className="font-medium text-foreground">{workflow.name}</h4>
                <p className="text-sm text-muted-foreground">{workflow.client}</p>
              </div>
              <div className="flex items-center space-x-2">
                {workflow.status === "Completed" && <CheckCircle className="h-4 w-4 text-green-600" />}
                {workflow.status === "In Progress" && <Play className="h-4 w-4 text-blue-600" />}
                {workflow.status === "Pending" && <Clock className="h-4 w-4 text-yellow-600" />}
                <Badge
                  variant="secondary"
                  className={
                    workflow.status === "Completed"
                      ? "bg-green-100 text-green-800"
                      : workflow.status === "In Progress"
                        ? "bg-blue-100 text-blue-800"
                        : "bg-yellow-100 text-yellow-800"
                  }
                >
                  {workflow.status}
                </Badge>
              </div>
            </div>
            <Progress value={workflow.progress} className="h-2" />
            <div className="flex items-center justify-between text-sm text-muted-foreground">
              <span>Next: {workflow.nextStep}</span>
              <span>{workflow.timeRemaining}</span>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
