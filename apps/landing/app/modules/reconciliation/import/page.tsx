'use client';

import { useState, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Progress } from '@/components/ui/progress';
import { 
  Upload, 
  FileText, 
  CheckCircle, 
  AlertTriangle,
  Download,
  X
} from 'lucide-react';
import { tenantApi, tokenManager } from '@/lib/api';

interface ImportResult {
  success: boolean;
  message: string;
  job_id?: string;
  errors?: string[];
}

export default function ImportTransactionsPage() {
  const router = useRouter();
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [importConfig, setImportConfig] = useState({
    file_type: '',
    delimiter: ',',
    has_header: true,
    date_format: 'YYYY-MM-DD',
    amount_column: '',
    description_column: '',
    date_column: '',
  });
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [result, setResult] = useState<ImportResult | null>(null);
  const [error, setError] = useState('');

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setError('');
      setResult(null);
      
      // Auto-detect file type
      const extension = file.name.split('.').pop()?.toLowerCase();
      if (extension === 'csv') {
        setImportConfig(prev => ({ ...prev, file_type: 'csv' }));
      } else if (extension === 'xlsx' || extension === 'xls') {
        setImportConfig(prev => ({ ...prev, file_type: 'excel' }));
      } else if (extension === 'json') {
        setImportConfig(prev => ({ ...prev, file_type: 'json' }));
      }
    }
  };

  const handleConfigChange = (field: string, value: string | boolean) => {
    setImportConfig(prev => ({
      ...prev,
      [field]: value,
    }));
  };

  const validateConfig = () => {
    if (!selectedFile) {
      setError('Please select a file to upload');
      return false;
    }
    if (!importConfig.file_type) {
      setError('Please select a file type');
      return false;
    }
    if (importConfig.file_type === 'csv' && !importConfig.delimiter) {
      setError('Please specify a delimiter for CSV files');
      return false;
    }
    return true;
  };

  const handleUpload = async () => {
    if (!validateConfig()) {
      return;
    }

    setIsUploading(true);
    setError('');
    setResult(null);

    try {
      const formData = new FormData();
      formData.append('file', selectedFile!);
      formData.append('file_type', importConfig.file_type);
      formData.append('delimiter', importConfig.delimiter);
      formData.append('has_header', importConfig.has_header.toString());
      formData.append('date_format', importConfig.date_format);
      formData.append('amount_column', importConfig.amount_column);
      formData.append('description_column', importConfig.description_column);
      formData.append('date_column', importConfig.date_column);

      const response = await tenantApi.upload('/reconciliation/import/', selectedFile!, (progress) => {
        setUploadProgress(progress);
      });

      setResult({
        success: true,
        message: 'File uploaded successfully! Processing has started.',
        job_id: response.data.job_id,
      });

      // Redirect to job details after successful upload
      setTimeout(() => {
        if (response.data.job_id) {
          router.push(`/modules/reconciliation/jobs/${response.data.job_id}`);
        }
      }, 2000);

    } catch (err: any) {
      setResult({
        success: false,
        message: err.response?.data?.message || 'Upload failed. Please try again.',
        errors: err.response?.data?.errors || [],
      });
    } finally {
      setIsUploading(false);
      setUploadProgress(0);
    }
  };

  const handleRemoveFile = () => {
    setSelectedFile(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Import Transactions</h1>
          <p className="text-gray-600">Upload and process transaction files for reconciliation</p>
        </div>
        <Button variant="outline" onClick={() => router.push('/modules/reconciliation')}>
          Back to Reconciliation
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* File Upload Section */}
        <Card>
          <CardHeader>
            <CardTitle>Upload File</CardTitle>
            <CardDescription>Select your transaction file to import</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {!selectedFile ? (
              <div
                className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-gray-400 cursor-pointer"
                onClick={() => fileInputRef.current?.click()}
              >
                <Upload className="mx-auto h-12 w-12 text-gray-400" />
                <div className="mt-4">
                  <p className="text-sm text-gray-600">
                    Click to upload or drag and drop
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    CSV, Excel, or JSON files up to 10MB
                  </p>
                </div>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".csv,.xlsx,.xls,.json"
                  onChange={handleFileSelect}
                  className="hidden"
                />
              </div>
            ) : (
              <div className="border rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <FileText className="h-8 w-8 text-blue-500" />
                    <div>
                      <p className="text-sm font-medium text-gray-900">{selectedFile.name}</p>
                      <p className="text-xs text-gray-500">
                        {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                      </p>
                    </div>
                  </div>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={handleRemoveFile}
                  >
                    <X className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            )}

            {isUploading && (
              <div className="space-y-2">
                <div className="flex items-center justify-between text-sm">
                  <span>Uploading...</span>
                  <span>{uploadProgress}%</span>
                </div>
                <Progress value={uploadProgress} />
              </div>
            )}
          </CardContent>
        </Card>

        {/* Configuration Section */}
        <Card>
          <CardHeader>
            <CardTitle>Import Configuration</CardTitle>
            <CardDescription>Configure how your file should be processed</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="file_type">File Type</Label>
              <Select
                value={importConfig.file_type}
                onValueChange={(value) => handleConfigChange('file_type', value)}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Select file type" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="csv">CSV</SelectItem>
                  <SelectItem value="excel">Excel (XLSX/XLS)</SelectItem>
                  <SelectItem value="json">JSON</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {importConfig.file_type === 'csv' && (
              <div className="space-y-2">
                <Label htmlFor="delimiter">Delimiter</Label>
                <Select
                  value={importConfig.delimiter}
                  onValueChange={(value) => handleConfigChange('delimiter', value)}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value=",">Comma (,)</SelectItem>
                    <SelectItem value=";">Semicolon (;)</SelectItem>
                    <SelectItem value="\t">Tab</SelectItem>
                    <SelectItem value="|">Pipe (|)</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            )}

            <div className="space-y-2">
              <Label htmlFor="date_format">Date Format</Label>
              <Select
                value={importConfig.date_format}
                onValueChange={(value) => handleConfigChange('date_format', value)}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="YYYY-MM-DD">YYYY-MM-DD</SelectItem>
                  <SelectItem value="MM/DD/YYYY">MM/DD/YYYY</SelectItem>
                  <SelectItem value="DD/MM/YYYY">DD/MM/YYYY</SelectItem>
                  <SelectItem value="YYYY/MM/DD">YYYY/MM/DD</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label htmlFor="amount_column">Amount Column</Label>
              <Input
                id="amount_column"
                value={importConfig.amount_column}
                onChange={(e) => handleConfigChange('amount_column', e.target.value)}
                placeholder="e.g., amount, value, total"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="description_column">Description Column</Label>
              <Input
                id="description_column"
                value={importConfig.description_column}
                onChange={(e) => handleConfigChange('description_column', e.target.value)}
                placeholder="e.g., description, memo, notes"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="date_column">Date Column</Label>
              <Input
                id="date_column"
                value={importConfig.date_column}
                onChange={(e) => handleConfigChange('date_column', e.target.value)}
                placeholder="e.g., date, transaction_date"
              />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Results Section */}
      {result && (
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center space-x-3">
              {result.success ? (
                <CheckCircle className="h-6 w-6 text-green-500" />
              ) : (
                <AlertTriangle className="h-6 w-6 text-red-500" />
              )}
              <div className="flex-1">
                <p className={`text-sm font-medium ${result.success ? 'text-green-800' : 'text-red-800'}`}>
                  {result.message}
                </p>
                {result.errors && result.errors.length > 0 && (
                  <ul className="mt-2 text-sm text-red-600">
                    {result.errors.map((error, index) => (
                      <li key={index}>• {error}</li>
                    ))}
                  </ul>
                )}
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Action Buttons */}
      <div className="flex justify-end space-x-2">
        <Button
          variant="outline"
          onClick={() => router.push('/modules/reconciliation')}
        >
          Cancel
        </Button>
        <Button
          onClick={handleUpload}
          disabled={!selectedFile || isUploading}
        >
          {isUploading ? 'Uploading...' : 'Import Transactions'}
        </Button>
      </div>
    </div>
  );
}
