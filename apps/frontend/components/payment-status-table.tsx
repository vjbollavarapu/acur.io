"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"

interface PaymentRecord {
  id: string
  tenantName: string
  plan: "Enterprise" | "Professional" | "Starter" | "Trial"
  paymentStatus: "paid" | "pending" | "overdue"
  nextInvoice: string
  amount: number
}

const paymentRecords: PaymentRecord[] = [
  {
    id: "1",
    tenantName: "Acme Corporation",
    plan: "Enterprise",
    paymentStatus: "paid",
    nextInvoice: "2025-04-15",
    amount: 4999,
  },
  {
    id: "2",
    tenantName: "TechStart Inc",
    plan: "Professional",
    paymentStatus: "paid",
    nextInvoice: "2025-04-10",
    amount: 1999,
  },
  {
    id: "3",
    tenantName: "Global Logistics",
    plan: "Enterprise",
    paymentStatus: "pending",
    nextInvoice: "2025-04-05",
    amount: 4999,
  },
  {
    id: "4",
    tenantName: "Retail Solutions",
    plan: "Starter",
    paymentStatus: "paid",
    nextInvoice: "2025-04-20",
    amount: 499,
  },
  {
    id: "5",
    tenantName: "Finance Pro",
    plan: "Professional",
    paymentStatus: "overdue",
    nextInvoice: "2025-03-25",
    amount: 1999,
  },
  {
    id: "6",
    tenantName: "Manufacturing Co",
    plan: "Enterprise",
    paymentStatus: "paid",
    nextInvoice: "2025-04-18",
    amount: 4999,
  },
  {
    id: "7",
    tenantName: "Consulting Group",
    plan: "Professional",
    paymentStatus: "paid",
    nextInvoice: "2025-04-12",
    amount: 1999,
  },
  {
    id: "8",
    tenantName: "E-commerce Plus",
    plan: "Starter",
    paymentStatus: "pending",
    nextInvoice: "2025-04-08",
    amount: 499,
  },
  {
    id: "9",
    tenantName: "DataTech Solutions",
    plan: "Trial",
    paymentStatus: "pending",
    nextInvoice: "2025-04-30",
    amount: 0,
  },
  {
    id: "10",
    tenantName: "Cloud Services Ltd",
    plan: "Professional",
    paymentStatus: "paid",
    nextInvoice: "2025-04-22",
    amount: 1999,
  },
]

export function PaymentStatusTable() {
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

  const getPaymentStatusBadge = (status: string) => {
    switch (status) {
      case "paid":
        return <Badge className="bg-accent text-accent-foreground">Paid</Badge>
      case "pending":
        return <Badge variant="secondary">Pending</Badge>
      case "overdue":
        return <Badge variant="destructive">Overdue</Badge>
      default:
        return <Badge variant="outline">{status}</Badge>
    }
  }

  return (
    <Card className="border-border">
      <CardHeader>
        <CardTitle className="text-foreground">Payment Status</CardTitle>
        <CardDescription className="text-muted-foreground">
          {paymentRecords.length} tenant payment records and upcoming invoices
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="rounded-md border border-border">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Tenant Name</TableHead>
                <TableHead>Plan</TableHead>
                <TableHead>Payment Status</TableHead>
                <TableHead>Next Invoice</TableHead>
                <TableHead className="text-right">Amount</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {paymentRecords.map((record) => (
                <TableRow key={record.id}>
                  <TableCell className="font-medium">{record.tenantName}</TableCell>
                  <TableCell>{getPlanBadge(record.plan)}</TableCell>
                  <TableCell>{getPaymentStatusBadge(record.paymentStatus)}</TableCell>
                  <TableCell>
                    {new Date(record.nextInvoice).toLocaleDateString("en-US", {
                      year: "numeric",
                      month: "short",
                      day: "numeric",
                    })}
                  </TableCell>
                  <TableCell className="text-right font-mono">
                    {record.amount > 0 ? `$${record.amount.toLocaleString()}` : "—"}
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
