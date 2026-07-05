'use client';

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  CheckCircle, 
  AlertCircle, 
  XCircle,
  Eye,
  Edit,
  Save,
  RefreshCw,
  Download,
  Upload,
  Filter,
  Search
} from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface DataValidationTabProps {
  importSession: any;
  onValidationComplete: (data: any) => void;
}

interface ValidationIssue {
  id: string;
  type: 'error' | 'warning' | 'info';
  field: string;
  message: string;
  row: number;
  value?: any;
  suggestion?: string;
}

interface ValidationResult {
  totalRecords: number;
  validRecords: number;
  invalidRecords: number;
  warnings: number;
  issues: ValidationIssue[];
  duplicates: any[];
  missingFields: any[];
  dataQuality: number;
}

export default function DataValidationTab({ importSession, onValidationComplete }: DataValidationTabProps) {
  const [validationResult, setValidationResult] = useState<ValidationResult | null>(null);
  const [isValidating, setIsValidating] = useState(false);
  const [selectedIssues, setSelectedIssues] = useState<string[]>([]);
  const [filterType, setFilterType] = useState<'all' | 'error' | 'warning' | 'info'>('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [editingRecord, setEditingRecord] = useState<any>(null);
  const { toast } = useToast();

  useEffect(() => {
    if (importSession) {
      runValidation();
    }
  }, [importSession]);

  const runValidation = async () => {
    if (!importSession) return;

    setIsValidating(true);
    
    try {
      // Simulate validation process
      await new Promise(resolve => setTimeout(resolve, 2000));

      // Mock validation results
      const mockValidationResult: ValidationResult = {
        totalRecords: 150,
        validRecords: 120,
        invalidRecords: 15,
        warnings: 15,
        dataQuality: 85,
        issues: [
          {
            id: '1',
            type: 'error',
            field: 'date',
            message: 'Invalid date format',
            row: 5,
            value: '15/01/2024',
            suggestion: 'Use YYYY-MM-DD format'
          },
          {
            id: '2',
            type: 'error',
            field: 'amount',
            message: 'Negative amount in debit field',
            row: 12,
            value: -150.00,
            suggestion: 'Use positive value for debit'
          },
          {
            id: '3',
            type: 'warning',
            field: 'account',
            message: 'Account code not found in chart of accounts',
            row: 8,
            value: '9999',
            suggestion: 'Verify account code exists'
          },
          {
            id: '4',
            type: 'warning',
            field: 'description',
            message: 'Description is very short',
            row: 23,
            value: 'Fee',
            suggestion: 'Add more descriptive text'
          },
          {
            id: '5',
            type: 'info',
            field: 'reference',
            message: 'Missing reference number',
            row: 31,
            value: '',
            suggestion: 'Add transaction reference'
          }
        ],
        duplicates: [
          {
            id: 'dup1',
            records: [45, 67],
            fields: ['date', 'amount', 'description'],
            confidence: 95
          },
          {
            id: 'dup2',
            records: [89, 112],
            fields: ['reference'],
            confidence: 100
          }
        ],
        missingFields: [
          { field: 'tax_code', count: 23 },
          { field: 'reference', count: 8 },
          { field: 'description', count: 2 }
        ]
      };

      setValidationResult(mockValidationResult);
      
      toast({
        title: 'Validation completed',
        description: `Found ${mockValidationResult.issues.length} issues across ${mockValidationResult.totalRecords} records`,
      });

    } catch (error) {
      toast({
        title: 'Validation failed',
        description: 'Failed to validate imported data',
        variant: 'destructive'
      });
    } finally {
      setIsValidating(false);
    }
  };

  const handleApproveAll = () => {
    toast({
      title: 'Data approved',
      description: 'All valid records have been approved for import',
    });
    onValidationComplete(validationResult);
  };

  const handleFixIssue = (issueId: string) => {
    setSelectedIssues(prev => [...prev, issueId]);
    toast({
      title: 'Issue marked for fixing',
      description: 'This issue will be addressed before import',
    });
  };

  const handleIgnoreIssue = (issueId: string) => {
    setSelectedIssues(prev => [...prev, issueId]);
    toast({
      title: 'Issue ignored',
      description: 'This issue will be ignored during import',
    });
  };

  const getIssueIcon = (type: string) => {
    switch (type) {
      case 'error':
        return <XCircle className="h-4 w-4 text-red-600" />;
      case 'warning':
        return <AlertCircle className="h-4 w-4 text-yellow-600" />;
      case 'info':
        return <CheckCircle className="h-4 w-4 text-blue-600" />;
      default:
        return <AlertCircle className="h-4 w-4 text-gray-400" />;
    }
  };

  const getIssueBadge = (type: string) => {
    switch (type) {
      case 'error':
        return <Badge variant="destructive">Error</Badge>;
      case 'warning':
        return <Badge variant="secondary" className="bg-yellow-100 text-yellow-800">Warning</Badge>;
      case 'info':
        return <Badge variant="outline" className="bg-blue-100 text-blue-800">Info</Badge>;
      default:
        return <Badge variant="outline">Unknown</Badge>;
    }
  };

  const filteredIssues = validationResult?.issues.filter(issue => {
    const matchesFilter = filterType === 'all' || issue.type === filterType;
    const matchesSearch = searchTerm === '' || 
      issue.message.toLowerCase().includes(searchTerm.toLowerCase()) ||
      issue.field.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesFilter && matchesSearch;
  }) || [];

  if (!importSession) {
    return (
      <div className="text-center py-8">
        <AlertCircle className="h-12 w-12 mx-auto text-gray-400 mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">No Import Session</h3>
        <p className="text-gray-600">
          Please upload data or connect to an API first to begin validation.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-lg font-semibold">Data Validation</h3>
          <p className="text-sm text-gray-600">
            Review and validate your imported data before final import
          </p>
        </div>
        <div className="flex space-x-2">
          <Button onClick={runValidation} variant="outline" size="sm" disabled={isValidating}>
            <RefreshCw className={`h-4 w-4 mr-2 ${isValidating ? 'animate-spin' : ''}`} />
            Re-validate
          </Button>
          <Button onClick={handleApproveAll} size="sm">
            <CheckCircle className="h-4 w-4 mr-2" />
            Approve All
          </Button>
        </div>
      </div>

      {/* Validation Progress */}
      {isValidating && (
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-4">
              <RefreshCw className="h-6 w-6 animate-spin text-blue-600" />
              <div className="flex-1">
                <p className="font-medium text-gray-900">Validating data...</p>
                <p className="text-sm text-gray-600">Checking for errors, duplicates, and data quality issues</p>
                <Progress value={75} className="mt-2" />
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Validation Summary */}
      {validationResult && !isValidating && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card>
            <CardContent className="p-4">
              <div className="flex items-center space-x-2">
                <CheckCircle className="h-5 w-5 text-green-600" />
                <div>
                  <p className="text-sm font-medium text-gray-600">Valid Records</p>
                  <p className="text-2xl font-bold text-gray-900">{validationResult.validRecords}</p>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card>
            <CardContent className="p-4">
              <div className="flex items-center space-x-2">
                <XCircle className="h-5 w-5 text-red-600" />
                <div>
                  <p className="text-sm font-medium text-gray-600">Errors</p>
                  <p className="text-2xl font-bold text-gray-900">{validationResult.invalidRecords}</p>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card>
            <CardContent className="p-4">
              <div className="flex items-center space-x-2">
                <AlertCircle className="h-5 w-5 text-yellow-600" />
                <div>
                  <p className="text-sm font-medium text-gray-600">Warnings</p>
                  <p className="text-2xl font-bold text-gray-900">{validationResult.warnings}</p>
                </div>
              </div>
            </CardContent>
          </Card>
          
          <Card>
            <CardContent className="p-4">
              <div className="flex items-center space-x-2">
                <div className="w-5 h-5 rounded-full bg-gradient-to-r from-green-400 to-blue-500"></div>
                <div>
                  <p className="text-sm font-medium text-gray-600">Data Quality</p>
                  <p className="text-2xl font-bold text-gray-900">{validationResult.dataQuality}%</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Issues List */}
      {validationResult && !isValidating && (
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>Validation Issues</CardTitle>
                <CardDescription>
                  Review and resolve data quality issues before import
                </CardDescription>
              </div>
              <div className="flex space-x-2">
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                  <input
                    type="text"
                    placeholder="Search issues..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="pl-10 pr-4 py-2 border border-gray-300 rounded-md text-sm"
                  />
                </div>
                <select
                  value={filterType}
                  onChange={(e) => setFilterType(e.target.value as any)}
                  className="px-3 py-2 border border-gray-300 rounded-md text-sm"
                >
                  <option value="all">All Issues</option>
                  <option value="error">Errors</option>
                  <option value="warning">Warnings</option>
                  <option value="info">Info</option>
                </select>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {filteredIssues.map((issue) => (
                <div key={issue.id} className="border rounded-lg p-4">
                  <div className="flex items-start justify-between">
                    <div className="flex items-start space-x-3">
                      {getIssueIcon(issue.type)}
                      <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-1">
                          {getIssueBadge(issue.type)}
                          <span className="text-sm text-gray-500">Row {issue.row}</span>
                          <span className="text-sm text-gray-500">•</span>
                          <span className="text-sm text-gray-500">{issue.field}</span>
                        </div>
                        <p className="font-medium text-gray-900 mb-1">{issue.message}</p>
                        {issue.value && (
                          <p className="text-sm text-gray-600 mb-2">
                            Current value: <code className="bg-gray-100 px-1 rounded">{issue.value}</code>
                          </p>
                        )}
                        {issue.suggestion && (
                          <p className="text-sm text-blue-600">
                            Suggestion: {issue.suggestion}
                          </p>
                        )}
                      </div>
                    </div>
                    <div className="flex space-x-2">
                      <Button variant="outline" size="sm">
                        <Edit className="h-4 w-4 mr-2" />
                        Fix
                      </Button>
                      <Button variant="outline" size="sm">
                        <Eye className="h-4 w-4 mr-2" />
                        View
                      </Button>
                      <Button 
                        variant="outline" 
                        size="sm"
                        onClick={() => handleIgnoreIssue(issue.id)}
                      >
                        Ignore
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
              
              {filteredIssues.length === 0 && (
                <div className="text-center py-8">
                  <CheckCircle className="h-12 w-12 mx-auto text-green-600 mb-4" />
                  <h3 className="text-lg font-medium text-gray-900 mb-2">No Issues Found</h3>
                  <p className="text-gray-600">
                    {filterType === 'all' 
                      ? 'All data has been validated successfully!'
                      : `No ${filterType} issues found.`
                    }
                  </p>
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Duplicates */}
      {validationResult && validationResult.duplicates.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Duplicate Records</CardTitle>
            <CardDescription>
              Potential duplicate transactions found in your data
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {validationResult.duplicates.map((duplicate) => (
                <div key={duplicate.id} className="border rounded-lg p-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="font-medium text-gray-900">
                        Duplicate Records: {duplicate.records.join(', ')}
                      </p>
                      <p className="text-sm text-gray-600">
                        Matching fields: {duplicate.fields.join(', ')}
                      </p>
                      <p className="text-sm text-gray-500">
                        Confidence: {duplicate.confidence}%
                      </p>
                    </div>
                    <div className="flex space-x-2">
                      <Button variant="outline" size="sm">
                        <Eye className="h-4 w-4 mr-2" />
                        Review
                      </Button>
                      <Button variant="outline" size="sm">
                        Remove Duplicates
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Missing Fields Summary */}
      {validationResult && validationResult.missingFields.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Missing Fields Summary</CardTitle>
            <CardDescription>
              Fields that are missing or empty across your records
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {validationResult.missingFields.map((field, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <span className="font-medium text-gray-900">{field.field}</span>
                  <Badge variant="secondary">{field.count} records</Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Import Actions */}
      {validationResult && !isValidating && (
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <h4 className="font-medium text-gray-900">Ready to Import</h4>
                <p className="text-sm text-gray-600">
                  {validationResult.validRecords} valid records ready for import
                </p>
              </div>
              <div className="flex space-x-2">
                <Button variant="outline">
                  <Download className="h-4 w-4 mr-2" />
                  Export Issues
                </Button>
                <Button onClick={handleApproveAll}>
                  <Upload className="h-4 w-4 mr-2" />
                  Import Valid Data
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
