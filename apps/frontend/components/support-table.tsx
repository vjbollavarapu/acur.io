"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Pagination,
  PaginationContent,
  PaginationEllipsis,
  PaginationItem,
  PaginationLink,
  PaginationNext,
  PaginationPrevious,
} from "@/components/ui/pagination"
import { KeyRound, UserX, MoreVertical } from "lucide-react"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

interface SupportTicket {
  id: string
  tenantId: string
  tenantName: string
  email: string
  plan: "Enterprise" | "Professional" | "Starter" | "Trial"
  lastLogin: string
  issueStatus: "open" | "in-progress" | "resolved" | "closed"
}

const supportTickets: SupportTicket[] = [
  {
    id: "1",
    tenantId: "TNT-1001",
    tenantName: "Acme Corporation",
    email: "admin@acmecorp.com",
    plan: "Enterprise",
    lastLogin: "2025-03-26 14:32",
    issueStatus: "open",
  },
  {
    id: "2",
    tenantId: "TNT-1002",
    tenantName: "TechStart Inc",
    email: "support@techstart.io",
    plan: "Professional",
    lastLogin: "2025-03-26 11:15",
    issueStatus: "in-progress",
  },
  {
    id: "3",
    tenantId: "TNT-1003",
    tenantName: "Global Logistics",
    email: "it@globallogistics.com",
    plan: "Enterprise",
    lastLogin: "2025-03-25 16:48",
    issueStatus: "resolved",
  },
  {
    id: "4",
    tenantId: "TNT-1004",
    tenantName: "Retail Solutions",
    email: "admin@retailsolutions.com",
    plan: "Starter",
    lastLogin: "2025-03-26 09:22",
    issueStatus: "closed",
  },
  {
    id: "5",
    tenantId: "TNT-1005",
    tenantName: "Finance Pro",
    email: "contact@financepro.com",
    plan: "Professional",
    lastLogin: "2025-03-24 13:05",
    issueStatus: "open",
  },
  {
    id: "6",
    tenantId: "TNT-1006",
    tenantName: "Manufacturing Co",
    email: "support@mfgco.com",
    plan: "Enterprise",
    lastLogin: "2025-03-26 15:40",
    issueStatus: "in-progress",
  },
  {
    id: "7",
    tenantId: "TNT-1007",
    tenantName: "Consulting Group",
    email: "admin@consultinggroup.com",
    plan: "Professional",
    lastLogin: "2025-03-26 10:18",
    issueStatus: "resolved",
  },
  {
    id: "8",
    tenantId: "TNT-1008",
    tenantName: "E-commerce Plus",
    email: "tech@ecommerceplus.com",
    plan: "Starter",
    lastLogin: "2025-03-25 14:02",
    issueStatus: "open",
  },
  {
    id: "9",
    tenantId: "TNT-1009",
    tenantName: "DataTech Solutions",
    email: "info@datatech.com",
    plan: "Trial",
    lastLogin: "2025-03-26 12:30",
    issueStatus: "closed",
  },
  {
    id: "10",
    tenantId: "TNT-1010",
    tenantName: "Cloud Services Ltd",
    email: "support@cloudservices.com",
    plan: "Professional",
    lastLogin: "2025-03-26 08:45",
    issueStatus: "in-progress",
  },
  {
    id: "11",
    tenantId: "TNT-1011",
    tenantName: "Marketing Agency",
    email: "admin@marketingagency.com",
    plan: "Starter",
    lastLogin: "2025-03-25 17:20",
    issueStatus: "open",
  },
  {
    id: "12",
    tenantId: "TNT-1012",
    tenantName: "Legal Partners",
    email: "it@legalpartners.com",
    plan: "Enterprise",
    lastLogin: "2025-03-26 13:55",
    issueStatus: "resolved",
  },
]

interface SupportTableProps {
  searchQuery: string
  statusFilter: string
  planFilter: string
}

const ITEMS_PER_PAGE = 8

export function SupportTable({ searchQuery, statusFilter, planFilter }: SupportTableProps) {
  const [currentPage, setCurrentPage] = useState(1)

  // Filter tickets
  const filteredTickets = supportTickets.filter((ticket) => {
    const matchesSearch =
      searchQuery === "" ||
      ticket.tenantName.toLowerCase().includes(searchQuery.toLowerCase()) ||
      ticket.email.toLowerCase().includes(searchQuery.toLowerCase()) ||
      ticket.tenantId.toLowerCase().includes(searchQuery.toLowerCase())

    const matchesStatus = statusFilter === "all" || ticket.issueStatus === statusFilter

    const matchesPlan = planFilter === "all" || ticket.plan.toLowerCase() === planFilter

    return matchesSearch && matchesStatus && matchesPlan
  })

  // Pagination
  const totalPages = Math.ceil(filteredTickets.length / ITEMS_PER_PAGE)
  const startIndex = (currentPage - 1) * ITEMS_PER_PAGE
  const endIndex = startIndex + ITEMS_PER_PAGE
  const paginatedTickets = filteredTickets.slice(startIndex, endIndex)

  // Reset to page 1 when filters change
  const handleFilterChange = () => {
    setCurrentPage(1)
  }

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
      case "open":
        return <Badge className="bg-destructive text-white">Open</Badge>
      case "in-progress":
        return <Badge className="bg-warning text-warning-foreground">In Progress</Badge>
      case "resolved":
        return <Badge className="bg-accent text-accent-foreground">Resolved</Badge>
      case "closed":
        return (
          <Badge variant="outline" className="text-muted-foreground">
            Closed
          </Badge>
        )
      default:
        return <Badge variant="outline">{status}</Badge>
    }
  }

  const handleResetPassword = (tenantId: string, tenantName: string) => {
    console.log("[v0] Resetting password for tenant:", tenantId, tenantName)
    // Handle password reset logic
  }

  const handleDeactivateTenant = (tenantId: string, tenantName: string) => {
    console.log("[v0] Deactivating tenant:", tenantId, tenantName)
    // Handle tenant deactivation logic
  }

  return (
    <Card className="border-border">
      <CardHeader>
        <CardTitle className="text-foreground">Support Tickets</CardTitle>
        <CardDescription className="text-muted-foreground">
          {filteredTickets.length} tenant{filteredTickets.length !== 1 ? "s" : ""} found
          {searchQuery && ` matching "${searchQuery}"`}
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="rounded-md border border-border">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Tenant ID</TableHead>
                <TableHead>Tenant Name</TableHead>
                <TableHead>Email</TableHead>
                <TableHead>Plan</TableHead>
                <TableHead>Last Login</TableHead>
                <TableHead>Issue Status</TableHead>
                <TableHead className="text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {paginatedTickets.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} className="text-center text-muted-foreground py-8">
                    No tenants found matching your search criteria
                  </TableCell>
                </TableRow>
              ) : (
                paginatedTickets.map((ticket) => (
                  <TableRow key={ticket.id}>
                    <TableCell className="font-mono text-sm">{ticket.tenantId}</TableCell>
                    <TableCell className="font-medium">{ticket.tenantName}</TableCell>
                    <TableCell className="text-muted-foreground">{ticket.email}</TableCell>
                    <TableCell>{getPlanBadge(ticket.plan)}</TableCell>
                    <TableCell className="font-mono text-xs text-muted-foreground">{ticket.lastLogin}</TableCell>
                    <TableCell>{getStatusBadge(ticket.issueStatus)}</TableCell>
                    <TableCell className="text-right">
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <Button variant="ghost" size="icon-sm">
                            <MoreVertical className="h-4 w-4" />
                          </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                          <DropdownMenuLabel>Actions</DropdownMenuLabel>
                          <DropdownMenuSeparator />
                          <DropdownMenuItem onClick={() => handleResetPassword(ticket.tenantId, ticket.tenantName)}>
                            <KeyRound className="h-4 w-4 mr-2" />
                            Reset Password
                          </DropdownMenuItem>
                          <DropdownMenuItem
                            onClick={() => handleDeactivateTenant(ticket.tenantId, ticket.tenantName)}
                            className="text-destructive focus:text-destructive"
                          >
                            <UserX className="h-4 w-4 mr-2" />
                            Deactivate Tenant
                          </DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </div>

        {/* Pagination */}
        {totalPages > 1 && (
          <Pagination>
            <PaginationContent>
              <PaginationItem>
                <PaginationPrevious
                  onClick={() => setCurrentPage((prev) => Math.max(1, prev - 1))}
                  className={currentPage === 1 ? "pointer-events-none opacity-50" : "cursor-pointer"}
                />
              </PaginationItem>

              {Array.from({ length: totalPages }, (_, i) => i + 1).map((page) => {
                // Show first page, last page, current page, and pages around current
                if (page === 1 || page === totalPages || (page >= currentPage - 1 && page <= currentPage + 1)) {
                  return (
                    <PaginationItem key={page}>
                      <PaginationLink
                        onClick={() => setCurrentPage(page)}
                        isActive={currentPage === page}
                        className="cursor-pointer"
                      >
                        {page}
                      </PaginationLink>
                    </PaginationItem>
                  )
                } else if (page === currentPage - 2 || page === currentPage + 2) {
                  return (
                    <PaginationItem key={page}>
                      <PaginationEllipsis />
                    </PaginationItem>
                  )
                }
                return null
              })}

              <PaginationItem>
                <PaginationNext
                  onClick={() => setCurrentPage((prev) => Math.min(totalPages, prev + 1))}
                  className={currentPage === totalPages ? "pointer-events-none opacity-50" : "cursor-pointer"}
                />
              </PaginationItem>
            </PaginationContent>
          </Pagination>
        )}
      </CardContent>
    </Card>
  )
}
