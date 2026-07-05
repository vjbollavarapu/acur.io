"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Eye, Download } from "lucide-react"
import { AIExplanationTrigger } from "@/components/ai-explanation-trigger"

const transactions = [
  {
    id: "TXN-2024-001",
    date: "2024-03-15",
    description: "Wire Transfer - Vendor Payment",
    amount: -45000,
    status: "Reconciled",
    account: "Operating Account",
    aiDecision: {
      id: "AI-TXN-001",
      type: "Transaction Matching",
      description: "Automated matching of wire transfer transaction",
      confidence: 98,
      outcome: "Successfully matched with bank record",
      timestamp: "2024-03-15 14:32:15",
    },
  },
  {
    id: "TXN-2024-002",
    date: "2024-03-15",
    description: "Customer Payment - Invoice #INV-2024-156",
    amount: 78500,
    status: "Reconciled",
    account: "Receivables Account",
    aiDecision: {
      id: "AI-TXN-002",
      type: "Payment Matching",
      description: "Customer payment reconciliation with invoice",
      confidence: 96,
      outcome: "Matched to Invoice #INV-2024-156",
      timestamp: "2024-03-15 14:28:42",
    },
  },
  {
    id: "TXN-2024-003",
    date: "2024-03-14",
    description: "Payroll Processing - March 2024",
    amount: -125000,
    status: "Pending Review",
    account: "Payroll Account",
    aiDecision: {
      id: "AI-TXN-003",
      type: "Payroll Validation",
      description: "Payroll transaction validation and compliance check",
      confidence: 87,
      outcome: "Requires manual review - variance detected",
      timestamp: "2024-03-14 16:15:33",
    },
  },
  {
    id: "TXN-2024-004",
    date: "2024-03-14",
    description: "Investment Income - Q1 Dividends",
    amount: 12750,
    status: "Reconciled",
    account: "Investment Account",
    aiDecision: {
      id: "AI-TXN-004",
      type: "Income Recognition",
      description: "Dividend income processing and categorization",
      confidence: 99,
      outcome: "Properly categorized and reconciled",
      timestamp: "2024-03-14 15:45:18",
    },
  },
  {
    id: "TXN-2024-005",
    date: "2024-03-13",
    description: "Office Rent - March 2024",
    amount: -8500,
    status: "Exception",
    account: "Operating Account",
    aiDecision: {
      id: "AI-TXN-005",
      type: "Exception Analysis",
      description: "Rent payment exception analysis and resolution",
      confidence: 82,
      outcome: "Exception flagged - amount variance detected",
      timestamp: "2024-03-13 11:22:07",
    },
  },
]

export function TransactionSummary() {
  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle>Recent Transactions</CardTitle>
            <CardDescription>Latest financial transactions and their reconciliation status</CardDescription>
          </div>
          <Button variant="outline" size="sm">
            <Download className="h-4 w-4 mr-2" />
            Export
          </Button>
        </div>
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Transaction ID</TableHead>
              <TableHead>Date</TableHead>
              <TableHead>Description</TableHead>
              <TableHead>Account</TableHead>
              <TableHead className="text-right">Amount</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {transactions.map((transaction) => (
              <TableRow key={transaction.id}>
                <TableCell className="font-medium">{transaction.id}</TableCell>
                <TableCell>{transaction.date}</TableCell>
                <TableCell>{transaction.description}</TableCell>
                <TableCell className="text-sm text-muted-foreground">{transaction.account}</TableCell>
                <TableCell
                  className={`text-right font-medium ${transaction.amount > 0 ? "text-green-600" : "text-red-600"}`}
                >
                  ${Math.abs(transaction.amount).toLocaleString()}
                </TableCell>
                <TableCell>
                  <Badge
                    variant="secondary"
                    className={
                      transaction.status === "Reconciled"
                        ? "bg-green-100 text-green-800"
                        : transaction.status === "Pending Review"
                          ? "bg-yellow-100 text-yellow-800"
                          : "bg-red-100 text-red-800"
                    }
                  >
                    {transaction.status}
                  </Badge>
                </TableCell>
                <TableCell>
                  <div className="flex items-center space-x-1">
                    <Button variant="ghost" size="sm">
                      <Eye className="h-4 w-4" />
                    </Button>
                    <AIExplanationTrigger decision={transaction.aiDecision} variant="ghost" size="sm" />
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
