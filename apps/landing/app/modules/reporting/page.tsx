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
import { 
  Dialog, 
  DialogContent, 
  DialogDescription, 
  DialogHeader, 
  DialogTitle, 
  DialogTrigger 
} from '@/components/ui/dialog';
import AuthenticatedLayout from '@/components/authenticated-layout';
import { useAuth } from '@/lib/auth-context';
import { 
  FileText, 
  Download, 
  Calendar,
  Filter,
  BarChart3,
  PieChart,
  TrendingUp,
  Users,
  DollarSign,
  Shield,
  Clock,
  CheckCircle,
  AlertTriangle,
  Plus,
  Eye,
  Edit,
  Trash2,
  RefreshCw,
  Settings,
  Mail,
  Bell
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

interface Report {
  id: string;
  name: string;
  type: 'reconciliation' | 'compliance' | 'financial' | 'audit' | 'custom';
  status: 'draft' | 'generating' | 'completed' | 'failed';
  created_at: string;
  generated_at?: string;
  created_by: string;
  format: 'PDF' | 'Excel' | 'CSV';
  size: number;
  download_count: number;
  last_downloaded?: string;
  parameters: Record<string, any>;
  description: string;
}

interface ScheduledReport {
  id: string;
  name: string;
  type: string;
  frequency: 'daily' | 'weekly' | 'monthly' | 'quarterly';
  next_run: string;
  last_run?: string;
  status: 'active' | 'paused' | 'failed';
  recipients: string[];
  format: 'PDF' | 'Excel' | 'CSV';
  created_by: string;
  created_at: string;
}

interface ReportTemplate {
  id: string;
  name: string;
  type: string;
  description: string;
  parameters: Array<{
    name: string;
    type: 'date' | 'select' | 'text' | 'number';
    required: boolean;
    options?: string[];
  }>;
  preview_data: any[];
}

export default function ReportingPage() {
  const router = useRouter();
  const { user } = useAuth();
  const [reports, setReports] = useState<Report[]>([]);
  const [scheduledReports, setScheduledReports] = useState<ScheduledReport[]>([]);
  const [templates, setTemplates] = useState<ReportTemplate[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [selectedTemplate, setSelectedTemplate] = useState<ReportTemplate | null>(null);
  const [reportParameters, setReportParameters] = useState<Record<string, any>>({});
  const [isGenerating, setIsGenerating] = useState(false);

  useEffect(() => {
    fetchReportingData();
  }, []);

  const fetchReportingData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockReports: Report[] = [
        {
          id: '1',
          name: 'Q3 2024 Reconciliation Summary',
          type: 'reconciliation',
          status: 'completed',
          created_at: '2024-09-12T10:00:00Z',
          generated_at: '2024-09-12T10:05:00Z',
          created_by: 'John Smith',
          format: 'PDF',
          size: 2048576, // 2MB
          download_count: 5,
          last_downloaded: '2024-09-12T14:30:00Z',
          parameters: {
            start_date: '2024-07-01',
            end_date: '2024-09-30',
            include_unmatched: true,
          },
          description: 'Comprehensive reconciliation report for Q3 2024',
        },
        {
          id: '2',
          name: 'Monthly Compliance Report',
          type: 'compliance',
          status: 'completed',
          created_at: '2024-09-01T09:00:00Z',
          generated_at: '2024-09-01T09:03:00Z',
          created_by: 'Jane Doe',
          format: 'Excel',
          size: 1536000, // 1.5MB
          download_count: 12,
          last_downloaded: '2024-09-10T16:45:00Z',
          parameters: {
            month: '2024-09',
            jurisdiction: 'US',
            include_recommendations: true,
          },
          description: 'Monthly tax compliance status and recommendations',
        },
        {
          id: '3',
          name: 'Financial Performance Analysis',
          type: 'financial',
          status: 'generating',
          created_at: '2024-09-12T15:00:00Z',
          created_by: 'Mike Johnson',
          format: 'PDF',
          size: 0,
          download_count: 0,
          parameters: {
            year: '2024',
            quarter: 'Q3',
            include_forecasts: true,
          },
          description: 'Financial performance analysis with forecasts',
        },
      ];

      const mockScheduledReports: ScheduledReport[] = [
        {
          id: '1',
          name: 'Weekly Reconciliation Report',
          type: 'reconciliation',
          frequency: 'weekly',
          next_run: '2024-09-16T09:00:00Z',
          last_run: '2024-09-09T09:00:00Z',
          status: 'active',
          recipients: ['john@company.com', 'jane@company.com'],
          format: 'PDF',
          created_by: 'John Smith',
          created_at: '2024-08-01T10:00:00Z',
        },
        {
          id: '2',
          name: 'Monthly Compliance Summary',
          type: 'compliance',
          frequency: 'monthly',
          next_run: '2024-10-01T08:00:00Z',
          last_run: '2024-09-01T08:00:00Z',
          status: 'active',
          recipients: ['compliance@company.com'],
          format: 'Excel',
          created_by: 'Jane Doe',
          created_at: '2024-07-15T14:30:00Z',
        },
      ];

      const mockTemplates: ReportTemplate[] = [
        {
          id: '1',
          name: 'Reconciliation Summary',
          type: 'reconciliation',
          description: 'Comprehensive reconciliation report with matching statistics',
          parameters: [
            { name: 'start_date', type: 'date', required: true },
            { name: 'end_date', type: 'date', required: true },
            { name: 'include_unmatched', type: 'select', required: false, options: ['true', 'false'] },
          ],
          preview_data: [
            { month: 'Jan', matched: 95, unmatched: 5 },
            { month: 'Feb', matched: 97, unmatched: 3 },
            { month: 'Mar', matched: 96, unmatched: 4 },
          ],
        },
        {
          id: '2',
          name: 'Compliance Status Report',
          type: 'compliance',
          description: 'Tax compliance status and recommendations',
          parameters: [
            { name: 'month', type: 'select', required: true, options: ['2024-09', '2024-10', '2024-11'] },
            { name: 'jurisdiction', type: 'select', required: true, options: ['US', 'EU', 'UK'] },
          ],
          preview_data: [
            { type: 'VAT', score: 95, status: 'compliant' },
            { type: 'GST', score: 88, status: 'warning' },
            { type: 'Income Tax', score: 92, status: 'compliant' },
          ],
        },
      ];

      setReports(mockReports);
      setScheduledReports(mockScheduledReports);
      setTemplates(mockTemplates);
    } catch (err: any) {
      setError('Failed to load reporting data');
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'bg-green-100 text-green-800';
      case 'generating': return 'bg-blue-100 text-blue-800';
      case 'failed': return 'bg-red-100 text-red-800';
      case 'draft': return 'bg-gray-100 text-gray-800';
      case 'active': return 'bg-green-100 text-green-800';
      case 'paused': return 'bg-yellow-100 text-yellow-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'reconciliation': return <BarChart3 className="h-4 w-4 text-blue-500" />;
      case 'compliance': return <Shield className="h-4 w-4 text-green-500" />;
      case 'financial': return <DollarSign className="h-4 w-4 text-purple-500" />;
      case 'audit': return <FileText className="h-4 w-4 text-orange-500" />;
      default: return <FileText className="h-4 w-4 text-gray-500" />;
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleString();
  };

  const handleGenerateReport = async (template: ReportTemplate) => {
    setIsGenerating(true);
    try {
      // Mock API call - replace with actual implementation
      const newReport: Report = {
        id: Date.now().toString(),
        name: template.name,
        type: template.type,
        status: 'generating',
        created_at: new Date().toISOString(),
        created_by: user?.first_name + ' ' + user?.last_name || 'Unknown',
        format: 'PDF',
        size: 0,
        download_count: 0,
        parameters: reportParameters,
        description: template.description,
      };
      
      setReports(prev => [newReport, ...prev]);
      setIsCreateDialogOpen(false);
      setSelectedTemplate(null);
      setReportParameters({});
      
      // Simulate report generation
      setTimeout(() => {
        setReports(prev => prev.map(r => 
          r.id === newReport.id 
            ? { ...r, status: 'completed', generated_at: new Date().toISOString(), size: 2048576 }
            : r
        ));
      }, 3000);
    } catch (err: any) {
      setError('Failed to generate report');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleDownloadReport = async (report: Report) => {
    try {
      // Mock download - replace with actual implementation
      const link = document.createElement('a');
      link.href = `#`; // Replace with actual download URL
      link.download = `${report.name}.${report.format.toLowerCase()}`;
      link.click();
      
      // Update download count
      setReports(prev => prev.map(r => 
        r.id === report.id 
          ? { ...r, download_count: r.download_count + 1, last_downloaded: new Date().toISOString() }
          : r
      ));
    } catch (err: any) {
      setError('Failed to download report');
    }
  };

  if (isLoading) {
    return (
      <AuthenticatedLayout>
        <div className="flex items-center justify-center min-h-96">
          <div className="text-center">
            <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading reporting data...</p>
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
            <h1 className="text-3xl font-bold text-gray-900">Reporting Dashboard</h1>
            <p className="text-gray-600">Generate, schedule, and export reports with PDF/Excel support</p>
          </div>
          <div className="flex space-x-2">
            <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
              <DialogTrigger asChild>
                <Button>
                  <Plus className="mr-2 h-4 w-4" />
                  Generate Report
                </Button>
              </DialogTrigger>
              <DialogContent className="max-w-2xl">
                <DialogHeader>
                  <DialogTitle>Generate New Report</DialogTitle>
                  <DialogDescription>
                    Select a template and configure parameters to generate your report.
                  </DialogDescription>
                </DialogHeader>
                <div className="space-y-4">
                  {!selectedTemplate ? (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {templates.map((template) => (
                        <Card 
                          key={template.id} 
                          className="cursor-pointer hover:bg-gray-50"
                          onClick={() => setSelectedTemplate(template)}
                        >
                          <CardHeader>
                            <CardTitle className="text-lg flex items-center space-x-2">
                              {getTypeIcon(template.type)}
                              <span>{template.name}</span>
                            </CardTitle>
                            <CardDescription>{template.description}</CardDescription>
                          </CardHeader>
                        </Card>
                      ))}
                    </div>
                  ) : (
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <h3 className="text-lg font-medium">{selectedTemplate.name}</h3>
                        <Button 
                          variant="outline" 
                          onClick={() => setSelectedTemplate(null)}
                        >
                          Back to Templates
                        </Button>
                      </div>
                      <div className="space-y-3">
                        {selectedTemplate.parameters.map((param) => (
                          <div key={param.name}>
                            <Label htmlFor={param.name}>
                              {param.name.replace('_', ' ').toUpperCase()}
                              {param.required && <span className="text-red-500 ml-1">*</span>}
                            </Label>
                            {param.type === 'date' ? (
                              <Input
                                id={param.name}
                                type="date"
                                value={reportParameters[param.name] || ''}
                                onChange={(e) => setReportParameters(prev => ({ ...prev, [param.name]: e.target.value }))}
                                required={param.required}
                              />
                            ) : param.type === 'select' ? (
                              <Select
                                value={reportParameters[param.name] || ''}
                                onValueChange={(value) => setReportParameters(prev => ({ ...prev, [param.name]: value }))}
                              >
                                <SelectTrigger>
                                  <SelectValue placeholder={`Select ${param.name}`} />
                                </SelectTrigger>
                                <SelectContent>
                                  {param.options?.map((option) => (
                                    <SelectItem key={option} value={option}>
                                      {option}
                                    </SelectItem>
                                  ))}
                                </SelectContent>
                              </Select>
                            ) : (
                              <Input
                                id={param.name}
                                type={param.type}
                                value={reportParameters[param.name] || ''}
                                onChange={(e) => setReportParameters(prev => ({ ...prev, [param.name]: e.target.value }))}
                                required={param.required}
                              />
                            )}
                          </div>
                        ))}
                      </div>
                      <div className="flex justify-end space-x-2">
                        <Button variant="outline" onClick={() => setIsCreateDialogOpen(false)}>
                          Cancel
                        </Button>
                        <Button 
                          onClick={() => handleGenerateReport(selectedTemplate)}
                          disabled={isGenerating}
                        >
                          {isGenerating ? (
                            <>
                              <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                              Generating...
                            </>
                          ) : (
                            'Generate Report'
                          )}
                        </Button>
                      </div>
                    </div>
                  )}
                </div>
              </DialogContent>
            </Dialog>
            <Button variant="outline" onClick={fetchReportingData}>
              <RefreshCw className="mr-2 h-4 w-4" />
              Refresh
            </Button>
          </div>
        </div>

        {error && (
          <Alert variant="destructive">
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        {/* Reporting Tabs */}
        <Tabs defaultValue="reports" className="space-y-4">
          <TabsList>
            <TabsTrigger value="reports">Generated Reports</TabsTrigger>
            <TabsTrigger value="scheduled">Scheduled Reports</TabsTrigger>
            <TabsTrigger value="templates">Report Templates</TabsTrigger>
          </TabsList>

          <TabsContent value="reports" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Generated Reports</CardTitle>
                <CardDescription>View and download your generated reports</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {reports.map((report) => (
                    <div key={report.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className="flex-shrink-0">
                          {getTypeIcon(report.type)}
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900">{report.name}</h3>
                          <p className="text-sm text-gray-500">{report.description}</p>
                          <div className="flex items-center space-x-4 mt-1">
                            <span className="text-xs text-gray-500">
                              Created: {formatTimestamp(report.created_at)}
                            </span>
                            <span className="text-xs text-gray-500">
                              By: {report.created_by}
                            </span>
                            {report.generated_at && (
                              <span className="text-xs text-gray-500">
                                Generated: {formatTimestamp(report.generated_at)}
                              </span>
                            )}
                            <span className="text-xs text-gray-500">
                              Size: {formatFileSize(report.size)}
                            </span>
                            <span className="text-xs text-gray-500">
                              Downloads: {report.download_count}
                            </span>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Badge className={getStatusColor(report.status)}>
                          {report.status}
                        </Badge>
                        <Badge variant="outline">
                          {report.format}
                        </Badge>
                        {report.status === 'completed' && (
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => handleDownloadReport(report)}
                          >
                            <Download className="h-4 w-4" />
                          </Button>
                        )}
                        <Button variant="outline" size="sm">
                          <Eye className="h-4 w-4" />
                        </Button>
                        <Button variant="outline" size="sm">
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="scheduled" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Scheduled Reports</CardTitle>
                <CardDescription>Manage your automated report schedules</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {scheduledReports.map((scheduled) => (
                    <div key={scheduled.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className="flex-shrink-0">
                          <Calendar className="h-8 w-8 text-gray-400" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900">{scheduled.name}</h3>
                          <p className="text-sm text-gray-500">
                            Frequency: {scheduled.frequency} • Format: {scheduled.format}
                          </p>
                          <div className="flex items-center space-x-4 mt-1">
                            <span className="text-xs text-gray-500">
                              Next run: {formatTimestamp(scheduled.next_run)}
                            </span>
                            {scheduled.last_run && (
                              <span className="text-xs text-gray-500">
                                Last run: {formatTimestamp(scheduled.last_run)}
                              </span>
                            )}
                            <span className="text-xs text-gray-500">
                              Recipients: {scheduled.recipients.length}
                            </span>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Badge className={getStatusColor(scheduled.status)}>
                          {scheduled.status}
                        </Badge>
                        <div className="flex space-x-1">
                          <Button variant="outline" size="sm">
                            <Settings className="h-4 w-4" />
                          </Button>
                          <Button variant="outline" size="sm">
                            <Edit className="h-4 w-4" />
                          </Button>
                          <Button variant="outline" size="sm">
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="templates" className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {templates.map((template) => (
                <Card key={template.id}>
                  <CardHeader>
                    <CardTitle className="flex items-center space-x-2">
                      {getTypeIcon(template.type)}
                      <span>{template.name}</span>
                    </CardTitle>
                    <CardDescription>{template.description}</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <div>
                        <h4 className="text-sm font-medium mb-2">Parameters:</h4>
                        <div className="space-y-1">
                          {template.parameters.map((param) => (
                            <div key={param.name} className="flex items-center justify-between text-xs">
                              <span className="text-gray-600">{param.name}</span>
                              <Badge variant="outline" className="text-xs">
                                {param.type}
                              </Badge>
                            </div>
                          ))}
                        </div>
                      </div>
                      <div className="flex space-x-2">
                        <Button 
                          variant="outline" 
                          size="sm" 
                          className="flex-1"
                          onClick={() => {
                            setSelectedTemplate(template);
                            setIsCreateDialogOpen(true);
                          }}
                        >
                          <Plus className="mr-1 h-3 w-3" />
                          Use Template
                        </Button>
                        <Button variant="outline" size="sm">
                          <Eye className="h-3 w-3" />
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
