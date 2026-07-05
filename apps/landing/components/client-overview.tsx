import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { CheckCircle, Clock, AlertTriangle, DollarSign } from "lucide-react"

export function ClientOverview() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-foreground">Welcome back, TechCorp Solutions</h1>
        <p className="text-muted-foreground">Here's your current reconciliation and compliance status</p>
      </div>

      <div className="grid md:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Account Balance</CardTitle>
            <DollarSign className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">$2,847,392</div>
            <p className="text-xs text-muted-foreground">Reconciled as of today</p>
            <Badge variant="secondary" className="mt-2 bg-green-100 text-green-800">
              Balanced
            </Badge>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Reconciliation Status</CardTitle>
            <CheckCircle className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">Complete</div>
            <p className="text-xs text-muted-foreground">Last updated 2 hours ago</p>
            <Badge variant="secondary" className="mt-2 bg-green-100 text-green-800">
              Up to Date
            </Badge>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Pending Items</CardTitle>
            <Clock className="h-4 w-4 text-yellow-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-yellow-600">7</div>
            <p className="text-xs text-muted-foreground">Require your attention</p>
            <Badge variant="secondary" className="mt-2 bg-yellow-100 text-yellow-800">
              Action Needed
            </Badge>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Next Filing</CardTitle>
            <AlertTriangle className="h-4 w-4 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-600">15 days</div>
            <p className="text-xs text-muted-foreground">Q3 2024 tax filing due</p>
            <Badge variant="secondary" className="mt-2 bg-blue-100 text-blue-800">
              Scheduled
            </Badge>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
