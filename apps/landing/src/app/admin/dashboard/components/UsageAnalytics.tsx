'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { 
  BarChart3, 
  TrendingUp, 
  TrendingDown,
  Users,
  Activity,
  FileText,
  Zap,
  Database,
  RefreshCw,
  Download,
  Calendar,
  Target
} from "lucide-react"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell } from 'recharts'
import { adminService, type SystemAnalytics, type UsageTrends } from '@/services/adminService'

interface UsageAnalyticsProps {
  systemAnalytics: SystemAnalytics | null
}

export function UsageAnalytics({ systemAnalytics }: UsageAnalyticsProps) {
  const [selectedResource, setSelectedResource] = useState<string>('transactions')
  const [periodDays, setPeriodDays] = useState<number>(30)
  const [usageTrends, setUsageTrends] = useState<UsageTrends | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (selectedResource) {
      fetchUsageTrends()
    }
  }, [selectedResource, periodDays])

  const fetchUsageTrends = async () => {
    try {
      setLoading(true)
      const trends = await adminService.getUsageTrends(selectedResource, periodDays)
      setUsageTrends(trends)
    } catch (error) {
      console.error('Failed to fetch usage trends:', error)
    } finally {
      setLoading(false)
    }
  }

  const getResourceIcon = (resourceType: string) => {
    switch (resourceType) {
      case 'transactions':
        return <Database className="h-4 w-4" />
      case 'ai_runs':
        return <Zap className="h-4 w-4" />
      case 'reports':
        return <FileText className="h-4 w-4" />
      case 'api_calls':
        return <Activity className="h-4 w-4" />
      default:
        return <BarChart3 className="h-4 w-4" />
    }
  }

  const getResourceColor = (resourceType: string) => {
    switch (resourceType) {
      case 'transactions':
        return '#3b82f6'
      case 'ai_runs':
        return '#8b5cf6'
      case 'reports':
        return '#10b981'
      case 'api_calls':
        return '#f59e0b'
      default:
        return '#6b7280'
    }
  }

  // Mock data for charts
  const usageByTenantData = [
    { tenant: 'Tenant A', transactions: 12000, ai_runs: 850, reports: 320 },
    { tenant: 'Tenant B', transactions: 9800, ai_runs: 720, reports: 280 },
    { tenant: 'Tenant C', transactions: 8500, ai_runs: 650, reports: 240 },
    { tenant: 'Tenant D', transactions: 7200, ai_runs: 580, reports: 200 },
    { tenant: 'Tenant E', transactions: 6500, ai_runs: 520, reports: 180 },
  ]

  const planDistributionData = [
    { name: 'Basic', value: 45, color: '#3b82f6' },
    { name: 'Pro', value: 35, color: '#8b5cf6' },
    { name: 'Enterprise', value: 20, color: '#f59e0b' },
  ]

  const reconciliationStats = [
    { metric: 'Total Transactions', value: '1,250,000', change: '+15%', trend: 'up' },
    { metric: 'Reconciled', value: '1,180,000', change: '+12%', trend: 'up' },
    { metric: 'Unreconciled', value: '70,000', change: '-5%', trend: 'down' },
    { metric: 'Reconciliation Rate', value: '94.4%', change: '+2.1%', trend: 'up' },
  ]

  const complianceStats = [
    { metric: 'Compliance Checks', value: '85,000', change: '+18%', trend: 'up' },
    { metric: 'Passed', value: '82,000', change: '+16%', trend: 'up' },
    { metric: 'Failed', value: '3,000', change: '-12%', trend: 'down' },
    { metric: 'Compliance Rate', value: '96.5%', change: '+3.2%', trend: 'up' },
  ]

  return (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {systemAnalytics?.total_usage.map((usage) => (
          <Card key={usage.resource_type}>
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-600 capitalize">
                    {usage.resource_type.replace('_', ' ')}
                  </p>
                  <p className="text-2xl font-bold text-gray-900">
                    {usage.total_count?.toLocaleString()}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {usage.tenant_count} tenants
                  </p>
                </div>
                <div className="text-blue-600">
                  {getResourceIcon(usage.resource_type)}
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Reconciliation Analytics */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Target className="h-5 w-5" />
            <span>Reconciliation Analytics</span>
          </CardTitle>
          <CardDescription>Transaction reconciliation performance metrics</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
            {reconciliationStats.map((stat, index) => (
              <div key={index} className="text-center p-4 border rounded-lg">
                <p className="text-sm font-medium text-gray-600">{stat.metric}</p>
                <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
                <div className="flex items-center justify-center mt-1">
                  {stat.trend === 'up' ? (
                    <TrendingUp className="h-3 w-3 text-green-600 mr-1" />
                  ) : (
                    <TrendingDown className="h-3 w-3 text-red-600 mr-1" />
                  )}
                  <span className={`text-xs ${stat.trend === 'up' ? 'text-green-600' : 'text-red-600'}`}>
                    {stat.change}
                  </span>
                </div>
              </div>
            ))}
          </div>

          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={usageByTenantData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="tenant" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="transactions" fill="#3b82f6" name="Transactions" />
                <Bar dataKey="ai_runs" fill="#8b5cf6" name="AI Runs" />
                <Bar dataKey="reports" fill="#10b981" name="Reports" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>

      {/* Compliance Analytics */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <FileText className="h-5 w-5" />
            <span>Compliance Analytics</span>
          </CardTitle>
          <CardDescription>Compliance check performance and trends</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
            {complianceStats.map((stat, index) => (
              <div key={index} className="text-center p-4 border rounded-lg">
                <p className="text-sm font-medium text-gray-600">{stat.metric}</p>
                <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
                <div className="flex items-center justify-center mt-1">
                  {stat.trend === 'up' ? (
                    <TrendingUp className="h-3 w-3 text-green-600 mr-1" />
                  ) : (
                    <TrendingDown className="h-3 w-3 text-red-600 mr-1" />
                  )}
                  <span className={`text-xs ${stat.trend === 'up' ? 'text-green-600' : 'text-red-600'}`}>
                    {stat.change}
                  </span>
                </div>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div>
              <h4 className="font-semibold mb-4">Plan Distribution</h4>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={planDistributionData}
                      cx="50%"
                      cy="50%"
                      outerRadius={80}
                      dataKey="value"
                      label={({ name, value }) => `${name}: ${value}%`}
                    >
                      {planDistributionData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div>
              <h4 className="font-semibold mb-4">Top Performing Tenants</h4>
              <div className="space-y-3">
                {usageByTenantData.map((tenant, index) => (
                  <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                    <div>
                      <p className="font-medium">{tenant.tenant}</p>
                      <p className="text-sm text-muted-foreground">
                        {tenant.transactions.toLocaleString()} transactions
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="font-bold text-green-600">
                        {((tenant.ai_runs / tenant.transactions) * 100).toFixed(1)}%
                      </p>
                      <p className="text-xs text-muted-foreground">AI efficiency</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Usage Trends */}
      <Card>
        <CardHeader>
          <div className="flex justify-between items-center">
            <div>
              <CardTitle className="flex items-center space-x-2">
                <TrendingUp className="h-5 w-5" />
                <span>Usage Trends</span>
              </CardTitle>
              <CardDescription>Track usage patterns over time</CardDescription>
            </div>
            <div className="flex gap-2">
              <Select value={selectedResource} onValueChange={setSelectedResource}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="transactions">Transactions</SelectItem>
                  <SelectItem value="ai_runs">AI Runs</SelectItem>
                  <SelectItem value="reports">Reports</SelectItem>
                  <SelectItem value="api_calls">API Calls</SelectItem>
                </SelectContent>
              </Select>

              <Select value={periodDays.toString()} onValueChange={(value) => setPeriodDays(parseInt(value))}>
                <SelectTrigger className="w-32">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="7">7 days</SelectItem>
                  <SelectItem value="30">30 days</SelectItem>
                  <SelectItem value="90">90 days</SelectItem>
                </SelectContent>
              </Select>

              <Button variant="outline" size="sm" onClick={fetchUsageTrends}>
                <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {usageTrends ? (
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={usageTrends.trends}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis 
                    dataKey="date" 
                    tickFormatter={(value) => new Date(value).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                  />
                  <YAxis />
                  <Tooltip 
                    labelFormatter={(value) => new Date(value).toLocaleDateString()}
                    formatter={(value) => [value.toLocaleString(), 'Count']}
                  />
                  <Line 
                    type="monotone" 
                    dataKey="count" 
                    stroke={getResourceColor(selectedResource)} 
                    strokeWidth={3}
                    dot={{ fill: getResourceColor(selectedResource), strokeWidth: 2, r: 4 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="flex items-center justify-center h-80">
              <div className="text-center">
                <Activity className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                <p className="text-muted-foreground">Loading usage trends...</p>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
