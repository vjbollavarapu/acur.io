'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { 
  TrendingUp, 
  Brain, 
  Target, 
  AlertTriangle,
  CheckCircle,
  Clock,
  DollarSign,
  BarChart3,
  PieChart,
  LineChart,
  Lightbulb,
  Shield,
  Calendar,
  TrendingDown
} from 'lucide-react';
import { 
  LineChart as RechartsLineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart as RechartsPieChart,
  Cell,
  Area,
  AreaChart
} from 'recharts';
import { tokenManager } from '@/lib/api';
import { aiOperations } from '@/lib/aiClient';

interface AdvisoryInsight {
  id: string;
  category: 'CASHFLOW' | 'TAX_OPTIMIZATION' | 'FORECAST';
  title: string;
  description: string;
  confidence_score: number;
  impact_level: 'low' | 'medium' | 'high' | 'critical';
  recommendation: string;
  ai_reasoning: string;
  generated_at: string;
  actionable: boolean;
}

interface ForecastData {
  date: string;
  predicted_amount: number;
  confidence: number;
  lower_bound: number;
  upper_bound: number;
}

interface TaxOptimization {
  category: string;
  current_amount: number;
  optimized_amount: number;
  potential_savings: number;
  confidence: number;
  reasoning: string;
}

export default function AdvisoryModule() {
  const router = useRouter();
  const [insights, setInsights] = useState<AdvisoryInsight[]>([]);
  const [forecastData, setForecastData] = useState<ForecastData[]>([]);
  const [taxOptimizations, setTaxOptimizations] = useState<TaxOptimization[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isGeneratingAI, setIsGeneratingAI] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!tokenManager.isAuthenticated()) {
      router.push('/auth/login');
      return;
    }

    fetchAdvisoryData();
  }, [router]);

  const fetchAdvisoryData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockInsights: AdvisoryInsight[] = [
        {
          id: '1',
          category: 'CASHFLOW',
          title: 'Cash Flow Optimization Opportunity',
          description: 'Your cash flow can be improved by 15% through better invoice timing',
          confidence_score: 0.87,
          impact_level: 'high',
          recommendation: 'Send invoices 5 days earlier to improve cash flow',
          ai_reasoning: 'Analysis of 6 months of payment patterns shows 15% improvement potential',
          generated_at: '2024-01-15T10:00:00Z',
          actionable: true
        },
        {
          id: '2',
          category: 'TAX_OPTIMIZATION',
          title: 'Tax Deduction Opportunity',
          description: 'You may be missing $2,500 in deductible business expenses',
          confidence_score: 0.92,
          impact_level: 'medium',
          recommendation: 'Review and categorize recent business expenses for tax deductions',
          ai_reasoning: 'AI identified 12 transactions that qualify for business expense deductions',
          generated_at: '2024-01-15T09:30:00Z',
          actionable: true
        },
        {
          id: '3',
          category: 'FORECAST',
          title: 'Revenue Forecast Update',
          description: 'Q1 revenue is projected to be 8% higher than previous estimates',
          confidence_score: 0.78,
          impact_level: 'medium',
          recommendation: 'Adjust budget allocations to capitalize on increased revenue',
          ai_reasoning: 'Based on current trends and seasonal patterns, revenue is trending upward',
          generated_at: '2024-01-15T08:45:00Z',
          actionable: true
        }
      ];

      const mockForecastData: ForecastData[] = [
        { date: '2024-02-01', predicted_amount: 15000, confidence: 0.85, lower_bound: 12000, upper_bound: 18000 },
        { date: '2024-02-02', predicted_amount: 16500, confidence: 0.82, lower_bound: 13000, upper_bound: 20000 },
        { date: '2024-02-03', predicted_amount: 14200, confidence: 0.88, lower_bound: 11000, upper_bound: 17500 },
        { date: '2024-02-04', predicted_amount: 17800, confidence: 0.79, lower_bound: 14000, upper_bound: 22000 },
        { date: '2024-02-05', predicted_amount: 19200, confidence: 0.83, lower_bound: 15000, upper_bound: 24000 }
      ];

      const mockTaxOptimizations: TaxOptimization[] = [
        {
          category: 'Office Supplies',
          current_amount: 2500,
          optimized_amount: 1800,
          potential_savings: 700,
          confidence: 0.89,
          reasoning: 'Switch to bulk purchasing and negotiate better rates'
        },
        {
          category: 'Software Subscriptions',
          current_amount: 1200,
          optimized_amount: 800,
          potential_savings: 400,
          confidence: 0.92,
          reasoning: 'Consolidate similar tools and eliminate unused subscriptions'
        }
      ];

      setInsights(mockInsights);
      setForecastData(mockForecastData);
      setTaxOptimizations(mockTaxOptimizations);
    } catch (err: any) {
      setError('Failed to load advisory data');
    } finally {
      setIsLoading(false);
    }
  };

  const generateAIInsights = async () => {
    setIsGeneratingAI(true);
    setError('');
    
    try {
      // Sample transaction data for AI analysis
      const sampleTransactions = [
        { amount: 1500, date: '2024-01-15', category: 'office_supplies', description: 'Office supplies purchase' },
        { amount: 2500, date: '2024-01-16', category: 'software', description: 'Software license renewal' },
        { amount: 800, date: '2024-01-17', category: 'marketing', description: 'Marketing campaign' },
        { amount: 1200, date: '2024-01-18', category: 'utilities', description: 'Office utilities' }
      ];

      // Generate AI forecast
      const forecastResult = await aiOperations.generateCashflowForecast(sampleTransactions, 30);
      
      if (forecastResult.status === 'SUCCESS' && forecastResult.result) {
        // Update forecast data with AI results
        const aiForecastData = forecastResult.result.forecast_data.map(item => ({
          date: item.date,
          predicted_amount: item.predicted_amount,
          confidence: item.confidence,
          lower_bound: item.lower_bound,
          upper_bound: item.upper_bound
        }));
        
        setForecastData(aiForecastData);
        
        // Create new AI insight
        const newInsight: AdvisoryInsight = {
          id: `ai-${Date.now()}`,
          category: 'FORECAST',
          title: 'AI-Generated Cash Flow Forecast',
          description: forecastResult.result.trend_analysis,
          confidence_score: forecastResult.result.confidence_score,
          impact_level: 'medium',
          recommendation: forecastResult.result.recommendations[0] || 'Review forecast data for planning',
          ai_reasoning: forecastResult.result.reasoning,
          generated_at: new Date().toISOString(),
          actionable: true
        };
        
        setInsights(prev => [newInsight, ...prev]);
      } else {
        setError(forecastResult.message || 'AI forecast generation failed');
      }
    } catch (err: any) {
      setError('Failed to generate AI insights: ' + err.message);
    } finally {
      setIsGeneratingAI(false);
    }
  };

  const getImpactColor = (level: string) => {
    switch (level) {
      case 'critical': return 'bg-red-100 text-red-800';
      case 'high': return 'bg-orange-100 text-orange-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      default: return 'bg-green-100 text-green-800';
    }
  };

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case 'CASHFLOW': return <TrendingUp className="h-4 w-4" />;
      case 'TAX_OPTIMIZATION': return <Shield className="h-4 w-4" />;
      case 'FORECAST': return <BarChart3 className="h-4 w-4" />;
      default: return <Lightbulb className="h-4 w-4" />;
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading advisory insights...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">AI Advisory</h1>
          <p className="text-gray-600">AI-powered insights and recommendations for your business</p>
        </div>
        <div className="flex space-x-2">
          <Button 
            onClick={generateAIInsights}
            disabled={isGeneratingAI}
            className="bg-purple-600 hover:bg-purple-700"
          >
            {isGeneratingAI ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Generating AI Insights...
              </>
            ) : (
              <>
                <Brain className="mr-2 h-4 w-4" />
                Generate AI Insights
              </>
            )}
          </Button>
        </div>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      <Tabs defaultValue="insights" className="space-y-6">
        <TabsList>
          <TabsTrigger value="insights">AI Insights</TabsTrigger>
          <TabsTrigger value="forecast">Forecast</TabsTrigger>
          <TabsTrigger value="optimization">Tax Optimization</TabsTrigger>
        </TabsList>

        <TabsContent value="insights" className="space-y-6">
          {/* AI Insights */}
          <div className="grid gap-6">
            {insights.map((insight) => (
              <Card key={insight.id} className="border-l-4 border-l-blue-500">
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      {getCategoryIcon(insight.category)}
                      <CardTitle className="text-lg">{insight.title}</CardTitle>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Badge className={getImpactColor(insight.impact_level)}>
                        {insight.impact_level}
                      </Badge>
                      <Badge variant="outline">
                        {Math.round(insight.confidence_score * 100)}% confidence
                      </Badge>
                    </div>
                  </div>
                  <CardDescription>{insight.description}</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <h4 className="font-semibold text-sm text-gray-700 mb-2">Recommendation:</h4>
                    <p className="text-sm text-gray-600">{insight.recommendation}</p>
                  </div>
                  <div>
                    <h4 className="font-semibold text-sm text-gray-700 mb-2">AI Reasoning:</h4>
                    <p className="text-sm text-gray-600">{insight.ai_reasoning}</p>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-xs text-gray-500">
                      Generated: {new Date(insight.generated_at).toLocaleString()}
                    </span>
                    {insight.actionable && (
                      <Button size="sm" variant="outline">
                        Take Action
                      </Button>
                    )}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="forecast" className="space-y-6">
          {/* Forecast Chart */}
          <Card>
            <CardHeader>
              <CardTitle>Cash Flow Forecast</CardTitle>
              <CardDescription>AI-generated 30-day cash flow prediction</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={forecastData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                    <Area 
                      type="monotone" 
                      dataKey="predicted_amount" 
                      stroke="#3b82f6" 
                      fill="#3b82f6" 
                      fillOpacity={0.3}
                    />
                    <Area 
                      type="monotone" 
                      dataKey="upper_bound" 
                      stroke="#10b981" 
                      fill="#10b981" 
                      fillOpacity={0.1}
                    />
                    <Area 
                      type="monotone" 
                      dataKey="lower_bound" 
                      stroke="#ef4444" 
                      fill="#ef4444" 
                      fillOpacity={0.1}
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="optimization" className="space-y-6">
          {/* Tax Optimization */}
          <div className="grid gap-6">
            {taxOptimizations.map((optimization, index) => (
              <Card key={index}>
                <CardHeader>
                  <CardTitle className="flex items-center justify-between">
                    <span>{optimization.category}</span>
                    <Badge variant="outline">
                      {Math.round(optimization.confidence * 100)}% confidence
                    </Badge>
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-3 gap-4">
                    <div className="text-center">
                      <p className="text-sm text-gray-600">Current</p>
                      <p className="text-lg font-semibold">${optimization.current_amount.toLocaleString()}</p>
                    </div>
                    <div className="text-center">
                      <p className="text-sm text-gray-600">Optimized</p>
                      <p className="text-lg font-semibold">${optimization.optimized_amount.toLocaleString()}</p>
                    </div>
                    <div className="text-center">
                      <p className="text-sm text-gray-600">Savings</p>
                      <p className="text-lg font-semibold text-green-600">${optimization.potential_savings.toLocaleString()}</p>
                    </div>
                  </div>
                  <div>
                    <h4 className="font-semibold text-sm text-gray-700 mb-2">Optimization Strategy:</h4>
                    <p className="text-sm text-gray-600">{optimization.reasoning}</p>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
}
