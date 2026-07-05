"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { CheckCircle, Clock, AlertCircle } from "lucide-react"

const reconciliationAccounts = [
  {
    account: "Operating Account - USD",
    balance: "$1,247,392",
    status: "Reconciled",
    progress: 100,
    lastUpdate: "2 hours ago",
    items: 0,
  },
  {
    account: "Receivables Account - USD",
    balance: "$892,450",
    status: "Reconciled",
    progress: 100,
    lastUpdate: "3 hours ago",
    items: 0,
  },
  {
    account: "Payroll Account - USD",
    balance: "$125,000",
    status: "Pending Review",
    progress: 85,
    lastUpdate: "1 day ago",
    items: 3,
  },
  {
    account: "Investment Account - USD",
    balance: "$582,550",
    status: "Exception",
    progress: 75,
    lastUpdate: "2 days ago",
    items: 4,
  },
]

export function ReconciliationStatus() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Account Reconciliation Status</CardTitle>
        <CardDescription>Current reconciliation progress for all accounts</CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {reconciliationAccounts.map((account, index) => (
          <div key={index} className="space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <h4 className="font-medium text-foreground">{account.account}</h4>
                <p className="text-sm text-muted-foreground">Balance: {account.balance}</p>
              </div>
              <div className="flex items-center space-x-2">
                {account.status === "Reconciled" && <CheckCircle className="h-5 w-5 text-green-600" />}
                {account.status === "Pending Review" && <Clock className="h-5 w-5 text-yellow-600" />}
                {account.status === "Exception" && <AlertCircle className="h-5 w-5 text-red-600" />}
                <Badge
                  variant="secondary"
                  className={
                    account.status === "Reconciled"
                      ? "bg-green-100 text-green-800"
                      : account.status === "Pending Review"
                        ? "bg-yellow-100 text-yellow-800"
                        : "bg-red-100 text-red-800"
                  }
                >
                  {account.status}
                </Badge>
              </div>
            </div>
            <Progress value={account.progress} className="h-2" />
            <div className="flex items-center justify-between text-sm text-muted-foreground">
              <span>Last updated: {account.lastUpdate}</span>
              {account.items > 0 && <span className="text-yellow-600">{account.items} items need attention</span>}
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
