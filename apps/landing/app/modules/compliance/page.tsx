'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Shield, 
  CheckCircle, 
  AlertTriangle, 
  Clock, 
  FileText,
  Eye,
  Play,
  Settings
} from 'lucide-react';
import { tenantApiMethods, tokenManager } from '@/lib/api';

interface ComplianceCheck {
  id: string;
  name: string;
  framework: string;
  status: 'pending' | 'running' | 'passed' | 'failed' | 'warning';
  created_at: string;
  completed_at?: string;
  total_rules: number;
  passed_rules: number;
  failed_rules: number;
  warning_rules: number;
  progress: number;
}

export default function ComplianceModule() {
  const router = useRouter();
  const [checks, setChecks] = useState<ComplianceCheck[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!tokenManager.isAuthenticated()) {
      router.push('/auth/login');
      return;
    }

    fetchComplianceChecks();
  }, [router]);

  const fetchComplianceChecks = async () => {
    try {
      const response = await tenantApiMethods.getComplianceChecks();
      setChecks(response.data.results || []);
    } catch (err: any) {
      setError('Failed to load compliance checks');
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'passed': return 'bg-green-100 text-green-800';
      case 'failed': return 'bg-red-100 text-red-800';
      case 'warning': return 'bg-yellow-100 text-yellow-800';
      case 'running': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'passed': return <CheckCircle className="h-4 w-4" />;
      case 'failed': return <AlertTriangle className="h-4 w-4" />;
      case 'warning': return <AlertTriangle className="h-4 w-4" />;
      case 'running': return <Clock className="h-4 w-4" />;
      default: return <Clock className="h-4 w-4" />;
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading compliance data...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Compliance</h1>
          <p className="text-gray-600">Monitor and manage your compliance checks and tax obligations</p>
        </div>
        <div className="flex space-x-2">
          <Button onClick={() => router.push('/modules/compliance/checks')}>
            <Play className="mr-2 h-4 w-4" />
            Run Compliance Check
          </Button>
          <Button variant="outline" onClick={() => router.push('/modules/compliance/reports')}>
            <FileText className="mr-2 h-4 w-4" />
            View Reports
          </Button>
        </div>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Checks</CardTitle>
            <Shield className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{checks.length}</div>
            <p className="text-xs text-muted-foreground">
              All time compliance checks
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Passed</CardTitle>
            <CheckCircle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {checks.filter(check => check.status === 'passed').length}
            </div>
            <p className="text-xs text-muted-foreground">
              Successfully passed
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Failed</CardTitle>
            <AlertTriangle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {checks.filter(check => check.status === 'failed').length}
            </div>
            <p className="text-xs text-muted-foreground">
              Require attention
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Warnings</CardTitle>
            <AlertTriangle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {checks.filter(check => check.status === 'warning').length}
            </div>
            <p className="text-xs text-muted-foreground">
              Need review
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Recent Checks */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Compliance Checks</CardTitle>
          <CardDescription>Latest compliance monitoring and validation results</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {checks.slice(0, 5).map((check) => (
              <div key={check.id} className="flex items-center justify-between p-4 border rounded-lg">
                <div className="flex items-center space-x-4">
                  <div className="flex-shrink-0">
                    {getStatusIcon(check.status)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-medium text-gray-900">{check.name}</h3>
                    <p className="text-sm text-gray-500">
                      Framework: {check.framework} • Created: {new Date(check.created_at).toLocaleDateString()}
                    </p>
                    {check.status === 'running' && (
                      <div className="mt-2">
                        <Progress value={check.progress} className="w-32" />
                        <p className="text-xs text-gray-500 mt-1">{check.progress}% complete</p>
                      </div>
                    )}
                    {check.status !== 'running' && (
                      <div className="mt-2 flex space-x-4 text-xs text-gray-500">
                        <span>{check.passed_rules} passed</span>
                        <span>{check.failed_rules} failed</span>
                        <span>{check.warning_rules} warnings</span>
                      </div>
                    )}
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <Badge className={getStatusColor(check.status)}>
                    {check.status}
                  </Badge>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => router.push(`/modules/compliance/checks/${check.id}`)}
                  >
                    <Eye className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            ))}
            {checks.length === 0 && (
              <div className="text-center py-8">
                <Shield className="mx-auto h-12 w-12 text-gray-400" />
                <h3 className="mt-2 text-sm font-medium text-gray-900">No compliance checks</h3>
                <p className="mt-1 text-sm text-gray-500">
                  Get started by running your first compliance check.
                </p>
                <div className="mt-6">
                  <Button onClick={() => router.push('/modules/compliance/checks')}>
                    <Play className="mr-2 h-4 w-4" />
                    Run Compliance Check
                  </Button>
                </div>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
          <CardDescription>Common compliance tasks and shortcuts</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Button 
              variant="outline" 
              className="h-20 flex flex-col items-center justify-center space-y-2"
              onClick={() => router.push('/modules/compliance/checks')}
            >
              <Play className="h-6 w-6" />
              <span>Run Compliance Check</span>
            </Button>
            <Button 
              variant="outline" 
              className="h-20 flex flex-col items-center justify-center space-y-2"
              onClick={() => router.push('/modules/compliance/reports')}
            >
              <FileText className="h-6 w-6" />
              <span>Generate Tax Report</span>
            </Button>
            <Button 
              variant="outline" 
              className="h-20 flex flex-col items-center justify-center space-y-2"
              onClick={() => router.push('/modules/compliance/settings')}
            >
              <Settings className="h-6 w-6" />
              <span>Configure Rules</span>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
