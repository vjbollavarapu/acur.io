'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import AuthenticatedLayout from '@/components/authenticated-layout';
import { useAuth } from '@/lib/auth-context';
import { 
  Users, 
  Building2, 
  Shield, 
  Settings,
  Plus,
  Eye,
  Edit,
  Trash2,
  Activity,
  TrendingUp,
  DollarSign,
  Server,
  AlertTriangle,
  CheckCircle,
  Clock,
  BarChart3,
  PieChart,
  LineChart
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
  AreaChart
} from 'recharts';
import { tenantApiMethods } from '@/lib/api';

interface Tenant {
  id: string;
  name: string;
  type: 'Partner' | 'Firm' | 'Client';
  status: 'active' | 'inactive' | 'suspended';
  subscription_plan: string;
  created_at: string;
  user_count: number;
  last_activity: string;
  revenue: number;
  monthly_revenue: number;
}

interface SystemStats {
  total_tenants: number;
  active_tenants: number;
  total_users: number;
  total_reconciliation_jobs: number;
  total_compliance_checks: number;
  system_health: 'healthy' | 'warning' | 'critical';
  total_revenue: number;
  monthly_revenue: number;
  api_calls_today: number;
  storage_used: number;
  storage_limit: number;
}

interface UsageData {
  date: string;
  users: number;
  api_calls: number;
  revenue: number;
}

interface RevenueData {
  month: string;
  revenue: number;
  commission: number;
  growth: number;
}

interface SystemLog {
  id: string;
  timestamp: string;
  level: 'info' | 'warning' | 'error';
  message: string;
  service: string;
}

export default function SuperAdminPage() {
  const router = useRouter();
  const { user } = useAuth();
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const [stats, setStats] = useState<SystemStats | null>(null);
  const [usageData, setUsageData] = useState<UsageData[]>([]);
  const [revenueData, setRevenueData] = useState<RevenueData[]>([]);
  const [systemLogs, setSystemLogs] = useState<SystemLog[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchSystemData();
  }, []);

  const fetchSystemData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockStats: SystemStats = {
        total_tenants: 45,
        active_tenants: 42,
        total_users: 1250,
        total_reconciliation_jobs: 15800,
        total_compliance_checks: 8900,
        system_health: 'healthy',
        total_revenue: 1250000,
        monthly_revenue: 125000,
        api_calls_today: 45000,
        storage_used: 750,
        storage_limit: 1000,
      };

      const mockTenants: Tenant[] = [
        {
          id: '1',
          name: 'Acme Partners',
          type: 'Partner',
          status: 'active',
          subscription_plan: 'Enterprise',
          created_at: '2024-01-15',
          user_count: 25,
          last_activity: '2024-09-12',
          revenue: 45000,
          monthly_revenue: 4500,
        },
        {
          id: '2',
          name: 'Global Finance Firm',
          type: 'Firm',
          status: 'active',
          subscription_plan: 'Professional',
          created_at: '2024-02-20',
          user_count: 15,
          last_activity: '2024-09-12',
          revenue: 25000,
          monthly_revenue: 2500,
        },
      ];

      const mockUsageData: UsageData[] = [
        { date: '2024-09-06', users: 1200, api_calls: 42000, revenue: 12000 },
        { date: '2024-09-07', users: 1210, api_calls: 43500, revenue: 12500 },
        { date: '2024-09-08', users: 1220, api_calls: 41000, revenue: 11800 },
        { date: '2024-09-09', users: 1230, api_calls: 46000, revenue: 13200 },
        { date: '2024-09-10', users: 1240, api_calls: 48000, revenue: 13800 },
        { date: '2024-09-11', users: 1250, api_calls: 45000, revenue: 12900 },
        { date: '2024-09-12', users: 1250, api_calls: 45000, revenue: 12500 },
      ];

      const mockRevenueData: RevenueData[] = [
        { month: 'Jan', revenue: 95000, commission: 9500, growth: 5.2 },
        { month: 'Feb', revenue: 102000, commission: 10200, growth: 7.4 },
        { month: 'Mar', revenue: 108000, commission: 10800, growth: 5.9 },
        { month: 'Apr', revenue: 115000, commission: 11500, growth: 6.5 },
        { month: 'May', revenue: 120000, commission: 12000, growth: 4.3 },
        { month: 'Jun', revenue: 125000, commission: 12500, growth: 4.2 },
      ];

      const mockSystemLogs: SystemLog[] = [
        {
          id: '1',
          timestamp: '2024-09-12 15:30:00',
          level: 'info',
          message: 'User authentication successful',
          service: 'auth-service',
        },
        {
          id: '2',
          timestamp: '2024-09-12 15:25:00',
          level: 'warning',
          message: 'High API usage detected',
          service: 'api-gateway',
        },
        {
          id: '3',
          timestamp: '2024-09-12 15:20:00',
          level: 'error',
          message: 'Database connection timeout',
          service: 'database',
        },
      ];

      setStats(mockStats);
      setTenants(mockTenants);
      setUsageData(mockUsageData);
      setRevenueData(mockRevenueData);
      setSystemLogs(mockSystemLogs);
    } catch (err: any) {
      setError('Failed to load system data');
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'bg-green-100 text-green-800';
      case 'inactive': return 'bg-gray-100 text-gray-800';
      case 'suspended': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getTypeColor = (type: string) => {
    switch (type) {
      case 'Partner': return 'bg-blue-100 text-blue-800';
      case 'Firm': return 'bg-purple-100 text-purple-800';
      case 'Client': return 'bg-green-100 text-green-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getHealthColor = (health: string) => {
    switch (health) {
      case 'healthy': return 'text-green-600';
      case 'warning': return 'text-yellow-600';
      case 'critical': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  if (isLoading) {
    return (
      <AuthenticatedLayout>
        <div className="flex items-center justify-center min-h-96">
          <div className="text-center">
            <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading system data...</p>
          </div>
        </div>
      </AuthenticatedLayout>
    );
  }

  return (
    <AuthenticatedLayout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Super Admin Dashboard</h1>
            <p className="text-gray-600">System administration, analytics, and tenant management</p>
          </div>
          <div className="flex space-x-2">
            <Button onClick={() => router.push('/admin/superadmin/tenants/create')}>
              <Plus className="mr-2 h-4 w-4" />
              Create Tenant
            </Button>
            <Button variant="outline" onClick={() => router.push('/admin/superadmin/settings')}>
              <Settings className="mr-2 h-4 w-4" />
              System Settings
            </Button>
          </div>
        </div>

        {error && (
          <Alert variant="destructive">
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        {/* System Health & Key Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">System Health</CardTitle>
              <Activity className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className={`text-2xl font-bold ${getHealthColor(stats?.system_health || 'healthy')}`}>
                {stats?.system_health || 'healthy'}
              </div>
              <p className="text-xs text-muted-foreground">
                All systems operational
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Revenue</CardTitle>
              <DollarSign className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                ${stats?.total_revenue?.toLocaleString() || '0'}
              </div>
              <p className="text-xs text-muted-foreground">
                ${stats?.monthly_revenue?.toLocaleString() || '0'} this month
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">API Calls Today</CardTitle>
              <Server className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {stats?.api_calls_today?.toLocaleString() || '0'}
              </div>
              <p className="text-xs text-muted-foreground">
                Across all services
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Storage Used</CardTitle>
              <Server className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {stats?.storage_used || 0}GB
              </div>
              <p className="text-xs text-muted-foreground">
                of {stats?.storage_limit || 0}GB limit
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Analytics Tabs */}
        <Tabs defaultValue="overview" className="space-y-4">
          <TabsList>
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="revenue">Revenue Analytics</TabsTrigger>
            <TabsTrigger value="usage">Usage Analytics</TabsTrigger>
            <TabsTrigger value="tenants">Tenant Management</TabsTrigger>
            <TabsTrigger value="logs">System Logs</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Usage Trend Chart */}
              <Card>
                <CardHeader>
                  <CardTitle>Usage Trends (7 Days)</CardTitle>
                  <CardDescription>Daily active users and API calls</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <AreaChart data={usageData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="date" />
                      <YAxis />
                      <Tooltip />
                      <Area type="monotone" dataKey="users" stackId="1" stroke="#8884d8" fill="#8884d8" />
                      <Area type="monotone" dataKey="api_calls" stackId="2" stroke="#82ca9d" fill="#82ca9d" />
                    </AreaChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* System Stats */}
              <Card>
                <CardHeader>
                  <CardTitle>System Statistics</CardTitle>
                  <CardDescription>Key performance indicators</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Building2 className="h-4 w-4 text-blue-500" />
                      <span className="text-sm font-medium">Total Tenants</span>
                    </div>
                    <span className="text-lg font-bold">{stats?.total_tenants || 0}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Users className="h-4 w-4 text-green-500" />
                      <span className="text-sm font-medium">Total Users</span>
                    </div>
                    <span className="text-lg font-bold">{stats?.total_users || 0}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <BarChart3 className="h-4 w-4 text-purple-500" />
                      <span className="text-sm font-medium">Reconciliation Jobs</span>
                    </div>
                    <span className="text-lg font-bold">{stats?.total_reconciliation_jobs || 0}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Shield className="h-4 w-4 text-orange-500" />
                      <span className="text-sm font-medium">Compliance Checks</span>
                    </div>
                    <span className="text-lg font-bold">{stats?.total_compliance_checks || 0}</span>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="revenue" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Revenue Chart */}
              <Card>
                <CardHeader>
                  <CardTitle>Revenue Trends</CardTitle>
                  <CardDescription>Monthly revenue and commission tracking</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={revenueData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="revenue" fill="#8884d8" />
                      <Bar dataKey="commission" fill="#82ca9d" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Top Tenants by Revenue */}
              <Card>
                <CardHeader>
                  <CardTitle>Top Tenants by Revenue</CardTitle>
                  <CardDescription>Highest revenue generating tenants</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {tenants.map((tenant) => (
                      <div key={tenant.id} className="flex items-center justify-between p-3 border rounded-lg">
                        <div>
                          <h4 className="font-medium">{tenant.name}</h4>
                          <p className="text-sm text-gray-500">{tenant.type}</p>
                        </div>
                        <div className="text-right">
                          <p className="font-bold">${tenant.monthly_revenue.toLocaleString()}</p>
                          <p className="text-sm text-gray-500">/month</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="usage" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>API Usage Analytics</CardTitle>
                <CardDescription>Detailed usage patterns and trends</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={400}>
                  <LineChart data={usageData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                    <Line type="monotone" dataKey="api_calls" stroke="#8884d8" strokeWidth={2} />
                    <Line type="monotone" dataKey="users" stroke="#82ca9d" strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="tenants" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Tenant Management</CardTitle>
                <CardDescription>Manage all tenants in the system</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {tenants.map((tenant) => (
                    <div key={tenant.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className="flex-shrink-0">
                          <Building2 className="h-8 w-8 text-gray-400" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900">{tenant.name}</h3>
                          <p className="text-sm text-gray-500">
                            {tenant.user_count} users • Created: {new Date(tenant.created_at).toLocaleDateString()}
                          </p>
                          <p className="text-xs text-gray-500">
                            Revenue: ${tenant.monthly_revenue.toLocaleString()}/month
                          </p>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Badge className={getTypeColor(tenant.type)}>
                          {tenant.type}
                        </Badge>
                        <Badge className={getStatusColor(tenant.status)}>
                          {tenant.status}
                        </Badge>
                        <div className="flex space-x-1">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => router.push(`/admin/superadmin/tenants/${tenant.id}`)}
                          >
                            <Eye className="h-4 w-4" />
                          </Button>
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => router.push(`/admin/superadmin/tenants/${tenant.id}/edit`)}
                          >
                            <Edit className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="logs" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>System Logs</CardTitle>
                <CardDescription>Recent system events and alerts</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {systemLogs.map((log) => (
                    <div key={log.id} className="flex items-center space-x-3 p-3 border rounded-lg">
                      <div className={`flex-shrink-0 ${
                        log.level === 'error' ? 'text-red-500' :
                        log.level === 'warning' ? 'text-yellow-500' : 'text-green-500'
                      }`}>
                        {log.level === 'error' ? <AlertTriangle className="h-4 w-4" /> :
                         log.level === 'warning' ? <AlertTriangle className="h-4 w-4" /> :
                         <CheckCircle className="h-4 w-4" />}
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-gray-900">{log.message}</p>
                        <p className="text-xs text-gray-500">
                          {log.service} • {log.timestamp}
                        </p>
                      </div>
                      <Badge variant="outline" className="text-xs">
                        {log.level}
                      </Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </AuthenticatedLayout>
  );
}
