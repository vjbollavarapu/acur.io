"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Search, Eye, MessageSquare, FileText, MoreHorizontal } from "lucide-react"

const clients = [
  {
    id: "CLI-001",
    name: "TechCorp Solutions",
    industry: "Technology",
    status: "Active",
    compliance: 98.7,
    lastActivity: "2 hours ago",
    exceptions: 0,
    revenue: "$12,500",
  },
  {
    id: "CLI-002",
    name: "Global Manufacturing Inc",
    industry: "Manufacturing",
    status: "Active",
    compliance: 94.2,
    lastActivity: "1 day ago",
    exceptions: 3,
    revenue: "$18,750",
  },
  {
    id: "CLI-003",
    name: "Retail Dynamics LLC",
    industry: "Retail",
    status: "Review Required",
    compliance: 89.1,
    lastActivity: "3 days ago",
    exceptions: 7,
    revenue: "$8,900",
  },
  {
    id: "CLI-004",
    name: "Healthcare Partners",
    industry: "Healthcare",
    status: "Active",
    compliance: 99.1,
    lastActivity: "4 hours ago",
    exceptions: 1,
    revenue: "$15,200",
  },
  {
    id: "CLI-005",
    name: "Financial Services Co",
    industry: "Finance",
    status: "Active",
    compliance: 97.8,
    lastActivity: "6 hours ago",
    exceptions: 2,
    revenue: "$22,100",
  },
]

export function ClientManagement() {
  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle>Client Portfolio</CardTitle>
            <CardDescription>Manage and monitor all client accounts</CardDescription>
          </div>
          <div className="flex items-center space-x-2">
            <div className="relative">
              <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
              <Input placeholder="Search clients..." className="pl-8 w-64" />
            </div>
            <Button>Add Client</Button>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Client</TableHead>
              <TableHead>Industry</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Compliance</TableHead>
              <TableHead>Exceptions</TableHead>
              <TableHead>Revenue</TableHead>
              <TableHead>Last Activity</TableHead>
              <TableHead></TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {clients.map((client) => (
              <TableRow key={client.id}>
                <TableCell>
                  <div>
                    <div className="font-medium">{client.name}</div>
                    <div className="text-sm text-muted-foreground">{client.id}</div>
                  </div>
                </TableCell>
                <TableCell>{client.industry}</TableCell>
                <TableCell>
                  <Badge
                    variant="secondary"
                    className={
                      client.status === "Active" ? "bg-green-100 text-green-800" : "bg-yellow-100 text-yellow-800"
                    }
                  >
                    {client.status}
                  </Badge>
                </TableCell>
                <TableCell>
                  <div className="flex items-center space-x-2">
                    <div
                      className={`text-sm font-medium ${
                        client.compliance >= 95
                          ? "text-green-600"
                          : client.compliance >= 90
                            ? "text-yellow-600"
                            : "text-red-600"
                      }`}
                    >
                      {client.compliance}%
                    </div>
                  </div>
                </TableCell>
                <TableCell>
                  {client.exceptions > 0 ? (
                    <Badge variant="secondary" className="bg-red-100 text-red-800">
                      {client.exceptions}
                    </Badge>
                  ) : (
                    <span className="text-green-600">None</span>
                  )}
                </TableCell>
                <TableCell className="font-medium">{client.revenue}</TableCell>
                <TableCell className="text-sm text-muted-foreground">{client.lastActivity}</TableCell>
                <TableCell>
                  <div className="flex items-center space-x-1">
                    <Button variant="ghost" size="sm">
                      <Eye className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="sm">
                      <MessageSquare className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="sm">
                      <FileText className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="sm">
                      <MoreHorizontal className="h-4 w-4" />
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
