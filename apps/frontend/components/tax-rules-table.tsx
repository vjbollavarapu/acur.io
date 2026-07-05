"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"

interface TaxRule {
  id: string
  jurisdiction: string
  rate: number
  effectiveDate: string
  status: "active" | "pending" | "expired"
}

const taxRules: TaxRule[] = [
  {
    id: "1",
    jurisdiction: "California",
    rate: 7.25,
    effectiveDate: "2025-01-01",
    status: "active",
  },
  {
    id: "2",
    jurisdiction: "New York",
    rate: 8.875,
    effectiveDate: "2025-01-01",
    status: "active",
  },
  {
    id: "3",
    jurisdiction: "Texas",
    rate: 6.25,
    effectiveDate: "2025-01-01",
    status: "active",
  },
  {
    id: "4",
    jurisdiction: "Florida",
    rate: 6.0,
    effectiveDate: "2025-07-01",
    status: "pending",
  },
  {
    id: "5",
    jurisdiction: "Illinois",
    rate: 6.25,
    effectiveDate: "2025-01-01",
    status: "active",
  },
  {
    id: "6",
    jurisdiction: "Washington",
    rate: 6.5,
    effectiveDate: "2024-12-31",
    status: "expired",
  },
  {
    id: "7",
    jurisdiction: "Massachusetts",
    rate: 6.25,
    effectiveDate: "2025-01-01",
    status: "active",
  },
  {
    id: "8",
    jurisdiction: "Pennsylvania",
    rate: 6.0,
    effectiveDate: "2025-04-01",
    status: "pending",
  },
]

interface TaxRulesTableProps {
  statusFilter: string
}

export function TaxRulesTable({ statusFilter }: TaxRulesTableProps) {
  const filteredRules = taxRules.filter((rule) => {
    if (statusFilter === "all") return true
    if (statusFilter === "pending") return rule.status === "pending"
    if (statusFilter === "submitted") return rule.status === "active"
    return true
  })

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "active":
        return <Badge className="bg-accent text-accent-foreground">Active</Badge>
      case "pending":
        return <Badge variant="secondary">Pending</Badge>
      case "expired":
        return (
          <Badge variant="outline" className="text-muted-foreground">
            Expired
          </Badge>
        )
      default:
        return <Badge variant="outline">{status}</Badge>
    }
  }

  return (
    <Card className="border-border">
      <CardHeader>
        <CardTitle className="text-foreground">Tax Rules</CardTitle>
        <CardDescription className="text-muted-foreground">
          {filteredRules.length} tax rules across jurisdictions
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="rounded-md border border-border">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Jurisdiction</TableHead>
                <TableHead>Rate</TableHead>
                <TableHead>Effective Date</TableHead>
                <TableHead>Status</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {filteredRules.map((rule) => (
                <TableRow key={rule.id}>
                  <TableCell className="font-medium">{rule.jurisdiction}</TableCell>
                  <TableCell className="font-mono">{rule.rate}%</TableCell>
                  <TableCell>
                    {new Date(rule.effectiveDate).toLocaleDateString("en-US", {
                      year: "numeric",
                      month: "short",
                      day: "numeric",
                    })}
                  </TableCell>
                  <TableCell>{getStatusBadge(rule.status)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </CardContent>
    </Card>
  )
}
