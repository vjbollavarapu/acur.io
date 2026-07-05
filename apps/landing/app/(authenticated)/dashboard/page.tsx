'use client';

import { useState } from 'react';
import { InsightCard } from '@/components/insight-card';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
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
import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { toast } from 'sonner';

// Types
interface Insight {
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

interface AdvisoryInsightsResponse {
  count: number;
  next: string | null;
  previous: string | null;
  results: Insight[];
}

// Query keys
const QUERY_KEYS = {
  advisoryInsights: ['advisory', 'insights'] as const,
  advisoryInsightsList: (filters?: any) => [...QUERY_KEYS.advisoryInsights, 'list', filters] as const,
};

// API functions
const fetchAdvisoryInsights = async (): Promise<Insight[]> => {
  try {
    const response = await api.get<AdvisoryInsightsResponse>('/advisory/insights/');
    return response.data.results;
  } catch (error: any) {
    console.error('Failed to fetch advisory insights:', error);
    throw new Error(error.message || 'Failed to fetch advisory insights');
  }
};

// Main Dashboard Component
export default function DashboardPage() {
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
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white">Dashboard</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            AI-powered insights and business intelligence
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <Button
            variant="outline"
            onClick={handleRefresh}
            disabled={isFetching}
            className="border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-800"
          >
            {isFetching ? (
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            ) : (
              <RefreshCw className="mr-2 h-4 w-4" />
            )}
            Refresh
          </Button>
        </div>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
        <Card className="bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Total Insights</p>
                <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.total}</p>
              </div>
              <div className="h-8 w-8 bg-blue-100 dark:bg-blue-900 rounded-full flex items-center justify-center">
                <Brain className="h-4 w-4 text-blue-600 dark:text-blue-400" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Pending</p>
                <p className="text-2xl font-bold text-yellow-600 dark:text-yellow-400">{stats.pending}</p>
              </div>
              <div className="h-8 w-8 bg-yellow-100 dark:bg-yellow-900 rounded-full flex items-center justify-center">
                <AlertTriangle className="h-4 w-4 text-yellow-600 dark:text-yellow-400" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Implemented</p>
                <p className="text-2xl font-bold text-green-600 dark:text-green-400">{stats.implemented}</p>
              </div>
              <div className="h-8 w-8 bg-green-100 dark:bg-green-900 rounded-full flex items-center justify-center">
                <CheckCircle className="h-4 w-4 text-green-600 dark:text-green-400" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500 dark:text-gray-400">High Priority</p>
                <p className="text-2xl font-bold text-red-600 dark:text-red-400">{stats.highPriority}</p>
              </div>
              <div className="h-8 w-8 bg-red-100 dark:bg-red-900 rounded-full flex items-center justify-center">
                <Target className="h-4 w-4 text-red-600 dark:text-red-400" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Avg Confidence</p>
                <p className="text-2xl font-bold text-blue-600 dark:text-blue-400">
                  {Math.round(stats.averageConfidence * 100)}%
                </p>
              </div>
              <div className="h-8 w-8 bg-blue-100 dark:bg-blue-900 rounded-full flex items-center justify-center">
                <BarChart3 className="h-4 w-4 text-blue-600 dark:text-blue-400" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filters */}
      <Card className="bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700">
        <CardHeader>
          <CardTitle className="text-lg text-gray-900 dark:text-white">Filters</CardTitle>
          <CardDescription className="text-gray-600 dark:text-gray-400">
            Filter advisory insights by category or search term
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="space-y-2">
              <label className="text-sm font-medium text-gray-700 dark:text-gray-300">Search</label>
              <input
                type="text"
                placeholder="Search insights..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md bg-white dark:bg-gray-700 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400"
              />
            </div>
            
            <div className="space-y-2">
              <label className="text-sm font-medium text-gray-700 dark:text-gray-300">Category</label>
              <select
                value={categoryFilter}
                onChange={(e) => setCategoryFilter(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
              >
                <option value="">All Categories</option>
                <option value="CASHFLOW">Cash Flow</option>
                <option value="TAX_OPTIMIZATION">Tax Optimization</option>
                <option value="FORECAST">Forecast</option>
              </select>
            </div>
            
            <div className="space-y-2">
              <label className="text-sm font-medium text-gray-700 dark:text-gray-300">Actions</label>
              <div className="flex space-x-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setSearchTerm('');
                    setCategoryFilter('');
                  }}
                  className="border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700"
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
            <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4 text-blue-600" />
            <p className="text-gray-500 dark:text-gray-400">Loading advisory insights...</p>
          </div>
        </div>
      )}

      {/* Error State */}
      {isError && (
        <Alert variant="destructive" className="bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800">
          <AlertTriangle className="h-4 w-4 text-red-600 dark:text-red-400" />
          <AlertDescription className="text-red-800 dark:text-red-200">
            {error?.message || 'Failed to load advisory insights. Please try again.'}
          </AlertDescription>
        </Alert>
      )}

      {/* Advisory Insights Grid */}
      {!isLoading && !isError && (
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Advisory Insights</h2>
            <Badge variant="outline" className="border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300">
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
            <Card className="text-center py-12 bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700">
              <CardContent>
                <Lightbulb className="h-12 w-12 text-gray-400 dark:text-gray-500 mx-auto mb-4" />
                <CardTitle className="text-xl mb-2 text-gray-900 dark:text-white">No insights found</CardTitle>
                <CardDescription className="mb-6 text-gray-600 dark:text-gray-400">
                  {insights.length === 0 
                    ? 'No advisory insights available. Run a forecast to generate insights.'
                    : 'No insights match your current filters. Try adjusting your search criteria.'
                  }
                </CardDescription>
                <Button 
                  onClick={handleRefresh}
                  className="bg-blue-600 hover:bg-blue-700 text-white"
                >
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
