'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Upload, 
  BarChart3, 
  FileText, 
  CheckCircle, 
  Clock, 
  AlertTriangle,
  Eye,
  Download
} from 'lucide-react';
import { tenantApiMethods, tokenManager } from '@/lib/api';
import { aiOperations } from '@/lib/aiClient';

interface ReconciliationJob {
  id: string;
  name: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  created_at: string;
  completed_at?: string;
  total_transactions: number;
  matched_transactions: number;
  unmatched_transactions: number;
  progress: number;
}

export default function ReconciliationModule() {
  const router = useRouter();
  const [jobs, setJobs] = useState<ReconciliationJob[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [isRunningAI, setIsRunningAI] = useState(false);

  useEffect(() => {
    if (!tokenManager.isAuthenticated()) {
      router.push('/auth/login');
      return;
    }

    fetchReconciliationJobs();
  }, [router]);

  const fetchReconciliationJobs = async () => {
    try {
      const response = await tenantApiMethods.getReconciliationJobs();
      setJobs(response.data.results || []);
    } catch (err: any) {
      setError('Failed to load reconciliation jobs');
    } finally {
      setIsLoading(false);
    }
  };

  const runAIReconciliation = async () => {
    setIsRunningAI(true);
    setError('');
    
    try {
      // Get sample transactions for AI reconciliation
      const sampleTransactions = [
        {
          id: 'tx1',
          amount: 1500.00,
          date: '2024-01-15',
          description: 'Office supplies purchase',
          reference: 'INV-001'
        },
        {
          id: 'tx2', 
          amount: 2500.00,
          date: '2024-01-16',
          description: 'Software license renewal',
          reference: 'INV-002'
        }
      ];

      const sampleInvoices = [
        {
          id: 'inv1',
          amount: 1500.00,
          date: '2024-01-15',
          description: 'Office supplies invoice',
          reference: 'INV-001'
        },
        {
          id: 'inv2',
          amount: 2500.00,
          date: '2024-01-16', 
          description: 'Software license invoice',
          reference: 'INV-002'
        }
      ];

      const result = await aiOperations.reconcileTransactions(
        sampleTransactions,
        sampleInvoices,
        [],
        {
          amount_tolerance: 0.01,
          date_tolerance_days: 1,
          description_similarity_threshold: 0.8
        }
      );

      if (result.status === 'SUCCESS' && result.result) {
        // Create a new reconciliation job entry
        const newJob: ReconciliationJob = {
          id: `ai-job-${Date.now()}`,
          name: `AI Reconciliation - ${new Date().toLocaleDateString()}`,
          status: 'completed',
          created_at: new Date().toISOString(),
          completed_at: new Date().toISOString(),
          total_transactions: result.result.summary.total_transactions,
          matched_transactions: result.result.summary.matched_count,
          unmatched_transactions: result.result.summary.unmatched_count,
          progress: 100
        };

        setJobs(prev => [newJob, ...prev]);
      } else {
        setError(result.message || 'AI reconciliation failed');
      }
    } catch (err: any) {
      setError('Failed to run AI reconciliation: ' + err.message);
    } finally {
      setIsRunningAI(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'bg-green-100 text-green-800';
      case 'running': return 'bg-blue-100 text-blue-800';
      case 'failed': return 'bg-red-100 text-red-800';
      default: return 'bg-yellow-100 text-yellow-800';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed': return <CheckCircle className="h-4 w-4" />;
      case 'running': return <Clock className="h-4 w-4" />;
      case 'failed': return <AlertTriangle className="h-4 w-4" />;
      default: return <Clock className="h-4 w-4" />;
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading reconciliation data...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Reconciliation</h1>
          <p className="text-gray-600">Manage and monitor your transaction reconciliation processes</p>
        </div>
        <div className="flex space-x-2">
          <Button 
            onClick={runAIReconciliation}
            disabled={isRunningAI}
            className="bg-blue-600 hover:bg-blue-700"
          >
            {isRunningAI ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Running AI...
              </>
            ) : (
              <>
                <BarChart3 className="mr-2 h-4 w-4" />
                Run AI Reconciliation
              </>
            )}
          </Button>
          <Button onClick={() => router.push('/modules/reconciliation/import')}>
            <Upload className="mr-2 h-4 w-4" />
            Import Transactions
          </Button>
          <Button variant="outline" onClick={() => router.push('/modules/reconciliation/jobs')}>
            <BarChart3 className="mr-2 h-4 w-4" />
            View All Jobs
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
            <CardTitle className="text-sm font-medium">Total Jobs</CardTitle>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{jobs.length}</div>
            <p className="text-xs text-muted-foreground">
              All time reconciliation jobs
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Completed</CardTitle>
            <CheckCircle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {jobs.filter(job => job.status === 'completed').length}
            </div>
            <p className="text-xs text-muted-foreground">
              Successfully processed
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">In Progress</CardTitle>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {jobs.filter(job => job.status === 'running' || job.status === 'pending').length}
            </div>
            <p className="text-xs text-muted-foreground">
              Currently processing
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
              {jobs.filter(job => job.status === 'failed').length}
            </div>
            <p className="text-xs text-muted-foreground">
              Require attention
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Recent Jobs */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Reconciliation Jobs</CardTitle>
          <CardDescription>Latest reconciliation processing jobs</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {jobs.slice(0, 5).map((job) => (
              <div key={job.id} className="flex items-center justify-between p-4 border rounded-lg">
                <div className="flex items-center space-x-4">
                  <div className="flex-shrink-0">
                    {getStatusIcon(job.status)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-medium text-gray-900">{job.name}</h3>
                    <p className="text-sm text-gray-500">
                      Created: {new Date(job.created_at).toLocaleDateString()}
                    </p>
                    {job.status === 'running' && (
                      <div className="mt-2">
                        <Progress value={job.progress} className="w-32" />
                        <p className="text-xs text-gray-500 mt-1">{job.progress}% complete</p>
                      </div>
                    )}
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <Badge className={getStatusColor(job.status)}>
                    {job.status}
                  </Badge>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => router.push(`/modules/reconciliation/jobs/${job.id}`)}
                  >
                    <Eye className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            ))}
            {jobs.length === 0 && (
              <div className="text-center py-8">
                <BarChart3 className="mx-auto h-12 w-12 text-gray-400" />
                <h3 className="mt-2 text-sm font-medium text-gray-900">No reconciliation jobs</h3>
                <p className="mt-1 text-sm text-gray-500">
                  Get started by importing your first transaction file.
                </p>
                <div className="mt-6">
                  <Button onClick={() => router.push('/modules/reconciliation/import')}>
                    <Upload className="mr-2 h-4 w-4" />
                    Import Transactions
                  </Button>
                </div>
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
