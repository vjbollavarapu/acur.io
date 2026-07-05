"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Info } from "lucide-react"
import { AIReasoningModal } from "@/components/ai-reasoning-modal"

interface Transaction {
  id: string
  reference_no: string
  source: string
  amount: string
  currency: string
  txn_date: string
  status: "matched" | "unmatched" | "pending"
  description: string
  counterparty: string
  account_number: string
  external_id: string
  ai_confidence?: number
  ai_reasoning?: string
}

interface ReconciliationTableProps {
  transactions?: Transaction[]
}

const getStatusColor = (status: string) => {
  switch (status) {
    case 'matched':
      return 'bg-green-500 text-white'
    case 'unmatched':
      return 'bg-red-500 text-white'
    case 'pending':
      return 'bg-yellow-500 text-white'
    default:
      return 'bg-gray-500 text-white'
  }
}

export function ReconciliationTable({ transactions = [] }: ReconciliationTableProps) {
  const [selectedTransaction, setSelectedTransaction] = useState<Transaction | null>(null)
  const [isModalOpen, setIsModalOpen] = useState(false)

  const handleViewReasoning = (transaction: Transaction) => {
    setSelectedTransaction(transaction)
    setIsModalOpen(true)
  }

  if (transactions.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Transaction Reconciliation</CardTitle>
          <CardDescription>
            No transactions found for reconciliation
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-center text-muted-foreground py-8">
            No transactions available for reconciliation
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <>
      <Card>
        <CardHeader>
          <CardTitle>Transaction Reconciliation</CardTitle>
          <CardDescription>
            Review and manage transaction matches with AI-powered insights
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Reference</TableHead>
                <TableHead>Date</TableHead>
                <TableHead>Description</TableHead>
                <TableHead>Amount</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Confidence</TableHead>
                <TableHead>Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {transactions.map((transaction) => (
                <TableRow key={transaction.id}>
                  <TableCell className="font-medium">
                    {transaction.reference_no}
                  </TableCell>
                  <TableCell>
                    {new Date(transaction.txn_date).toLocaleDateString()}
                  </TableCell>
                  <TableCell>
                    <div>
                      <div className="font-medium">{transaction.description}</div>
                      <div className="text-sm text-muted-foreground">
                        {transaction.counterparty}
                      </div>
                    </div>
                  </TableCell>
                  <TableCell>
                    ${parseFloat(transaction.amount).toLocaleString()}
                  </TableCell>
                  <TableCell>
                    <Badge className={getStatusColor(transaction.status)}>
                      {transaction.status.toUpperCase()}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    {transaction.ai_confidence ? (
                      <span className="text-sm">
                        {(transaction.ai_confidence * 100).toFixed(1)}%
                      </span>
                    ) : (
                      <span className="text-sm text-muted-foreground">N/A</span>
                    )}
                  </TableCell>
                  <TableCell>
                    {transaction.ai_reasoning && (
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => handleViewReasoning(transaction)}
                      >
                        <Info className="h-4 w-4" />
                      </Button>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {selectedTransaction && (
        <AIReasoningModal
          isOpen={isModalOpen}
          onClose={() => setIsModalOpen(false)}
          transaction={selectedTransaction}
        />
      )}
    </>
  )
}