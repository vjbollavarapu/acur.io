"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { MoreHorizontal, ExternalLink } from "lucide-react"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

interface Tenant {
  id: string
  name: string
  plan: "Enterprise" | "Professional" | "Starter" | "Trial"
  status: "active" | "trial" | "suspended" | "expired"
  lastActive: string
  subscriptionExpiry: string
  users: number
}

const tenants: Tenant[] = [
  {
    id: "1",
    name: "Acme Corporation",
    plan: "Enterprise",
    status: "active",
    lastActive: "2 hours ago",
    subscriptionExpiry: "2026-03-15",
    users: 45,
  },
  {
    id: "2",
    name: "TechStart Inc",
    plan: "Professional",
    status: "active",
    lastActive: "1 day ago",
    subscriptionExpiry: "2025-12-20",
    users: 12,
  },
  {
    id: "3",
    name: "Global Ventures LLC",
    plan: "Trial",
    status: "trial",
    lastActive: "3 hours ago",
    subscriptionExpiry: "2025-11-05",
    users: 5,
  },
  {
    id: "4",
    name: "Innovate Solutions",
    plan: "Enterprise",
    status: "active",
    lastActive: "5 hours ago",
    subscriptionExpiry: "2026-01-10",
    users: 67,
  },
  {
    id: "5",
    name: "StartupHub",
    plan: "Starter",
    status: "active",
    lastActive: "2 days ago",
    subscriptionExpiry: "2025-11-30",
    users: 8,
  },
  {
    id: "6",
    name: "Enterprise Systems Co",
    plan: "Professional",
    status: "active",
    lastActive: "1 hour ago",
    subscriptionExpiry: "2025-12-15",
    users: 23,
  },
  {
    id: "7",
    name: "Beta Testing Group",
    plan: "Trial",
    status: "trial",
    lastActive: "6 hours ago",
    subscriptionExpiry: "2025-11-01",
    users: 3,
  },
  {
    id: "8",
    name: "Legacy Industries",
    plan: "Professional",
    status: "suspended",
    lastActive: "15 days ago",
    subscriptionExpiry: "2025-10-20",
    users: 15,
  },
]

export function TenantsTable() {
  const getPlanBadge = (plan: string) => {
    switch (plan) {
      case "Enterprise":
        return <Badge className="bg-primary text-primary-foreground">Enterprise</Badge>
      case "Professional":
        return <Badge className="bg-accent text-accent-foreground">Professional</Badge>
      case "Starter":
        return <Badge variant="secondary">Starter</Badge>
      case "Trial":
        return <Badge variant="outline">Trial</Badge>
      default:
        return <Badge variant="outline">{plan}</Badge>
    }
  }

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "active":
        return <Badge className="bg-accent text-accent-foreground">Active</Badge>
      case "trial":
        return <Badge className="bg-primary text-primary-foreground">Trial</Badge>
      case "suspended":
        return <Badge variant="destructive">Suspended</Badge>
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

  const isExpiringSoon = (expiryDate: string) => {
    const expiry = new Date(expiryDate)
    const today = new Date()
    const daysUntilExpiry = Math.ceil((expiry.getTime() - today.getTime()) / (1000 * 60 * 60 * 24))
    return daysUntilExpiry <= 30 && daysUntilExpiry > 0
  }

  return (
    <Card className="border-border">
      <CardHeader>
        <CardTitle className="text-foreground">Tenants</CardTitle>
        <CardDescription className="text-muted-foreground">
          {tenants.length} organizations using Acurio Compliance Intelligence
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="rounded-md border border-border">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Tenant Name</TableHead>
                <TableHead>Plan</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Last Active</TableHead>
                <TableHead>Subscription Expiry</TableHead>
                <TableHead className="text-right">Users</TableHead>
                <TableHead className="text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {tenants.map((tenant) => (
                <TableRow key={tenant.id}>
                  <TableCell className="font-medium">{tenant.name}</TableCell>
                  <TableCell>{getPlanBadge(tenant.plan)}</TableCell>
                  <TableCell>{getStatusBadge(tenant.status)}</TableCell>
                  <TableCell className="text-muted-foreground">{tenant.lastActive}</TableCell>
                  <TableCell>
                    <div className="flex items-center gap-2">
                      <span
                        className={
                          isExpiringSoon(tenant.subscriptionExpiry) ? "text-warning font-medium" : "text-foreground"
                        }
                      >
                        {new Date(tenant.subscriptionExpiry).toLocaleDateString("en-US", {
                          year: "numeric",
                          month: "short",
                          day: "numeric",
                        })}
                      </span>
                      {isExpiringSoon(tenant.subscriptionExpiry) && (
                        <Badge variant="outline" className="bg-warning/10 text-warning border-warning/20">
                          Expiring Soon
                        </Badge>
                      )}
                    </div>
                  </TableCell>
                  <TableCell className="text-right font-medium">{tenant.users}</TableCell>
                  <TableCell className="text-right">
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="ghost" size="icon">
                          <MoreHorizontal className="h-4 w-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        <DropdownMenuLabel>Actions</DropdownMenuLabel>
                        <DropdownMenuSeparator />
                        <DropdownMenuItem className="gap-2">
                          <ExternalLink className="h-4 w-4" />
                          View Details
                        </DropdownMenuItem>
                        <DropdownMenuItem>Edit Tenant</DropdownMenuItem>
                        <DropdownMenuItem>Manage Users</DropdownMenuItem>
                        <DropdownMenuItem>Change Plan</DropdownMenuItem>
                        <DropdownMenuSeparator />
                        <DropdownMenuItem className="text-destructive">Suspend Tenant</DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </CardContent>
    </Card>
  )
}
