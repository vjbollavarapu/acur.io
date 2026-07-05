'use client';

import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { 
  Cloud, 
  Upload, 
  FileText, 
  CheckCircle, 
  AlertCircle,
  Database,
  Zap
} from 'lucide-react';

// Import tab components
import ApiConnectionsTab from './components/ApiConnectionsTab';
import FileUploadTab from './components/FileUploadTab';
import PdfUploadTab from './components/PdfUploadTab';
import DataValidationTab from './components/DataValidationTab';

export default function ImportPortalPage() {
  const [activeTab, setActiveTab] = useState('api-connections');
  const [importSession, setImportSession] = useState<any>(null);
  const [validationData, setValidationData] = useState<any>(null);

  const handleImportComplete = (session: any) => {
    setImportSession(session);
    setActiveTab('validation');
  };

  const handleValidationComplete = (data: any) => {
    setValidationData(data);
  };

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Data Import Portal</h1>
          <p className="text-gray-600 mt-2">
            Import financial data from various sources with AI-powered validation and processing
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <Badge variant="secondary" className="flex items-center space-x-1">
            <Zap className="h-3 w-3" />
            <span>AI-Powered</span>
          </Badge>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center space-x-2">
              <Database className="h-5 w-5 text-blue-600" />
              <div>
                <p className="text-sm font-medium text-gray-600">Total Imports</p>
                <p className="text-2xl font-bold text-gray-900">1,247</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center space-x-2">
              <CheckCircle className="h-5 w-5 text-green-600" />
              <div>
                <p className="text-sm font-medium text-gray-600">Successful</p>
                <p className="text-2xl font-bold text-gray-900">1,189</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center space-x-2">
              <AlertCircle className="h-5 w-5 text-yellow-600" />
              <div>
                <p className="text-sm font-medium text-gray-600">Pending Review</p>
                <p className="text-2xl font-bold text-gray-900">58</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center space-x-2">
              <Cloud className="h-5 w-5 text-purple-600" />
              <div>
                <p className="text-sm font-medium text-gray-600">API Connections</p>
                <p className="text-2xl font-bold text-gray-900">12</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Main Import Portal */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Upload className="h-5 w-5" />
            <span>Import Data</span>
          </CardTitle>
          <CardDescription>
            Choose your import method and follow the guided process to import your financial data
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
            <TabsList className="grid w-full grid-cols-4">
              <TabsTrigger value="api-connections" className="flex items-center space-x-2">
                <Cloud className="h-4 w-4" />
                <span>API Connections</span>
              </TabsTrigger>
              <TabsTrigger value="csv-excel" className="flex items-center space-x-2">
                <Upload className="h-4 w-4" />
                <span>CSV/Excel</span>
              </TabsTrigger>
              <TabsTrigger value="pdf" className="flex items-center space-x-2">
                <FileText className="h-4 w-4" />
                <span>PDF Upload</span>
              </TabsTrigger>
              <TabsTrigger value="validation" className="flex items-center space-x-2">
                <CheckCircle className="h-4 w-4" />
                <span>Validation</span>
              </TabsTrigger>
            </TabsList>

            <TabsContent value="api-connections" className="mt-6">
              <ApiConnectionsTab onConnectionEstablished={handleImportComplete} />
            </TabsContent>

            <TabsContent value="csv-excel" className="mt-6">
              <FileUploadTab 
                fileTypes={['csv', 'xlsx', 'xls']}
                onUploadComplete={handleImportComplete}
              />
            </TabsContent>

            <TabsContent value="pdf" className="mt-6">
              <PdfUploadTab onUploadComplete={handleImportComplete} />
            </TabsContent>

            <TabsContent value="validation" className="mt-6">
              <DataValidationTab 
                importSession={importSession}
                onValidationComplete={handleValidationComplete}
              />
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>

      {/* Recent Imports */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Imports</CardTitle>
          <CardDescription>
            Track the status of your recent data imports
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {[
              {
                id: 1,
                name: 'Q1 2024 Transactions',
                type: 'QuickBooks',
                status: 'completed',
                records: 1247,
                date: '2024-01-15',
                icon: Cloud
              },
              {
                id: 2,
                name: 'Bank Statements',
                type: 'CSV',
                status: 'processing',
                records: 89,
                date: '2024-01-14',
                icon: Upload
              },
              {
                id: 3,
                name: 'Invoice Data',
                type: 'PDF',
                status: 'validation',
                records: 45,
                date: '2024-01-13',
                icon: FileText
              }
            ].map((import_item) => (
              <div key={import_item.id} className="flex items-center justify-between p-4 border rounded-lg">
                <div className="flex items-center space-x-3">
                  <import_item.icon className="h-5 w-5 text-gray-500" />
                  <div>
                    <p className="font-medium text-gray-900">{import_item.name}</p>
                    <p className="text-sm text-gray-500">
                      {import_item.type} • {import_item.records} records • {import_item.date}
                    </p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <Badge 
                    variant={
                      import_item.status === 'completed' ? 'default' :
                      import_item.status === 'processing' ? 'secondary' : 'outline'
                    }
                  >
                    {import_item.status}
                  </Badge>
                  <Button variant="outline" size="sm">
                    View
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
