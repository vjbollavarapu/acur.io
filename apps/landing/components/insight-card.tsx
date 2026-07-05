'use client';

import { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { 
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { 
  TrendingUp, 
  AlertTriangle, 
  Lightbulb, 
  Target,
  MoreHorizontal,
  Check,
  X,
  Clock,
  Star,
  ExternalLink
} from 'lucide-react';
import { toast } from 'sonner';
import { api } from '@/lib/api';

// Types
interface AdvisoryInsight {
  id: string;
  category: 'CASHFLOW' | 'TAX_OPTIMIZATION' | 'FORECAST' | 'COMPLIANCE' | 'RECONCILIATION';
  recommendation: string;
  ai_reasoning: string;
  confidence_score: number;
  priority: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  status: 'PENDING' | 'IMPLEMENTED' | 'DISMISSED';
  generated_at: string;
  expires_at?: string;
  related_entities?: string[];
  impact_score?: number;
}

interface InsightCardProps {
  insight: AdvisoryInsight;
  onRefresh?: () => void;
}

export function InsightCard({ insight, onRefresh }: InsightCardProps) {
  const [isLoading, setIsLoading] = useState(false);

  // Get category icon
  const getCategoryIcon = (category: string) => {
    switch (category) {
      case 'CASHFLOW': return <TrendingUp className="h-4 w-4" />;
      case 'TAX_OPTIMIZATION': return <Target className="h-4 w-4" />;
      case 'FORECAST': return <TrendingUp className="h-4 w-4" />;
      case 'COMPLIANCE': return <AlertTriangle className="h-4 w-4" />;
      case 'RECONCILIATION': return <Target className="h-4 w-4" />;
      default: return <Lightbulb className="h-4 w-4" />;
    }
  };

  // Get priority badge variant
  const getPriorityBadgeVariant = (priority: string) => {
    switch (priority) {
      case 'CRITICAL': return 'destructive';
      case 'HIGH': return 'destructive';
      case 'MEDIUM': return 'default';
      case 'LOW': return 'secondary';
      default: return 'outline';
    }
  };

  // Get status badge variant
  const getStatusBadgeVariant = (status: string) => {
    switch (status) {
      case 'IMPLEMENTED': return 'default';
      case 'PENDING': return 'secondary';
      case 'DISMISSED': return 'outline';
      default: return 'outline';
    }
  };

  // Get category display name
  const getCategoryDisplayName = (category: string) => {
    switch (category) {
      case 'CASHFLOW': return 'Cashflow';
      case 'TAX_OPTIMIZATION': return 'Tax Optimization';
      case 'FORECAST': return 'Forecast';
      case 'COMPLIANCE': return 'Compliance';
      case 'RECONCILIATION': return 'Reconciliation';
      default: return category;
    }
  };

  // Get priority display name
  const getPriorityDisplayName = (priority: string) => {
    switch (priority) {
      case 'CRITICAL': return 'Critical';
      case 'HIGH': return 'High';
      case 'MEDIUM': return 'Medium';
      case 'LOW': return 'Low';
      default: return priority;
    }
  };

  // Get status display name
  const getStatusDisplayName = (status: string) => {
    switch (status) {
      case 'IMPLEMENTED': return 'Implemented';
      case 'PENDING': return 'Pending';
      case 'DISMISSED': return 'Dismissed';
      default: return status;
    }
  };

  // Format date
  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  };

  // Handle status change
  const handleStatusChange = async (newStatus: string) => {
    setIsLoading(true);
    try {
      await api.patch(`/advisory/insights/${insight.id}/`, {
        status: newStatus,
      });
      toast.success(`Insight marked as ${getStatusDisplayName(newStatus).toLowerCase()}`);
      onRefresh?.();
    } catch (error: any) {
      console.error('Failed to update insight status:', error);
      toast.error('Failed to update insight status');
    } finally {
      setIsLoading(false);
    }
  };

  // Handle dismiss
  const handleDismiss = async () => {
    await handleStatusChange('DISMISSED');
  };

  // Handle implement
  const handleImplement = async () => {
    await handleStatusChange('IMPLEMENTED');
  };

  // Get confidence color
  const getConfidenceColor = (score: number) => {
    if (score >= 0.8) return 'text-green-600';
    if (score >= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  // Get confidence label
  const getConfidenceLabel = (score: number) => {
    if (score >= 0.8) return 'High';
    if (score >= 0.6) return 'Medium';
    return 'Low';
  };

  return (
    <Card className="h-full flex flex-col">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between">
          <div className="flex items-center space-x-2">
            {getCategoryIcon(insight.category)}
            <CardTitle className="text-lg">
              {getCategoryDisplayName(insight.category)}
            </CardTitle>
          </div>
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="sm" disabled={isLoading}>
                <MoreHorizontal className="h-4 w-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              {insight.status !== 'IMPLEMENTED' && (
                <DropdownMenuItem onClick={handleImplement} disabled={isLoading}>
                  <Check className="mr-2 h-4 w-4" />
                  Mark as Implemented
                </DropdownMenuItem>
              )}
              {insight.status !== 'DISMISSED' && (
                <DropdownMenuItem onClick={handleDismiss} disabled={isLoading}>
                  <X className="mr-2 h-4 w-4" />
                  Dismiss
                </DropdownMenuItem>
              )}
              <DropdownMenuItem>
                <ExternalLink className="mr-2 h-4 w-4" />
                View Details
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
        
        <div className="flex items-center space-x-2">
          <Badge variant={getPriorityBadgeVariant(insight.priority)}>
            {getPriorityDisplayName(insight.priority)}
          </Badge>
          <Badge variant={getStatusBadgeVariant(insight.status)}>
            {getStatusDisplayName(insight.status)}
          </Badge>
        </div>
      </CardHeader>

      <CardContent className="flex-1 flex flex-col">
        {/* Recommendation */}
        <div className="mb-4">
          <h4 className="font-semibold text-sm text-gray-900 mb-2">Recommendation</h4>
          <p className="text-sm text-gray-700 leading-relaxed">
            {insight.recommendation}
          </p>
        </div>

        {/* AI Reasoning */}
        <div className="mb-4">
          <h4 className="font-semibold text-sm text-gray-900 mb-2">AI Reasoning</h4>
          <p className="text-sm text-gray-600 leading-relaxed">
            {insight.ai_reasoning}
          </p>
        </div>

        {/* Confidence Score */}
        <div className="mb-4">
          <div className="flex items-center justify-between mb-2">
            <h4 className="font-semibold text-sm text-gray-900">Confidence</h4>
            <span className={`text-sm font-medium ${getConfidenceColor(insight.confidence_score)}`}>
              {getConfidenceLabel(insight.confidence_score)} ({Math.round(insight.confidence_score * 100)}%)
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className={`h-2 rounded-full ${
                insight.confidence_score >= 0.8 ? 'bg-green-500' :
                insight.confidence_score >= 0.6 ? 'bg-yellow-500' : 'bg-red-500'
              }`}
              style={{ width: `${insight.confidence_score * 100}%` }}
            />
          </div>
        </div>

        {/* Impact Score */}
        {insight.impact_score && (
          <div className="mb-4">
            <div className="flex items-center justify-between">
              <h4 className="font-semibold text-sm text-gray-900">Impact Score</h4>
              <div className="flex items-center space-x-1">
                {[...Array(5)].map((_, i) => (
                  <Star
                    key={i}
                    className={`h-4 w-4 ${
                      i < Math.round(insight.impact_score!) ? 'text-yellow-400 fill-current' : 'text-gray-300'
                    }`}
                  />
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Generated Date */}
        <div className="flex items-center space-x-1 text-xs text-gray-500 mt-auto">
          <Clock className="h-3 w-3" />
          <span>Generated {formatDate(insight.generated_at)}</span>
        </div>

        {/* Expires Date */}
        {insight.expires_at && (
          <div className="flex items-center space-x-1 text-xs text-gray-500 mt-1">
            <Clock className="h-3 w-3" />
            <span>Expires {formatDate(insight.expires_at)}</span>
          </div>
        )}

        {/* Related Entities */}
        {insight.related_entities && insight.related_entities.length > 0 && (
          <div className="mt-3">
            <h4 className="font-semibold text-sm text-gray-900 mb-2">Related Entities</h4>
            <div className="flex flex-wrap gap-1">
              {insight.related_entities.map((entity, index) => (
                <Badge key={index} variant="outline" className="text-xs">
                  {entity}
                </Badge>
              ))}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
