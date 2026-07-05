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
  DollarSign,
  Calendar,
  Upload,
  Download,
  Eye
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

interface ComplianceReport {
  id: string;
  title: string;
  type: 'VAT' | 'GST' | 'Income Tax' | 'Corporate Tax';
  status: 'completed' | 'pending' | 'overdue' | 'in_review';
  due_date: string;
  submitted_date?: string;
  score: number;
  issues: number;
  last_updated: string;
}

interface ReconciliationStatus {
  id: string;
  period: string;
  status: 'completed' | 'in_progress' | 'pending' | 'failed';
  accuracy: number;
  matched_transactions: number;
  total_transactions: number;
  unmatched_transactions: number;
  ai_confidence: number;
  last_run: string;
  next_scheduled: string;
}

interface TaxHealth {
  overall_score: number;
  vat_compliance: number;
  gst_compliance: number;
  income_tax_compliance: number;
  corporate_tax_compliance: number;
  last_assessment: string;
  next_assessment: string;
  risk_level: 'low' | 'medium' | 'high';
}

interface ClientStats {
  total_transactions: number;
  reconciled_transactions: number;
  pending_reconciliation: number;
  compliance_score: number;
  tax_health_score: number;
  overdue_reports: number;
  upcoming_deadlines: number;
  monthly_savings: number;
}

interface TransactionData {
  month: string;
  total: number;
  reconciled: number;
  unmatched: number;
  accuracy: number;
}

interface ComplianceData {
  month: string;
  score: number;
  reports: number;
  issues: number;
}

export default function ClientUserDashboard() {
  const router = useRouter();
  const { user } = useAuth();
  const [complianceReports, setComplianceReports] = useState<ComplianceReport[]>([]);
  const [reconciliationStatus, setReconciliationStatus] = useState<ReconciliationStatus[]>([]);
  const [taxHealth, setTaxHealth] = useState<TaxHealth | null>(null);
  const [stats, setStats] = useState<ClientStats | null>(null);
  const [transactionData, setTransactionData] = useState<TransactionData[]>([]);
  const [complianceData, setComplianceData] = useState<ComplianceData[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchClientData();
  }, []);

  const fetchClientData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockStats: ClientStats = {
        total_transactions: 15420,
        reconciled_transactions: 14250,
        pending_reconciliation: 1170,
        compliance_score: 88,
        tax_health_score: 92,
        overdue_reports: 1,
        upcoming_deadlines: 3,
        monthly_savings: 2500,
      };

      const mockTaxHealth: TaxHealth = {
        overall_score: 92,
        vat_compliance: 95,
        gst_compliance: 88,
        income_tax_compliance: 90,
        corporate_tax_compliance: 94,
        last_assessment: '2024-08-15',
        next_assessment: '2024-10-15',
        risk_level: 'low',
      };

      const mockComplianceReports: ComplianceReport[] = [
        {
          id: '1',
          title: 'Q3 2024 VAT Return',
          type: 'VAT',
          status: 'completed',
          due_date: '2024-09-30',
          submitted_date: '2024-09-25',
          score: 95,
          issues: 0,
          last_updated: '2024-09-25',
        },
        {
          id: '2',
          title: 'September GST Filing',
          type: 'GST',
          status: 'in_review',
          due_date: '2024-10-20',
          score: 88,
          issues: 2,
          last_updated: '2024-09-12',
        },
        {
          id: '3',
          title: 'Annual Income Tax Return',
          type: 'Income Tax',
          status: 'overdue',
          due_date: '2024-09-15',
          score: 75,
          issues: 5,
          last_updated: '2024-09-10',
        },
      ];

      const mockReconciliationStatus: ReconciliationStatus[] = [
        {
          id: '1',
          period: 'September 2024',
          status: 'completed',
          accuracy: 96,
          matched_transactions: 1250,
          total_transactions: 1300,
          unmatched_transactions: 50,
          ai_confidence: 94,
          last_run: '2024-09-12',
          next_scheduled: '2024-10-01',
        },
        {
          id: '2',
          period: 'August 2024',
          status: 'completed',
          accuracy: 94,
          matched_transactions: 1180,
          total_transactions: 1250,
          unmatched_transactions: 70,
          ai_confidence: 91,
          last_run: '2024-08-31',
          next_scheduled: '2024-09-01',
        },
      ];

      const mockTransactionData: TransactionData[] = [
        { month: 'Jan', total: 1200, reconciled: 1150, unmatched: 50, accuracy: 96 },
        { month: 'Feb', total: 1350, reconciled: 1280, unmatched: 70, accuracy: 95 },
        { month: 'Mar', total: 1420, reconciled: 1350, unmatched: 70, accuracy: 95 },
        { month: 'Apr', total: 1380, reconciled: 1320, unmatched: 60, accuracy: 96 },
        { month: 'May', total: 1450, reconciled: 1380, unmatched: 70, accuracy: 95 },
        { month: 'Jun', total: 1300, reconciled: 1250, unmatched: 50, accuracy: 96 },
      ];

      const mockComplianceData: ComplianceData[] = [
        { month: 'Jan', score: 85, reports: 3, issues: 2 },
        { month: 'Feb', score: 88, reports: 4, issues: 1 },
        { month: 'Mar', score: 90, reports: 3, issues: 1 },
        { month: 'Apr', score: 92, reports: 4, issues: 0 },
        { month: 'May', score: 88, reports: 3, issues: 2 },
        { month: 'Jun', score: 88, reports: 4, issues: 1 },
      ];

      setStats(mockStats);
      setTaxHealth(mockTaxHealth);
      setComplianceReports(mockComplianceReports);
      setReconciliationStatus(mockReconciliationStatus);
      setTransactionData(mockTransactionData);
      setComplianceData(mockComplianceData);
    } catch (err: any) {
      setError('Failed to load client data');
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'bg-green-100 text-green-800';
      case 'in_progress': return 'bg-blue-100 text-blue-800';
      case 'pending': return 'bg-yellow-100 text-yellow-800';
      case 'overdue': return 'bg-red-100 text-red-800';
      case 'in_review': return 'bg-purple-100 text-purple-800';
      case 'failed': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getRiskColor = (risk: string) => {
    switch (risk) {
      case 'low': return 'bg-green-100 text-green-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      case 'high': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getTypeColor = (type: string) => {
    switch (type) {
      case 'VAT': return 'bg-blue-100 text-blue-800';
      case 'GST': return 'bg-green-100 text-green-800';
      case 'Income Tax': return 'bg-purple-100 text-purple-800';
      case 'Corporate Tax': return 'bg-orange-100 text-orange-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  if (isLoading) {
    return (
      <AuthenticatedLayout>
        <div className="flex items-center justify-center min-h-96">
          <div className="text-center">
            <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading client data...</p>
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
            <h1 className="text-3xl font-bold text-gray-900">Client Dashboard</h1>
            <p className="text-gray-600">Compliance reports, AI reconciliation status, and tax health monitoring</p>
          </div>
          <div className="flex space-x-2">
            <Button onClick={() => router.push('/modules/reconciliation/import')}>
              <Upload className="mr-2 h-4 w-4" />
              Import Transactions
            </Button>
            <Button variant="outline" onClick={() => router.push('/modules/compliance')}>
              <Shield className="mr-2 h-4 w-4" />
              Compliance Center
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
              <CardTitle className="text-sm font-medium">Tax Health Score</CardTitle>
              <Shield className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{taxHealth?.overall_score || 0}%</div>
              <Progress value={taxHealth?.overall_score || 0} className="mt-2" />
              <p className="text-xs text-muted-foreground mt-1">
                Risk Level: <Badge className={getRiskColor(taxHealth?.risk_level || 'low')}>
                  {taxHealth?.risk_level || 'low'}
                </Badge>
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Reconciliation Accuracy</CardTitle>
              <BarChart3 className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {reconciliationStatus.length > 0 ? reconciliationStatus[0].accuracy : 0}%
              </div>
              <p className="text-xs text-muted-foreground">
                {stats?.reconciled_transactions || 0} of {stats?.total_transactions || 0} transactions
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Monthly Savings</CardTitle>
              <DollarSign className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                ${stats?.monthly_savings?.toLocaleString() || '0'}
              </div>
              <p className="text-xs text-muted-foreground">
                Through automated reconciliation
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Upcoming Deadlines</CardTitle>
              <Calendar className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.upcoming_deadlines || 0}</div>
              <p className="text-xs text-muted-foreground">
                {stats?.overdue_reports || 0} overdue reports
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Analytics Tabs */}
        <Tabs defaultValue="overview" className="space-y-4">
          <TabsList>
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="reconciliation">AI Reconciliation</TabsTrigger>
            <TabsTrigger value="compliance">Compliance Reports</TabsTrigger>
            <TabsTrigger value="tax-health">Tax Health</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Transaction Reconciliation Trend */}
              <Card>
                <CardHeader>
                  <CardTitle>Reconciliation Trends</CardTitle>
                  <CardDescription>Monthly transaction reconciliation accuracy</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <AreaChart data={transactionData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Area type="monotone" dataKey="accuracy" stackId="1" stroke="#8884d8" fill="#8884d8" />
                    </AreaChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Tax Health Breakdown */}
              <Card>
                <CardHeader>
                  <CardTitle>Tax Health Breakdown</CardTitle>
                  <CardDescription>Compliance scores by tax type</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Shield className="h-4 w-4 text-blue-500" />
                      <span className="text-sm font-medium">VAT Compliance</span>
                    </div>
                    <span className="text-lg font-bold">{taxHealth?.vat_compliance || 0}%</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Shield className="h-4 w-4 text-green-500" />
                      <span className="text-sm font-medium">GST Compliance</span>
                    </div>
                    <span className="text-lg font-bold">{taxHealth?.gst_compliance || 0}%</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Shield className="h-4 w-4 text-purple-500" />
                      <span className="text-sm font-medium">Income Tax</span>
                    </div>
                    <span className="text-lg font-bold">{taxHealth?.income_tax_compliance || 0}%</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Shield className="h-4 w-4 text-orange-500" />
                      <span className="text-sm font-medium">Corporate Tax</span>
                    </div>
                    <span className="text-lg font-bold">{taxHealth?.corporate_tax_compliance || 0}%</span>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="reconciliation" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Reconciliation Performance */}
              <Card>
                <CardHeader>
                  <CardTitle>Reconciliation Performance</CardTitle>
                  <CardDescription>Transaction matching accuracy over time</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={transactionData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Line type="monotone" dataKey="accuracy" stroke="#8884d8" strokeWidth={2} />
                    </LineChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Current Reconciliation Status */}
              <Card>
                <CardHeader>
                  <CardTitle>Current Reconciliation Status</CardTitle>
                  <CardDescription>Latest reconciliation job details</CardDescription>
                </CardHeader>
                <CardContent>
                  {reconciliationStatus.length > 0 && (
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium">Period</span>
                        <span className="text-sm">{reconciliationStatus[0].period}</span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium">Status</span>
                        <Badge className={getStatusColor(reconciliationStatus[0].status)}>
                          {reconciliationStatus[0].status}
                        </Badge>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium">Accuracy</span>
                        <span className="text-sm font-bold">{reconciliationStatus[0].accuracy}%</span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium">AI Confidence</span>
                        <span className="text-sm font-bold">{reconciliationStatus[0].ai_confidence}%</span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium">Matched</span>
                        <span className="text-sm">
                          {reconciliationStatus[0].matched_transactions} / {reconciliationStatus[0].total_transactions}
                        </span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium">Unmatched</span>
                        <span className="text-sm text-red-600">
                          {reconciliationStatus[0].unmatched_transactions}
                        </span>
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="compliance" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Compliance Reports</CardTitle>
                <CardDescription>Track your compliance reports and deadlines</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {complianceReports.map((report) => (
                    <div key={report.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className="flex-shrink-0">
                          <FileText className="h-8 w-8 text-gray-400" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900">{report.title}</h3>
                          <p className="text-sm text-gray-500">
                            Due: {new Date(report.due_date).toLocaleDateString()}
                            {report.submitted_date && (
                              <span> • Submitted: {new Date(report.submitted_date).toLocaleDateString()}</span>
                            )}
                          </p>
                          <div className="flex items-center space-x-4 mt-1">
                            <div className="flex items-center space-x-1">
                              <Target className="h-3 w-3 text-blue-500" />
                              <span className="text-xs text-gray-500">
                                Score: {report.score}%
                              </span>
                            </div>
                            {report.issues > 0 && (
                              <div className="flex items-center space-x-1">
                                <AlertTriangle className="h-3 w-3 text-red-500" />
                                <span className="text-xs text-red-500">
                                  {report.issues} issues
                                </span>
                              </div>
                            )}
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Badge className={getTypeColor(report.type)}>
                          {report.type}
                        </Badge>
                        <Badge className={getStatusColor(report.status)}>
                          {report.status}
                        </Badge>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => router.push(`/modules/compliance/reports/${report.id}`)}
                        >
                          <Eye className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="tax-health" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Tax Health Trends */}
              <Card>
                <CardHeader>
                  <CardTitle>Compliance Trends</CardTitle>
                  <CardDescription>Monthly compliance scores and issues</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={complianceData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="score" fill="#8884d8" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Tax Health Summary */}
              <Card>
                <CardHeader>
                  <CardTitle>Tax Health Summary</CardTitle>
                  <CardDescription>Overall tax compliance status</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Award className="h-4 w-4 text-green-500" />
                      <span className="text-sm font-medium">Overall Score</span>
                    </div>
                    <span className="text-lg font-bold">{taxHealth?.overall_score || 0}%</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Target className="h-4 w-4 text-blue-500" />
                      <span className="text-sm font-medium">Risk Level</span>
                    </div>
                    <Badge className={getRiskColor(taxHealth?.risk_level || 'low')}>
                      {taxHealth?.risk_level || 'low'}
                    </Badge>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Calendar className="h-4 w-4 text-purple-500" />
                      <span className="text-sm font-medium">Last Assessment</span>
                    </div>
                    <span className="text-sm">
                      {taxHealth?.last_assessment ? new Date(taxHealth.last_assessment).toLocaleDateString() : 'N/A'}
                    </span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Clock className="h-4 w-4 text-orange-500" />
                      <span className="text-sm font-medium">Next Assessment</span>
                    </div>
                    <span className="text-sm">
                      {taxHealth?.next_assessment ? new Date(taxHealth.next_assessment).toLocaleDateString() : 'N/A'}
                    </span>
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
