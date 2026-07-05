'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { 
  Activity, 
  AlertTriangle,
  CheckCircle,
  Clock,
  Server,
  Database,
  Cpu,
  HardDrive,
  Network,
  Zap,
  Users,
  RefreshCw,
  TrendingUp,
  TrendingDown,
  Eye,
  Settings
} from "lucide-react"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area } from 'recharts'
import { type DashboardStats } from '@/services/adminService'

interface SystemMonitoringProps {
  dashboardStats: DashboardStats
}

export function SystemMonitoring({ dashboardStats }: SystemMonitoringProps) {
  const [realTimeData, setRealTimeData] = useState<any[]>([])
  const [isRealTime, setIsRealTime] = useState(false)

  useEffect(() => {
    // Generate mock real-time data
    const generateData = () => {
      const now = new Date()
      const data = []
      for (let i = 59; i >= 0; i--) {
        const time = new Date(now.getTime() - i * 60000) // Every minute
        data.push({
          time: time.toISOString(),
          timestamp: time.getMinutes(),
          cpu: Math.random() * 100,
          memory: Math.random() * 100,
          disk: Math.random() * 100,
          api_calls: Math.floor(Math.random() * 1000) + 100,
          error_rate: Math.random() * 5,
          response_time: Math.random() * 2 + 0.1,
          active_users: Math.floor(Math.random() * 1000) + 500
        })
      }
      setRealTimeData(data)
    }

    generateData()

    let interval: NodeJS.Timeout
    if (isRealTime) {
      interval = setInterval(() => {
        const now = new Date()
        setRealTimeData(prev => {
          const newData = [...prev.slice(1)] // Remove first item
          newData.push({
            time: now.toISOString(),
            timestamp: now.getMinutes(),
            cpu: Math.random() * 100,
            memory: Math.random() * 100,
            disk: Math.random() * 100,
            api_calls: Math.floor(Math.random() * 1000) + 100,
            error_rate: Math.random() * 5,
            response_time: Math.random() * 2 + 0.1,
            active_users: Math.floor(Math.random() * 1000) + 500
          })
          return newData
        })
      }, 60000) // Update every minute
    }

    return () => {
      if (interval) clearInterval(interval)
    }
  }, [isRealTime])

  const getHealthStatus = (value: number, thresholds: { warning: number; critical: number }) => {
    if (value >= thresholds.critical) return { status: 'critical', color: 'text-red-600', bg: 'bg-red-100' }
    if (value >= thresholds.warning) return { status: 'warning', color: 'text-yellow-600', bg: 'bg-yellow-100' }
    return { status: 'healthy', color: 'text-green-600', bg: 'bg-green-100' }
  }

  const getHealthIcon = (status: string) => {
    switch (status) {
      case 'critical':
        return <AlertTriangle className="h-4 w-4 text-red-600" />
      case 'warning':
        return <AlertTriangle className="h-4 w-4 text-yellow-600" />
      default:
        return <CheckCircle className="h-4 w-4 text-green-600" />
    }
  }

  // System metrics
  const systemMetrics = [
    {
      name: 'CPU Usage',
      value: 45.2,
      unit: '%',
      icon: <Cpu className="h-5 w-5" />,
      thresholds: { warning: 70, critical: 90 },
      trend: '+2.1%'
    },
    {
      name: 'Memory Usage',
      value: 62.8,
      unit: '%',
      icon: <Database className="h-5 w-5" />,
      thresholds: { warning: 80, critical: 95 },
      trend: '-1.3%'
    },
    {
      name: 'Disk Usage',
      value: 34.5,
      unit: '%',
      icon: <HardDrive className="h-5 w-5" />,
      thresholds: { warning: 85, critical: 95 },
      trend: '+0.8%'
    },
    {
      name: 'Network I/O',
      value: 28.3,
      unit: 'Mbps',
      icon: <Network className="h-5 w-5" />,
      thresholds: { warning: 80, critical: 95 },
      trend: '+5.2%'
    }
  ]

  // Application metrics
  const appMetrics = [
    {
      name: 'API Response Time',
      value: dashboardStats.avg_response_time,
      unit: 's',
      icon: <Zap className="h-5 w-5" />,
      thresholds: { warning: 1.0, critical: 2.0 },
      trend: '-0.1s'
    },
    {
      name: 'Error Rate',
      value: dashboardStats.error_rate * 100,
      unit: '%',
      icon: <AlertTriangle className="h-5 w-5" />,
      thresholds: { warning: 2, critical: 5 },
      trend: '-0.1%'
    },
    {
      name: 'Active Users',
      value: dashboardStats.active_users,
      unit: '',
      icon: <Users className="h-5 w-5" />,
      thresholds: { warning: 2000, critical: 3000 },
      trend: '+120'
    },
    {
      name: 'System Health',
      value: dashboardStats.system_health_score,
      unit: '%',
      icon: <Activity className="h-5 w-5" />,
      thresholds: { warning: 80, critical: 60 },
      trend: '+2.1%'
    }
  ]

  return (
    <div className="space-y-6">
      {/* System Health Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {systemMetrics.map((metric, index) => {
          const health = getHealthStatus(metric.value, metric.thresholds)
          return (
            <Card key={index}>
              <CardContent className="p-4">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    {metric.icon}
                    <span className="text-sm font-medium">{metric.name}</span>
                  </div>
                  {getHealthIcon(health.status)}
                </div>
                <div className="text-2xl font-bold mb-1">
                  {metric.value}{metric.unit}
                </div>
                <Progress value={metric.value} className="h-2 mb-2" />
                <div className="flex items-center justify-between text-xs">
                  <span className={`${health.color}`}>
                    {health.status.toUpperCase()}
                  </span>
                  <span className="text-muted-foreground">{metric.trend}</span>
                </div>
              </CardContent>
            </Card>
          )
        })}
      </div>

      {/* Application Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {appMetrics.map((metric, index) => {
          const health = getHealthStatus(metric.value, metric.thresholds)
          return (
            <Card key={index}>
              <CardContent className="p-4">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    {metric.icon}
                    <span className="text-sm font-medium">{metric.name}</span>
                  </div>
                  {getHealthIcon(health.status)}
                </div>
                <div className="text-2xl font-bold mb-1">
                  {metric.value.toLocaleString()}{metric.unit}
                </div>
                <Progress value={metric.value} className="h-2 mb-2" />
                <div className="flex items-center justify-between text-xs">
                  <span className={`${health.color}`}>
                    {health.status.toUpperCase()}
                  </span>
                  <span className="text-muted-foreground">{metric.trend}</span>
                </div>
              </CardContent>
            </Card>
          )
        })}
      </div>

      {/* Real-time Monitoring */}
      <Card>
        <CardHeader>
          <div className="flex justify-between items-center">
            <div>
              <CardTitle className="flex items-center space-x-2">
                <Activity className="h-5 w-5" />
                <span>Real-time System Monitoring</span>
              </CardTitle>
              <CardDescription>Live system performance metrics</CardDescription>
            </div>
            <div className="flex gap-2">
              <Button 
                variant={isRealTime ? "default" : "outline"} 
                size="sm"
                onClick={() => setIsRealTime(!isRealTime)}
              >
                <RefreshCw className={`h-4 w-4 mr-2 ${isRealTime ? 'animate-spin' : ''}`} />
                {isRealTime ? 'Live' : 'Start Live'}
              </Button>
              <Button variant="outline" size="sm">
                <Settings className="h-4 w-4 mr-2" />
                Settings
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* System Resources */}
            <div>
              <h4 className="font-semibold mb-4">System Resources</h4>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={realTimeData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis 
                      dataKey="timestamp" 
                      tickFormatter={(value) => `${value}m`}
                    />
                    <YAxis />
                    <Tooltip 
                      labelFormatter={(value) => `${value} minutes ago`}
                      formatter={(value, name) => [value, name]}
                    />
                    <Area 
                      type="monotone" 
                      dataKey="cpu" 
                      stackId="1" 
                      stroke="#ef4444" 
                      fill="#ef4444" 
                      fillOpacity={0.3}
                      name="CPU %"
                    />
                    <Area 
                      type="monotone" 
                      dataKey="memory" 
                      stackId="2" 
                      stroke="#3b82f6" 
                      fill="#3b82f6" 
                      fillOpacity={0.3}
                      name="Memory %"
                    />
                    <Area 
                      type="monotone" 
                      dataKey="disk" 
                      stackId="3" 
                      stroke="#10b981" 
                      fill="#10b981" 
                      fillOpacity={0.3}
                      name="Disk %"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Application Metrics */}
            <div>
              <h4 className="font-semibold mb-4">Application Metrics</h4>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={realTimeData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis 
                      dataKey="timestamp" 
                      tickFormatter={(value) => `${value}m`}
                    />
                    <YAxis />
                    <Tooltip 
                      labelFormatter={(value) => `${value} minutes ago`}
                      formatter={(value, name) => [value, name]}
                    />
                    <Line 
                      type="monotone" 
                      dataKey="api_calls" 
                      stroke="#8b5cf6" 
                      strokeWidth={2}
                      name="API Calls"
                    />
                    <Line 
                      type="monotone" 
                      dataKey="error_rate" 
                      stroke="#ef4444" 
                      strokeWidth={2}
                      name="Error Rate %"
                    />
                    <Line 
                      type="monotone" 
                      dataKey="response_time" 
                      stroke="#f59e0b" 
                      strokeWidth={2}
                      name="Response Time (s)"
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* System Status */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Server className="h-5 w-5" />
            <span>System Status</span>
          </CardTitle>
          <CardDescription>Current system status and alerts</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <div className="flex items-center space-x-3 p-4 border rounded-lg">
              <CheckCircle className="h-5 w-5 text-green-600" />
              <div>
                <p className="font-medium">Database</p>
                <p className="text-sm text-muted-foreground">Operational</p>
              </div>
            </div>

            <div className="flex items-center space-x-3 p-4 border rounded-lg">
              <CheckCircle className="h-5 w-5 text-green-600" />
              <div>
                <p className="font-medium">Redis Cache</p>
                <p className="text-sm text-muted-foreground">Operational</p>
              </div>
            </div>

            <div className="flex items-center space-x-3 p-4 border rounded-lg">
              <CheckCircle className="h-5 w-5 text-green-600" />
              <div>
                <p className="font-medium">Celery Workers</p>
                <p className="text-sm text-muted-foreground">Operational</p>
              </div>
            </div>

            <div className="flex items-center space-x-3 p-4 border rounded-lg">
              <CheckCircle className="h-5 w-5 text-green-600" />
              <div>
                <p className="font-medium">Stripe Integration</p>
                <p className="text-sm text-muted-foreground">Operational</p>
              </div>
            </div>

            <div className="flex items-center space-x-3 p-4 border rounded-lg">
              <AlertTriangle className="h-5 w-5 text-yellow-600" />
              <div>
                <p className="font-medium">Email Service</p>
                <p className="text-sm text-muted-foreground">Degraded</p>
              </div>
            </div>

            <div className="flex items-center space-x-3 p-4 border rounded-lg">
              <CheckCircle className="h-5 w-5 text-green-600" />
              <div>
                <p className="font-medium">File Storage</p>
                <p className="text-sm text-muted-foreground">Operational</p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Recent Alerts */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <AlertTriangle className="h-5 w-5" />
            <span>Recent Alerts</span>
          </CardTitle>
          <CardDescription>System alerts and notifications</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 border rounded-lg">
              <div className="flex items-center space-x-3">
                <AlertTriangle className="h-5 w-5 text-yellow-600" />
                <div>
                  <p className="font-medium">Email Service Degraded</p>
                  <p className="text-sm text-muted-foreground">Some emails are experiencing delays</p>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                <Badge variant="outline" className="bg-yellow-50 text-yellow-700 border-yellow-200">
                  Warning
                </Badge>
                <span className="text-sm text-muted-foreground">2 hours ago</span>
              </div>
            </div>

            <div className="flex items-center justify-between p-3 border rounded-lg">
              <div className="flex items-center space-x-3">
                <CheckCircle className="h-5 w-5 text-green-600" />
                <div>
                  <p className="font-medium">High CPU Usage Resolved</p>
                  <p className="text-sm text-muted-foreground">CPU usage returned to normal levels</p>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                <Badge variant="outline" className="bg-green-50 text-green-700 border-green-200">
                  Resolved
                </Badge>
                <span className="text-sm text-muted-foreground">4 hours ago</span>
              </div>
            </div>

            <div className="flex items-center justify-between p-3 border rounded-lg">
              <div className="flex items-center space-x-3">
                <CheckCircle className="h-5 w-5 text-green-600" />
                <div>
                  <p className="font-medium">Database Backup Completed</p>
                  <p className="text-sm text-muted-foreground">Daily backup completed successfully</p>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                <Badge variant="outline" className="bg-green-50 text-green-700 border-green-200">
                  Info
                </Badge>
                <span className="text-sm text-muted-foreground">6 hours ago</span>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
