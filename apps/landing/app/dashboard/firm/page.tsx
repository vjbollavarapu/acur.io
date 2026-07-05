'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import AuthenticatedLayout from '@/components/authenticated-layout';
import { useAuth } from '@/lib/auth-context';
import { 
  Users, 
  Building2, 
  Shield, 
  BarChart3,
  TrendingUp,
  AlertTriangle,
  CheckCircle,
  Clock,
  FileText,
  Activity,
  Target,
  Award,
  UserPlus,
  DollarSign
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

interface Client {
  id: string;
  name: string;
  status: 'active' | 'inactive' | 'pending';
  subscription_plan: string;
  created_at: string;
  last_activity: string;
  compliance_score: number;
  reconciliation_health: number;
  monthly_revenue: number;
}

interface FirmStats {
  total_clients: number;
  active_clients: number;
  total_users: number;
  total_revenue: number;
  monthly_revenue: number;
  compliance_score: number;
  reconciliation_health: number;
  pending_tasks: number;
  overdue_tasks: number;
}

interface ComplianceData {
  month: string;
  score: number;
  checks: number;
  passed: number;
  failed: number;
}

interface ReconciliationData {
  month: string;
  jobs: number;
  matched: number;
  unmatched: number;
  accuracy: number;
}

interface Task {
  id: string;
  title: string;
  type: 'compliance' | 'reconciliation' | 'client' | 'system';
  priority: 'low' | 'medium' | 'high';
  status: 'pending' | 'in_progress' | 'completed' | 'overdue';
  due_date: string;
  assigned_to: string;
  client_name?: string;
}

export default function FirmAdminDashboard() {
  const router = useRouter();
  const { user } = useAuth();
  const [clients, setClients] = useState<Client[]>([]);
  const [stats, setStats] = useState<FirmStats | null>(null);
  const [complianceData, setComplianceData] = useState<ComplianceData[]>([]);
  const [reconciliationData, setReconciliationData] = useState<ReconciliationData[]>([]);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchFirmData();
  }, []);

  const fetchFirmData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockStats: FirmStats = {
        total_clients: 25,
        active_clients: 23,
        total_users: 45,
        total_revenue: 125000,
        monthly_revenue: 12500,
        compliance_score: 87,
        reconciliation_health: 92,
        pending_tasks: 8,
        overdue_tasks: 2,
      };

      const mockClients: Client[] = [
        {
          id: '1',
          name: 'ABC Corporation',
          status: 'active',
          subscription_plan: 'Professional',
          created_at: '2024-01-15',
          last_activity: '2024-09-12',
          compliance_score: 95,
          reconciliation_health: 98,
          monthly_revenue: 2500,
        },
        {
          id: '2',
          name: 'XYZ Industries',
          status: 'active',
          subscription_plan: 'Enterprise',
          created_at: '2024-02-20',
          last_activity: '2024-09-12',
          compliance_score: 78,
          reconciliation_health: 85,
          monthly_revenue: 3500,
        },
        {
          id: '3',
          name: 'Global Services Ltd',
          status: 'active',
          subscription_plan: 'Professional',
          created_at: '2024-03-10',
          last_activity: '2024-09-11',
          compliance_score: 92,
          reconciliation_health: 88,
          monthly_revenue: 2000,
        },
      ];

      const mockComplianceData: ComplianceData[] = [
        { month: 'Jan', score: 82, checks: 45, passed: 37, failed: 8 },
        { month: 'Feb', score: 85, checks: 52, passed: 44, failed: 8 },
        { month: 'Mar', score: 88, checks: 48, passed: 42, failed: 6 },
        { month: 'Apr', score: 90, checks: 55, passed: 50, failed: 5 },
        { month: 'May', score: 87, checks: 50, passed: 43, failed: 7 },
        { month: 'Jun', score: 87, checks: 48, passed: 42, failed: 6 },
      ];

      const mockReconciliationData: ReconciliationData[] = [
        { month: 'Jan', jobs: 120, matched: 108, unmatched: 12, accuracy: 90 },
        { month: 'Feb', jobs: 135, matched: 125, unmatched: 10, accuracy: 93 },
        { month: 'Mar', jobs: 142, matched: 132, unmatched: 10, accuracy: 93 },
        { month: 'Apr', jobs: 158, matched: 148, unmatched: 10, accuracy: 94 },
        { month: 'May', jobs: 145, matched: 135, unmatched: 10, accuracy: 93 },
        { month: 'Jun', jobs: 162, matched: 152, unmatched: 10, accuracy: 94 },
      ];

      const mockTasks: Task[] = [
        {
          id: '1',
          title: 'Q3 Tax Compliance Review',
          type: 'compliance',
          priority: 'high',
          status: 'overdue',
          due_date: '2024-09-10',
          assigned_to: 'John Smith',
          client_name: 'ABC Corporation',
        },
        {
          id: '2',
          title: 'Monthly Reconciliation Report',
          type: 'reconciliation',
          priority: 'medium',
          status: 'pending',
          due_date: '2024-09-15',
          assigned_to: 'Jane Doe',
        },
        {
          id: '3',
          title: 'Client Onboarding - New Corp',
          type: 'client',
          priority: 'high',
          status: 'in_progress',
          due_date: '2024-09-20',
          assigned_to: 'Mike Johnson',
          client_name: 'New Corp',
        },
      ];

      setStats(mockStats);
      setClients(mockClients);
      setComplianceData(mockComplianceData);
      setReconciliationData(mockReconciliationData);
      setTasks(mockTasks);
    } catch (err: any) {
      setError('Failed to load firm data');
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'bg-green-100 text-green-800';
      case 'inactive': return 'bg-gray-100 text-gray-800';
      case 'pending': return 'bg-yellow-100 text-yellow-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high': return 'bg-red-100 text-red-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getTaskStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'bg-green-100 text-green-800';
      case 'in_progress': return 'bg-blue-100 text-blue-800';
      case 'overdue': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  if (isLoading) {
    return (
      <AuthenticatedLayout>
        <div className="flex items-center justify-center min-h-96">
          <div className="text-center">
            <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading firm data...</p>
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
            <h1 className="text-3xl font-bold text-gray-900">Firm Dashboard</h1>
            <p className="text-gray-600">Compliance progress, reconciliation health, and client management</p>
          </div>
          <div className="flex space-x-2">
            <Button onClick={() => router.push('/modules/reconciliation')}>
              <BarChart3 className="mr-2 h-4 w-4" />
              Reconciliation
            </Button>
            <Button variant="outline" onClick={() => router.push('/modules/compliance')}>
              <Shield className="mr-2 h-4 w-4" />
              Compliance
            </Button>
          </div>
        </div>

        {error && (
          <Alert variant="destructive">
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        {/* Key Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Compliance Score</CardTitle>
              <Shield className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.compliance_score || 0}%</div>
              <Progress value={stats?.compliance_score || 0} className="mt-2" />
              <p className="text-xs text-muted-foreground mt-1">
                Overall compliance health
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Reconciliation Health</CardTitle>
              <BarChart3 className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.reconciliation_health || 0}%</div>
              <Progress value={stats?.reconciliation_health || 0} className="mt-2" />
              <p className="text-xs text-muted-foreground mt-1">
                Transaction matching accuracy
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Active Clients</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.active_clients || 0}</div>
              <p className="text-xs text-muted-foreground">
                of {stats?.total_clients || 0} total clients
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Monthly Revenue</CardTitle>
              <DollarSign className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                ${stats?.monthly_revenue?.toLocaleString() || '0'}
              </div>
              <p className="text-xs text-muted-foreground">
                Total: ${stats?.total_revenue?.toLocaleString() || '0'}
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Analytics Tabs */}
        <Tabs defaultValue="overview" className="space-y-4">
          <TabsList>
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="compliance">Compliance</TabsTrigger>
            <TabsTrigger value="reconciliation">Reconciliation</TabsTrigger>
            <TabsTrigger value="clients">Client Management</TabsTrigger>
            <TabsTrigger value="tasks">Tasks & Alerts</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Compliance Trend */}
              <Card>
                <CardHeader>
                  <CardTitle>Compliance Trends</CardTitle>
                  <CardDescription>Monthly compliance scores and checks</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <AreaChart data={complianceData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Area type="monotone" dataKey="score" stackId="1" stroke="#8884d8" fill="#8884d8" />
                    </AreaChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Reconciliation Health */}
              <Card>
                <CardHeader>
                  <CardTitle>Reconciliation Health</CardTitle>
                  <CardDescription>Transaction matching accuracy over time</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={reconciliationData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Line type="monotone" dataKey="accuracy" stroke="#82ca9d" strokeWidth={2} />
                    </LineChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="compliance" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Compliance Checks */}
              <Card>
                <CardHeader>
                  <CardTitle>Compliance Checks</CardTitle>
                  <CardDescription>Passed vs failed compliance checks</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={complianceData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="passed" fill="#82ca9d" />
                      <Bar dataKey="failed" fill="#ff7300" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Compliance Summary */}
              <Card>
                <CardHeader>
                  <CardTitle>Compliance Summary</CardTitle>
                  <CardDescription>Current compliance status</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <CheckCircle className="h-4 w-4 text-green-500" />
                      <span className="text-sm font-medium">Overall Score</span>
                    </div>
                    <span className="text-lg font-bold">{stats?.compliance_score || 0}%</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Target className="h-4 w-4 text-blue-500" />
                      <span className="text-sm font-medium">Target Score</span>
                    </div>
                    <span className="text-lg font-bold">90%</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <AlertTriangle className="h-4 w-4 text-yellow-500" />
                      <span className="text-sm font-medium">Pending Checks</span>
                    </div>
                    <span className="text-lg font-bold">{stats?.pending_tasks || 0}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <AlertTriangle className="h-4 w-4 text-red-500" />
                      <span className="text-sm font-medium">Overdue Tasks</span>
                    </div>
                    <span className="text-lg font-bold">{stats?.overdue_tasks || 0}</span>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="reconciliation" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Reconciliation Analytics</CardTitle>
                <CardDescription>Transaction matching performance and trends</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={400}>
                  <BarChart data={reconciliationData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="month" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="matched" fill="#82ca9d" />
                    <Bar dataKey="unmatched" fill="#ff7300" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="clients" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Client Management</CardTitle>
                <CardDescription>Manage your firm's clients and their performance</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {clients.map((client) => (
                    <div key={client.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className="flex-shrink-0">
                          <Building2 className="h-8 w-8 text-gray-400" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900">{client.name}</h3>
                          <p className="text-sm text-gray-500">
                            Plan: {client.subscription_plan} • Created: {new Date(client.created_at).toLocaleDateString()}
                          </p>
                          <div className="flex items-center space-x-4 mt-1">
                            <div className="flex items-center space-x-1">
                              <Shield className="h-3 w-3 text-blue-500" />
                              <span className="text-xs text-gray-500">
                                Compliance: {client.compliance_score}%
                              </span>
                            </div>
                            <div className="flex items-center space-x-1">
                              <BarChart3 className="h-3 w-3 text-green-500" />
                              <span className="text-xs text-gray-500">
                                Reconciliation: {client.reconciliation_health}%
                              </span>
                            </div>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Badge className={getStatusColor(client.status)}>
                          {client.status}
                        </Badge>
                        <div className="text-right">
                          <p className="text-sm font-medium">
                            ${client.monthly_revenue.toLocaleString()}/month
                          </p>
                        </div>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => router.push(`/clients/${client.id}`)}
                        >
                          View
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="tasks" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Tasks & Alerts</CardTitle>
                <CardDescription>Pending tasks and important alerts</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {tasks.map((task) => (
                    <div key={task.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className="flex-shrink-0">
                          {task.type === 'compliance' ? <Shield className="h-5 w-5 text-blue-500" /> :
                           task.type === 'reconciliation' ? <BarChart3 className="h-5 w-5 text-green-500" /> :
                           task.type === 'client' ? <Users className="h-5 w-5 text-purple-500" /> :
                           <Activity className="h-5 w-5 text-gray-500" />}
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900">{task.title}</h3>
                          <p className="text-sm text-gray-500">
                            Assigned to: {task.assigned_to} • Due: {new Date(task.due_date).toLocaleDateString()}
                          </p>
                          {task.client_name && (
                            <p className="text-xs text-gray-500">
                              Client: {task.client_name}
                            </p>
                          )}
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Badge className={getPriorityColor(task.priority)}>
                          {task.priority}
                        </Badge>
                        <Badge className={getTaskStatusColor(task.status)}>
                          {task.status}
                        </Badge>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => router.push(`/tasks/${task.id}`)}
                        >
                          View
                        </Button>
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
