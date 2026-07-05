'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { 
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import AuthenticatedLayout from '@/components/authenticated-layout';
import { useAuth } from '@/lib/auth-context';
import { 
  BarChart3, 
  TrendingUp, 
  Users, 
  Activity,
  Download,
  RefreshCw,
  Settings,
  Eye,
  Filter,
  Search,
  AlertTriangle,
  CheckCircle,
  Clock,
  Zap,
  Database,
  Server,
  Globe,
  Smartphone,
  Monitor,
  Tablet
} from 'lucide-react';
import { 
  LineChart as RechartsLineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart as RechartsPieChart,
  Cell,
  Area,
  AreaChart,
  Pie
} from 'recharts';
import { tenantApiMethods } from '@/lib/api';

interface UsageStats {
  total_api_calls: number;
  total_reports_generated: number;
  total_data_processed: number;
  total_storage_used: number;
  active_users: number;
  active_integrations: number;
  average_usage_per_tenant: number;
}

interface TenantUsage {
  tenant_id: string;
  tenant_name: string;
  plan_name: string;
  current_usage: Record<string, any>;
  usage_percentage: number;
  overage_amount: number;
  last_activity: string;
}

interface SystemAnalytics {
  event_counts: Array<{
    analytics_type: string;
    count: number;
  }>;
  top_events: Array<{
    event_name: string;
    count: number;
  }>;
  user_activity: Array<{
    user__email: string;
    activity_count: number;
  }>;
  tenant_activity: Array<{
    tenant__name: string;
    activity_count: number;
  }>;
  hourly_distribution: Array<{
    hour: number;
    count: number;
  }>;
  total_events: number;
}

interface UsageTrend {
  date: string;
  api_calls: number;
  reports: number;
  users: number;
  data_processed: number;
}

export default function AnalyticsPage() {
  const router = useRouter();
  const { user } = useAuth();
  const [usageStats, setUsageStats] = useState<UsageStats | null>(null);
  const [tenantUsage, setTenantUsage] = useState<TenantUsage[]>([]);
  const [systemAnalytics, setSystemAnalytics] = useState<SystemAnalytics | null>(null);
  const [usageTrends, setUsageTrends] = useState<UsageTrend[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [dateRange, setDateRange] = useState('30');
  const [metricType, setMetricType] = useState('all');

  useEffect(() => {
    if (user?.role !== 'SuperAdmin') {
      router.push('/dashboard/main');
      return;
    }
    fetchAnalyticsData();
  }, [user, router, dateRange, metricType]);

  const fetchAnalyticsData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockUsageStats: UsageStats = {
        total_api_calls: 2500000,
        total_reports_generated: 1250,
        total_data_processed: 45.2,
        total_storage_used: 125.8,
        active_users: 450,
        active_integrations: 85,
        average_usage_per_tenant: 12500,
      };

      const mockTenantUsage: TenantUsage[] = [
        {
          tenant_id: '1',
          tenant_name: 'Acme Corporation',
          plan_name: 'Enterprise',
          current_usage: { api_calls: 45000, reports: 85, storage: 8.5, users: 25 },
          usage_percentage: 75,
          overage_amount: 0,
          last_activity: '2024-09-12T15:30:00Z',
        },
        {
          tenant_id: '2',
          tenant_name: 'TechStart Inc',
          plan_name: 'Professional',
          current_usage: { api_calls: 25000, reports: 45, storage: 4.2, users: 12 },
          usage_percentage: 95,
          overage_amount: 125.50,
          last_activity: '2024-09-12T14:15:00Z',
        },
        {
          tenant_id: '3',
          tenant_name: 'Global Finance',
          plan_name: 'Enterprise',
          current_usage: { api_calls: 65000, reports: 120, storage: 12.8, users: 35 },
          usage_percentage: 85,
          overage_amount: 0,
          last_activity: '2024-09-12T16:45:00Z',
        },
        {
          tenant_id: '4',
          tenant_name: 'Business Solutions',
          plan_name: 'Basic',
          current_usage: { api_calls: 15000, reports: 25, storage: 2.1, users: 8 },
          usage_percentage: 60,
          overage_amount: 0,
          last_activity: '2024-09-12T13:20:00Z',
        },
      ];

      const mockSystemAnalytics: SystemAnalytics = {
        event_counts: [
          { analytics_type: 'user_activity', count: 12500 },
          { analytics_type: 'api_usage', count: 8500 },
          { analytics_type: 'system_performance', count: 3200 },
          { analytics_type: 'error_logs', count: 150 },
          { analytics_type: 'security_events', count: 25 },
        ],
        top_events: [
          { event_name: 'user_login', count: 2500 },
          { event_name: 'api_call', count: 1800 },
          { event_name: 'report_generated', count: 1200 },
          { event_name: 'data_sync', count: 900 },
          { event_name: 'user_logout', count: 800 },
        ],
        user_activity: [
          { user__email: 'admin@acme.com', activity_count: 450 },
          { user__email: 'user@techstart.com', activity_count: 320 },
          { user__email: 'manager@global.com', activity_count: 280 },
          { user__email: 'analyst@business.com', activity_count: 200 },
        ],
        tenant_activity: [
          { tenant__name: 'Acme Corporation', activity_count: 2500 },
          { tenant__name: 'Global Finance', activity_count: 1800 },
          { tenant__name: 'TechStart Inc', activity_count: 1200 },
          { tenant__name: 'Business Solutions', activity_count: 800 },
        ],
        hourly_distribution: Array.from({ length: 24 }, (_, i) => ({
          hour: i,
          count: Math.floor(Math.random() * 100) + 10,
        })),
        total_events: 25000,
      };

      const mockUsageTrends: UsageTrend[] = [
        { date: '2024-09-06', api_calls: 45000, reports: 85, users: 120, data_processed: 8.5 },
        { date: '2024-09-07', api_calls: 52000, reports: 95, users: 125, data_processed: 9.2 },
        { date: '2024-09-08', api_calls: 48000, reports: 88, users: 118, data_processed: 8.8 },
        { date: '2024-09-09', api_calls: 55000, reports: 105, users: 130, data_processed: 10.1 },
        { date: '2024-09-10', api_calls: 58000, reports: 110, users: 135, data_processed: 10.5 },
        { date: '2024-09-11', api_calls: 62000, reports: 115, users: 140, data_processed: 11.2 },
        { date: '2024-09-12', api_calls: 65000, reports: 120, users: 145, data_processed: 11.8 },
      ];

      setUsageStats(mockUsageStats);
      setTenantUsage(mockTenantUsage);
      setSystemAnalytics(mockSystemAnalytics);
      setUsageTrends(mockUsageTrends);
    } catch (err: any) {
      setError('Failed to load analytics data');
    } finally {
      setIsLoading(false);
    }
  };

  const formatNumber = (num: number) => {
    if (num >= 1000000) {
      return (num / 1000000).toFixed(1) + 'M';
    } else if (num >= 1000) {
      return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
  };

  const formatBytes = (bytes: number) => {
    if (bytes >= 1024) {
      return (bytes / 1024).toFixed(1) + ' GB';
    }
    return bytes.toFixed(1) + ' MB';
  };

  const getUsageColor = (percentage: number) => {
    if (percentage >= 90) return 'text-red-600';
    if (percentage >= 75) return 'text-yellow-600';
    return 'text-green-600';
  };

  const getUsageBgColor = (percentage: number) => {
    if (percentage >= 90) return 'bg-red-100';
    if (percentage >= 75) return 'bg-yellow-100';
    return 'bg-green-100';
  };

  if (isLoading) {
    return (
      <AuthenticatedLayout>
        <div className="flex items-center justify-center min-h-96">
          <div className="text-center">
            <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading analytics data...</p>
          </div>
        </div>
      </AuthenticatedLayout>
    );
  }

  if (error) {
    return (
      <AuthenticatedLayout>
        <div className="flex items-center justify-center min-h-96">
          <Alert variant="destructive">
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        </div>
      </AuthenticatedLayout>
    );
  }

  return (
    <AuthenticatedLayout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">System Analytics</h1>
            <p className="text-gray-600">Comprehensive usage analytics and system performance metrics</p>
          </div>
          <div className="flex items-center space-x-4">
            <Select value={dateRange} onValueChange={setDateRange}>
              <SelectTrigger className="w-32">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="7">Last 7 days</SelectItem>
                <SelectItem value="30">Last 30 days</SelectItem>
                <SelectItem value="90">Last 90 days</SelectItem>
                <SelectItem value="365">Last year</SelectItem>
              </SelectContent>
            </Select>
            <Button variant="outline" onClick={fetchAnalyticsData}>
              <RefreshCw className="mr-2 h-4 w-4" />
              Refresh
            </Button>
            <Button>
              <Download className="mr-2 h-4 w-4" />
              Export
            </Button>
          </div>
        </div>

        {/* Key Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total API Calls</CardTitle>
              <BarChart3 className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatNumber(usageStats?.total_api_calls || 0)}</div>
              <p className="text-xs text-muted-foreground">
                +15% from last month
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Active Users</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{usageStats?.active_users || 0}</div>
              <p className="text-xs text-muted-foreground">
                {usageStats?.active_integrations || 0} active integrations
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Data Processed</CardTitle>
              <Database className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatBytes(usageStats?.total_data_processed || 0)}</div>
              <p className="text-xs text-muted-foreground">
                {usageStats?.total_reports_generated || 0} reports generated
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Storage Used</CardTitle>
              <Server className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatBytes(usageStats?.total_storage_used || 0)}</div>
              <p className="text-xs text-muted-foreground">
                Average: {formatNumber(usageStats?.average_usage_per_tenant || 0)} per tenant
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Usage Trends Chart */}
        <Card>
          <CardHeader>
            <CardTitle>Usage Trends</CardTitle>
            <CardDescription>Daily usage patterns and growth</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={usageTrends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Area 
                  type="monotone" 
                  dataKey="api_calls" 
                  stackId="1"
                  stroke="#3b82f6" 
                  fill="#3b82f6" 
                  fillOpacity={0.6}
                />
                <Area 
                  type="monotone" 
                  dataKey="reports" 
                  stackId="2"
                  stroke="#10b981" 
                  fill="#10b981" 
                  fillOpacity={0.6}
                />
                <Area 
                  type="monotone" 
                  dataKey="users" 
                  stackId="3"
                  stroke="#f59e0b" 
                  fill="#f59e0b" 
                  fillOpacity={0.6}
                />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Analytics Tabs */}
        <Tabs defaultValue="overview" className="space-y-4">
          <TabsList>
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="tenants">Tenant Usage</TabsTrigger>
            <TabsTrigger value="system">System Events</TabsTrigger>
            <TabsTrigger value="performance">Performance</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Event Distribution */}
              <Card>
                <CardHeader>
                  <CardTitle>Event Distribution</CardTitle>
                  <CardDescription>System events by type</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={200}>
                    <PieChart>
                      <Pie
                        data={systemAnalytics?.event_counts || []}
                        cx="50%"
                        cy="50%"
                        outerRadius={80}
                        dataKey="count"
                        label={({ analytics_type, count }) => `${analytics_type}: ${count}`}
                      >
                        {systemAnalytics?.event_counts?.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={`hsl(${index * 72}, 70%, 50%)`} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Hourly Activity */}
              <Card>
                <CardHeader>
                  <CardTitle>Hourly Activity</CardTitle>
                  <CardDescription>System activity throughout the day</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={200}>
                    <BarChart data={systemAnalytics?.hourly_distribution || []}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="hour" />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="count" fill="#3b82f6" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="tenants" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Tenant Usage Analytics</CardTitle>
                <CardDescription>Detailed usage metrics for each tenant</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {tenantUsage.map((tenant) => (
                    <div key={tenant.tenant_id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className="flex-shrink-0">
                          <div className="h-10 w-10 bg-blue-100 rounded-full flex items-center justify-center">
                            <Users className="h-5 w-5 text-blue-600" />
                          </div>
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900">{tenant.tenant_name}</h3>
                          <p className="text-sm text-gray-500">{tenant.plan_name} Plan</p>
                          <div className="flex items-center space-x-4 mt-1">
                            <span className="text-xs text-gray-500">
                              API Calls: {formatNumber(tenant.current_usage.api_calls)}
                            </span>
                            <span className="text-xs text-gray-500">
                              Reports: {tenant.current_usage.reports}
                            </span>
                            <span className="text-xs text-gray-500">
                              Users: {tenant.current_usage.users}
                            </span>
                            <span className="text-xs text-gray-500">
                              Storage: {formatBytes(tenant.current_usage.storage)}
                            </span>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Badge className={getUsageBgColor(tenant.usage_percentage)}>
                          {tenant.usage_percentage}% usage
                        </Badge>
                        {tenant.overage_amount > 0 && (
                          <Badge variant="destructive">
                            ${tenant.overage_amount.toFixed(2)} overage
                          </Badge>
                        )}
                        <div className="flex space-x-1">
                          <Button variant="outline" size="sm">
                            <Eye className="h-4 w-4" />
                          </Button>
                          <Button variant="outline" size="sm">
                            <Settings className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="system" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Top Events */}
              <Card>
                <CardHeader>
                  <CardTitle>Top Events</CardTitle>
                  <CardDescription>Most frequent system events</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {systemAnalytics?.top_events?.slice(0, 5).map((event, index) => (
                      <div key={index} className="flex items-center justify-between">
                        <div className="flex items-center space-x-2">
                          <div className="flex-shrink-0">
                            <Activity className="h-4 w-4 text-blue-500" />
                          </div>
                          <span className="text-sm">{event.event_name}</span>
                        </div>
                        <Badge variant="outline">{event.count}</Badge>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* User Activity */}
              <Card>
                <CardHeader>
                  <CardTitle>Top Users</CardTitle>
                  <CardDescription>Most active users</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {systemAnalytics?.user_activity?.slice(0, 5).map((user, index) => (
                      <div key={index} className="flex items-center justify-between">
                        <div className="flex items-center space-x-2">
                          <div className="flex-shrink-0">
                            <Users className="h-4 w-4 text-green-500" />
                          </div>
                          <span className="text-sm">{user.user__email}</span>
                        </div>
                        <Badge variant="outline">{user.activity_count}</Badge>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="performance" className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle>System Health</CardTitle>
                  <CardDescription>Overall system performance</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="text-sm">CPU Usage</span>
                      <Badge className="bg-green-100 text-green-800">45%</Badge>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm">Memory Usage</span>
                      <Badge className="bg-yellow-100 text-yellow-800">72%</Badge>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm">Disk Usage</span>
                      <Badge className="bg-green-100 text-green-800">38%</Badge>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm">Network I/O</span>
                      <Badge className="bg-green-100 text-green-800">Normal</Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Response Times</CardTitle>
                  <CardDescription>API response performance</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="text-sm">Average Response</span>
                      <span className="text-sm font-medium">125ms</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm">95th Percentile</span>
                      <span className="text-sm font-medium">450ms</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm">99th Percentile</span>
                      <span className="text-sm font-medium">1.2s</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm">Error Rate</span>
                      <Badge className="bg-green-100 text-green-800">0.1%</Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Database Performance</CardTitle>
                  <CardDescription>Database metrics and health</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="text-sm">Query Time</span>
                      <span className="text-sm font-medium">45ms</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm">Connections</span>
                      <span className="text-sm font-medium">25/100</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm">Cache Hit Rate</span>
                      <Badge className="bg-green-100 text-green-800">94%</Badge>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm">Replication Lag</span>
                      <Badge className="bg-green-100 text-green-800">0ms</Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </AuthenticatedLayout>
  );
}
