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
  Award,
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
  Zap,
  Star,
  Trophy,
  Gift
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

interface CommissionStats {
  total_commissions_paid: number;
  pending_commissions: number;
  total_partners: number;
  active_partners: number;
  average_commission_rate: number;
  top_partner: string;
  top_partner_earnings: number;
}

interface PartnerPerformance {
  partner_id: string;
  partner_name: string;
  total_earnings: number;
  clients_referred: number;
  active_clients: number;
  commission_rate: number;
  last_payment: string;
  performance_score: number;
}

interface Commission {
  id: string;
  partner_name: string;
  client_name: string;
  commission_type: string;
  amount: number;
  percentage: number;
  base_amount: number;
  status: string;
  earned_date: string;
  approved_date?: string;
  paid_date?: string;
  description: string;
}

interface CommissionTrend {
  month: string;
  commissions: number;
  partners: number;
  new_clients: number;
}

export default function CommissionPage() {
  const router = useRouter();
  const { user } = useAuth();
  const [commissionStats, setCommissionStats] = useState<CommissionStats | null>(null);
  const [partnerPerformance, setPartnerPerformance] = useState<PartnerPerformance[]>([]);
  const [commissions, setCommissions] = useState<Commission[]>([]);
  const [commissionTrends, setCommissionTrends] = useState<CommissionTrend[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [dateRange, setDateRange] = useState('30');
  const [statusFilter, setStatusFilter] = useState('all');

  useEffect(() => {
    if (!['SuperAdmin', 'PartnerAdmin'].includes(user?.role || '')) {
      router.push('/dashboard/main');
      return;
    }
    fetchCommissionData();
  }, [user, router, dateRange, statusFilter]);

  const fetchCommissionData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockCommissionStats: CommissionStats = {
        total_commissions_paid: 125000.50,
        pending_commissions: 15000.25,
        total_partners: 25,
        active_partners: 18,
        average_commission_rate: 12.5,
        top_partner: 'TechPartners LLC',
        top_partner_earnings: 25000.00,
      };

      const mockPartnerPerformance: PartnerPerformance[] = [
        {
          partner_id: '1',
          partner_name: 'TechPartners LLC',
          total_earnings: 25000.00,
          clients_referred: 15,
          active_clients: 12,
          commission_rate: 15.0,
          last_payment: '2024-09-01T00:00:00Z',
          performance_score: 95,
        },
        {
          partner_id: '2',
          partner_name: 'Business Solutions Inc',
          total_earnings: 18000.50,
          clients_referred: 12,
          active_clients: 10,
          commission_rate: 12.5,
          last_payment: '2024-08-15T00:00:00Z',
          performance_score: 88,
        },
        {
          partner_id: '3',
          partner_name: 'Enterprise Partners',
          total_earnings: 15000.75,
          clients_referred: 8,
          active_clients: 7,
          commission_rate: 10.0,
          last_payment: '2024-09-05T00:00:00Z',
          performance_score: 82,
        },
      ];

      const mockCommissions: Commission[] = [
        {
          id: '1',
          partner_name: 'TechPartners LLC',
          client_name: 'Acme Corporation',
          commission_type: 'recurring',
          amount: 450.00,
          percentage: 15.0,
          base_amount: 3000.00,
          status: 'paid',
          earned_date: '2024-09-01T00:00:00Z',
          approved_date: '2024-09-02T00:00:00Z',
          paid_date: '2024-09-05T00:00:00Z',
          description: 'Monthly recurring commission for Acme Corporation subscription',
        },
        {
          id: '2',
          partner_name: 'Business Solutions Inc',
          client_name: 'TechStart Inc',
          commission_type: 'one_time',
          amount: 250.00,
          percentage: 12.5,
          base_amount: 2000.00,
          status: 'pending',
          earned_date: '2024-09-10T00:00:00Z',
          description: 'One-time commission for new client onboarding',
        },
        {
          id: '3',
          partner_name: 'Enterprise Partners',
          client_name: 'Global Finance',
          commission_type: 'recurring',
          amount: 600.00,
          percentage: 10.0,
          base_amount: 6000.00,
          status: 'approved',
          earned_date: '2024-09-08T00:00:00Z',
          approved_date: '2024-09-09T00:00:00Z',
          description: 'Monthly recurring commission for Global Finance subscription',
        },
      ];

      const mockCommissionTrends: CommissionTrend[] = [
        { month: '2024-01', commissions: 8500, partners: 20, new_clients: 8 },
        { month: '2024-02', commissions: 9200, partners: 22, new_clients: 6 },
        { month: '2024-03', commissions: 10800, partners: 23, new_clients: 10 },
        { month: '2024-04', commissions: 12500, partners: 24, new_clients: 12 },
        { month: '2024-05', commissions: 14200, partners: 25, new_clients: 9 },
        { month: '2024-06', commissions: 15800, partners: 25, new_clients: 11 },
        { month: '2024-07', commissions: 17200, partners: 26, new_clients: 8 },
        { month: '2024-08', commissions: 18900, partners: 26, new_clients: 13 },
        { month: '2024-09', commissions: 21000, partners: 28, new_clients: 15 },
      ];

      setCommissionStats(mockCommissionStats);
      setPartnerPerformance(mockPartnerPerformance);
      setCommissions(mockCommissions);
      setCommissionTrends(mockCommissionTrends);
    } catch (err: any) {
      setError('Failed to load commission data');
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

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'paid': return 'bg-green-100 text-green-800';
      case 'approved': return 'bg-blue-100 text-blue-800';
      case 'pending': return 'bg-yellow-100 text-yellow-800';
      case 'cancelled': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getPerformanceColor = (score: number) => {
    if (score >= 90) return 'text-green-600';
    if (score >= 80) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getPerformanceBadgeColor = (score: number) => {
    if (score >= 90) return 'bg-green-100 text-green-800';
    if (score >= 80) return 'bg-yellow-100 text-yellow-800';
    return 'bg-red-100 text-red-800';
  };

  if (isLoading) {
    return (
      <AuthenticatedLayout>
        <div className="flex items-center justify-center min-h-96">
          <div className="text-center">
            <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading commission data...</p>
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
            <h1 className="text-3xl font-bold text-gray-900">Commission Reports</h1>
            <p className="text-gray-600">Track partner commissions and performance analytics</p>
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
            <Button variant="outline" onClick={fetchCommissionData}>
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
              <CardTitle className="text-sm font-medium">Total Commissions Paid</CardTitle>
              <DollarSign className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatCurrency(commissionStats?.total_commissions_paid || 0)}</div>
              <p className="text-xs text-muted-foreground">
                +8.5% from last month
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Pending Commissions</CardTitle>
              <Clock className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatCurrency(commissionStats?.pending_commissions || 0)}</div>
              <p className="text-xs text-muted-foreground">
                {commissionStats?.active_partners || 0} active partners
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Average Commission Rate</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatPercentage(commissionStats?.average_commission_rate || 0)}</div>
              <p className="text-xs text-muted-foreground">
                Across all partners
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Top Partner</CardTitle>
              <Award className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{commissionStats?.top_partner || 'N/A'}</div>
              <p className="text-xs text-muted-foreground">
                {formatCurrency(commissionStats?.top_partner_earnings || 0)} earned
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Commission Trends Chart */}
        <Card>
          <CardHeader>
            <CardTitle>Commission Trends</CardTitle>
            <CardDescription>Monthly commission payments and partner growth</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={commissionTrends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip formatter={(value) => formatCurrency(Number(value))} />
                <Area 
                  type="monotone" 
                  dataKey="commissions" 
                  stroke="#10b981" 
                  fill="#10b981" 
                  fillOpacity={0.3}
                />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Commission Tabs */}
        <Tabs defaultValue="overview" className="space-y-4">
          <TabsList>
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="partners">Partner Performance</TabsTrigger>
            <TabsTrigger value="commissions">Commissions</TabsTrigger>
            <TabsTrigger value="analytics">Analytics</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Commission Status Distribution */}
              <Card>
                <CardHeader>
                  <CardTitle>Commission Status</CardTitle>
                  <CardDescription>Distribution of commission statuses</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <CheckCircle className="h-4 w-4 text-green-500" />
                        <span className="text-sm">Paid</span>
                      </div>
                      <span className="text-sm font-medium">75%</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <Clock className="h-4 w-4 text-yellow-500" />
                        <span className="text-sm">Pending</span>
                      </div>
                      <span className="text-sm font-medium">15%</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <CheckCircle className="h-4 w-4 text-blue-500" />
                        <span className="text-sm">Approved</span>
                      </div>
                      <span className="text-sm font-medium">10%</span>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Top Performers */}
              <Card>
                <CardHeader>
                  <CardTitle>Top Performers</CardTitle>
                  <CardDescription>Highest earning partners this month</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {partnerPerformance.slice(0, 3).map((partner, index) => (
                      <div key={partner.partner_id} className="flex items-center justify-between">
                        <div className="flex items-center space-x-3">
                          <div className="flex-shrink-0">
                            {index === 0 && <Trophy className="h-5 w-5 text-yellow-500" />}
                            {index === 1 && <Award className="h-5 w-5 text-gray-400" />}
                            {index === 2 && <Star className="h-5 w-5 text-orange-500" />}
                          </div>
                          <div>
                            <p className="text-sm font-medium">{partner.partner_name}</p>
                            <p className="text-xs text-gray-500">{partner.clients_referred} clients</p>
                          </div>
                        </div>
                        <div className="text-right">
                          <p className="text-sm font-medium">{formatCurrency(partner.total_earnings)}</p>
                          <Badge className={getPerformanceBadgeColor(partner.performance_score)}>
                            {partner.performance_score}%
                          </Badge>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="partners" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Partner Performance</CardTitle>
                <CardDescription>Detailed partner performance metrics</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {partnerPerformance.map((partner) => (
                    <div key={partner.partner_id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className="flex-shrink-0">
                          <div className="h-10 w-10 bg-green-100 rounded-full flex items-center justify-center">
                            <Users className="h-5 w-5 text-green-600" />
                          </div>
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900">{partner.partner_name}</h3>
                          <p className="text-sm text-gray-500">
                            {partner.clients_referred} clients referred • {partner.active_clients} active
                          </p>
                          <div className="flex items-center space-x-4 mt-1">
                            <span className="text-xs text-gray-500">
                              Commission Rate: {formatPercentage(partner.commission_rate)}
                            </span>
                            <span className="text-xs text-gray-500">
                              Last Payment: {new Date(partner.last_payment).toLocaleDateString()}
                            </span>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="text-right">
                          <div className="text-sm font-medium">{formatCurrency(partner.total_earnings)}</div>
                          <Badge className={getPerformanceBadgeColor(partner.performance_score)}>
                            {partner.performance_score}% score
                          </Badge>
                        </div>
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

          <TabsContent value="commissions" className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <Select value={statusFilter} onValueChange={setStatusFilter}>
                  <SelectTrigger className="w-32">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Status</SelectItem>
                    <SelectItem value="paid">Paid</SelectItem>
                    <SelectItem value="pending">Pending</SelectItem>
                    <SelectItem value="approved">Approved</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <Button>
                <Plus className="mr-2 h-4 w-4" />
                Add Commission
              </Button>
            </div>
            <Card>
              <CardHeader>
                <CardTitle>Commission History</CardTitle>
                <CardDescription>All commission transactions and payments</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {commissions.map((commission) => (
                    <div key={commission.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className="flex-shrink-0">
                          <div className="h-10 w-10 bg-blue-100 rounded-full flex items-center justify-center">
                            <DollarSign className="h-5 w-5 text-blue-600" />
                          </div>
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900">
                            {commission.partner_name} → {commission.client_name}
                          </h3>
                          <p className="text-sm text-gray-500">{commission.description}</p>
                          <div className="flex items-center space-x-4 mt-1">
                            <span className="text-xs text-gray-500">
                              Type: {commission.commission_type}
                            </span>
                            <span className="text-xs text-gray-500">
                              Rate: {formatPercentage(commission.percentage)}
                            </span>
                            <span className="text-xs text-gray-500">
                              Earned: {new Date(commission.earned_date).toLocaleDateString()}
                            </span>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="text-right">
                          <div className="text-sm font-medium">{formatCurrency(commission.amount)}</div>
                          <Badge className={getStatusColor(commission.status)}>
                            {commission.status}
                          </Badge>
                        </div>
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

          <TabsContent value="analytics" className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Commission Type Distribution */}
              <Card>
                <CardHeader>
                  <CardTitle>Commission Types</CardTitle>
                  <CardDescription>Distribution of commission types</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={200}>
                    <PieChart>
                      <Pie
                        data={[
                          { name: 'Recurring', value: 65, color: '#3b82f6' },
                          { name: 'One-time', value: 25, color: '#10b981' },
                          { name: 'Bonus', value: 10, color: '#f59e0b' },
                        ]}
                        cx="50%"
                        cy="50%"
                        outerRadius={80}
                        dataKey="value"
                      >
                        {[
                          { name: 'Recurring', value: 65, color: '#3b82f6' },
                          { name: 'One-time', value: 25, color: '#10b981' },
                          { name: 'Bonus', value: 10, color: '#f59e0b' },
                        ].map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Partner Growth */}
              <Card>
                <CardHeader>
                  <CardTitle>Partner Growth</CardTitle>
                  <CardDescription>New partners and client referrals</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={200}>
                    <BarChart data={commissionTrends}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="new_clients" fill="#10b981" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </AuthenticatedLayout>
  );
}
