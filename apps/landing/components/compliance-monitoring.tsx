"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Search, Eye, FileText } from "lucide-react"
import { Button } from "@/components/ui/button"

const entities = [
  {
    id: "ENT-2024-001",
    name: "TechCorp Solutions Inc.",
    jurisdiction: "Delaware, USA",
    industry: "Technology",
    complianceScore: 98.7,
    status: "Compliant",
    lastFiling: "2024-03-10",
    nextDue: "2024-06-15",
    riskLevel: "Low",
  },
  {
    id: "ENT-2024-002",
    name: "Global Manufacturing Ltd.",
    jurisdiction: "Ontario, Canada",
    industry: "Manufacturing",
    complianceScore: 94.2,
    status: "Compliant",
    lastFiling: "2024-03-08",
    nextDue: "2024-06-20",
    riskLevel: "Medium",
  },
  {
    id: "ENT-2024-003",
    name: "Financial Services Corp.",
    jurisdiction: "New York, USA",
    industry: "Finance",
    complianceScore: 89.1,
    status: "Under Review",
    lastFiling: "2024-02-28",
    nextDue: "2024-05-30",
    riskLevel: "High",
  },
  {
    id: "ENT-2024-004",
    name: "Healthcare Partners LLC",
    jurisdiction: "California, USA",
    industry: "Healthcare",
    complianceScore: 99.1,
    status: "Compliant",
    lastFiling: "2024-03-12",
    nextDue: "2024-06-10",
    riskLevel: "Low",
  },
  {
    id: "ENT-2024-005",
    name: "Retail Dynamics Inc.",
    jurisdiction: "Texas, USA",
    industry: "Retail",
    complianceScore: 91.8,
    status: "Pending Review",
    lastFiling: "2024-03-05",
    nextDue: "2024-06-25",
    riskLevel: "Medium",
  },
]

export function ComplianceMonitoring() {
  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle>Entity Compliance Monitoring</CardTitle>
            <CardDescription>Real-time compliance status across all registered entities</CardDescription>
          </div>
          <div className="flex items-center space-x-2">
            <div className="relative">
              <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
              <Input placeholder="Search entities..." className="pl-8 w-64" />
            </div>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Entity</TableHead>
              <TableHead>Jurisdiction</TableHead>
              <TableHead>Industry</TableHead>
              <TableHead>Compliance Score</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Risk Level</TableHead>
              <TableHead>Next Filing</TableHead>
              <TableHead></TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {entities.map((entity) => (
              <TableRow key={entity.id}>
                <TableCell>
                  <div>
                    <div className="font-medium">{entity.name}</div>
                    <div className="text-sm text-muted-foreground">{entity.id}</div>
                  </div>
                </TableCell>
                <TableCell>{entity.jurisdiction}</TableCell>
                <TableCell>{entity.industry}</TableCell>
                <TableCell>
                  <div
                    className={`text-sm font-medium ${
                      entity.complianceScore >= 95
                        ? "text-green-600"
                        : entity.complianceScore >= 90
                          ? "text-yellow-600"
                          : "text-red-600"
                    }`}
                  >
                    {entity.complianceScore}%
                  </div>
                </TableCell>
                <TableCell>
                  <Badge
                    variant="secondary"
                    className={
                      entity.status === "Compliant"
                        ? "bg-green-100 text-green-800"
                        : entity.status === "Under Review"
                          ? "bg-yellow-100 text-yellow-800"
                          : "bg-red-100 text-red-800"
                    }
                  >
                    {entity.status}
                  </Badge>
                </TableCell>
                <TableCell>
                  <Badge
                    variant="outline"
                    className={
                      entity.riskLevel === "Low"
                        ? "border-green-200 text-green-700"
                        : entity.riskLevel === "Medium"
                          ? "border-yellow-200 text-yellow-700"
                          : "border-red-200 text-red-700"
                    }
                  >
                    {entity.riskLevel}
                  </Badge>
                </TableCell>
                <TableCell className="text-sm">{entity.nextDue}</TableCell>
                <TableCell>
                  <div className="flex items-center space-x-1">
                    <Button variant="ghost" size="sm">
                      <Eye className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="sm">
                      <FileText className="h-4 w-4" />
                    </Button>
                  </div>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  )
}
