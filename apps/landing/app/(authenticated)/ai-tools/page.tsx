'use client';

import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  RefreshCw, 
  Play, 
  CheckCircle, 
  AlertTriangle,
  Loader2,
  Brain,
  Target,
  BarChart3,
  Shield,
  Code,
  Copy,
  Download
} from 'lucide-react';
import aiClient from '@/lib/aiClient';
import { toast } from 'sonner';

// Types
interface AIResult {
  result: any;
  confidence_score: number;
  reasoning: string;
}

interface AIError {
  message: string;
  details?: string;
}

// Main AI Tools Component
export default function AIToolsPage() {
  const [activeTab, setActiveTab] = useState('reconcile');
  const [payloads, setPayloads] = useState({
    reconcile: '',
    classify: '',
    forecast: '',
    anomaly: '',
  });
  const [results, setResults] = useState<Record<string, AIResult | AIError | null>>({
    reconcile: null,
    classify: null,
    forecast: null,
    anomaly: null,
  });
  const [isLoading, setIsLoading] = useState<Record<string, boolean>>({
    reconcile: false,
    classify: false,
    forecast: false,
    anomaly: false,
  });

  // Handle payload change
  const handlePayloadChange = (tab: string, value: string) => {
    setPayloads(prev => ({
      ...prev,
      [tab]: value
    }));
  };

  // Handle AI service call
  const handleAICall = async (tab: string) => {
    const payload = payloads[tab as keyof typeof payloads];
    
    if (!payload.trim()) {
      toast.error('Please enter a payload');
      return;
    }

    let parsedPayload;
    try {
      parsedPayload = JSON.parse(payload);
    } catch (error) {
      toast.error('Invalid JSON payload');
      return;
    }

    setIsLoading(prev => ({ ...prev, [tab]: true }));
    
    try {
      let result: AIResult;
      
      switch (tab) {
        case 'reconcile':
          result = await aiClient.reconcile(parsedPayload);
          break;
        case 'classify':
          result = await aiClient.classify(parsedPayload);
          break;
        case 'forecast':
          result = await aiClient.forecast(parsedPayload);
          break;
        case 'anomaly':
          result = await aiClient.anomaly(parsedPayload);
          break;
        default:
          throw new Error('Invalid AI service');
      }
      
      setResults(prev => ({ ...prev, [tab]: result }));
      toast.success(`${tab.charAt(0).toUpperCase() + tab.slice(1)} completed successfully`);
    } catch (error: any) {
      const errorResult: AIError = {
        message: error.message || 'An error occurred',
        details: error.details || error.toString(),
      };
      setResults(prev => ({ ...prev, [tab]: errorResult }));
      toast.error(`Failed to run ${tab}: ${error.message}`);
    } finally {
      setIsLoading(prev => ({ ...prev, [tab]: false }));
    }
  };

  // Clear result
  const clearResult = (tab: string) => {
    setResults(prev => ({ ...prev, [tab]: null }));
  };

  // Copy result to clipboard
  const copyResult = (tab: string) => {
    const result = results[tab as keyof typeof results];
    if (result) {
      const text = JSON.stringify(result, null, 2);
      navigator.clipboard.writeText(text);
      toast.success('Result copied to clipboard');
    }
  };

  // Download result
  const downloadResult = (tab: string) => {
    const result = results[tab as keyof typeof results];
    if (result) {
      const text = JSON.stringify(result, null, 2);
      const blob = new Blob([text], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${tab}-result.json`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      toast.success('Result downloaded');
    }
  };

  // Get tab icon
  const getTabIcon = (tab: string) => {
    switch (tab) {
      case 'reconcile': return <Target className="h-4 w-4" />;
      case 'classify': return <Shield className="h-4 w-4" />;
      case 'forecast': return <BarChart3 className="h-4 w-4" />;
      case 'anomaly': return <AlertTriangle className="h-4 w-4" />;
      default: return <Brain className="h-4 w-4" />;
    }
  };

  // Get tab description
  const getTabDescription = (tab: string) => {
    switch (tab) {
      case 'reconcile': return 'AI-powered transaction matching and reconciliation';
      case 'classify': return 'Intelligent tax classification and categorization';
      case 'forecast': return 'Predictive analytics and financial forecasting';
      case 'anomaly': return 'Fraud detection and anomaly identification';
      default: return 'AI-powered business intelligence';
    }
  };

  // Get sample payload
  const getSamplePayload = (tab: string) => {
    switch (tab) {
      case 'reconcile':
        return JSON.stringify({
          bank_transactions: [
            { id: "txn_1", amount: 100.00, date: "2024-01-15", description: "Payment to Vendor A" },
            { id: "txn_2", amount: 250.00, date: "2024-01-16", description: "Payment to Vendor B" }
          ],
          invoices: [
            { id: "inv_1", amount: 100.00, date: "2024-01-15", vendor: "Vendor A" },
            { id: "inv_2", amount: 250.00, date: "2024-01-16", vendor: "Vendor B" }
          ]
        }, null, 2);
      case 'classify':
        return JSON.stringify({
          transactions: [
            { description: "Office supplies purchase", amount: 150.00, date: "2024-01-15" },
            { description: "Business meal with client", amount: 75.00, date: "2024-01-16" },
            { description: "Software subscription", amount: 299.00, date: "2024-01-17" }
          ],
          jurisdiction: "California",
          business_type: "SaaS"
        }, null, 2);
      case 'forecast':
        return JSON.stringify({
          historical_data: [
            { period: "2024-01", revenue: 50000, expenses: 30000 },
            { period: "2024-02", revenue: 55000, expenses: 32000 },
            { period: "2024-03", revenue: 52000, expenses: 31000 }
          ],
          forecast_periods: 6,
          business_type: "SaaS",
          growth_rate: 0.1
        }, null, 2);
      case 'anomaly':
        return JSON.stringify({
          transactions: [
            { id: "txn_1", amount: 100.00, date: "2024-01-15", type: "normal" },
            { id: "txn_2", amount: 50000.00, date: "2024-01-16", type: "suspicious" },
            { id: "txn_3", amount: 150.00, date: "2024-01-17", type: "normal" }
          ],
          threshold: 1000.00,
          time_window: "30d"
        }, null, 2);
      default:
        return '{}';
    }
  };

  // Load sample payload
  const loadSample = (tab: string) => {
    const sample = getSamplePayload(tab);
    setPayloads(prev => ({ ...prev, [tab]: sample }));
    toast.success('Sample payload loaded');
  };

  // Format result for display
  const formatResult = (result: AIResult | AIError | null) => {
    if (!result) return null;
    return JSON.stringify(result, null, 2);
  };

  return (
    <div className="w-full space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">AI Tools</h1>
          <p className="text-gray-600 mt-1">
            Test and interact with AI services directly
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <Button
            variant="outline"
            onClick={() => {
              setPayloads({ reconcile: '', classify: '', forecast: '', anomaly: '' });
              setResults({ reconcile: null, classify: null, forecast: null, anomaly: null });
            }}
          >
            <RefreshCw className="mr-2 h-4 w-4" />
            Clear All
          </Button>
        </div>
      </div>

      {/* AI Tools Tabs */}
      <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="reconcile" className="flex items-center space-x-2">
            {getTabIcon('reconcile')}
            <span>Reconcile</span>
          </TabsTrigger>
          <TabsTrigger value="classify" className="flex items-center space-x-2">
            {getTabIcon('classify')}
            <span>Classify</span>
          </TabsTrigger>
          <TabsTrigger value="forecast" className="flex items-center space-x-2">
            {getTabIcon('forecast')}
            <span>Forecast</span>
          </TabsTrigger>
          <TabsTrigger value="anomaly" className="flex items-center space-x-2">
            {getTabIcon('anomaly')}
            <span>Anomaly</span>
          </TabsTrigger>
        </TabsList>

        {/* Reconcile Tab */}
        <TabsContent value="reconcile" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                {getTabIcon('reconcile')}
                <span>Transaction Reconciliation</span>
              </CardTitle>
              <CardDescription>
                {getTabDescription('reconcile')}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <label className="text-sm font-medium">Payload (JSON)</label>
                <Textarea
                  value={payloads.reconcile}
                  onChange={(e) => handlePayloadChange('reconcile', e.target.value)}
                  placeholder="Enter JSON payload for reconciliation..."
                  className="min-h-[200px] font-mono text-sm"
                />
              </div>
              <div className="flex items-center space-x-2">
                <Button
                  onClick={() => handleAICall('reconcile')}
                  disabled={isLoading.reconcile}
                >
                  {isLoading.reconcile ? (
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  ) : (
                    <Play className="mr-2 h-4 w-4" />
                  )}
                  Run Reconciliation
                </Button>
                <Button
                  variant="outline"
                  onClick={() => loadSample('reconcile')}
                >
                  Load Sample
                </Button>
                {results.reconcile && (
                  <>
                    <Button
                      variant="outline"
                      onClick={() => clearResult('reconcile')}
                    >
                      Clear
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() => copyResult('reconcile')}
                    >
                      <Copy className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() => downloadResult('reconcile')}
                    >
                      <Download className="h-4 w-4" />
                    </Button>
                  </>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Result */}
          {results.reconcile && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Code className="h-5 w-5" />
                  <span>Result</span>
                  {results.reconcile && 'confidence_score' in results.reconcile && (
                    <Badge variant="outline">
                      Confidence: {Math.round(results.reconcile.confidence_score * 100)}%
                    </Badge>
                  )}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <pre className="bg-gray-50 p-4 rounded-lg overflow-auto text-sm">
                  {formatResult(results.reconcile)}
                </pre>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Classify Tab */}
        <TabsContent value="classify" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                {getTabIcon('classify')}
                <span>Tax Classification</span>
              </CardTitle>
              <CardDescription>
                {getTabDescription('classify')}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <label className="text-sm font-medium">Payload (JSON)</label>
                <Textarea
                  value={payloads.classify}
                  onChange={(e) => handlePayloadChange('classify', e.target.value)}
                  placeholder="Enter JSON payload for classification..."
                  className="min-h-[200px] font-mono text-sm"
                />
              </div>
              <div className="flex items-center space-x-2">
                <Button
                  onClick={() => handleAICall('classify')}
                  disabled={isLoading.classify}
                >
                  {isLoading.classify ? (
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  ) : (
                    <Play className="mr-2 h-4 w-4" />
                  )}
                  Run Classification
                </Button>
                <Button
                  variant="outline"
                  onClick={() => loadSample('classify')}
                >
                  Load Sample
                </Button>
                {results.classify && (
                  <>
                    <Button
                      variant="outline"
                      onClick={() => clearResult('classify')}
                    >
                      Clear
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() => copyResult('classify')}
                    >
                      <Copy className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() => downloadResult('classify')}
                    >
                      <Download className="h-4 w-4" />
                    </Button>
                  </>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Result */}
          {results.classify && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Code className="h-5 w-5" />
                  <span>Result</span>
                  {results.classify && 'confidence_score' in results.classify && (
                    <Badge variant="outline">
                      Confidence: {Math.round(results.classify.confidence_score * 100)}%
                    </Badge>
                  )}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <pre className="bg-gray-50 p-4 rounded-lg overflow-auto text-sm">
                  {formatResult(results.classify)}
                </pre>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Forecast Tab */}
        <TabsContent value="forecast" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                {getTabIcon('forecast')}
                <span>Financial Forecasting</span>
              </CardTitle>
              <CardDescription>
                {getTabDescription('forecast')}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <label className="text-sm font-medium">Payload (JSON)</label>
                <Textarea
                  value={payloads.forecast}
                  onChange={(e) => handlePayloadChange('forecast', e.target.value)}
                  placeholder="Enter JSON payload for forecasting..."
                  className="min-h-[200px] font-mono text-sm"
                />
              </div>
              <div className="flex items-center space-x-2">
                <Button
                  onClick={() => handleAICall('forecast')}
                  disabled={isLoading.forecast}
                >
                  {isLoading.forecast ? (
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  ) : (
                    <Play className="mr-2 h-4 w-4" />
                  )}
                  Run Forecast
                </Button>
                <Button
                  variant="outline"
                  onClick={() => loadSample('forecast')}
                >
                  Load Sample
                </Button>
                {results.forecast && (
                  <>
                    <Button
                      variant="outline"
                      onClick={() => clearResult('forecast')}
                    >
                      Clear
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() => copyResult('forecast')}
                    >
                      <Copy className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() => downloadResult('forecast')}
                    >
                      <Download className="h-4 w-4" />
                    </Button>
                  </>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Result */}
          {results.forecast && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Code className="h-5 w-5" />
                  <span>Result</span>
                  {results.forecast && 'confidence_score' in results.forecast && (
                    <Badge variant="outline">
                      Confidence: {Math.round(results.forecast.confidence_score * 100)}%
                    </Badge>
                  )}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <pre className="bg-gray-50 p-4 rounded-lg overflow-auto text-sm">
                  {formatResult(results.forecast)}
                </pre>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Anomaly Tab */}
        <TabsContent value="anomaly" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                {getTabIcon('anomaly')}
                <span>Anomaly Detection</span>
              </CardTitle>
              <CardDescription>
                {getTabDescription('anomaly')}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <label className="text-sm font-medium">Payload (JSON)</label>
                <Textarea
                  value={payloads.anomaly}
                  onChange={(e) => handlePayloadChange('anomaly', e.target.value)}
                  placeholder="Enter JSON payload for anomaly detection..."
                  className="min-h-[200px] font-mono text-sm"
                />
              </div>
              <div className="flex items-center space-x-2">
                <Button
                  onClick={() => handleAICall('anomaly')}
                  disabled={isLoading.anomaly}
                >
                  {isLoading.anomaly ? (
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  ) : (
                    <Play className="mr-2 h-4 w-4" />
                  )}
                  Run Anomaly Detection
                </Button>
                <Button
                  variant="outline"
                  onClick={() => loadSample('anomaly')}
                >
                  Load Sample
                </Button>
                {results.anomaly && (
                  <>
                    <Button
                      variant="outline"
                      onClick={() => clearResult('anomaly')}
                    >
                      Clear
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() => copyResult('anomaly')}
                    >
                      <Copy className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() => downloadResult('anomaly')}
                    >
                      <Download className="h-4 w-4" />
                    </Button>
                  </>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Result */}
          {results.anomaly && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Code className="h-5 w-5" />
                  <span>Result</span>
                  {results.anomaly && 'confidence_score' in results.anomaly && (
                    <Badge variant="outline">
                      Confidence: {Math.round(results.anomaly.confidence_score * 100)}%
                    </Badge>
                  )}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <pre className="bg-gray-50 p-4 rounded-lg overflow-auto text-sm">
                  {formatResult(results.anomaly)}
                </pre>
              </CardContent>
            </Card>
          )}
        </TabsContent>
      </Tabs>
    </div>
  );
}
