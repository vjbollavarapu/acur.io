"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import { useToast } from "@/components/ui/use-toast"
import { FinanceSidebar } from "@/components/finance-sidebar"
import { useInvoices, useInvoiceStats, useInvoiceActions } from "@/lib/finance-hooks"
import {
  FileText,
  DollarSign,
  Clock,
  CheckCircle,
  AlertCircle,
  RefreshCw,
  Download,
  Eye,
  Send
} from "lucide-react"

export default function FinanceInvoicesPage() {
  const { invoices, error, isLoading, mutate } = useInvoices()
  const { stats } = useInvoiceStats()
  const { markAsPaid, sendInvoice } = useInvoiceActions()
  const [filter, setFilter] = useState("all")
  const { toast } = useToast()

  const handleMarkAsPaid = async (invoiceId: string, paymentMethod: string) => {
    try {
      await markAsPaid(invoiceId, paymentMethod)
      toast({
        title: "Invoice Updated",
        description: "Invoice has been marked as paid",
      })
      mutate()
    } catch (error: any) {
      toast({
        title: "Update Failed",
        description: error.message || "Failed to update invoice",
        variant: "destructive",
      })
    }
  }

  const handleSendInvoice = async (invoiceId: string) => {
    try {
      await sendInvoice(invoiceId)
      toast({
        title: "Invoice Sent",
        description: "Invoice has been sent to client",
      })
      mutate()
    } catch (error: any) {
      toast({
        title: "Send Failed",
        description: error.message || "Failed to send invoice",
        variant: "destructive",
      })
    }
  }

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
    }).format(amount)
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case "paid": return "bg-green-100 text-green-800"
      case "pending": return "bg-yellow-100 text-yellow-800"
      case "overdue": return "bg-red-100 text-red-800"
      default: return "bg-gray-100 text-gray-800"
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "paid": return <CheckCircle className="h-4 w-4 text-green-600" />
      case "pending": return <Clock className="h-4 w-4 text-yellow-600" />
      case "overdue": return <AlertCircle className="h-4 w-4 text-red-600" />
      default: return <Clock className="h-4 w-4 text-gray-600" />
    }
  }

  const filteredInvoices = invoices?.filter(invoice => 
    filter === "all" || invoice.status === filter
  ) || []

  const totalAmount = invoices?.reduce((sum, invoice) => sum + invoice.amount, 0) || 0
  const paidAmount = invoices?.filter(inv => inv.status === "paid").reduce((sum, invoice) => sum + invoice.amount, 0) || 0
  const pendingAmount = invoices?.filter(inv => inv.status === "pending").reduce((sum, invoice) => sum + invoice.amount, 0) || 0
  const overdueAmount = invoices?.filter(inv => inv.status === "overdue").reduce((sum, invoice) => sum + invoice.amount, 0) || 0

  return (
    <div className="min-h-screen bg-background">
      <div className="flex">
        <FinanceSidebar isOpen={false} onClose={() => {}} />
        <main className="flex-1 lg:ml-64">
          <div className="p-6">
            <div className="space-y-6">
              {/* Header */}
              <div className="flex items-center justify-between">
                <div>
                  <h1 className="text-3xl font-bold text-gray-900">Invoice Management</h1>
                  <p className="text-gray-600 mt-1">Track and manage client invoices</p>
                </div>
                <div className="flex gap-2">
                  <Button variant="outline" onClick={() => {}}>
                    <Download className="h-4 w-4 mr-2" />
                    Export
                  </Button>
                  <Button variant="outline" onClick={() => {}}>
                    <RefreshCw className="h-4 w-4 mr-2" />
                    Refresh
                  </Button>
                  <Button onClick={() => {}}>
                    <FileText className="h-4 w-4 mr-2" />
                    Create Invoice
                  </Button>
                </div>
              </div>

              {/* Stats Cards */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center">
                      <div className="p-2 bg-blue-100 rounded-lg">
                        <DollarSign className="h-6 w-6 text-blue-600" />
                      </div>
                      <div className="ml-4">
                        <p className="text-sm font-medium text-gray-600">Total Value</p>
                        <p className="text-2xl font-bold text-gray-900">{formatCurrency(totalAmount)}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center">
                      <div className="p-2 bg-green-100 rounded-lg">
                        <CheckCircle className="h-6 w-6 text-green-600" />
                      </div>
                      <div className="ml-4">
                        <p className="text-sm font-medium text-gray-600">Paid</p>
                        <p className="text-2xl font-bold text-gray-900">{formatCurrency(paidAmount)}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center">
                      <div className="p-2 bg-yellow-100 rounded-lg">
                        <Clock className="h-6 w-6 text-yellow-600" />
                      </div>
                      <div className="ml-4">
                        <p className="text-sm font-medium text-gray-600">Pending</p>
                        <p className="text-2xl font-bold text-gray-900">{formatCurrency(pendingAmount)}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center">
                      <div className="p-2 bg-red-100 rounded-lg">
                        <AlertCircle className="h-6 w-6 text-red-600" />
                      </div>
                      <div className="ml-4">
                        <p className="text-sm font-medium text-gray-600">Overdue</p>
                        <p className="text-2xl font-bold text-gray-900">{formatCurrency(overdueAmount)}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>

              {/* Filters */}
              <Card>
                <CardHeader>
                  <CardTitle>Invoice List</CardTitle>
                  <CardDescription>Manage and track all client invoices</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="flex gap-2 mb-4">
                    <Button
                      variant={filter === "all" ? "default" : "outline"}
                      onClick={() => setFilter("all")}
                    >
                      All
                    </Button>
                    <Button
                      variant={filter === "paid" ? "default" : "outline"}
                      onClick={() => setFilter("paid")}
                    >
                      Paid
                    </Button>
                    <Button
                      variant={filter === "pending" ? "default" : "outline"}
                      onClick={() => setFilter("pending")}
                    >
                      Pending
                    </Button>
                    <Button
                      variant={filter === "overdue" ? "default" : "outline"}
                      onClick={() => setFilter("overdue")}
                    >
                      Overdue
                    </Button>
                  </div>

                  {/* Invoice List */}
                  <div className="space-y-4">
                    {isLoading ? (
                      Array.from({ length: 5 }).map((_, i) => (
                        <Card key={i}>
                          <CardContent className="p-4">
                            <Skeleton className="h-4 w-full mb-2" />
                            <Skeleton className="h-3 w-3/4 mb-2" />
                            <Skeleton className="h-3 w-1/2" />
                          </CardContent>
                        </Card>
                      ))
                    ) : (
                      filteredInvoices.map((invoice) => (
                        <Card key={invoice.id}>
                          <CardContent className="p-4">
                            <div className="flex items-center justify-between">
                              <div className="flex-1">
                                <div className="flex items-center gap-3 mb-2">
                                  <FileText className="h-5 w-5 text-primary" />
                                  <h3 className="font-semibold">{invoice.id}</h3>
                                  <Badge className={getStatusColor(invoice.status)}>
                                    {getStatusIcon(invoice.status)}
                                    <span className="ml-1">{invoice.status}</span>
                                  </Badge>
                                </div>
                                <p className="text-gray-700 mb-1">{invoice.client}</p>
                                <p className="text-sm text-gray-500 mb-2">{invoice.description}</p>
                                <div className="flex items-center gap-4 text-sm text-gray-500">
                                  <span>Amount: {formatCurrency(invoice.amount)}</span>
                                  <span>Due: {invoice.dueDate}</span>
                                  <span>Created: {invoice.createdDate}</span>
                                </div>
                              </div>
                              <div className="flex gap-2">
                                <Button variant="outline" size="sm">
                                  <Eye className="h-4 w-4" />
                                </Button>
                                <Button variant="outline" size="sm">
                                  <Download className="h-4 w-4" />
                                </Button>
                                {invoice.status === "pending" && (
                                  <Button variant="outline" size="sm">
                                    <Send className="h-4 w-4" />
                                  </Button>
                                )}
                              </div>
                            </div>
                          </CardContent>
                        </Card>
                      ))
                    )}
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
