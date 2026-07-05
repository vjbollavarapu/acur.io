'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Progress } from "@/components/ui/progress"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { 
  TrendingUp, 
  TrendingDown, 
  Users, 
  DollarSign, 
  Calendar,
  Download,
  RefreshCw,
  Building2,
  CreditCard,
  FileText,
  BarChart3,
  Target,
  Clock,
  CheckCircle,
  AlertTriangle
} from "lucide-react"
import { partnerService, type PartnerDashboardStats, type FirmOnboardingStats } from '@/services/partnerService'

export default function PartnerDashboard() {
  const [dashboardStats, setDashboardStats] = useState<PartnerDashboardStats | null>(null)
  const [firmStats, setFirmStats] = useState<FirmOnboardingStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      setLoading(true)
      setError(null)
      
      const [statsData, firmData] = await Promise.all([
        partnerService.getDashboardStats(),
        partnerService.getFirmOnboardingStats()
      ])
      
      setDashboardStats(statsData)
      setFirmStats(firmData)
    } catch (err) {
      setError('Failed to load dashboard data')
      console.error('Dashboard data fetch error:', err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading partner dashboard...</p>
        </div>
      </div>
    )
  }

  if (error || !dashboardStats || !firmStats) {
    return (
      <Alert className="m-4">
        <AlertTriangle className="h-4 w-4" />
        <AlertTitle>Error</AlertTitle>
        <AlertDescription>{error || 'Failed to load dashboard data'}</AlertDescription>
      </Alert>
    )
  }

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Partner Dashboard</h1>
          <p className="text-muted-foreground">
            Welcome back, {dashboardStats.partner_name} ({dashboardStats.partner_code})
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={fetchDashboardData}>
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </Button>
          <Button>
            <Download className="h-4 w-4 mr-2" />
            Export Report
          </Button>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Firms Onboarded</CardTitle>
            <Building2 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{firmStats.total_firms}</div>
            <p className="text-xs text-muted-foreground">
              <span className="text-green-600">+{firmStats.firms_this_month}</span> this month
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Subscriptions</CardTitle>
            <CreditCard className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{dashboardStats.active_subscriptions}</div>
            <p className="text-xs text-muted-foreground">
              {dashboardStats.total_subscriptions} total subscriptions
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Commission Earned (Monthly)</CardTitle>
            <DollarSign className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">${dashboardStats.current_month_earnings.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">
              {dashboardStats.commission_rate}% commission rate
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Commission Earned (YTD)</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">${dashboardStats.ytd_earnings.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">
              ${dashboardStats.total_earnings.toLocaleString()} all-time
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Main Dashboard Content */}
      <Tabs defaultValue="overview" className="space-y-4">
        <TabsList>
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="firms">Firm Management</TabsTrigger>
          <TabsTrigger value="commissions">Commission Tracking</TabsTrigger>
          <TabsTrigger value="performance">Performance Analytics</TabsTrigger>
        </TabsList>

        <TabsContent value="overview" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Revenue Overview */}
            <Card>
              <CardHeader>
                <CardTitle>Revenue Overview</CardTitle>
                <CardDescription>Monthly and yearly revenue breakdown</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Calendar className="h-5 w-5 text-blue-600" />
                    <span>Current Month Revenue</span>
                  </div>
                  <div className="text-right">
                    <div className="font-semibold">${dashboardStats.current_month_revenue.toLocaleString()}</div>
                    <div className="text-sm text-muted-foreground">
                      {dashboardStats.current_month_subscriptions} subscriptions
                    </div>
                  </div>
                </div>
                
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <BarChart3 className="h-5 w-5 text-green-600" />
                    <span>Year-to-Date Revenue</span>
                  </div>
                  <div className="text-right">
                    <div className="font-semibold">${dashboardStats.ytd_revenue.toLocaleString()}</div>
                    <div className="text-sm text-muted-foreground">
                      {dashboardStats.ytd_subscriptions} subscriptions
                    </div>
                  </div>
                </div>
                
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Target className="h-5 w-5 text-purple-600" />
                    <span>All-Time Revenue</span>
                  </div>
                  <div className="text-right">
                    <div className="font-semibold">${dashboardStats.total_revenue.toLocaleString()}</div>
                    <div className="text-sm text-muted-foreground">
                      {dashboardStats.total_subscriptions} subscriptions
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Commission Summary */}
            <Card>
              <CardHeader>
                <CardTitle>Commission Summary</CardTitle>
                <CardDescription>Commission earnings and pending amounts</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <CheckCircle className="h-5 w-5 text-green-600" />
                    <span>Paid Commissions</span>
                  </div>
                  <div className="text-right">
                    <div className="font-semibold">
                      ${(dashboardStats.total_earnings - dashboardStats.pending_commissions).toLocaleString()}
                    </div>
                    <div className="text-sm text-muted-foreground">
                      {dashboardStats.total_subscriptions - dashboardStats.active_subscriptions} completed
                    </div>
                  </div>
                </div>
                
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Clock className="h-5 w-5 text-yellow-600" />
                    <span>Pending Commissions</span>
                  </div>
                  <div className="text-right">
                    <div className="font-semibold">${dashboardStats.pending_commissions.toLocaleString()}</div>
                    <div className="text-sm text-muted-foreground">
                      {dashboardStats.active_subscriptions} active subscriptions
                    </div>
                  </div>
                </div>
                
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Calendar className="h-5 w-5 text-blue-600" />
                    <span>Next Payment</span>
                  </div>
                  <div className="text-right">
                    <div className="font-semibold">
                      {dashboardStats.next_payment_date ? new Date(dashboardStats.next_payment_date).toLocaleDateString() : 'TBD'}
                    </div>
                    <div className="text-sm text-muted-foreground">
                      Estimated payment date
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Recent Activity */}
          <Card>
            <CardHeader>
              <CardTitle>Recent Firm Onboarding</CardTitle>
              <CardDescription>Latest firms that joined your partner network</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {firmStats.recent_firms.map((firm) => (
                  <div key={firm.id} className="flex items-center justify-between p-3 border rounded-lg">
                    <div className="flex items-center space-x-3">
                      <Building2 className="h-5 w-5 text-muted-foreground" />
                      <div>
                        <p className="font-medium">{firm.name}</p>
                        <p className="text-sm text-muted-foreground">
                          {firm.subscription_plan} • Joined {new Date(firm.created_at).toLocaleDateString()}
                        </p>
                      </div>
                    </div>
                    <Badge variant={firm.status === 'active' ? 'default' : 'secondary'}>
                      {firm.status}
                    </Badge>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="firms" className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Total Firms</CardTitle>
                <CardDescription>All firms in your network</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">{firmStats.total_firms}</div>
                <p className="text-sm text-muted-foreground">
                  <span className="text-green-600">+{firmStats.firms_this_year}</span> this year
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Active Firms</CardTitle>
                <CardDescription>Currently active subscriptions</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold text-green-600">{firmStats.active_firms}</div>
                <p className="text-sm text-muted-foreground">
                  {((firmStats.active_firms / firmStats.total_firms) * 100).toFixed(1)}% of total
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Average per Month</CardTitle>
                <CardDescription>New firms joining monthly</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">{firmStats.average_firms_per_month}</div>
                <p className="text-sm text-muted-foreground">
                  <span className="text-green-600">+{firmStats.firms_this_month}</span> this month
                </p>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Firm Status Overview</CardTitle>
              <CardDescription>Distribution of firms by status</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span>Active Firms</span>
                  <div className="flex items-center space-x-2">
                    <Progress value={(firmStats.active_firms / firmStats.total_firms) * 100} className="w-32" />
                    <span className="text-sm font-medium">{firmStats.active_firms}</span>
                  </div>
                </div>
                <div className="flex items-center justify-between">
                  <span>Inactive Firms</span>
                  <div className="flex items-center space-x-2">
                    <Progress value={(firmStats.inactive_firms / firmStats.total_firms) * 100} className="w-32" />
                    <span className="text-sm font-medium">{firmStats.inactive_firms}</span>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="commissions" className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Commission Performance</CardTitle>
                <CardDescription>Your commission earning metrics</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <span>Average Commission per Subscription</span>
                  <span className="font-semibold">${dashboardStats.average_commission_per_subscription.toFixed(2)}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Commission Rate</span>
                  <span className="font-semibold">{dashboardStats.commission_rate}%</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Total Commissions Earned</span>
                  <span className="font-semibold">${dashboardStats.total_earnings.toLocaleString()}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Pending Commissions</span>
                  <span className="font-semibold text-yellow-600">${dashboardStats.pending_commissions.toLocaleString()}</span>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Quick Actions</CardTitle>
                <CardDescription>Common partner tasks</CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                <Button className="w-full justify-start">
                  <FileText className="h-4 w-4 mr-2" />
                  Generate Commission Report
                </Button>
                <Button variant="outline" className="w-full justify-start">
                  <Download className="h-4 w-4 mr-2" />
                  Export Subscriptions
                </Button>
                <Button variant="outline" className="w-full justify-start">
                  <BarChart3 className="h-4 w-4 mr-2" />
                  View Analytics
                </Button>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="performance" className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Performance Metrics</CardTitle>
                <CardDescription>Key performance indicators</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <span>Firm Retention Rate</span>
                  <span className="font-semibold text-green-600">
                    {((firmStats.active_firms / firmStats.total_firms) * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Monthly Growth Rate</span>
                  <span className="font-semibold text-green-600">
                    +{((firmStats.firms_this_month / firmStats.total_firms) * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Average Revenue per Firm</span>
                  <span className="font-semibold">
                    ${(dashboardStats.total_revenue / firmStats.total_firms).toFixed(2)}
                  </span>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Growth Trends</CardTitle>
                <CardDescription>Monthly and yearly growth patterns</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <span>Firms This Month</span>
                  <span className="font-semibold text-green-600">+{firmStats.firms_this_month}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Firms This Year</span>
                  <span className="font-semibold text-green-600">+{firmStats.firms_this_year}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Average Monthly Growth</span>
                  <span className="font-semibold">{firmStats.average_firms_per_month}</span>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  )
}
