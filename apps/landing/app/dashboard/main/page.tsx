'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import AuthenticatedLayout from '@/components/authenticated-layout';
import { useAuth } from '@/lib/auth-context';
import { 
  BarChart3, 
  FileText, 
  AlertTriangle, 
  CheckCircle, 
  Clock, 
  TrendingUp,
  Users,
  DollarSign,
  Activity,
  Settings
} from 'lucide-react';
import { tenantApiMethods } from '@/lib/api';

interface DashboardStats {
  reconciliation: {
    total_jobs: number;
    completed_jobs: number;
    pending_jobs: number;
    failed_jobs: number;
  };
  compliance: {
    total_checks: number;
    passed_checks: number;
    failed_checks: number;
    pending_checks: number;
  };
  recent_activity: Array<{
    id: string;
    type: string;
    message: string;
    timestamp: string;
    status: 'success' | 'warning' | 'error';
  }>;
}

export default function MainDashboard() {
  const router = useRouter();
  const { user } = useAuth();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    // Redirect to role-specific dashboard
    if (user?.role) {
      switch (user.role) {
        case 'SuperAdmin':
          router.push('/admin/superadmin');
          return;
        case 'PartnerAdmin':
          router.push('/admin/partner');
          return;
        case 'FirmAdmin':
          router.push('/dashboard/firm');
          return;
        case 'ClientUser':
          router.push('/dashboard/client');
          return;
        default:
          // Fallback to generic dashboard
          fetchDashboardData();
      }
    } else {
      fetchDashboardData();
    }
  }, [user, router]);

  const fetchDashboardData = async () => {
    try {
      const response = await tenantApiMethods.getDashboard();
      setStats(response.data);
    } catch (err: any) {
      setError('Failed to load dashboard data');
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'success': return 'text-green-600';
      case 'warning': return 'text-yellow-600';
      case 'error': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'success': return <CheckCircle className="h-4 w-4" />;
      case 'warning': return <AlertTriangle className="h-4 w-4" />;
      case 'error': return <AlertTriangle className="h-4 w-4" />;
      default: return <Clock className="h-4 w-4" />;
    }
  };

  if (isLoading) {
    return (
      <AuthenticatedLayout>
        <div className="flex items-center justify-center min-h-96">
          <div className="text-center">
            <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading dashboard...</p>
          </div>
        </div>
      </AuthenticatedLayout>
    );
  }

  if (error) {
    return (
      <AuthenticatedLayout>
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      </AuthenticatedLayout>
    );
  }

  return (
    <AuthenticatedLayout>
      <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600">Welcome back! Here's what's happening with your account.</p>
        </div>
        <div className="flex space-x-2">
          <Button variant="outline" onClick={() => router.push('/modules/reconciliation')}>
            <BarChart3 className="mr-2 h-4 w-4" />
            Reconciliation
          </Button>
          <Button variant="outline" onClick={() => router.push('/modules/compliance')}>
            <FileText className="mr-2 h-4 w-4" />
            Compliance
          </Button>
        </div>
      </div>

      {/* Stats Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Reconciliation Jobs</CardTitle>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats?.reconciliation.total_jobs || 0}</div>
            <p className="text-xs text-muted-foreground">
              {stats?.reconciliation.completed_jobs || 0} completed
            </p>
            <Progress 
              value={stats?.reconciliation.total_jobs ? 
                (stats.reconciliation.completed_jobs / stats.reconciliation.total_jobs) * 100 : 0
              } 
              className="mt-2" 
            />
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Compliance Checks</CardTitle>
            <FileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats?.compliance.total_checks || 0}</div>
            <p className="text-xs text-muted-foreground">
              {stats?.compliance.passed_checks || 0} passed
            </p>
            <Progress 
              value={stats?.compliance.total_checks ? 
                (stats.compliance.passed_checks / stats.compliance.total_checks) * 100 : 0
              } 
              className="mt-2" 
            />
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Pending Tasks</CardTitle>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {(stats?.reconciliation.pending_jobs || 0) + (stats?.compliance.pending_checks || 0)}
            </div>
            <p className="text-xs text-muted-foreground">
              Requires attention
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Success Rate</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {stats?.reconciliation.total_jobs && stats?.compliance.total_checks ? 
                Math.round(((stats.reconciliation.completed_jobs + stats.compliance.passed_checks) / 
                (stats.reconciliation.total_jobs + stats.compliance.total_checks)) * 100) : 0}%
            </div>
            <p className="text-xs text-muted-foreground">
              Overall performance
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
          <CardDescription>Common tasks and shortcuts</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Button 
              variant="outline" 
              className="h-20 flex flex-col items-center justify-center space-y-2"
              onClick={() => router.push('/modules/reconciliation/import')}
            >
              <BarChart3 className="h-6 w-6" />
              <span>Import Transactions</span>
            </Button>
            <Button 
              variant="outline" 
              className="h-20 flex flex-col items-center justify-center space-y-2"
              onClick={() => router.push('/modules/compliance/checks')}
            >
              <FileText className="h-6 w-6" />
              <span>Run Compliance Check</span>
            </Button>
            <Button 
              variant="outline" 
              className="h-20 flex flex-col items-center justify-center space-y-2"
              onClick={() => router.push('/modules/reporting')}
            >
              <Activity className="h-6 w-6" />
              <span>Generate Report</span>
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Recent Activity */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Activity</CardTitle>
          <CardDescription>Latest updates and notifications</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {stats?.recent_activity?.map((activity) => (
              <div key={activity.id} className="flex items-center space-x-4">
                <div className={`flex-shrink-0 ${getStatusColor(activity.status)}`}>
                  {getStatusIcon(activity.status)}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-gray-900">{activity.message}</p>
                  <p className="text-xs text-gray-500">{activity.timestamp}</p>
                </div>
                <Badge variant="outline">{activity.type}</Badge>
              </div>
            )) || (
              <p className="text-gray-500 text-center py-4">No recent activity</p>
            )}
          </div>
        </CardContent>
      </Card>
      </div>
    </AuthenticatedLayout>
  );
}
