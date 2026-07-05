'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Shield, 
  TrendingUp, 
  TrendingDown, 
  AlertTriangle, 
  CheckCircle, 
  Info,
  RefreshCw,
  Eye,
  Download,
  BarChart3,
  Target,
  Award,
  Clock,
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
  Cell
} from 'recharts';

interface ComplianceScore {
  overall: number;
  vat: number;
  gst: number;
  income_tax: number;
  corporate_tax: number;
  payroll_tax: number;
  sales_tax: number;
}

interface ComplianceTrend {
  date: string;
  score: number;
  risk_level: 'low' | 'medium' | 'high';
  issues_count: number;
}

interface ComplianceIssue {
  id: string;
  type: 'error' | 'warning' | 'info';
  category: string;
  description: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  status: 'open' | 'in_progress' | 'resolved';
  created_at: string;
  due_date?: string;
  ai_confidence: number;
  recommendation: string;
}

interface ComplianceRecommendation {
  id: string;
  title: string;
  description: string;
  impact: 'high' | 'medium' | 'low';
  effort: 'low' | 'medium' | 'high';
  priority: 'urgent' | 'high' | 'medium' | 'low';
  category: string;
  estimated_savings?: number;
  deadline?: string;
}

interface AIComplianceScorecardProps {
  tenantId?: string;
  refreshInterval?: number;
  showDetails?: boolean;
  compact?: boolean;
}

export default function AIComplianceScorecard({ 
  tenantId, 
  refreshInterval = 300000, // 5 minutes
  showDetails = true,
  compact = false 
}: AIComplianceScorecardProps) {
  const [scores, setScores] = useState<ComplianceScore | null>(null);
  const [trends, setTrends] = useState<ComplianceTrend[]>([]);
  const [issues, setIssues] = useState<ComplianceIssue[]>([]);
  const [recommendations, setRecommendations] = useState<ComplianceRecommendation[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);

  useEffect(() => {
    fetchComplianceData();
    
    if (refreshInterval > 0) {
      const interval = setInterval(fetchComplianceData, refreshInterval);
      return () => clearInterval(interval);
    }
  }, [tenantId, refreshInterval]);

  const fetchComplianceData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockScores: ComplianceScore = {
        overall: 87,
        vat: 92,
        gst: 85,
        income_tax: 88,
        corporate_tax: 90,
        payroll_tax: 83,
        sales_tax: 89,
      };

      const mockTrends: ComplianceTrend[] = [
        { date: '2024-09-06', score: 82, risk_level: 'medium', issues_count: 8 },
        { date: '2024-09-07', score: 84, risk_level: 'medium', issues_count: 7 },
        { date: '2024-09-08', score: 85, risk_level: 'medium', issues_count: 6 },
        { date: '2024-09-09', score: 86, risk_level: 'low', issues_count: 5 },
        { date: '2024-09-10', score: 87, risk_level: 'low', issues_count: 4 },
        { date: '2024-09-11', score: 87, risk_level: 'low', issues_count: 4 },
        { date: '2024-09-12', score: 87, risk_level: 'low', issues_count: 3 },
      ];

      const mockIssues: ComplianceIssue[] = [
        {
          id: '1',
          type: 'warning',
          category: 'VAT',
          description: 'Missing VAT registration for EU operations',
          severity: 'medium',
          status: 'open',
          created_at: '2024-09-10T10:00:00Z',
          due_date: '2024-09-20T23:59:59Z',
          ai_confidence: 94,
          recommendation: 'Register for VAT in Germany and France to comply with EU regulations',
        },
        {
          id: '2',
          type: 'error',
          category: 'Income Tax',
          description: 'Incorrect tax calculation for Q3 2024',
          severity: 'high',
          status: 'in_progress',
          created_at: '2024-09-08T14:30:00Z',
          due_date: '2024-09-15T23:59:59Z',
          ai_confidence: 98,
          recommendation: 'Recalculate Q3 income tax using updated rates and deductions',
        },
        {
          id: '3',
          type: 'info',
          category: 'GST',
          description: 'Consider quarterly GST filing for better cash flow',
          severity: 'low',
          status: 'open',
          created_at: '2024-09-12T09:15:00Z',
          ai_confidence: 87,
          recommendation: 'Switch to quarterly GST filing to improve cash flow management',
        },
      ];

      const mockRecommendations: ComplianceRecommendation[] = [
        {
          id: '1',
          title: 'Implement Automated Tax Calculations',
          description: 'Use AI-powered tax calculation engine to reduce errors and improve accuracy',
          impact: 'high',
          effort: 'medium',
          priority: 'high',
          category: 'Automation',
          estimated_savings: 15000,
          deadline: '2024-10-15',
        },
        {
          id: '2',
          title: 'Set up Real-time Compliance Monitoring',
          description: 'Implement continuous compliance monitoring with AI alerts',
          impact: 'high',
          effort: 'high',
          priority: 'medium',
          category: 'Monitoring',
          estimated_savings: 25000,
        },
        {
          id: '3',
          title: 'Optimize Tax Deductions',
          description: 'Review and optimize tax deductions to maximize savings',
          impact: 'medium',
          effort: 'low',
          priority: 'medium',
          category: 'Optimization',
          estimated_savings: 8000,
        },
      ];

      setScores(mockScores);
      setTrends(mockTrends);
      setIssues(mockIssues);
      setRecommendations(mockRecommendations);
      setLastUpdated(new Date());
    } catch (err: any) {
      setError('Failed to load compliance data');
    } finally {
      setIsLoading(false);
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 90) return 'text-green-600';
    if (score >= 80) return 'text-yellow-600';
    if (score >= 70) return 'text-orange-600';
    return 'text-red-600';
  };

  const getScoreBgColor = (score: number) => {
    if (score >= 90) return 'bg-green-100';
    if (score >= 80) return 'bg-yellow-100';
    if (score >= 70) return 'bg-orange-100';
    return 'bg-red-100';
  };

  const getRiskColor = (risk: string) => {
    switch (risk) {
      case 'low': return 'bg-green-100 text-green-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      case 'high': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'bg-red-100 text-red-800';
      case 'high': return 'bg-orange-100 text-orange-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      case 'low': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'urgent': return 'bg-red-100 text-red-800';
      case 'high': return 'bg-orange-100 text-orange-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      case 'low': return 'bg-green-100 text-green-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getImpactColor = (impact: string) => {
    switch (impact) {
      case 'high': return 'text-green-600';
      case 'medium': return 'text-yellow-600';
      case 'low': return 'text-gray-600';
      default: return 'text-gray-600';
    }
  };

  if (isLoading) {
    return (
      <Card>
        <CardContent className="p-6">
          <div className="flex items-center justify-center">
            <RefreshCw className="h-8 w-8 animate-spin text-gray-400" />
            <span className="ml-2 text-gray-600">Loading compliance data...</span>
          </div>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card>
        <CardContent className="p-6">
          <Alert variant="destructive">
            <AlertTriangle className="h-4 w-4" />
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    );
  }

  if (compact) {
    return (
      <Card>
        <CardHeader className="pb-3">
          <div className="flex items-center justify-between">
            <CardTitle className="text-lg flex items-center space-x-2">
              <Shield className="h-5 w-5 text-blue-500" />
              <span>AI Compliance Score</span>
            </CardTitle>
            <Badge className={getRiskColor(trends[trends.length - 1]?.risk_level || 'low')}>
              {trends[trends.length - 1]?.risk_level || 'low'} risk
            </Badge>
          </div>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className={`text-3xl font-bold ${getScoreColor(scores?.overall || 0)}`}>
                {scores?.overall || 0}%
              </div>
              <div className="text-sm text-gray-600">
                <div>Overall Score</div>
                <div className="flex items-center space-x-1">
                  {trends.length > 1 && (
                    <>
                      {trends[trends.length - 1].score > trends[trends.length - 2].score ? (
                        <TrendingUp className="h-3 w-3 text-green-500" />
                      ) : (
                        <TrendingDown className="h-3 w-3 text-red-500" />
                      )}
                      <span className="text-xs">
                        {Math.abs(trends[trends.length - 1].score - trends[trends.length - 2].score)}%
                      </span>
                    </>
                  )}
                </div>
              </div>
            </div>
            <div className="text-right text-sm text-gray-600">
              <div>{issues.filter(i => i.status === 'open').length} open issues</div>
              <div>{recommendations.length} recommendations</div>
            </div>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      {/* Main Scorecard */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle className="flex items-center space-x-2">
                <Shield className="h-6 w-6 text-blue-500" />
                <span>AI Compliance Scorecard</span>
              </CardTitle>
              <CardDescription>
                Real-time compliance monitoring with AI-powered insights
                {lastUpdated && (
                  <span className="ml-2 text-xs text-gray-500">
                    Last updated: {lastUpdated.toLocaleTimeString()}
                  </span>
                )}
              </CardDescription>
            </div>
            <div className="flex items-center space-x-2">
              <Button variant="outline" size="sm" onClick={fetchComplianceData}>
                <RefreshCw className="h-4 w-4" />
              </Button>
              <Badge className={getRiskColor(trends[trends.length - 1]?.risk_level || 'low')}>
                {trends[trends.length - 1]?.risk_level || 'low'} risk
              </Badge>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {/* Overall Score */}
            <div className="text-center">
              <div className={`text-4xl font-bold ${getScoreColor(scores?.overall || 0)}`}>
                {scores?.overall || 0}%
              </div>
              <div className="text-sm text-gray-600 mt-1">Overall Score</div>
              <Progress value={scores?.overall || 0} className="mt-2" />
            </div>

            {/* Trend Chart */}
            <div className="md:col-span-2 lg:col-span-3">
              <ResponsiveContainer width="100%" height={120}>
                <LineChart data={trends}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" hide />
                  <YAxis hide />
                  <Tooltip />
                  <Line 
                    type="monotone" 
                    dataKey="score" 
                    stroke="#3b82f6" 
                    strokeWidth={2}
                    dot={{ fill: '#3b82f6', strokeWidth: 2, r: 4 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Detailed Scores */}
          {showDetails && (
            <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
              {scores && Object.entries(scores).filter(([key]) => key !== 'overall').map(([key, value]) => (
                <div key={key} className="text-center">
                  <div className={`text-2xl font-bold ${getScoreColor(value)}`}>
                    {value}%
                  </div>
                  <div className="text-xs text-gray-600 mt-1">
                    {key.replace('_', ' ').toUpperCase()}
                  </div>
                  <Progress value={value} className="mt-1" />
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {showDetails && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Issues */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <AlertTriangle className="h-5 w-5 text-orange-500" />
                <span>Compliance Issues</span>
                <Badge variant="outline">{issues.filter(i => i.status === 'open').length} open</Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {issues.slice(0, 5).map((issue) => (
                  <div key={issue.id} className="flex items-start space-x-3 p-3 border rounded-lg">
                    <div className={`flex-shrink-0 ${
                      issue.type === 'error' ? 'text-red-500' :
                      issue.type === 'warning' ? 'text-yellow-500' : 'text-blue-500'
                    }`}>
                      {issue.type === 'error' ? <AlertTriangle className="h-4 w-4" /> :
                       issue.type === 'warning' ? <AlertTriangle className="h-4 w-4" /> :
                       <Info className="h-4 w-4" />}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center space-x-2">
                        <h4 className="text-sm font-medium text-gray-900">{issue.category}</h4>
                        <Badge className={getSeverityColor(issue.severity)}>
                          {issue.severity}
                        </Badge>
                        <Badge variant="outline">
                          {Math.round(issue.ai_confidence)}% AI
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-600 mt-1">{issue.description}</p>
                      <p className="text-xs text-gray-500 mt-1">{issue.recommendation}</p>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Recommendations */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Zap className="h-5 w-5 text-purple-500" />
                <span>AI Recommendations</span>
                <Badge variant="outline">{recommendations.length} total</Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {recommendations.slice(0, 5).map((rec) => (
                  <div key={rec.id} className="p-3 border rounded-lg">
                    <div className="flex items-start justify-between">
                      <div className="flex-1 min-w-0">
                        <h4 className="text-sm font-medium text-gray-900">{rec.title}</h4>
                        <p className="text-sm text-gray-600 mt-1">{rec.description}</p>
                        <div className="flex items-center space-x-2 mt-2">
                          <Badge className={getPriorityColor(rec.priority)}>
                            {rec.priority}
                          </Badge>
                          <span className="text-xs text-gray-500">
                            Impact: <span className={getImpactColor(rec.impact)}>{rec.impact}</span>
                          </span>
                          <span className="text-xs text-gray-500">
                            Effort: {rec.effort}
                          </span>
                        </div>
                      </div>
                      {rec.estimated_savings && (
                        <div className="text-right">
                          <div className="text-sm font-medium text-green-600">
                            ${rec.estimated_savings.toLocaleString()}
                          </div>
                          <div className="text-xs text-gray-500">savings</div>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
