'use client';

import React, { useState, useCallback } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  Upload, 
  FileText, 
  CheckCircle, 
  AlertCircle, 
  X,
  Eye,
  Brain,
  RefreshCw,
  Download
} from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface PdfUploadTabProps {
  onUploadComplete: (session: any) => void;
}

interface UploadedPdf {
  id: string;
  name: string;
  size: number;
  status: 'uploading' | 'processing' | 'extracting' | 'completed' | 'error';
  progress: number;
  extractedData?: any;
  confidence?: number;
  error?: string;
  pages?: number;
  tables?: number;
}

export default function PdfUploadTab({ onUploadComplete }: PdfUploadTabProps) {
  const [uploadedPdfs, setUploadedPdfs] = useState<UploadedPdf[]>([]);
  const [isDragOver, setIsDragOver] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const { toast } = useToast();

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const validatePdfFile = (file: File): boolean => {
    if (file.type !== 'application/pdf') {
      toast({
        title: 'Invalid file type',
        description: 'Please upload a PDF file',
        variant: 'destructive'
      });
      return false;
    }

    const maxSize = 20 * 1024 * 1024; // 20MB
    if (file.size > maxSize) {
      toast({
        title: 'File too large',
        description: 'Please upload a PDF smaller than 20MB',
        variant: 'destructive'
      });
      return false;
    }

    return true;
  };

  const handlePdfUpload = async (file: File) => {
    if (!validatePdfFile(file)) return;

    const fileId = Date.now().toString();
    const newPdf: UploadedPdf = {
      id: fileId,
      name: file.name,
      size: file.size,
      status: 'uploading',
      progress: 0
    };

    setUploadedPdfs(prev => [...prev, newPdf]);
    setIsProcessing(true);

    try {
      // Simulate upload progress
      for (let progress = 0; progress <= 100; progress += 10) {
        await new Promise(resolve => setTimeout(resolve, 100));
        setUploadedPdfs(prev => 
          prev.map(f => f.id === fileId ? { ...f, progress } : f)
        );
      }

      // Update status to processing
      setUploadedPdfs(prev => 
        prev.map(f => f.id === fileId ? { ...f, status: 'processing', progress: 0 } : f)
      );

      // Simulate PDF analysis
      for (let progress = 0; progress <= 50; progress += 10) {
        await new Promise(resolve => setTimeout(resolve, 200));
        setUploadedPdfs(prev => 
          prev.map(f => f.id === fileId ? { ...f, progress } : f)
        );
      }

      // Update status to extracting
      setUploadedPdfs(prev => 
        prev.map(f => f.id === fileId ? { ...f, status: 'extracting', progress: 50 } : f)
      );

      // Simulate AI extraction
      for (let progress = 50; progress <= 100; progress += 10) {
        await new Promise(resolve => setTimeout(resolve, 300));
        setUploadedPdfs(prev => 
          prev.map(f => f.id === fileId ? { ...f, progress } : f)
        );
      }

      // Mock extracted data
      const mockExtractedData = {
        pages: 3,
        tables: 2,
        confidence: 94,
        transactions: [
          {
            date: '2024-01-15',
            account: '1000',
            description: 'Office Supplies Purchase',
            debit: 245.50,
            credit: 0,
            source: 'Table 1, Row 2',
            confidence: 98
          },
          {
            date: '2024-01-16',
            account: '2000',
            description: 'Client Payment - ABC Corp',
            debit: 0,
            credit: 2500.00,
            source: 'Table 1, Row 3',
            confidence: 96
          },
          {
            date: '2024-01-17',
            account: '3000',
            description: 'Bank Service Fee',
            debit: 15.00,
            credit: 0,
            source: 'Table 2, Row 1',
            confidence: 92
          },
          {
            date: '2024-01-18',
            account: '1000',
            description: 'Equipment Purchase',
            debit: 1200.00,
            credit: 0,
            source: 'Table 2, Row 2',
            confidence: 95
          }
        ],
        warnings: [
          'Low confidence on amount in row 3 (92%)',
          'Date format inconsistent in some entries'
        ],
        metadata: {
          extractedAt: new Date().toISOString(),
          processingTime: '2.3s',
          aiModel: 'GPT-4 Vision',
          ocrUsed: true
        }
      };

      setUploadedPdfs(prev => 
        prev.map(f => f.id === fileId ? { 
          ...f, 
          status: 'completed', 
          progress: 100,
          extractedData: mockExtractedData,
          confidence: mockExtractedData.confidence,
          pages: mockExtractedData.pages,
          tables: mockExtractedData.tables
        } : f)
      );

      toast({
        title: 'PDF processed successfully',
        description: `Extracted ${mockExtractedData.transactions.length} transactions with ${mockExtractedData.confidence}% confidence`,
      });

      // Trigger import completion
      onUploadComplete({
        type: 'pdf',
        filename: file.name,
        records: mockExtractedData.transactions.length,
        confidence: mockExtractedData.confidence,
        extractedData: mockExtractedData
      });

    } catch (error) {
      setUploadedPdfs(prev => 
        prev.map(f => f.id === fileId ? { 
          ...f, 
          status: 'error', 
          error: 'Failed to process PDF'
        } : f)
      );
      
      toast({
        title: 'Processing failed',
        description: 'Failed to extract data from PDF',
        variant: 'destructive'
      });
    } finally {
      setIsProcessing(false);
    }
  };

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    
    const files = Array.from(e.dataTransfer.files);
    files.forEach(handlePdfUpload);
  }, []);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
  }, []);

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []);
    files.forEach(handlePdfUpload);
  };

  const removePdf = (fileId: string) => {
    setUploadedPdfs(prev => prev.filter(f => f.id !== fileId));
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'uploading':
      case 'processing':
      case 'extracting':
        return <RefreshCw className="h-4 w-4 animate-spin text-blue-600" />;
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-green-600" />;
      case 'error':
        return <AlertCircle className="h-4 w-4 text-red-600" />;
      default:
        return <Upload className="h-4 w-4 text-gray-400" />;
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'uploading':
        return <Badge variant="secondary">Uploading</Badge>;
      case 'processing':
        return <Badge variant="secondary">Analyzing</Badge>;
      case 'extracting':
        return <Badge variant="secondary" className="bg-purple-100 text-purple-800">
          <Brain className="h-3 w-3 mr-1" />
          AI Extracting
        </Badge>;
      case 'completed':
        return <Badge variant="default" className="bg-green-100 text-green-800">Completed</Badge>;
      case 'error':
        return <Badge variant="destructive">Error</Badge>;
      default:
        return <Badge variant="outline">Pending</Badge>;
    }
  };

  return (
    <div className="space-y-6">
      {/* Upload Area */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <FileText className="h-5 w-5" />
            <span>Upload PDF Documents</span>
          </CardTitle>
          <CardDescription>
            Upload PDF files with financial data. Our AI will extract tables and transaction information automatically.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div
            className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
              isDragOver 
                ? 'border-blue-500 bg-blue-50' 
                : 'border-gray-300 hover:border-gray-400'
            }`}
            onDrop={handleDrop}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
          >
            <FileText className="h-12 w-12 mx-auto text-gray-400 mb-4" />
            <p className="text-lg font-medium text-gray-900 mb-2">
              Drop your PDF files here
            </p>
            <p className="text-sm text-gray-500 mb-4">
              or click to browse your computer
            </p>
            <input
              type="file"
              multiple
              accept=".pdf"
              onChange={handleFileInput}
              className="hidden"
              id="pdf-upload"
            />
            <label htmlFor="pdf-upload">
              <Button asChild>
                <span>Choose PDF Files</span>
              </Button>
            </label>
          </div>
        </CardContent>
      </Card>

      {/* AI Processing Info */}
      <Card className="bg-gradient-to-r from-purple-50 to-blue-50 border-purple-200">
        <CardContent className="p-4">
          <div className="flex items-center space-x-3">
            <Brain className="h-6 w-6 text-purple-600" />
            <div>
              <h4 className="font-medium text-gray-900">AI-Powered PDF Processing</h4>
              <p className="text-sm text-gray-600">
                Our advanced AI automatically detects and extracts financial tables, 
                handles both structured and scanned documents, and provides confidence scores for each extraction.
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Uploaded PDFs */}
      {uploadedPdfs.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Processing Status</CardTitle>
            <CardDescription>
              Track the AI extraction progress for your uploaded PDFs
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {uploadedPdfs.map((pdf) => (
                <div key={pdf.id} className="border rounded-lg p-4">
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center space-x-3">
                      {getStatusIcon(pdf.status)}
                      <div>
                        <p className="font-medium text-gray-900">{pdf.name}</p>
                        <p className="text-sm text-gray-500">
                          {formatFileSize(pdf.size)} • PDF
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      {getStatusBadge(pdf.status)}
                      {pdf.status === 'completed' && (
                        <Button variant="outline" size="sm">
                          <Eye className="h-4 w-4 mr-2" />
                          View Results
                        </Button>
                      )}
                      <Button 
                        variant="outline" 
                        size="sm"
                        onClick={() => removePdf(pdf.id)}
                      >
                        <X className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>

                  {/* Progress Bar */}
                  {(pdf.status === 'uploading' || pdf.status === 'processing' || pdf.status === 'extracting') && (
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-600">
                          {pdf.status === 'uploading' && 'Uploading...'}
                          {pdf.status === 'processing' && 'Analyzing PDF structure...'}
                          {pdf.status === 'extracting' && 'AI extracting data...'}
                        </span>
                        <span className="text-gray-600">{pdf.progress}%</span>
                      </div>
                      <Progress value={pdf.progress} className="h-2" />
                    </div>
                  )}

                  {/* Error Message */}
                  {pdf.status === 'error' && pdf.error && (
                    <div className="bg-red-50 border border-red-200 rounded p-3">
                      <p className="text-sm text-red-800">{pdf.error}</p>
                    </div>
                  )}

                  {/* Extraction Results */}
                  {pdf.status === 'completed' && pdf.extractedData && (
                    <div className="mt-4 space-y-4">
                      {/* Summary Stats */}
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                        <div className="text-center p-3 bg-blue-50 rounded-lg">
                          <p className="text-2xl font-bold text-blue-600">{pdf.pages}</p>
                          <p className="text-sm text-gray-600">Pages</p>
                        </div>
                        <div className="text-center p-3 bg-green-50 rounded-lg">
                          <p className="text-2xl font-bold text-green-600">{pdf.tables}</p>
                          <p className="text-sm text-gray-600">Tables</p>
                        </div>
                        <div className="text-center p-3 bg-purple-50 rounded-lg">
                          <p className="text-2xl font-bold text-purple-600">{pdf.confidence}%</p>
                          <p className="text-sm text-gray-600">Confidence</p>
                        </div>
                        <div className="text-center p-3 bg-orange-50 rounded-lg">
                          <p className="text-2xl font-bold text-orange-600">
                            {pdf.extractedData.transactions.length}
                          </p>
                          <p className="text-sm text-gray-600">Transactions</p>
                        </div>
                      </div>

                      {/* Extracted Transactions Preview */}
                      <div>
                        <h4 className="font-medium text-gray-900 mb-2">Extracted Transactions</h4>
                        <div className="overflow-x-auto">
                          <table className="min-w-full text-sm">
                            <thead>
                              <tr className="border-b">
                                <th className="text-left py-2 px-3">Date</th>
                                <th className="text-left py-2 px-3">Account</th>
                                <th className="text-left py-2 px-3">Description</th>
                                <th className="text-right py-2 px-3">Debit</th>
                                <th className="text-right py-2 px-3">Credit</th>
                                <th className="text-center py-2 px-3">Confidence</th>
                              </tr>
                            </thead>
                            <tbody>
                              {pdf.extractedData.transactions.slice(0, 5).map((transaction: any, index: number) => (
                                <tr key={index} className="border-b">
                                  <td className="py-2 px-3">{transaction.date}</td>
                                  <td className="py-2 px-3">{transaction.account}</td>
                                  <td className="py-2 px-3">{transaction.description}</td>
                                  <td className="py-2 px-3 text-right">
                                    {transaction.debit > 0 ? `$${transaction.debit.toFixed(2)}` : '-'}
                                  </td>
                                  <td className="py-2 px-3 text-right">
                                    {transaction.credit > 0 ? `$${transaction.credit.toFixed(2)}` : '-'}
                                  </td>
                                  <td className="py-2 px-3 text-center">
                                    <Badge 
                                      variant={transaction.confidence >= 95 ? 'default' : 'secondary'}
                                      className="text-xs"
                                    >
                                      {transaction.confidence}%
                                    </Badge>
                                  </td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                          {pdf.extractedData.transactions.length > 5 && (
                            <p className="text-sm text-gray-500 mt-2">
                              ... and {pdf.extractedData.transactions.length - 5} more transactions
                            </p>
                          )}
                        </div>
                      </div>

                      {/* Warnings */}
                      {pdf.extractedData.warnings && pdf.extractedData.warnings.length > 0 && (
                        <div className="bg-yellow-50 border border-yellow-200 rounded p-3">
                          <h5 className="font-medium text-yellow-800 mb-2">AI Warnings</h5>
                          <ul className="text-sm text-yellow-700 space-y-1">
                            {pdf.extractedData.warnings.map((warning: string, index: number) => (
                              <li key={index}>• {warning}</li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {/* Processing Metadata */}
                      <div className="bg-gray-50 rounded p-3">
                        <h5 className="font-medium text-gray-800 mb-2">Processing Details</h5>
                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                          <div>
                            <p className="text-gray-600">Processing Time</p>
                            <p className="font-medium">{pdf.extractedData.metadata.processingTime}</p>
                          </div>
                          <div>
                            <p className="text-gray-600">AI Model</p>
                            <p className="font-medium">{pdf.extractedData.metadata.aiModel}</p>
                          </div>
                          <div>
                            <p className="text-gray-600">OCR Used</p>
                            <p className="font-medium">{pdf.extractedData.metadata.ocrUsed ? 'Yes' : 'No'}</p>
                          </div>
                          <div>
                            <p className="text-gray-600">Extracted At</p>
                            <p className="font-medium">
                              {new Date(pdf.extractedData.metadata.extractedAt).toLocaleTimeString()}
                            </p>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Instructions */}
      <Card>
        <CardHeader>
          <CardTitle>PDF Processing Guidelines</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Supported PDF Types</h4>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• Structured PDFs with tables (best results)</li>
                <li>• Scanned documents (OCR processing)</li>
                <li>• Bank statements and invoices</li>
                <li>• Financial reports and ledgers</li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-medium text-gray-900 mb-2">AI Processing Features</h4>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• Automatic table detection and extraction</li>
                <li>• OCR for scanned documents</li>
                <li>• Confidence scoring for each extracted value</li>
                <li>• Smart date and amount recognition</li>
                <li>• Duplicate detection and validation</li>
              </ul>
            </div>

            <div>
              <h4 className="font-medium text-gray-900 mb-2">Tips for Best Results</h4>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• Ensure PDFs are clear and readable</li>
                <li>• Tables should be well-formatted</li>
                <li>• Avoid heavily rotated or skewed pages</li>
                <li>• Maximum file size: 20MB</li>
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
