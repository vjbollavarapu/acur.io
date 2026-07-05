'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Checkbox } from '@/components/ui/checkbox';
import { 
  FileText, 
  Calendar, 
  DollarSign, 
  CheckCircle, 
  Clock, 
  AlertTriangle,
  Upload,
  Download,
  Eye,
  Edit,
  Trash2,
  Plus,
  Brain,
  Shield
} from 'lucide-react';
import { tokenManager } from '@/lib/api';
import { aiOperations } from '@/lib/aiClient';

interface TaxFiling {
  id: string;
  title: string;
  type: 'VAT' | 'GST' | 'Income Tax' | 'Corporate Tax' | 'Payroll Tax';
  status: 'draft' | 'in_review' | 'submitted' | 'approved' | 'rejected';
  due_date: string;
  submitted_date?: string;
  amount: number;
  description: string;
  attachments: string[];
  ai_classification?: {
    category: string;
    confidence: number;
    reasoning: string;
  };
  created_at: string;
  updated_at: string;
}

interface TaxRule {
  id: string;
  name: string;
  description: string;
  rate: number;
  effective_date: string;
  is_active: boolean;
}

export default function TaxFilingModule() {
  const router = useRouter();
  const [filings, setFilings] = useState<TaxFiling[]>([]);
  const [taxRules, setTaxRules] = useState<TaxRule[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isRunningAI, setIsRunningAI] = useState(false);

  // Form state
  const [formData, setFormData] = useState({
    title: '',
    type: '',
    due_date: '',
    amount: '',
    description: '',
    attachments: [] as string[]
  });

  useEffect(() => {
    if (!tokenManager.isAuthenticated()) {
      router.push('/auth/login');
      return;
    }

    fetchTaxData();
  }, [router]);

  const fetchTaxData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockFilings: TaxFiling[] = [
        {
          id: '1',
          title: 'Q4 2023 VAT Return',
          type: 'VAT',
          status: 'submitted',
          due_date: '2024-01-31',
          submitted_date: '2024-01-28',
          amount: 12500.00,
          description: 'Quarterly VAT return for Q4 2023',
          attachments: ['vat_return_q4_2023.pdf'],
          ai_classification: {
            category: 'VAT_RETURN',
            confidence: 0.95,
            reasoning: 'High confidence based on amount, timing, and document type'
          },
          created_at: '2024-01-15T10:00:00Z',
          updated_at: '2024-01-28T14:30:00Z'
        },
        {
          id: '2',
          title: 'Annual Income Tax Return',
          type: 'Income Tax',
          status: 'draft',
          due_date: '2024-04-15',
          amount: 45000.00,
          description: 'Annual income tax return for 2023',
          attachments: [],
          created_at: '2024-01-10T09:00:00Z',
          updated_at: '2024-01-15T11:00:00Z'
        }
      ];

      const mockTaxRules: TaxRule[] = [
        {
          id: '1',
          name: 'Standard VAT Rate',
          description: 'Standard VAT rate for most goods and services',
          rate: 20.0,
          effective_date: '2023-01-01',
          is_active: true
        },
        {
          id: '2',
          name: 'Reduced VAT Rate',
          description: 'Reduced VAT rate for essential goods',
          rate: 5.0,
          effective_date: '2023-01-01',
          is_active: true
        }
      ];

      setFilings(mockFilings);
      setTaxRules(mockTaxRules);
    } catch (err: any) {
      setError('Failed to load tax filing data');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCreateFiling = async () => {
    setIsSubmitting(true);
    setError('');

    try {
      const newFiling: TaxFiling = {
        id: `filing-${Date.now()}`,
        title: formData.title,
        type: formData.type as any,
        status: 'draft',
        due_date: formData.due_date,
        amount: parseFloat(formData.amount),
        description: formData.description,
        attachments: formData.attachments,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString()
      };

      setFilings(prev => [newFiling, ...prev]);
      setShowCreateForm(false);
      setFormData({
        title: '',
        type: '',
        due_date: '',
        amount: '',
        description: '',
        attachments: []
      });
    } catch (err: any) {
      setError('Failed to create tax filing: ' + err.message);
    } finally {
      setIsSubmitting(false);
    }
  };

  const runAIClassification = async (filingId: string) => {
    setIsRunningAI(true);
    setError('');

    try {
      const filing = filings.find(f => f.id === filingId);
      if (!filing) return;

      const result = await aiOperations.classifyTransaction(
        filing.description,
        filing.amount,
        {
          category: filing.type,
          merchant: 'Business',
          location: 'UK'
        }
      );

      if (result.status === 'SUCCESS' && result.result) {
        // Update filing with AI classification
        setFilings(prev => prev.map(f => 
          f.id === filingId 
            ? {
                ...f,
                ai_classification: {
                  category: result.result!.category,
                  confidence: result.result!.confidence_score,
                  reasoning: result.result!.reasoning
                }
              }
            : f
        ));
      } else {
        setError(result.message || 'AI classification failed');
      }
    } catch (err: any) {
      setError('Failed to run AI classification: ' + err.message);
    } finally {
      setIsRunningAI(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'submitted': return 'bg-green-100 text-green-800';
      case 'approved': return 'bg-blue-100 text-blue-800';
      case 'in_review': return 'bg-yellow-100 text-yellow-800';
      case 'rejected': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'submitted': return <CheckCircle className="h-4 w-4" />;
      case 'approved': return <Shield className="h-4 w-4" />;
      case 'in_review': return <Clock className="h-4 w-4" />;
      case 'rejected': return <AlertTriangle className="h-4 w-4" />;
      default: return <FileText className="h-4 w-4" />;
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading tax filings...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Tax Filing</h1>
          <p className="text-gray-600">Manage your tax filings and compliance</p>
        </div>
        <div className="flex space-x-2">
          <Button onClick={() => setShowCreateForm(true)}>
            <Plus className="mr-2 h-4 w-4" />
            New Filing
          </Button>
        </div>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Create Filing Form */}
      {showCreateForm && (
        <Card>
          <CardHeader>
            <CardTitle>Create New Tax Filing</CardTitle>
            <CardDescription>Fill in the details for your new tax filing</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="title">Title</Label>
                <Input
                  id="title"
                  value={formData.title}
                  onChange={(e) => setFormData(prev => ({ ...prev, title: e.target.value }))}
                  placeholder="e.g., Q1 2024 VAT Return"
                />
              </div>
              <div>
                <Label htmlFor="type">Type</Label>
                <Select value={formData.type} onValueChange={(value) => setFormData(prev => ({ ...prev, type: value }))}>
                  <SelectTrigger>
                    <SelectValue placeholder="Select tax type" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="VAT">VAT</SelectItem>
                    <SelectItem value="GST">GST</SelectItem>
                    <SelectItem value="Income Tax">Income Tax</SelectItem>
                    <SelectItem value="Corporate Tax">Corporate Tax</SelectItem>
                    <SelectItem value="Payroll Tax">Payroll Tax</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="due_date">Due Date</Label>
                <Input
                  id="due_date"
                  type="date"
                  value={formData.due_date}
                  onChange={(e) => setFormData(prev => ({ ...prev, due_date: e.target.value }))}
                />
              </div>
              <div>
                <Label htmlFor="amount">Amount</Label>
                <Input
                  id="amount"
                  type="number"
                  step="0.01"
                  value={formData.amount}
                  onChange={(e) => setFormData(prev => ({ ...prev, amount: e.target.value }))}
                  placeholder="0.00"
                />
              </div>
            </div>
            <div>
              <Label htmlFor="description">Description</Label>
              <Textarea
                id="description"
                value={formData.description}
                onChange={(e) => setFormData(prev => ({ ...prev, description: e.target.value }))}
                placeholder="Describe the tax filing..."
                rows={3}
              />
            </div>
            <div className="flex justify-end space-x-2">
              <Button variant="outline" onClick={() => setShowCreateForm(false)}>
                Cancel
              </Button>
              <Button onClick={handleCreateFiling} disabled={isSubmitting}>
                {isSubmitting ? 'Creating...' : 'Create Filing'}
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Tax Filings List */}
      <div className="space-y-4">
        {filings.map((filing) => (
          <Card key={filing.id}>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  {getStatusIcon(filing.status)}
                  <div>
                    <CardTitle className="text-lg">{filing.title}</CardTitle>
                    <CardDescription>{filing.description}</CardDescription>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <Badge className={getStatusColor(filing.status)}>
                    {filing.status}
                  </Badge>
                  {filing.ai_classification && (
                    <Badge variant="outline">
                      AI: {Math.round(filing.ai_classification.confidence * 100)}%
                    </Badge>
                  )}
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-4 gap-4">
                <div>
                  <p className="text-sm text-gray-600">Type</p>
                  <p className="font-semibold">{filing.type}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Amount</p>
                  <p className="font-semibold">${filing.amount.toLocaleString()}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Due Date</p>
                  <p className="font-semibold">{new Date(filing.due_date).toLocaleDateString()}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Status</p>
                  <p className="font-semibold capitalize">{filing.status.replace('_', ' ')}</p>
                </div>
              </div>

              {filing.ai_classification && (
                <div className="bg-blue-50 p-4 rounded-lg">
                  <h4 className="font-semibold text-sm text-blue-900 mb-2">AI Classification</h4>
                  <p className="text-sm text-blue-800 mb-2">
                    <strong>Category:</strong> {filing.ai_classification.category}
                  </p>
                  <p className="text-sm text-blue-800">
                    <strong>Reasoning:</strong> {filing.ai_classification.reasoning}
                  </p>
                </div>
              )}

              <div className="flex justify-end space-x-2">
                {!filing.ai_classification && (
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => runAIClassification(filing.id)}
                    disabled={isRunningAI}
                  >
                    {isRunningAI ? (
                      <>
                        <div className="animate-spin rounded-full h-3 w-3 border-b-2 border-gray-900 mr-2"></div>
                        Running AI...
                      </>
                    ) : (
                      <>
                        <Brain className="mr-2 h-3 w-3" />
                        AI Classify
                      </>
                    )}
                  </Button>
                )}
                <Button variant="outline" size="sm">
                  <Eye className="mr-2 h-3 w-3" />
                  View
                </Button>
                <Button variant="outline" size="sm">
                  <Edit className="mr-2 h-3 w-3" />
                  Edit
                </Button>
                <Button variant="outline" size="sm">
                  <Download className="mr-2 h-3 w-3" />
                  Download
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Tax Rules */}
      <Card>
        <CardHeader>
          <CardTitle>Active Tax Rules</CardTitle>
          <CardDescription>Current tax rules and rates</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {taxRules.map((rule) => (
              <div key={rule.id} className="flex items-center justify-between p-4 border rounded-lg">
                <div>
                  <h3 className="font-semibold">{rule.name}</h3>
                  <p className="text-sm text-gray-600">{rule.description}</p>
                  <p className="text-xs text-gray-500">
                    Effective: {new Date(rule.effective_date).toLocaleDateString()}
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-lg font-bold">{rule.rate}%</p>
                  <Badge variant={rule.is_active ? "default" : "secondary"}>
                    {rule.is_active ? 'Active' : 'Inactive'}
                  </Badge>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
