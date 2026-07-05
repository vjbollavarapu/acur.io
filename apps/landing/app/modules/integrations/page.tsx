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
import { Switch } from '@/components/ui/switch';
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
  Plug, 
  Key, 
  RefreshCw, 
  CheckCircle, 
  AlertTriangle, 
  XCircle,
  Plus,
  Settings,
  Eye,
  EyeOff,
  Copy,
  Trash2,
  Edit,
  Activity,
  Database,
  CreditCard,
  Building2,
  FileText,
  Calendar,
  Clock,
  TrendingUp
} from 'lucide-react';
import { tenantApiMethods } from '@/lib/api';

interface Connector {
  id: string;
  name: string;
  type: 'ERP' | 'Bank' | 'Payment' | 'Accounting';
  provider: string;
  status: 'connected' | 'disconnected' | 'error' | 'syncing';
  last_sync: string;
  next_sync: string;
  sync_frequency: 'real-time' | 'hourly' | 'daily' | 'weekly';
  api_endpoint?: string;
  version?: string;
  health_score: number;
  total_records: number;
  last_error?: string;
}

interface ApiKey {
  id: string;
  name: string;
  key: string;
  masked_key: string;
  connector_id: string;
  permissions: string[];
  created_at: string;
  last_used: string;
  expires_at?: string;
  is_active: boolean;
}

interface SyncLog {
  id: string;
  connector_id: string;
  connector_name: string;
  status: 'success' | 'error' | 'partial';
  records_processed: number;
  records_synced: number;
  records_failed: number;
  started_at: string;
  completed_at: string;
  duration: number;
  error_message?: string;
}

export default function IntegrationsPage() {
  const router = useRouter();
  const { user } = useAuth();
  const [connectors, setConnectors] = useState<Connector[]>([]);
  const [apiKeys, setApiKeys] = useState<ApiKey[]>([]);
  const [syncLogs, setSyncLogs] = useState<SyncLog[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [showApiKey, setShowApiKey] = useState<string | null>(null);
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [newConnector, setNewConnector] = useState({
    name: '',
    type: 'ERP' as const,
    provider: '',
    api_endpoint: '',
    sync_frequency: 'daily' as const,
  });

  useEffect(() => {
    fetchIntegrationData();
  }, []);

  const fetchIntegrationData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockConnectors: Connector[] = [
        {
          id: '1',
          name: 'SAP ERP Integration',
          type: 'ERP',
          provider: 'SAP',
          status: 'connected',
          last_sync: '2024-09-12T15:30:00Z',
          next_sync: '2024-09-12T16:30:00Z',
          sync_frequency: 'hourly',
          api_endpoint: 'https://api.sap.com/v1',
          version: '2.1.0',
          health_score: 95,
          total_records: 15420,
        },
        {
          id: '2',
          name: 'Chase Bank API',
          type: 'Bank',
          provider: 'Chase',
          status: 'connected',
          last_sync: '2024-09-12T15:25:00Z',
          next_sync: '2024-09-12T16:25:00Z',
          sync_frequency: 'real-time',
          api_endpoint: 'https://api.chase.com/v2',
          version: '1.8.2',
          health_score: 98,
          total_records: 8750,
        },
        {
          id: '3',
          name: 'QuickBooks Online',
          type: 'Accounting',
          provider: 'Intuit',
          status: 'syncing',
          last_sync: '2024-09-12T14:45:00Z',
          next_sync: '2024-09-12T15:45:00Z',
          sync_frequency: 'daily',
          api_endpoint: 'https://sandbox-quickbooks.api.intuit.com',
          version: '3.0.1',
          health_score: 87,
          total_records: 12300,
        },
        {
          id: '4',
          name: 'Stripe Payment Gateway',
          type: 'Payment',
          provider: 'Stripe',
          status: 'error',
          last_sync: '2024-09-12T13:20:00Z',
          next_sync: '2024-09-12T14:20:00Z',
          sync_frequency: 'real-time',
          api_endpoint: 'https://api.stripe.com/v1',
          version: '2020-08-27',
          health_score: 45,
          total_records: 3200,
          last_error: 'API rate limit exceeded',
        },
      ];

      const mockApiKeys: ApiKey[] = [
        {
          id: '1',
          name: 'SAP Production Key',
          key: 'sk_live_1234567890abcdef',
          masked_key: 'sk_live_****cdef',
          connector_id: '1',
          permissions: ['read', 'write', 'sync'],
          created_at: '2024-01-15T10:00:00Z',
          last_used: '2024-09-12T15:30:00Z',
          is_active: true,
        },
        {
          id: '2',
          name: 'Chase Bank Key',
          key: 'chase_prod_abcdef123456',
          masked_key: 'chase_prod_****3456',
          connector_id: '2',
          permissions: ['read', 'sync'],
          created_at: '2024-02-20T14:30:00Z',
          last_used: '2024-09-12T15:25:00Z',
          expires_at: '2025-02-20T14:30:00Z',
          is_active: true,
        },
        {
          id: '3',
          name: 'QuickBooks Sandbox',
          key: 'qb_sandbox_xyz789',
          masked_key: 'qb_sandbox_****789',
          connector_id: '3',
          permissions: ['read', 'write'],
          created_at: '2024-03-10T09:15:00Z',
          last_used: '2024-09-12T14:45:00Z',
          is_active: false,
        },
      ];

      const mockSyncLogs: SyncLog[] = [
        {
          id: '1',
          connector_id: '1',
          connector_name: 'SAP ERP Integration',
          status: 'success',
          records_processed: 150,
          records_synced: 150,
          records_failed: 0,
          started_at: '2024-09-12T15:30:00Z',
          completed_at: '2024-09-12T15:32:00Z',
          duration: 120,
        },
        {
          id: '2',
          connector_id: '2',
          connector_name: 'Chase Bank API',
          status: 'success',
          records_processed: 75,
          records_synced: 75,
          records_failed: 0,
          started_at: '2024-09-12T15:25:00Z',
          completed_at: '2024-09-12T15:26:30Z',
          duration: 90,
        },
        {
          id: '3',
          connector_id: '4',
          connector_name: 'Stripe Payment Gateway',
          status: 'error',
          records_processed: 25,
          records_synced: 0,
          records_failed: 25,
          started_at: '2024-09-12T13:20:00Z',
          completed_at: '2024-09-12T13:21:15Z',
          duration: 75,
          error_message: 'API rate limit exceeded',
        },
      ];

      setConnectors(mockConnectors);
      setApiKeys(mockApiKeys);
      setSyncLogs(mockSyncLogs);
    } catch (err: any) {
      setError('Failed to load integration data');
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'connected': return 'bg-green-100 text-green-800';
      case 'disconnected': return 'bg-gray-100 text-gray-800';
      case 'error': return 'bg-red-100 text-red-800';
      case 'syncing': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'connected': return <CheckCircle className="h-4 w-4 text-green-500" />;
      case 'disconnected': return <XCircle className="h-4 w-4 text-gray-500" />;
      case 'error': return <AlertTriangle className="h-4 w-4 text-red-500" />;
      case 'syncing': return <RefreshCw className="h-4 w-4 text-blue-500 animate-spin" />;
      default: return <XCircle className="h-4 w-4 text-gray-500" />;
    }
  };

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'ERP': return <Database className="h-5 w-5 text-blue-500" />;
      case 'Bank': return <CreditCard className="h-5 w-5 text-green-500" />;
      case 'Payment': return <CreditCard className="h-5 w-5 text-purple-500" />;
      case 'Accounting': return <FileText className="h-5 w-5 text-orange-500" />;
      default: return <Plug className="h-5 w-5 text-gray-500" />;
    }
  };

  const getHealthColor = (score: number) => {
    if (score >= 90) return 'text-green-600';
    if (score >= 70) return 'text-yellow-600';
    return 'text-red-600';
  };

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffInMinutes = Math.floor((now.getTime() - date.getTime()) / (1000 * 60));
    
    if (diffInMinutes < 1) return 'Just now';
    if (diffInMinutes < 60) return `${diffInMinutes}m ago`;
    if (diffInMinutes < 1440) return `${Math.floor(diffInMinutes / 60)}h ago`;
    return date.toLocaleDateString();
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
  };

  const toggleApiKeyVisibility = (keyId: string) => {
    setShowApiKey(showApiKey === keyId ? null : keyId);
  };

  const handleCreateConnector = async () => {
    try {
      // Mock API call - replace with actual implementation
      const newConnectorData: Connector = {
        id: Date.now().toString(),
        name: newConnector.name,
        type: newConnector.type,
        provider: newConnector.provider,
        status: 'disconnected',
        last_sync: '',
        next_sync: '',
        sync_frequency: newConnector.sync_frequency,
        api_endpoint: newConnector.api_endpoint,
        health_score: 0,
        total_records: 0,
      };
      
      setConnectors(prev => [...prev, newConnectorData]);
      setIsCreateDialogOpen(false);
      setNewConnector({
        name: '',
        type: 'ERP',
        provider: '',
        api_endpoint: '',
        sync_frequency: 'daily',
      });
    } catch (err: any) {
      setError('Failed to create connector');
    }
  };

  if (isLoading) {
    return (
      <AuthenticatedLayout>
        <div className="flex items-center justify-center min-h-96">
          <div className="text-center">
            <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading integration data...</p>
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
            <h1 className="text-3xl font-bold text-gray-900">Integration Portal</h1>
            <p className="text-gray-600">Manage ERP, bank, and payment system integrations</p>
          </div>
          <div className="flex space-x-2">
            <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
              <DialogTrigger asChild>
                <Button>
                  <Plus className="mr-2 h-4 w-4" />
                  Add Connector
                </Button>
              </DialogTrigger>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>Add New Connector</DialogTitle>
                  <DialogDescription>
                    Configure a new integration connector for your systems.
                  </DialogDescription>
                </DialogHeader>
                <div className="space-y-4">
                  <div>
                    <Label htmlFor="name">Connector Name</Label>
                    <Input
                      id="name"
                      value={newConnector.name}
                      onChange={(e) => setNewConnector(prev => ({ ...prev, name: e.target.value }))}
                      placeholder="e.g., SAP ERP Integration"
                    />
                  </div>
                  <div>
                    <Label htmlFor="type">Type</Label>
                    <select
                      id="type"
                      value={newConnector.type}
                      onChange={(e) => setNewConnector(prev => ({ ...prev, type: e.target.value as any }))}
                      className="w-full p-2 border rounded-md"
                    >
                      <option value="ERP">ERP</option>
                      <option value="Bank">Bank</option>
                      <option value="Payment">Payment</option>
                      <option value="Accounting">Accounting</option>
                    </select>
                  </div>
                  <div>
                    <Label htmlFor="provider">Provider</Label>
                    <Input
                      id="provider"
                      value={newConnector.provider}
                      onChange={(e) => setNewConnector(prev => ({ ...prev, provider: e.target.value }))}
                      placeholder="e.g., SAP, Chase, Stripe"
                    />
                  </div>
                  <div>
                    <Label htmlFor="endpoint">API Endpoint</Label>
                    <Input
                      id="endpoint"
                      value={newConnector.api_endpoint}
                      onChange={(e) => setNewConnector(prev => ({ ...prev, api_endpoint: e.target.value }))}
                      placeholder="https://api.example.com/v1"
                    />
                  </div>
                  <div>
                    <Label htmlFor="frequency">Sync Frequency</Label>
                    <select
                      id="frequency"
                      value={newConnector.sync_frequency}
                      onChange={(e) => setNewConnector(prev => ({ ...prev, sync_frequency: e.target.value as any }))}
                      className="w-full p-2 border rounded-md"
                    >
                      <option value="real-time">Real-time</option>
                      <option value="hourly">Hourly</option>
                      <option value="daily">Daily</option>
                      <option value="weekly">Weekly</option>
                    </select>
                  </div>
                  <div className="flex justify-end space-x-2">
                    <Button variant="outline" onClick={() => setIsCreateDialogOpen(false)}>
                      Cancel
                    </Button>
                    <Button onClick={handleCreateConnector}>
                      Create Connector
                    </Button>
                  </div>
                </div>
              </DialogContent>
            </Dialog>
            <Button variant="outline" onClick={fetchIntegrationData}>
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

        {/* Integration Tabs */}
        <Tabs defaultValue="connectors" className="space-y-4">
          <TabsList>
            <TabsTrigger value="connectors">Connectors</TabsTrigger>
            <TabsTrigger value="api-keys">API Keys</TabsTrigger>
            <TabsTrigger value="sync-logs">Sync Logs</TabsTrigger>
          </TabsList>

          <TabsContent value="connectors" className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {connectors.map((connector) => (
                <Card key={connector.id} className="relative">
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        {getTypeIcon(connector.type)}
                        <div>
                          <CardTitle className="text-lg">{connector.name}</CardTitle>
                          <CardDescription>{connector.provider}</CardDescription>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        {getStatusIcon(connector.status)}
                        <Badge className={getStatusColor(connector.status)}>
                          {connector.status}
                        </Badge>
                      </div>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <div className="flex items-center justify-between">
                        <span className="text-sm text-gray-600">Health Score</span>
                        <span className={`text-sm font-medium ${getHealthColor(connector.health_score)}`}>
                          {connector.health_score}%
                        </span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-sm text-gray-600">Total Records</span>
                        <span className="text-sm font-medium">
                          {connector.total_records.toLocaleString()}
                        </span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-sm text-gray-600">Sync Frequency</span>
                        <span className="text-sm font-medium">{connector.sync_frequency}</span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-sm text-gray-600">Last Sync</span>
                        <span className="text-sm font-medium">
                          {connector.last_sync ? formatTimestamp(connector.last_sync) : 'Never'}
                        </span>
                      </div>
                      {connector.last_error && (
                        <div className="p-2 bg-red-50 border border-red-200 rounded-md">
                          <p className="text-xs text-red-600">{connector.last_error}</p>
                        </div>
                      )}
                      <div className="flex space-x-2 pt-2">
                        <Button variant="outline" size="sm" className="flex-1">
                          <Settings className="mr-1 h-3 w-3" />
                          Configure
                        </Button>
                        <Button variant="outline" size="sm" className="flex-1">
                          <Activity className="mr-1 h-3 w-3" />
                          Test
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          <TabsContent value="api-keys" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>API Keys Management</CardTitle>
                <CardDescription>Manage API keys for your integrations</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {apiKeys.map((apiKey) => (
                    <div key={apiKey.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <Key className="h-8 w-8 text-gray-400" />
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900">{apiKey.name}</h3>
                          <p className="text-sm text-gray-500">
                            Connector: {connectors.find(c => c.id === apiKey.connector_id)?.name || 'Unknown'}
                          </p>
                          <div className="flex items-center space-x-4 mt-1">
                            <span className="text-xs text-gray-500">
                              Created: {new Date(apiKey.created_at).toLocaleDateString()}
                            </span>
                            <span className="text-xs text-gray-500">
                              Last used: {formatTimestamp(apiKey.last_used)}
                            </span>
                            {apiKey.expires_at && (
                              <span className="text-xs text-gray-500">
                                Expires: {new Date(apiKey.expires_at).toLocaleDateString()}
                              </span>
                            )}
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="flex items-center space-x-1">
                          <code className="text-sm font-mono bg-gray-100 px-2 py-1 rounded">
                            {showApiKey === apiKey.id ? apiKey.key : apiKey.masked_key}
                          </code>
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => toggleApiKeyVisibility(apiKey.id)}
                          >
                            {showApiKey === apiKey.id ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                          </Button>
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => copyToClipboard(apiKey.key)}
                          >
                            <Copy className="h-4 w-4" />
                          </Button>
                        </div>
                        <Badge variant={apiKey.is_active ? 'default' : 'secondary'}>
                          {apiKey.is_active ? 'Active' : 'Inactive'}
                        </Badge>
                        <div className="flex space-x-1">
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

          <TabsContent value="sync-logs" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Sync Logs</CardTitle>
                <CardDescription>Recent synchronization activity</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {syncLogs.map((log) => (
                    <div key={log.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className="flex-shrink-0">
                          {log.status === 'success' ? <CheckCircle className="h-5 w-5 text-green-500" /> :
                           log.status === 'error' ? <AlertTriangle className="h-5 w-5 text-red-500" /> :
                           <Clock className="h-5 w-5 text-yellow-500" />}
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900">{log.connector_name}</h3>
                          <p className="text-sm text-gray-500">
                            Started: {formatTimestamp(log.started_at)} • Duration: {log.duration}s
                          </p>
                          <div className="flex items-center space-x-4 mt-1">
                            <span className="text-xs text-gray-500">
                              Processed: {log.records_processed}
                            </span>
                            <span className="text-xs text-green-600">
                              Synced: {log.records_synced}
                            </span>
                            {log.records_failed > 0 && (
                              <span className="text-xs text-red-600">
                                Failed: {log.records_failed}
                              </span>
                            )}
                          </div>
                          {log.error_message && (
                            <p className="text-xs text-red-600 mt-1">{log.error_message}</p>
                          )}
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Badge className={getStatusColor(log.status)}>
                          {log.status}
                        </Badge>
                        <Button variant="outline" size="sm">
                          <Eye className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </AuthenticatedLayout>
  );
}
