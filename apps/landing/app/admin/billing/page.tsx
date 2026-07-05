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
  DollarSign, 
  TrendingUp, 
  Users, 
  CreditCard,
  BarChart3,
  PieChart,
  Download,
  RefreshCw,
  Settings,
  Eye,
  Edit,
  Plus,
  Calendar,
  Filter,
  Search,
  AlertTriangle,
  CheckCircle,
  Clock,
  Activity,
  Target,
  Award,
  Zap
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

interface BillingStats {
  total_revenue: number;
  monthly_recurring_revenue: number;
  active_subscriptions: number;
  churn_rate: number;
  average_revenue_per_user: number;
  total_transactions: number;
  successful_transactions: number;
  failed_transactions: number;
}

interface RevenueTrend {
  period: string;
  revenue: number;
  subscriptions: number;
  churn: number;
  new_customers: number;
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

interface SubscriptionPlan {
  id: string;
  name: string;
  plan_type: string;
  base_price: number;
  billing_cycle: string;
  max_users: number;
  max_integrations: number;
  max_reports_per_month: number;
  is_active: boolean;
}

export default function AdminBillingPage() {
  const router = useRouter();
  const { user } = useAuth();
  const [billingStats, setBillingStats] = useState<BillingStats | null>(null);
  const [revenueTrends, setRevenueTrends] = useState<RevenueTrend[]>([]);
  const [tenantUsage, setTenantUsage] = useState<TenantUsage[]>([]);
  const [subscriptionPlans, setSubscriptionPlans] = useState<SubscriptionPlan[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [dateRange, setDateRange] = useState('30');

  useEffect(() => {
    if (user?.role !== 'SuperAdmin') {
      router.push('/dashboard/main');
      return;
    }
    fetchBillingData();
  }, [user, router, dateRange]);

  const fetchBillingData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockBillingStats: BillingStats = {
        total_revenue: 125000.50,
        monthly_recurring_revenue: 45000.00,
        active_subscriptions: 125,
        churn_rate: 5.2,
        average_revenue_per_user: 125.50,
        total_transactions: 450,
        successful_transactions: 425,
        failed_transactions: 25,
      };

      const mockRevenueTrends: RevenueTrend[] = [
        { period: '2024-01', revenue: 35000, subscriptions: 95, churn: 3, new_customers: 12 },
        { period: '2024-02', revenue: 38000, subscriptions: 98, churn: 2, new_customers: 8 },
        { period: '2024-03', revenue: 42000, subscriptions: 105, churn: 4, new_customers: 15 },
        { period: '2024-04', revenue: 45000, subscriptions: 110, churn: 3, new_customers: 12 },
        { period: '2024-05', revenue: 48000, subscriptions: 115, churn: 5, new_customers: 18 },
        { period: '2024-06', revenue: 52000, subscriptions: 120, churn: 2, new_customers: 14 },
        { period: '2024-07', revenue: 55000, subscriptions: 125, churn: 4, new_customers: 16 },
        { period: '2024-08', revenue: 58000, subscriptions: 128, churn: 3, new_customers: 11 },
        { period: '2024-09', revenue: 62000, subscriptions: 130, churn: 2, new_customers: 9 },
      ];

      const mockTenantUsage: TenantUsage[] = [
        {
          tenant_id: '1',
          tenant_name: 'Acme Corporation',
          plan_name: 'Enterprise',
          current_usage: { api_calls: 45000, reports: 85, storage: 8.5 },
          usage_percentage: 75,
          overage_amount: 0,
          last_activity: '2024-09-12T15:30:00Z',
        },
        {
          tenant_id: '2',
          tenant_name: 'TechStart Inc',
          plan_name: 'Professional',
          current_usage: { api_calls: 25000, reports: 45, storage: 4.2 },
          usage_percentage: 95,
          overage_amount: 125.50,
          last_activity: '2024-09-12T14:15:00Z',
        },
        {
          tenant_id: '3',
          tenant_name: 'Global Finance',
          plan_name: 'Enterprise',
          current_usage: { api_calls: 65000, reports: 120, storage: 12.8 },
          usage_percentage: 85,
          overage_amount: 0,
          last_activity: '2024-09-12T16:45:00Z',
        },
      ];

      const mockSubscriptionPlans: SubscriptionPlan[] = [
        {
          id: '1',
          name: 'Basic',
          plan_type: 'basic',
          base_price: 29.99,
          billing_cycle: 'monthly',
          max_users: 5,
          max_integrations: 3,
          max_reports_per_month: 50,
          is_active: true,
        },
        {
          id: '2',
          name: 'Professional',
          plan_type: 'professional',
          base_price: 99.99,
          billing_cycle: 'monthly',
          max_users: 25,
          max_integrations: 10,
          max_reports_per_month: 200,
          is_active: true,
        },
        {
          id: '3',
          name: 'Enterprise',
          plan_type: 'enterprise',
          base_price: 299.99,
          billing_cycle: 'monthly',
          max_users: 100,
          max_integrations: 50,
          max_reports_per_month: 1000,
          is_active: true,
        },
      ];

      setBillingStats(mockBillingStats);
      setRevenueTrends(mockRevenueTrends);
      setTenantUsage(mockTenantUsage);
      setSubscriptionPlans(mockSubscriptionPlans);
    } catch (err: any) {
      setError('Failed to load billing data');
    } finally {
      setIsLoading(false);
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount);
  };

  const formatPercentage = (value: number) => {
    return `${value.toFixed(1)}%`;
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
            <p className="mt-4 text-gray-600">Loading billing data...</p>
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
            <h1 className="text-3xl font-bold text-gray-900">Billing Dashboard</h1>
            <p className="text-gray-600">Manage subscriptions, revenue, and billing analytics</p>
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
            <Button variant="outline" onClick={fetchBillingData}>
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
              <CardTitle className="text-sm font-medium">Total Revenue</CardTitle>
              <DollarSign className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatCurrency(billingStats?.total_revenue || 0)}</div>
              <p className="text-xs text-muted-foreground">
                +12.5% from last month
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Monthly Recurring Revenue</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatCurrency(billingStats?.monthly_recurring_revenue || 0)}</div>
              <p className="text-xs text-muted-foreground">
                {billingStats?.active_subscriptions || 0} active subscriptions
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Churn Rate</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatPercentage(billingStats?.churn_rate || 0)}</div>
              <p className="text-xs text-muted-foreground">
                -0.3% from last month
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">ARPU</CardTitle>
              <CreditCard className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatCurrency(billingStats?.average_revenue_per_user || 0)}</div>
              <p className="text-xs text-muted-foreground">
                Average revenue per user
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Revenue Trends Chart */}
        <Card>
          <CardHeader>
            <CardTitle>Revenue Trends</CardTitle>
            <CardDescription>Monthly revenue and subscription growth</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={revenueTrends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="period" />
                <YAxis />
                <Tooltip formatter={(value) => formatCurrency(Number(value))} />
                <Area 
                  type="monotone" 
                  dataKey="revenue" 
                  stroke="#3b82f6" 
                  fill="#3b82f6" 
                  fillOpacity={0.3}
                />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Billing Tabs */}
        <Tabs defaultValue="overview" className="space-y-4">
          <TabsList>
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="subscriptions">Subscriptions</TabsTrigger>
            <TabsTrigger value="usage">Usage Analytics</TabsTrigger>
            <TabsTrigger value="plans">Plans</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Transaction Status */}
              <Card>
                <CardHeader>
                  <CardTitle>Transaction Status</CardTitle>
                  <CardDescription>Payment success and failure rates</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <CheckCircle className="h-4 w-4 text-green-500" />
                        <span className="text-sm">Successful</span>
                      </div>
                      <span className="text-sm font-medium">
                        {billingStats?.successful_transactions || 0}
                      </span>
                    </div>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <AlertTriangle className="h-4 w-4 text-red-500" />
                        <span className="text-sm">Failed</span>
                      </div>
                      <span className="text-sm font-medium">
                        {billingStats?.failed_transactions || 0}
                      </span>
                    </div>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <Clock className="h-4 w-4 text-yellow-500" />
                        <span className="text-sm">Pending</span>
                      </div>
                      <span className="text-sm font-medium">
                        {(billingStats?.total_transactions || 0) - (billingStats?.successful_transactions || 0) - (billingStats?.failed_transactions || 0)}
                      </span>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Recent Activity */}
              <Card>
                <CardHeader>
                  <CardTitle>Recent Billing Activity</CardTitle>
                  <CardDescription>Latest transactions and events</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium">Acme Corporation</p>
                        <p className="text-xs text-gray-500">Subscription renewal</p>
                      </div>
                      <div className="text-right">
                        <p className="text-sm font-medium">{formatCurrency(299.99)}</p>
                        <p className="text-xs text-green-600">Success</p>
                      </div>
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium">TechStart Inc</p>
                        <p className="text-xs text-gray-500">Plan upgrade</p>
                      </div>
                      <div className="text-right">
                        <p className="text-sm font-medium">{formatCurrency(99.99)}</p>
                        <p className="text-xs text-green-600">Success</p>
                      </div>
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium">Global Finance</p>
                        <p className="text-xs text-gray-500">Payment failed</p>
                      </div>
                      <div className="text-right">
                        <p className="text-sm font-medium">{formatCurrency(299.99)}</p>
                        <p className="text-xs text-red-600">Failed</p>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="subscriptions" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Active Subscriptions</CardTitle>
                <CardDescription>Manage tenant subscriptions and billing</CardDescription>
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
                              API Calls: {tenant.current_usage.api_calls?.toLocaleString()}
                            </span>
                            <span className="text-xs text-gray-500">
                              Reports: {tenant.current_usage.reports}
                            </span>
                            <span className="text-xs text-gray-500">
                              Storage: {tenant.current_usage.storage}GB
                            </span>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Badge className={getUsageBgColor(tenant.usage_percentage)}>
                          {formatPercentage(tenant.usage_percentage)} usage
                        </Badge>
                        {tenant.overage_amount > 0 && (
                          <Badge variant="destructive">
                            {formatCurrency(tenant.overage_amount)} overage
                          </Badge>
                        )}
                        <div className="flex space-x-1">
                          <Button variant="outline" size="sm">
                            <Eye className="h-4 w-4" />
                          </Button>
                          <Button variant="outline" size="sm">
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

          <TabsContent value="usage" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Usage Analytics</CardTitle>
                <CardDescription>Tenant usage patterns and trends</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div className="text-center">
                    <div className="text-3xl font-bold text-blue-600">2.5M</div>
                    <div className="text-sm text-gray-600">Total API Calls</div>
                    <div className="text-xs text-green-600">+15% this month</div>
                  </div>
                  <div className="text-center">
                    <div className="text-3xl font-bold text-green-600">1,250</div>
                    <div className="text-sm text-gray-600">Reports Generated</div>
                    <div className="text-xs text-green-600">+8% this month</div>
                  </div>
                  <div className="text-center">
                    <div className="text-3xl font-bold text-purple-600">45.2GB</div>
                    <div className="text-sm text-gray-600">Data Processed</div>
                    <div className="text-xs text-green-600">+22% this month</div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="plans" className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-medium">Subscription Plans</h3>
              <Button>
                <Plus className="mr-2 h-4 w-4" />
                Add Plan
              </Button>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {subscriptionPlans.map((plan) => (
                <Card key={plan.id}>
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      {plan.name}
                      <Badge variant={plan.is_active ? 'default' : 'secondary'}>
                        {plan.is_active ? 'Active' : 'Inactive'}
                      </Badge>
                    </CardTitle>
                    <CardDescription>{plan.plan_type} plan</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <div className="text-3xl font-bold">{formatCurrency(plan.base_price)}</div>
                      <div className="text-sm text-gray-600">per {plan.billing_cycle}</div>
                      <div className="space-y-2">
                        <div className="flex justify-between text-sm">
                          <span>Max Users:</span>
                          <span>{plan.max_users}</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span>Max Integrations:</span>
                          <span>{plan.max_integrations}</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span>Max Reports:</span>
                          <span>{plan.max_reports_per_month}</span>
                        </div>
                      </div>
                      <div className="flex space-x-2 pt-2">
                        <Button variant="outline" size="sm" className="flex-1">
                          <Edit className="mr-1 h-3 w-3" />
                          Edit
                        </Button>
                        <Button variant="outline" size="sm" className="flex-1">
                          <Settings className="mr-1 h-3 w-3" />
                          Configure
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </AuthenticatedLayout>
  );
}
