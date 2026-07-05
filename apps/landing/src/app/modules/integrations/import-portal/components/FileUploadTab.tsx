'use client';

import React, { useState, useCallback } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  Upload, 
  FileSpreadsheet, 
  CheckCircle, 
  AlertCircle, 
  X,
  Eye,
  Download,
  RefreshCw
} from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface FileUploadTabProps {
  fileTypes: string[];
  onUploadComplete: (session: any) => void;
}

interface UploadedFile {
  id: string;
  name: string;
  size: number;
  type: string;
  status: 'uploading' | 'parsing' | 'parsed' | 'error';
  progress: number;
  preview?: any[];
  error?: string;
}

export default function FileUploadTab({ fileTypes, onUploadComplete }: FileUploadTabProps) {
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);
  const [isDragOver, setIsDragOver] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const { toast } = useToast();

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const validateFile = (file: File): boolean => {
    const extension = file.name.split('.').pop()?.toLowerCase();
    if (!extension || !fileTypes.includes(extension)) {
      toast({
        title: 'Invalid file type',
        description: `Please upload a ${fileTypes.join(', ')} file`,
        variant: 'destructive'
      });
      return false;
    }

    const maxSize = 10 * 1024 * 1024; // 10MB
    if (file.size > maxSize) {
      toast({
        title: 'File too large',
        description: 'Please upload a file smaller than 10MB',
        variant: 'destructive'
      });
      return false;
    }

    return true;
  };

  const handleFileUpload = async (file: File) => {
    if (!validateFile(file)) return;

    const fileId = Date.now().toString();
    const newFile: UploadedFile = {
      id: fileId,
      name: file.name,
      size: file.size,
      type: file.type,
      status: 'uploading',
      progress: 0
    };

    setUploadedFiles(prev => [...prev, newFile]);
    setIsUploading(true);

    try {
      // Simulate upload progress
      for (let progress = 0; progress <= 100; progress += 10) {
        await new Promise(resolve => setTimeout(resolve, 100));
        setUploadedFiles(prev => 
          prev.map(f => f.id === fileId ? { ...f, progress } : f)
        );
      }

      // Update status to parsing
      setUploadedFiles(prev => 
        prev.map(f => f.id === fileId ? { ...f, status: 'parsing', progress: 0 } : f)
      );

      // Simulate parsing
      for (let progress = 0; progress <= 100; progress += 20) {
        await new Promise(resolve => setTimeout(resolve, 200));
        setUploadedFiles(prev => 
          prev.map(f => f.id === fileId ? { ...f, progress } : f)
        );
      }

      // Mock parsed data
      const mockPreview = [
        { date: '2024-01-15', account: '1000', description: 'Office Supplies', debit: 150.00, credit: 0 },
        { date: '2024-01-16', account: '2000', description: 'Client Payment', debit: 0, credit: 2500.00 },
        { date: '2024-01-17', account: '3000', description: 'Bank Fees', debit: 25.00, credit: 0 },
        { date: '2024-01-18', account: '1000', description: 'Equipment Purchase', debit: 1200.00, credit: 0 },
        { date: '2024-01-19', account: '2000', description: 'Service Revenue', debit: 0, credit: 3500.00 }
      ];

      setUploadedFiles(prev => 
        prev.map(f => f.id === fileId ? { 
          ...f, 
          status: 'parsed', 
          progress: 100,
          preview: mockPreview
        } : f)
      );

      toast({
        title: 'File uploaded successfully',
        description: `${file.name} has been parsed and is ready for validation`,
      });

      // Trigger import completion
      onUploadComplete({
        type: 'file',
        filename: file.name,
        fileType: file.type,
        records: mockPreview.length,
        preview: mockPreview
      });

    } catch (error) {
      setUploadedFiles(prev => 
        prev.map(f => f.id === fileId ? { 
          ...f, 
          status: 'error', 
          error: 'Failed to parse file'
        } : f)
      );
      
      toast({
        title: 'Upload failed',
        description: 'Failed to upload and parse the file',
        variant: 'destructive'
      });
    } finally {
      setIsUploading(false);
    }
  };

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    
    const files = Array.from(e.dataTransfer.files);
    files.forEach(handleFileUpload);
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
    files.forEach(handleFileUpload);
  };

  const removeFile = (fileId: string) => {
    setUploadedFiles(prev => prev.filter(f => f.id !== fileId));
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'uploading':
      case 'parsing':
        return <RefreshCw className="h-4 w-4 animate-spin text-blue-600" />;
      case 'parsed':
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
      case 'parsing':
        return <Badge variant="secondary">Parsing</Badge>;
      case 'parsed':
        return <Badge variant="default" className="bg-green-100 text-green-800">Ready</Badge>;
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
            <Upload className="h-5 w-5" />
            <span>Upload {fileTypes.join('/').toUpperCase()} Files</span>
          </CardTitle>
          <CardDescription>
            Drag and drop your files here or click to browse. Supported formats: {fileTypes.join(', ')}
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
            <FileSpreadsheet className="h-12 w-12 mx-auto text-gray-400 mb-4" />
            <p className="text-lg font-medium text-gray-900 mb-2">
              Drop your files here
            </p>
            <p className="text-sm text-gray-500 mb-4">
              or click to browse your computer
            </p>
            <input
              type="file"
              multiple
              accept={fileTypes.map(type => `.${type}`).join(',')}
              onChange={handleFileInput}
              className="hidden"
              id="file-upload"
            />
            <label htmlFor="file-upload">
              <Button asChild>
                <span>Choose Files</span>
              </Button>
            </label>
          </div>
        </CardContent>
      </Card>

      {/* Uploaded Files */}
      {uploadedFiles.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Uploaded Files</CardTitle>
            <CardDescription>
              Review your uploaded files and their parsing status
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {uploadedFiles.map((file) => (
                <div key={file.id} className="border rounded-lg p-4">
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center space-x-3">
                      {getStatusIcon(file.status)}
                      <div>
                        <p className="font-medium text-gray-900">{file.name}</p>
                        <p className="text-sm text-gray-500">
                          {formatFileSize(file.size)} • {file.type}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      {getStatusBadge(file.status)}
                      {file.status === 'parsed' && (
                        <Button variant="outline" size="sm">
                          <Eye className="h-4 w-4 mr-2" />
                          Preview
                        </Button>
                      )}
                      <Button 
                        variant="outline" 
                        size="sm"
                        onClick={() => removeFile(file.id)}
                      >
                        <X className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>

                  {/* Progress Bar */}
                  {(file.status === 'uploading' || file.status === 'parsing') && (
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-600">
                          {file.status === 'uploading' ? 'Uploading...' : 'Parsing...'}
                        </span>
                        <span className="text-gray-600">{file.progress}%</span>
                      </div>
                      <Progress value={file.progress} className="h-2" />
                    </div>
                  )}

                  {/* Error Message */}
                  {file.status === 'error' && file.error && (
                    <div className="bg-red-50 border border-red-200 rounded p-3">
                      <p className="text-sm text-red-800">{file.error}</p>
                    </div>
                  )}

                  {/* Preview Data */}
                  {file.status === 'parsed' && file.preview && (
                    <div className="mt-4">
                      <h4 className="font-medium text-gray-900 mb-2">Data Preview</h4>
                      <div className="overflow-x-auto">
                        <table className="min-w-full text-sm">
                          <thead>
                            <tr className="border-b">
                              <th className="text-left py-2 px-3">Date</th>
                              <th className="text-left py-2 px-3">Account</th>
                              <th className="text-left py-2 px-3">Description</th>
                              <th className="text-right py-2 px-3">Debit</th>
                              <th className="text-right py-2 px-3">Credit</th>
                            </tr>
                          </thead>
                          <tbody>
                            {file.preview.slice(0, 5).map((row, index) => (
                              <tr key={index} className="border-b">
                                <td className="py-2 px-3">{row.date}</td>
                                <td className="py-2 px-3">{row.account}</td>
                                <td className="py-2 px-3">{row.description}</td>
                                <td className="py-2 px-3 text-right">
                                  {row.debit > 0 ? `$${row.debit.toFixed(2)}` : '-'}
                                </td>
                                <td className="py-2 px-3 text-right">
                                  {row.credit > 0 ? `$${row.credit.toFixed(2)}` : '-'}
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                        {file.preview.length > 5 && (
                          <p className="text-sm text-gray-500 mt-2">
                            ... and {file.preview.length - 5} more records
                          </p>
                        )}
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
          <CardTitle>File Format Requirements</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div>
              <h4 className="font-medium text-gray-900 mb-2">CSV Files</h4>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• First row should contain column headers</li>
                <li>• Required columns: Date, Account, Description, Debit, Credit</li>
                <li>• Date format: YYYY-MM-DD or MM/DD/YYYY</li>
                <li>• Amounts should be numeric (no currency symbols)</li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Excel Files</h4>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• Data should be in the first worksheet</li>
                <li>• Same column requirements as CSV files</li>
                <li>• Supports .xlsx and .xls formats</li>
                <li>• Maximum file size: 10MB</li>
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
