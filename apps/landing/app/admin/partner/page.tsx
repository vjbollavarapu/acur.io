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
  Plus,
  Eye,
  Edit,
  Trash2,
  Activity,
  TrendingUp,
  UserPlus,
  Settings,
  DollarSign,
  Percent,
  Target,
  Award,
  BarChart3,
  PieChart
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

interface Firm {
  id: string;
  name: string;
  status: 'active' | 'inactive' | 'suspended';
  subscription_plan: string;
  created_at: string;
  user_count: number;
  client_count: number;
  last_activity: string;
  monthly_revenue: number;
  commission_rate: number;
  total_commission: number;
}

interface PartnerStats {
  total_firms: number;
  active_firms: number;
  total_users: number;
  total_clients: number;
  total_revenue: number;
  monthly_revenue: number;
  total_commission: number;
  monthly_commission: number;
  commission_rate: number;
  target_commission: number;
}

interface CommissionData {
  month: string;
  revenue: number;
  commission: number;
  target: number;
  growth: number;
}

interface FirmPerformance {
  firm_id: string;
  firm_name: string;
  revenue: number;
  commission: number;
  clients: number;
  growth: number;
}

export default function PartnerAdminPage() {
  const router = useRouter();
  const { user } = useAuth();
  const [firms, setFirms] = useState<Firm[]>([]);
  const [stats, setStats] = useState<PartnerStats | null>(null);
  const [commissionData, setCommissionData] = useState<CommissionData[]>([]);
  const [firmPerformance, setFirmPerformance] = useState<FirmPerformance[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchPartnerData();
  }, []);

  const fetchPartnerData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockStats: PartnerStats = {
        total_firms: 12,
        active_firms: 11,
        total_users: 180,
        total_clients: 450,
        total_revenue: 180000,
        monthly_revenue: 18000,
        total_commission: 18000,
        monthly_commission: 1800,
        commission_rate: 10,
        target_commission: 2000,
      };

      const mockFirms: Firm[] = [
        {
          id: '1',
          name: 'Acme Accounting Firm',
          status: 'active',
          subscription_plan: 'Professional',
          created_at: '2024-01-15',
          user_count: 25,
          client_count: 75,
          last_activity: '2024-09-12',
          monthly_revenue: 5000,
          commission_rate: 10,
          total_commission: 500,
        },
        {
          id: '2',
          name: 'Global Tax Services',
          status: 'active',
          subscription_plan: 'Enterprise',
          created_at: '2024-02-20',
          user_count: 35,
          client_count: 120,
          last_activity: '2024-09-12',
          monthly_revenue: 8000,
          commission_rate: 12,
          total_commission: 960,
        },
        {
          id: '3',
          name: 'Regional Finance Group',
          status: 'active',
          subscription_plan: 'Professional',
          created_at: '2024-03-10',
          user_count: 20,
          client_count: 60,
          last_activity: '2024-09-11',
          monthly_revenue: 3000,
          commission_rate: 10,
          total_commission: 300,
        },
      ];

      const mockCommissionData: CommissionData[] = [
        { month: 'Jan', revenue: 15000, commission: 1500, target: 2000, growth: 5.2 },
        { month: 'Feb', revenue: 16000, commission: 1600, target: 2000, growth: 6.7 },
        { month: 'Mar', revenue: 17000, commission: 1700, target: 2000, growth: 6.3 },
        { month: 'Apr', revenue: 17500, commission: 1750, target: 2000, growth: 2.9 },
        { month: 'May', revenue: 18000, commission: 1800, target: 2000, growth: 2.9 },
        { month: 'Jun', revenue: 18000, commission: 1800, target: 2000, growth: 0 },
      ];

      const mockFirmPerformance: FirmPerformance[] = [
        {
          firm_id: '1',
          firm_name: 'Acme Accounting Firm',
          revenue: 5000,
          commission: 500,
          clients: 75,
          growth: 8.5,
        },
        {
          firm_id: '2',
          firm_name: 'Global Tax Services',
          revenue: 8000,
          commission: 960,
          clients: 120,
          growth: 12.3,
        },
        {
          firm_id: '3',
          firm_name: 'Regional Finance Group',
          revenue: 3000,
          commission: 300,
          clients: 60,
          growth: 4.2,
        },
      ];

      setStats(mockStats);
      setFirms(mockFirms);
      setCommissionData(mockCommissionData);
      setFirmPerformance(mockFirmPerformance);
    } catch (err: any) {
      setError('Failed to load partner data');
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

  if (isLoading) {
    return (
      <AuthenticatedLayout>
        <div className="flex items-center justify-center min-h-96">
          <div className="text-center">
            <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading partner data...</p>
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
            <h1 className="text-3xl font-bold text-gray-900">Partner Dashboard</h1>
            <p className="text-gray-600">Commission tracking, firm management, and performance analytics</p>
          </div>
          <div className="flex space-x-2">
            <Button onClick={() => router.push('/admin/partner/firms/create')}>
              <Plus className="mr-2 h-4 w-4" />
              Create Firm
            </Button>
            <Button variant="outline" onClick={() => router.push('/admin/partner/settings')}>
              <Settings className="mr-2 h-4 w-4" />
              Partner Settings
            </Button>
          </div>
        </div>

        {error && (
          <Alert variant="destructive">
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        {/* Commission & Performance Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Monthly Commission</CardTitle>
              <DollarSign className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                ${stats?.monthly_commission?.toLocaleString() || '0'}
              </div>
              <p className="text-xs text-muted-foreground">
                Target: ${stats?.target_commission?.toLocaleString() || '0'}
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Commission Rate</CardTitle>
              <Percent className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {stats?.commission_rate || 0}%
              </div>
              <p className="text-xs text-muted-foreground">
                Average across firms
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Firms</CardTitle>
              <Building2 className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.total_firms || 0}</div>
              <p className="text-xs text-muted-foreground">
                {stats?.active_firms || 0} active
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Clients</CardTitle>
              <UserPlus className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.total_clients || 0}</div>
              <p className="text-xs text-muted-foreground">
                Managed by firms
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Analytics Tabs */}
        <Tabs defaultValue="overview" className="space-y-4">
          <TabsList>
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="commission">Commission Analytics</TabsTrigger>
            <TabsTrigger value="firms">Firm Performance</TabsTrigger>
            <TabsTrigger value="management">Firm Management</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Commission Trend Chart */}
              <Card>
                <CardHeader>
                  <CardTitle>Commission Trends</CardTitle>
                  <CardDescription>Monthly commission vs targets</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <AreaChart data={commissionData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Area type="monotone" dataKey="commission" stackId="1" stroke="#8884d8" fill="#8884d8" />
                      <Area type="monotone" dataKey="target" stackId="2" stroke="#82ca9d" fill="#82ca9d" />
                    </AreaChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Key Performance Indicators */}
              <Card>
                <CardHeader>
                  <CardTitle>Performance Summary</CardTitle>
                  <CardDescription>Key metrics and achievements</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Target className="h-4 w-4 text-blue-500" />
                      <span className="text-sm font-medium">Target Achievement</span>
                    </div>
                    <span className="text-lg font-bold">
                      {stats && stats.target_commission > 0 
                        ? Math.round((stats.monthly_commission / stats.target_commission) * 100)
                        : 0}%
                    </span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <TrendingUp className="h-4 w-4 text-green-500" />
                      <span className="text-sm font-medium">Revenue Growth</span>
                    </div>
                    <span className="text-lg font-bold">
                      {commissionData.length > 0 ? commissionData[commissionData.length - 1].growth : 0}%
                    </span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Award className="h-4 w-4 text-purple-500" />
                      <span className="text-sm font-medium">Top Performing Firm</span>
                    </div>
                    <span className="text-lg font-bold">
                      {firmPerformance.length > 0 ? firmPerformance[0].firm_name.split(' ')[0] : 'N/A'}
                    </span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Users className="h-4 w-4 text-orange-500" />
                      <span className="text-sm font-medium">Total Users</span>
                    </div>
                    <span className="text-lg font-bold">{stats?.total_users || 0}</span>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="commission" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Commission vs Revenue Chart */}
              <Card>
                <CardHeader>
                  <CardTitle>Commission vs Revenue</CardTitle>
                  <CardDescription>Monthly revenue and commission tracking</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={commissionData}>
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

              {/* Commission Breakdown */}
              <Card>
                <CardHeader>
                  <CardTitle>Commission Breakdown</CardTitle>
                  <CardDescription>Commission by firm performance</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {firmPerformance.map((firm) => (
                      <div key={firm.firm_id} className="flex items-center justify-between p-3 border rounded-lg">
                        <div>
                          <h4 className="font-medium">{firm.firm_name}</h4>
                          <p className="text-sm text-gray-500">{firm.clients} clients</p>
                        </div>
                        <div className="text-right">
                          <p className="font-bold">${firm.commission.toLocaleString()}</p>
                          <p className="text-sm text-gray-500">{firm.growth}% growth</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="firms" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Firm Performance Analytics</CardTitle>
                <CardDescription>Detailed performance metrics for each firm</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={400}>
                  <BarChart data={firmPerformance}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="firm_name" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="revenue" fill="#8884d8" />
                    <Bar dataKey="commission" fill="#82ca9d" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="management" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Firm Management</CardTitle>
                <CardDescription>Manage firms under your partner organization</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {firms.map((firm) => (
                    <div key={firm.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className="flex-shrink-0">
                          <Building2 className="h-8 w-8 text-gray-400" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900">{firm.name}</h3>
                          <p className="text-sm text-gray-500">
                            {firm.user_count} users • {firm.client_count} clients • Created: {new Date(firm.created_at).toLocaleDateString()}
                          </p>
                          <p className="text-xs text-gray-500">
                            Revenue: ${firm.monthly_revenue.toLocaleString()}/month • Commission: {firm.commission_rate}%
                          </p>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Badge className={getStatusColor(firm.status)}>
                          {firm.status}
                        </Badge>
                        <Badge variant="outline">
                          {firm.subscription_plan}
                        </Badge>
                        <div className="flex space-x-1">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => router.push(`/admin/partner/firms/${firm.id}`)}
                          >
                            <Eye className="h-4 w-4" />
                          </Button>
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => router.push(`/admin/partner/firms/${firm.id}/edit`)}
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
        </Tabs>
      </div>
    </AuthenticatedLayout>
  );
}
