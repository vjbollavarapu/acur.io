'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { 
  DollarSign, 
  TrendingUp, 
  TrendingDown,
  CreditCard,
  Receipt,
  Calendar,
  Users,
  Download,
  Eye,
  RefreshCw,
  AlertTriangle,
  CheckCircle,
  Clock,
  BarChart3,
  PieChart
} from "lucide-react"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, PieChart as RechartsPieChart, Pie, Cell } from 'recharts'
import { adminService, type DashboardStats, type BillingTransaction } from '@/services/adminService'

interface BillingOverviewProps {
  dashboardStats: DashboardStats
}

export function BillingOverview({ dashboardStats }: BillingOverviewProps) {
  const [billingTransactions, setBillingTransactions] = useState<BillingTransaction[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchBillingData()
  }, [])

  const fetchBillingData = async () => {
    try {
      setLoading(true)
      const transactions = await adminService.getBillingTransactions()
      setBillingTransactions(transactions)
    } catch (error) {
      console.error('Failed to fetch billing data:', error)
    } finally {
      setLoading(false)
    }
  }

  // Mock revenue data for charts
  const revenueData = [
    { month: 'Jan', revenue: 42000, subscriptions: 45 },
    { month: 'Feb', revenue: 45000, subscriptions: 48 },
    { month: 'Mar', revenue: 48000, subscriptions: 52 },
    { month: 'Apr', revenue: 52000, subscriptions: 58 },
    { month: 'May', revenue: 55000, subscriptions: 62 },
    { month: 'Jun', revenue: 58000, subscriptions: 68 },
    { month: 'Jul', revenue: 62000, subscriptions: 72 },
    { month: 'Aug', revenue: 58000, subscriptions: 68 },
    { month: 'Sep', revenue: 55000, subscriptions: 65 },
    { month: 'Oct', revenue: 52000, subscriptions: 62 },
    { month: 'Nov', revenue: 48000, subscriptions: 58 },
    { month: 'Dec', revenue: 45000, subscriptions: 55 },
  ]

  const planRevenueData = [
    { name: 'Basic Plan', value: 45, revenue: 135000, color: '#3b82f6' },
    { name: 'Pro Plan', value: 35, revenue: 315000, color: '#8b5cf6' },
    { name: 'Enterprise Plan', value: 20, revenue: 600000, color: '#f59e0b' },
  ]

  const paymentMethodsData = [
    { name: 'Credit Card', value: 75, color: '#10b981' },
    { name: 'Bank Transfer', value: 15, color: '#3b82f6' },
    { name: 'PayPal', value: 10, color: '#f59e0b' },
  ]

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'succeeded':
        return 'bg-green-100 text-green-800 border-green-200'
      case 'pending':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200'
      case 'failed':
        return 'bg-red-100 text-red-800 border-red-200'
      case 'refunded':
        return 'bg-blue-100 text-blue-800 border-blue-200'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200'
    }
  }

  const getTransactionTypeColor = (type: string) => {
    switch (type.toLowerCase()) {
      case 'subscription':
        return 'bg-purple-100 text-purple-800'
      case 'setup_fee':
        return 'bg-blue-100 text-blue-800'
      case 'usage':
        return 'bg-green-100 text-green-800'
      case 'refund':
        return 'bg-red-100 text-red-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  // Calculate billing metrics
  const totalTransactions = billingTransactions.length
  const successfulTransactions = billingTransactions.filter(t => t.status === 'succeeded').length
  const failedTransactions = billingTransactions.filter(t => t.status === 'failed').length
  const pendingTransactions = billingTransactions.filter(t => t.status === 'pending').length
  const totalRevenue = billingTransactions.filter(t => t.status === 'succeeded').reduce((sum, t) => sum + t.total_amount, 0)
  const averageTransactionValue = totalRevenue / successfulTransactions || 0

  return (
    <div className="space-y-6">
      {/* Billing Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Revenue</p>
                <p className="text-2xl font-bold text-gray-900">${dashboardStats.total_revenue.toLocaleString()}</p>
                <p className="text-xs text-muted-foreground">
                  ${dashboardStats.monthly_revenue.toLocaleString()} this month
                </p>
              </div>
              <DollarSign className="h-8 w-8 text-green-600" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Successful Payments</p>
                <p className="text-2xl font-bold text-green-600">{successfulTransactions}</p>
                <p className="text-xs text-muted-foreground">
                  {totalTransactions > 0 ? ((successfulTransactions / totalTransactions) * 100).toFixed(1) : 0}% success rate
                </p>
              </div>
              <CheckCircle className="h-8 w-8 text-green-600" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Failed Payments</p>
                <p className="text-2xl font-bold text-red-600">{failedTransactions}</p>
                <p className="text-xs text-muted-foreground">
                  {pendingTransactions} pending
                </p>
              </div>
              <AlertTriangle className="h-8 w-8 text-red-600" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Avg Transaction</p>
                <p className="text-2xl font-bold text-blue-600">${averageTransactionValue.toFixed(0)}</p>
                <p className="text-xs text-muted-foreground">
                  Per successful payment
                </p>
              </div>
              <CreditCard className="h-8 w-8 text-blue-600" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Revenue Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <BarChart3 className="h-5 w-5" />
              <span>Monthly Revenue</span>
            </CardTitle>
            <CardDescription>Revenue and subscription trends</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={revenueData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <Tooltip 
                    formatter={(value, name) => [
                      name === 'revenue' ? `$${value.toLocaleString()}` : value,
                      name === 'revenue' ? 'Revenue' : 'Subscriptions'
                    ]}
                  />
                  <Line 
                    type="monotone" 
                    dataKey="revenue" 
                    stroke="#10b981" 
                    strokeWidth={3}
                    name="Revenue"
                  />
                  <Line 
                    type="monotone" 
                    dataKey="subscriptions" 
                    stroke="#3b82f6" 
                    strokeWidth={3}
                    name="Subscriptions"
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <PieChart className="h-5 w-5" />
              <span>Revenue by Plan</span>
            </CardTitle>
            <CardDescription>Revenue distribution across subscription plans</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <RechartsPieChart>
                  <Pie
                    data={planRevenueData}
                    cx="50%"
                    cy="50%"
                    outerRadius={80}
                    dataKey="revenue"
                    label={({ name, revenue }) => `${name}: $${revenue.toLocaleString()}`}
                  >
                    {planRevenueData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value) => `$${value.toLocaleString()}`} />
                </RechartsPieChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Payment Methods and Recent Transactions */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <CreditCard className="h-5 w-5" />
              <span>Payment Methods</span>
            </CardTitle>
            <CardDescription>Payment method distribution</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {paymentMethodsData.map((method, index) => (
                <div key={index} className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <div 
                      className="w-4 h-4 rounded-full" 
                      style={{ backgroundColor: method.color }}
                    ></div>
                    <span className="font-medium">{method.name}</span>
                  </div>
                  <div className="flex items-center space-x-3">
                    <Progress value={method.value} className="w-20 h-2" />
                    <span className="text-sm font-medium">{method.value}%</span>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <div className="flex justify-between items-center">
              <div>
                <CardTitle className="flex items-center space-x-2">
                  <Receipt className="h-5 w-5" />
                  <span>Recent Transactions</span>
                </CardTitle>
                <CardDescription>Latest billing transactions</CardDescription>
              </div>
              <Button variant="outline" size="sm" onClick={fetchBillingData}>
                <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
              </Button>
            </div>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {billingTransactions.slice(0, 5).map((transaction) => (
                <div key={transaction.id} className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex-1">
                    <div className="flex items-center space-x-2 mb-1">
                      <p className="font-medium">{transaction.tenant_name}</p>
                      <Badge className={getTransactionTypeColor(transaction.transaction_type)}>
                        {transaction.transaction_type.toUpperCase()}
                      </Badge>
                      <Badge className={getStatusColor(transaction.status)}>
                        {transaction.status.toUpperCase()}
                      </Badge>
                    </div>
                    <p className="text-sm text-muted-foreground">{transaction.description}</p>
                    <p className="text-xs text-muted-foreground">
                      {new Date(transaction.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="font-bold">${transaction.total_amount.toFixed(2)}</p>
                    <Button size="sm" variant="outline">
                      <Eye className="h-3 w-3" />
                    </Button>
                  </div>
                </div>
              ))}
              
              {billingTransactions.length === 0 && (
                <div className="text-center py-8">
                  <Receipt className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <p className="text-muted-foreground">No transactions found</p>
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Billing Insights */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <TrendingUp className="h-5 w-5" />
            <span>Billing Insights</span>
          </CardTitle>
          <CardDescription>Key billing metrics and trends</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="text-center p-4 border rounded-lg">
              <div className="text-2xl font-bold text-green-600 mb-2">
                {totalTransactions > 0 ? ((successfulTransactions / totalTransactions) * 100).toFixed(1) : 0}%
              </div>
              <p className="text-sm font-medium">Payment Success Rate</p>
              <p className="text-xs text-muted-foreground mt-1">
                {successfulTransactions} of {totalTransactions} payments
              </p>
            </div>

            <div className="text-center p-4 border rounded-lg">
              <div className="text-2xl font-bold text-blue-600 mb-2">
                ${dashboardStats.monthly_revenue.toLocaleString()}
              </div>
              <p className="text-sm font-medium">Monthly Recurring Revenue</p>
              <p className="text-xs text-muted-foreground mt-1">
                +12% from last month
              </p>
            </div>

            <div className="text-center p-4 border rounded-lg">
              <div className="text-2xl font-bold text-purple-600 mb-2">
                {dashboardStats.active_subscriptions}
              </div>
              <p className="text-sm font-medium">Active Subscriptions</p>
              <p className="text-xs text-muted-foreground mt-1">
                {dashboardStats.total_tenants} total tenants
              </p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
