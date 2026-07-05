'use client';

import { useState } from 'react';
import { InsightCard } from '@/components/insight-card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend, 
  ResponsiveContainer 
} from 'recharts';
import { 
  RefreshCw, 
  TrendingUp, 
  Brain, 
  Lightbulb,
  Loader2,
  AlertTriangle,
  CheckCircle,
  Target,
  BarChart3,
  Calendar
} from 'lucide-react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import aiClient from '@/lib/aiClient';
import { toast } from 'sonner';

// Types
interface AdvisoryInsight {
  id: string;
  category: 'CASHFLOW' | 'TAX_OPTIMIZATION' | 'FORECAST';
  recommendation: string;
  ai_reasoning: string;
  confidence_score: number;
  generated_at: string;
  status: 'PENDING' | 'IMPLEMENTED' | 'REJECTED';
  priority: 'LOW' | 'MEDIUM' | 'HIGH';
  tenant_id: string;
}

interface ForecastData {
  period: string;
  predicted_amount: number;
  confidence_interval_low: number;
  confidence_interval_high: number;
  actual_amount?: number;
}

interface ForecastResponse {
  result: {
    forecast_data: ForecastData[];
    total_predicted: number;
    growth_rate: number;
    risk_factors: string[];
  };
  confidence_score: number;
  reasoning: string;
}

interface AdvisoryInsightsResponse {
  count: number;
  next: string | null;
  previous: string | null;
  results: AdvisoryInsight[];
}

// Query keys
const QUERY_KEYS = {
  advisoryInsights: ['advisory', 'insights'] as const,
  advisoryInsightsList: (filters?: any) => [...QUERY_KEYS.advisoryInsights, 'list', filters] as const,
};

// API functions
const fetchAdvisoryInsights = async (): Promise<AdvisoryInsight[]> => {
  try {
    const response = await api.get<AdvisoryInsightsResponse>('/advisory/insights/');
    return response.data.results;
  } catch (error: any) {
    console.error('Failed to fetch advisory insights:', error);
    throw new Error(error.message || 'Failed to fetch advisory insights');
  }
};

const runForecast = async (): Promise<ForecastResponse> => {
  try {
    // Mock data for forecast
    const mockPayload = {
      historical_data: [
        { period: '2024-01', amount: 50000 },
        { period: '2024-02', amount: 55000 },
        { period: '2024-03', amount: 52000 },
        { period: '2024-04', amount: 58000 },
        { period: '2024-05', amount: 60000 },
        { period: '2024-06', amount: 62000 },
      ],
      forecast_periods: 6,
      business_type: 'SaaS',
      growth_rate: 0.1,
    };

    const response = await aiClient.forecast(mockPayload);
    return response;
  } catch (error: any) {
    console.error('Failed to run forecast:', error);
    throw new Error(error.message || 'Failed to run forecast');
  }
};

// Main Advisory Component
export default function AdvisoryPage() {
  const queryClient = useQueryClient();
  const [forecastData, setForecastData] = useState<ForecastData[]>([]);
  const [forecastReasoning, setForecastReasoning] = useState('');
  const [isRunningForecast, setIsRunningForecast] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');

  // Fetch advisory insights with TanStack Query
  const {
    data: insights = [],
    isLoading,
    isError,
    error,
    refetch,
    isFetching,
  } = useQuery({
    queryKey: QUERY_KEYS.advisoryInsightsList(),
    queryFn: fetchAdvisoryInsights,
    staleTime: 2 * 60 * 1000, // 2 minutes
    gcTime: 5 * 60 * 1000, // 5 minutes
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });

  // Filter insights based on search and filters
  const filteredInsights = insights.filter(insight => {
    const matchesSearch = searchTerm === '' || 
      insight.recommendation.toLowerCase().includes(searchTerm.toLowerCase()) ||
      insight.ai_reasoning.toLowerCase().includes(searchTerm.toLowerCase());
    
    const matchesCategory = categoryFilter === '' || insight.category === categoryFilter;
    
    return matchesSearch && matchesCategory;
  });

  // Handle refresh
  const handleRefresh = async () => {
    try {
      await refetch();
      toast.success('Advisory insights refreshed successfully');
    } catch (error) {
      toast.error('Failed to refresh advisory insights');
    }
  };

  // Handle forecast
  const handleRunForecast = async () => {
    setIsRunningForecast(true);
    try {
      const result = await runForecast();
      
      // Transform data for chart
      const chartData = result.result.forecast_data.map(item => ({
        period: item.period,
        predicted: item.predicted_amount,
        confidenceLow: item.confidence_interval_low,
        confidenceHigh: item.confidence_interval_high,
        actual: item.actual_amount || null,
      }));
      
      setForecastData(chartData);
      setForecastReasoning(result.reasoning);
      
      toast.success('Forecast completed successfully');
    } catch (error: any) {
      console.error('Forecast failed:', error);
      toast.error(error.message || 'Failed to run forecast');
    } finally {
      setIsRunningForecast(false);
    }
  };

  // Calculate statistics
  const stats = {
    total: insights.length,
    pending: insights.filter(i => i.status === 'PENDING').length,
    implemented: insights.filter(i => i.status === 'IMPLEMENTED').length,
    rejected: insights.filter(i => i.status === 'REJECTED').length,
    highPriority: insights.filter(i => i.priority === 'HIGH').length,
    averageConfidence: insights.length > 0 
      ? insights.reduce((sum, i) => sum + i.confidence_score, 0) / insights.length 
      : 0,
  };

  return (
    <div className="w-full space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">AI Advisory</h1>
          <p className="text-gray-600 mt-1">
            AI-powered insights and forecasting for business optimization
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <Button
            variant="outline"
            onClick={handleRefresh}
            disabled={isFetching}
          >
            {isFetching ? (
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            ) : (
              <RefreshCw className="mr-2 h-4 w-4" />
            )}
            Refresh
          </Button>
          <Button
            onClick={handleRunForecast}
            disabled={isRunningForecast}
          >
            {isRunningForecast ? (
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            ) : (
              <TrendingUp className="mr-2 h-4 w-4" />
            )}
            Run Forecast
          </Button>
        </div>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Total Insights</p>
                <p className="text-2xl font-bold text-gray-900">{stats.total}</p>
              </div>
              <div className="h-8 w-8 bg-blue-100 rounded-full flex items-center justify-center">
                <Brain className="h-4 w-4 text-blue-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Pending</p>
                <p className="text-2xl font-bold text-yellow-600">{stats.pending}</p>
              </div>
              <div className="h-8 w-8 bg-yellow-100 rounded-full flex items-center justify-center">
                <AlertTriangle className="h-4 w-4 text-yellow-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Implemented</p>
                <p className="text-2xl font-bold text-green-600">{stats.implemented}</p>
              </div>
              <div className="h-8 w-8 bg-green-100 rounded-full flex items-center justify-center">
                <CheckCircle className="h-4 w-4 text-green-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">High Priority</p>
                <p className="text-2xl font-bold text-red-600">{stats.highPriority}</p>
              </div>
              <div className="h-8 w-8 bg-red-100 rounded-full flex items-center justify-center">
                <Target className="h-4 w-4 text-red-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Avg Confidence</p>
                <p className="text-2xl font-bold text-blue-600">
                  {Math.round(stats.averageConfidence * 100)}%
                </p>
              </div>
              <div className="h-8 w-8 bg-blue-100 rounded-full flex items-center justify-center">
                <BarChart3 className="h-4 w-4 text-blue-600" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Forecast Chart */}
      {forecastData.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <TrendingUp className="h-5 w-5" />
              <span>AI Forecast</span>
            </CardTitle>
            <CardDescription>
              AI-powered financial forecasting with confidence intervals
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-96 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={forecastData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="period" />
                  <YAxis />
                  <Tooltip 
                    formatter={(value, name) => [
                      new Intl.NumberFormat('en-US', {
                        style: 'currency',
                        currency: 'USD',
                      }).format(value as number),
                      name
                    ]}
                  />
                  <Legend />
                  <Line 
                    type="monotone" 
                    dataKey="predicted" 
                    stroke="#3b82f6" 
                    strokeWidth={3}
                    name="Predicted"
                  />
                  <Line 
                    type="monotone" 
                    dataKey="confidenceLow" 
                    stroke="#ef4444" 
                    strokeDasharray="5 5"
                    name="Confidence Low"
                  />
                  <Line 
                    type="monotone" 
                    dataKey="confidenceHigh" 
                    stroke="#ef4444" 
                    strokeDasharray="5 5"
                    name="Confidence High"
                  />
                  {forecastData.some(d => d.actual !== null) && (
                    <Line 
                      type="monotone" 
                      dataKey="actual" 
                      stroke="#10b981" 
                      strokeWidth={2}
                      name="Actual"
                    />
                  )}
                </LineChart>
              </ResponsiveContainer>
            </div>
            
            {/* Forecast Reasoning */}
            {forecastReasoning && (
              <div className="mt-6 p-4 bg-gray-50 rounded-lg">
                <h4 className="font-semibold text-sm text-gray-900 mb-2">AI Reasoning</h4>
                <p className="text-sm text-gray-700 leading-relaxed">
                  {forecastReasoning}
                </p>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Filters */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Filters</CardTitle>
          <CardDescription>
            Filter advisory insights by category or search term
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="space-y-2">
              <label className="text-sm font-medium">Search</label>
              <Input
                placeholder="Search insights..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
            
            <div className="space-y-2">
              <label className="text-sm font-medium">Category</label>
              <select
                value={categoryFilter}
                onChange={(e) => setCategoryFilter(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              >
                <option value="">All Categories</option>
                <option value="CASHFLOW">Cash Flow</option>
                <option value="TAX_OPTIMIZATION">Tax Optimization</option>
                <option value="FORECAST">Forecast</option>
              </select>
            </div>
            
            <div className="space-y-2">
              <label className="text-sm font-medium">Actions</label>
              <div className="flex space-x-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setSearchTerm('');
                    setCategoryFilter('');
                  }}
                >
                  Clear
                </Button>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Loading State */}
      {isLoading && (
        <div className="flex items-center justify-center py-12">
          <div className="text-center">
            <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4" />
            <p className="text-gray-500">Loading advisory insights...</p>
          </div>
        </div>
      )}

      {/* Error State */}
      {isError && (
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            {error?.message || 'Failed to load advisory insights. Please try again.'}
          </AlertDescription>
        </Alert>
      )}

      {/* Advisory Insights Grid */}
      {!isLoading && !isError && (
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-2xl font-bold text-gray-900">Advisory Insights</h2>
            <Badge variant="outline">
              {filteredInsights.length} insights
            </Badge>
          </div>
          
          {filteredInsights.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {filteredInsights.map((insight) => (
                <InsightCard key={insight.id} insight={insight} />
              ))}
            </div>
          ) : (
            <Card className="text-center py-12">
              <CardContent>
                <Lightbulb className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <CardTitle className="text-xl mb-2">No insights found</CardTitle>
                <CardDescription className="mb-6">
                  {insights.length === 0 
                    ? 'No advisory insights available. Run a forecast to generate insights.'
                    : 'No insights match your current filters. Try adjusting your search criteria.'
                  }
                </CardDescription>
                <Button onClick={handleRunForecast}>
                  <Brain className="mr-2 h-4 w-4" />
                  Generate Insights
                </Button>
              </CardContent>
            </Card>
          )}
        </div>
      )}
    </div>
  );
}
