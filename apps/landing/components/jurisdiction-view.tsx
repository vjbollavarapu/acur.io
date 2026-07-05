"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"

const jurisdictions = [
  {
    name: "United States",
    states: ["Delaware", "New York", "California", "Texas", "Florida"],
    totalEntities: 1247,
    compliantEntities: 1198,
    complianceRate: 96.1,
    violations: 8,
    pendingReviews: 41,
  },
  {
    name: "Canada",
    states: ["Ontario", "Quebec", "British Columbia", "Alberta"],
    totalEntities: 456,
    compliantEntities: 441,
    complianceRate: 96.7,
    violations: 3,
    pendingReviews: 12,
  },
  {
    name: "European Union",
    states: ["Germany", "France", "Netherlands", "Ireland"],
    totalEntities: 892,
    compliantEntities: 863,
    complianceRate: 96.7,
    violations: 7,
    pendingReviews: 22,
  },
  {
    name: "United Kingdom",
    states: ["England", "Scotland", "Wales", "Northern Ireland"],
    totalEntities: 252,
    compliantEntities: 245,
    complianceRate: 97.2,
    violations: 2,
    pendingReviews: 5,
  },
]

export function JurisdictionView() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Jurisdiction Overview</CardTitle>
        <CardDescription>Compliance monitoring across different regulatory jurisdictions</CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {jurisdictions.map((jurisdiction, index) => (
          <div key={index} className="p-4 rounded-lg border border-border">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h4 className="font-semibold text-foreground">{jurisdiction.name}</h4>
                <p className="text-sm text-muted-foreground">
                  {jurisdiction.states.slice(0, 3).join(", ")}
                  {jurisdiction.states.length > 3 && ` +${jurisdiction.states.length - 3} more`}
                </p>
              </div>
              <Badge
                variant="secondary"
                className={
                  jurisdiction.complianceRate >= 96
                    ? "bg-green-100 text-green-800"
                    : jurisdiction.complianceRate >= 94
                      ? "bg-yellow-100 text-yellow-800"
                      : "bg-red-100 text-red-800"
                }
              >
                {jurisdiction.complianceRate}% Compliant
              </Badge>
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
              <div className="text-center">
                <div className="text-lg font-bold text-foreground">{jurisdiction.totalEntities}</div>
                <div className="text-xs text-muted-foreground">Total Entities</div>
              </div>
              <div className="text-center">
                <div className="text-lg font-bold text-green-600">{jurisdiction.compliantEntities}</div>
                <div className="text-xs text-muted-foreground">Compliant</div>
              </div>
              <div className="text-center">
                <div className="text-lg font-bold text-red-600">{jurisdiction.violations}</div>
                <div className="text-xs text-muted-foreground">Violations</div>
              </div>
              <div className="text-center">
                <div className="text-lg font-bold text-yellow-600">{jurisdiction.pendingReviews}</div>
                <div className="text-xs text-muted-foreground">Pending</div>
              </div>
            </div>

            <Progress value={jurisdiction.complianceRate} className="h-2" />
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
