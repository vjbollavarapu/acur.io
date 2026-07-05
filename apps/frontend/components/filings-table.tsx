"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Send, Calendar, DollarSign } from "lucide-react"

interface Filing {
  id: string
  period_start: string
  period_end: string
  liability_amount: string
  filing_status: "pending" | "submitted" | "approved" | "rejected"
  filing_type: string
  jurisdiction: string
  due_date: string
  is_overdue: boolean
  is_due_soon: boolean
  is_fully_paid: boolean
  payment_amount: string
}

interface FilingsTableProps {
  filings?: Filing[]
  statusFilter?: string
}

const getStatusColor = (status: string) => {
  switch (status) {
    case 'approved':
      return 'bg-green-500 text-white'
    case 'submitted':
      return 'bg-blue-500 text-white'
    case 'pending':
      return 'bg-yellow-500 text-white'
    case 'rejected':
      return 'bg-red-500 text-white'
    default:
      return 'bg-gray-500 text-white'
  }
}

const getStatusIcon = (status: string) => {
  switch (status) {
    case 'approved':
      return '✓'
    case 'submitted':
      return '📤'
    case 'pending':
      return '⏳'
    case 'rejected':
      return '❌'
    default:
      return '❓'
  }
}

export function FilingsTable({ filings = [], statusFilter = "all" }: FilingsTableProps) {
  const filteredFilings = statusFilter === "all" 
    ? filings 
    : filings.filter(filing => filing.filing_status === statusFilter)

  if (filings.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Tax Filings</CardTitle>
          <CardDescription>
            No tax filings found
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-center text-muted-foreground py-8">
            No tax filings available
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Tax Filings</CardTitle>
        <CardDescription>
          Manage and track your tax filings across different jurisdictions
        </CardDescription>
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Period</TableHead>
              <TableHead>Type</TableHead>
              <TableHead>Jurisdiction</TableHead>
              <TableHead>Liability</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Due Date</TableHead>
              <TableHead>Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {filteredFilings.map((filing) => (
              <TableRow key={filing.id}>
                <TableCell>
                  <div className="font-medium">
                    {new Date(filing.period_start).toLocaleDateString()} - {new Date(filing.period_end).toLocaleDateString()}
                  </div>
                </TableCell>
                <TableCell>
                  <div className="flex items-center gap-2">
                    <Calendar className="h-4 w-4 text-muted-foreground" />
                    <span className="capitalize">{filing.filing_type}</span>
                  </div>
                </TableCell>
                <TableCell>
                  <Badge variant="outline">{filing.jurisdiction}</Badge>
                </TableCell>
                <TableCell>
                  <div className="flex items-center gap-2">
                    <DollarSign className="h-4 w-4 text-muted-foreground" />
                    <span className="font-medium">
                      ${parseFloat(filing.liability_amount).toLocaleString()}
                    </span>
                  </div>
                </TableCell>
                <TableCell>
                  <div className="flex items-center gap-2">
                    <span>{getStatusIcon(filing.filing_status)}</span>
                    <Badge className={getStatusColor(filing.filing_status)}>
                      {filing.filing_status.toUpperCase()}
                    </Badge>
                    {filing.is_overdue && (
                      <Badge variant="destructive" className="text-xs">
                        OVERDUE
                      </Badge>
                    )}
                    {filing.is_due_soon && !filing.is_overdue && (
                      <Badge variant="outline" className="text-xs border-yellow-500 text-yellow-600">
                        DUE SOON
                      </Badge>
                    )}
                  </div>
                </TableCell>
                <TableCell>
                  <div className="text-sm">
                    {new Date(filing.due_date).toLocaleDateString()}
                  </div>
                </TableCell>
                <TableCell>
                  <div className="flex gap-2">
                    {filing.filing_status === 'pending' && (
                      <Button size="sm" variant="outline">
                        <Send className="h-4 w-4 mr-1" />
                        Submit
                      </Button>
                    )}
                    {filing.filing_status === 'submitted' && (
                      <Button size="sm" variant="outline">
                        View
                      </Button>
                    )}
                    {filing.filing_status === 'approved' && (
                      <Button size="sm" variant="outline">
                        Download
                      </Button>
                    )}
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