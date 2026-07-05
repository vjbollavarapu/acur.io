'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { 
  CreditCard, 
  Download, 
  Calendar,
  DollarSign,
  TrendingUp,
  RefreshCw,
  FileText,
  CheckCircle,
  Clock,
  AlertTriangle,
  Building2,
  Filter
} from "lucide-react"
import { partnerService, type PartnerEarning } from '@/services/partnerService'

export default function PayoutHistory() {
  const [payouts, setPayouts] = useState<PartnerEarning[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [filter, setFilter] = useState<'all' | 'paid' | 'pending'>('all')

  useEffect(() => {
    fetchPayouts()
  }, [filter])

  const fetchPayouts = async () => {
    try {
      setLoading(true)
      setError(null)
      const response = await partnerService.getPayoutHistory()
      
      // Filter based on selected filter
      let filteredPayouts = response.results
      if (filter === 'paid') {
        filteredPayouts = response.results.filter(p => p.payment_status === 'paid')
      } else if (filter === 'pending') {
        filteredPayouts = response.results.filter(p => p.payment_status === 'pending')
      }
      
      setPayouts(filteredPayouts)
    } catch (err) {
      setError('Failed to load payout history')
      console.error('Payouts fetch error:', err)
    } finally {
      setLoading(false)
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'paid':
        return <CheckCircle className="h-4 w-4 text-green-600" />
      case 'pending':
        return <Clock className="h-4 w-4 text-yellow-600" />
      case 'cancelled':
        return <AlertTriangle className="h-4 w-4 text-red-600" />
      case 'refunded':
        return <AlertTriangle className="h-4 w-4 text-orange-600" />
      default:
        return <Clock className="h-4 w-4 text-gray-600" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'paid':
        return 'bg-green-100 text-green-800'
      case 'pending':
        return 'bg-yellow-100 text-yellow-800'
      case 'cancelled':
        return 'bg-red-100 text-red-800'
      case 'refunded':
        return 'bg-orange-100 text-orange-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const getPaymentMethodIcon = (method: string) => {
    switch (method.toLowerCase()) {
      case 'bank transfer':
        return <CreditCard className="h-4 w-4" />
      case 'paypal':
        return <CreditCard className="h-4 w-4" />
      case 'check':
        return <FileText className="h-4 w-4" />
      default:
        return <CreditCard className="h-4 w-4" />
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading payout history...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <Alert className="m-4">
        <AlertTriangle className="h-4 w-4" />
        <AlertTitle>Error</AlertTitle>
        <AlertDescription>{error}</AlertDescription>
      </Alert>
    )
  }

  // Calculate summary statistics
  const totalPaid = payouts.filter(p => p.payment_status === 'paid').reduce((sum, p) => sum + p.commission_amount, 0)
  const totalPending = payouts.filter(p => p.payment_status === 'pending').reduce((sum, p) => sum + p.commission_amount, 0)
  const totalPayouts = payouts.length
  const paidPayouts = payouts.filter(p => p.payment_status === 'paid').length

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Payout History</h1>
          <p className="text-muted-foreground">
            Track your commission payments and payout status
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={fetchPayouts}>
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </Button>
          <Button>
            <Download className="h-4 w-4 mr-2" />
            Export
          </Button>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Paid</CardTitle>
            <CheckCircle className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">${totalPaid.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">
              {paidPayouts} completed payments
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Pending</CardTitle>
            <Clock className="h-4 w-4 text-yellow-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-yellow-600">${totalPending.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">
              {payouts.filter(p => p.payment_status === 'pending').length} pending payments
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Payouts</CardTitle>
            <CreditCard className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{totalPayouts}</div>
            <p className="text-xs text-muted-foreground">
              All commission payments
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Success Rate</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {totalPayouts > 0 ? ((paidPayouts / totalPayouts) * 100).toFixed(1) : 0}%
            </div>
            <p className="text-xs text-muted-foreground">
              Payment completion rate
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Filter Tabs */}
      <Tabs value={filter} onValueChange={(value) => setFilter(value as 'all' | 'paid' | 'pending')} className="space-y-4">
        <div className="flex items-center justify-between">
          <TabsList>
            <TabsTrigger value="all">All Payouts</TabsTrigger>
            <TabsTrigger value="paid">Paid</TabsTrigger>
            <TabsTrigger value="pending">Pending</TabsTrigger>
          </TabsList>
          
          <div className="flex items-center space-x-2">
            <Filter className="h-4 w-4 text-muted-foreground" />
            <span className="text-sm text-muted-foreground">
              {payouts.length} payout{payouts.length !== 1 ? 's' : ''}
            </span>
          </div>
        </div>

        <TabsContent value={filter} className="space-y-4">
          {payouts.length === 0 ? (
            <Card>
              <CardContent className="text-center py-8">
                <CreditCard className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                <h3 className="text-lg font-semibold mb-2">No payouts found</h3>
                <p className="text-muted-foreground">
                  {filter === 'all' 
                    ? 'No commission payments have been recorded yet.'
                    : `No ${filter} payments found.`
                  }
                </p>
              </CardContent>
            </Card>
          ) : (
            <div className="space-y-4">
              {payouts.map((payout) => (
                <Card key={payout.id}>
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between mb-4">
                      <div className="flex items-center space-x-3">
                        {getStatusIcon(payout.payment_status)}
                        <div>
                          <h3 className="font-semibold">{payout.tenant_name}</h3>
                          <p className="text-sm text-muted-foreground">
                            {payout.subscription_plan} • {new Date(payout.earned_at).toLocaleDateString()}
                          </p>
                        </div>
                      </div>
                      <Badge className={getStatusColor(payout.payment_status)}>
                        {payout.payment_status.charAt(0).toUpperCase() + payout.payment_status.slice(1)}
                      </Badge>
                    </div>

                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                      <div className="text-center">
                        <div className="text-2xl font-bold">${payout.commission_amount.toLocaleString()}</div>
                        <div className="text-sm text-muted-foreground">Commission</div>
                      </div>
                      <div className="text-center">
                        <div className="text-2xl font-bold">${payout.base_amount.toLocaleString()}</div>
                        <div className="text-sm text-muted-foreground">Base Amount</div>
                      </div>
                      <div className="text-center">
                        <div className="text-2xl font-bold">{payout.commission_rate}%</div>
                        <div className="text-sm text-muted-foreground">Rate</div>
                      </div>
                      <div className="text-center">
                        <div className="text-2xl font-bold">
                          {payout.payment_status === 'paid' ? (
                            payout.payment_date ? new Date(payout.payment_date).toLocaleDateString() : 'N/A'
                          ) : (
                            'Pending'
                          )}
                        </div>
                        <div className="text-sm text-muted-foreground">Payment Date</div>
                      </div>
                    </div>

                    <div className="flex items-center justify-between pt-4 border-t">
                      <div className="flex items-center space-x-4 text-sm text-muted-foreground">
                        <div className="flex items-center space-x-1">
                          <Calendar className="h-4 w-4" />
                          <span>Earned: {new Date(payout.earned_at).toLocaleDateString()}</span>
                        </div>
                        {payout.payment_reference && (
                          <div className="flex items-center space-x-1">
                            <span>Ref: {payout.payment_reference}</span>
                          </div>
                        )}
                        {payout.payment_method && (
                          <div className="flex items-center space-x-1">
                            {getPaymentMethodIcon(payout.payment_method)}
                            <span>{payout.payment_method}</span>
                          </div>
                        )}
                      </div>
                      
                      <div className="flex items-center space-x-2">
                        <Button variant="outline" size="sm">
                          <FileText className="h-4 w-4 mr-2" />
                          Details
                        </Button>
                        {payout.payment_status === 'paid' && (
                          <Button variant="outline" size="sm">
                            <Download className="h-4 w-4 mr-2" />
                            Receipt
                          </Button>
                        )}
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </TabsContent>
      </Tabs>

      {/* Payment Information */}
      <Card>
        <CardHeader>
          <CardTitle>Payment Information</CardTitle>
          <CardDescription>
            Important details about commission payments
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-semibold mb-2">Payment Schedule</h4>
              <ul className="text-sm text-muted-foreground space-y-1">
                <li>• Commissions are calculated monthly</li>
                <li>• Payments are processed on the 15th of each month</li>
                <li>• Payment method: Bank Transfer (default)</li>
                <li>• Minimum payout threshold: $50</li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-2">Payment Methods</h4>
              <ul className="text-sm text-muted-foreground space-y-1">
                <li>• Bank Transfer (recommended)</li>
                <li>• PayPal (available on request)</li>
                <li>• Check (for amounts over $1000)</li>
                <li>• Wire Transfer (for international)</li>
              </ul>
            </div>
          </div>
          
          <Alert>
            <AlertTriangle className="h-4 w-4" />
            <AlertTitle>Payment Processing</AlertTitle>
            <AlertDescription>
              Commission payments typically take 2-3 business days to appear in your account after processing.
              If you haven't received a payment within 5 business days, please contact support.
            </AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    </div>
  )
}
