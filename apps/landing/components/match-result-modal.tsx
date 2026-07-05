'use client';

import { useState } from 'react';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { 
  CheckCircle, 
  AlertTriangle, 
  XCircle,
  TrendingUp,
  Target,
  Lightbulb,
  Download,
  RefreshCw
} from 'lucide-react';

// Types
interface MatchResult {
  id: string;
  transaction: string;
  matched_to: string;
  confidence_score: number;
  ai_reasoning: string;
  status: 'MATCHED' | 'REVIEW' | 'REJECTED';
  created_at: string;
  updated_at: string;
}

interface MatchResultModalProps {
  isOpen: boolean;
  onClose: () => void;
  matchResults: MatchResult[];
}

export function MatchResultModal({ isOpen, onClose, matchResults }: MatchResultModalProps) {
  const [selectedResult, setSelectedResult] = useState<MatchResult | null>(null);

  // Get confidence color
  const getConfidenceColor = (score: number) => {
    if (score >= 0.8) return 'text-green-600';
    if (score >= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  // Get confidence background color
  const getConfidenceBgColor = (score: number) => {
    if (score >= 0.8) return 'bg-green-100';
    if (score >= 0.6) return 'bg-yellow-100';
    return 'bg-red-100';
  };

  // Get confidence label
  const getConfidenceLabel = (score: number) => {
    if (score >= 0.8) return 'High';
    if (score >= 0.6) return 'Medium';
    return 'Low';
  };

  // Get status badge variant
  const getStatusBadgeVariant = (status: string) => {
    switch (status) {
      case 'MATCHED': return 'default';
      case 'REVIEW': return 'destructive';
      case 'REJECTED': return 'outline';
      default: return 'outline';
    }
  };

  // Get status display name
  const getStatusDisplayName = (status: string) => {
    switch (status) {
      case 'MATCHED': return 'Matched';
      case 'REVIEW': return 'Review';
      case 'REJECTED': return 'Rejected';
      default: return status;
    }
  };

  // Get status icon
  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'MATCHED': return <CheckCircle className="h-4 w-4 text-green-600" />;
      case 'REVIEW': return <AlertTriangle className="h-4 w-4 text-yellow-600" />;
      case 'REJECTED': return <XCircle className="h-4 w-4 text-red-600" />;
      default: return <AlertTriangle className="h-4 w-4 text-gray-600" />;
    }
  };

  // Calculate statistics
  const stats = {
    total: matchResults.length,
    matched: matchResults.filter(r => r.status === 'MATCHED').length,
    review: matchResults.filter(r => r.status === 'REVIEW').length,
    rejected: matchResults.filter(r => r.status === 'REJECTED').length,
    highConfidence: matchResults.filter(r => r.confidence_score >= 0.8).length,
    mediumConfidence: matchResults.filter(r => r.confidence_score >= 0.6 && r.confidence_score < 0.8).length,
    lowConfidence: matchResults.filter(r => r.confidence_score < 0.6).length,
  };

  // Sort results by confidence score (highest first)
  const sortedResults = [...matchResults].sort((a, b) => b.confidence_score - a.confidence_score);

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="max-w-4xl max-h-[80vh] overflow-hidden flex flex-col">
        <DialogHeader>
          <DialogTitle className="flex items-center space-x-2">
            <Target className="h-5 w-5" />
            <span>Reconciliation Results</span>
          </DialogTitle>
          <DialogDescription>
            AI-powered transaction matching results with confidence scores and reasoning
          </DialogDescription>
        </DialogHeader>

        <div className="flex-1 overflow-y-auto space-y-6">
          {/* Statistics Overview */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <Card className="bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700">
              <CardContent className="p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Total Matches</p>
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.total}</p>
                  </div>
                  <div className="h-8 w-8 bg-blue-100 dark:bg-blue-900 rounded-full flex items-center justify-center">
                    <Target className="h-4 w-4 text-blue-600 dark:text-blue-400" />
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700">
              <CardContent className="p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Matched</p>
                    <p className="text-2xl font-bold text-green-600 dark:text-green-400">{stats.matched}</p>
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
                    <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Review</p>
                    <p className="text-2xl font-bold text-yellow-600 dark:text-yellow-400">{stats.review}</p>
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
                    <p className="text-sm font-medium text-gray-500 dark:text-gray-400">High Confidence</p>
                    <p className="text-2xl font-bold text-blue-600 dark:text-blue-400">{stats.highConfidence}</p>
                  </div>
                  <div className="h-8 w-8 bg-blue-100 dark:bg-blue-900 rounded-full flex items-center justify-center">
                    <TrendingUp className="h-4 w-4 text-blue-600 dark:text-blue-400" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Match Results List */}
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white">Match Results</h3>
            <div className="space-y-3">
              {sortedResults.map((result) => (
                <Card 
                  key={result.id} 
                  className={`cursor-pointer transition-colors hover:bg-gray-50 dark:hover:bg-gray-700 ${
                    selectedResult?.id === result.id ? 'ring-2 ring-blue-500' : ''
                  }`}
                  onClick={() => setSelectedResult(selectedResult?.id === result.id ? null : result)}
                >
                  <CardContent className="p-4">
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <div className="flex items-center space-x-3">
                          <div className="flex items-center space-x-2">
                            {getStatusIcon(result.status)}
                            <span className="font-medium text-gray-900 dark:text-white">
                              {result.transaction}
                            </span>
                          </div>
                          <span className="text-gray-500 dark:text-gray-400">→</span>
                          <span className="text-gray-700 dark:text-gray-300">
                            {result.matched_to}
                          </span>
                        </div>
                        
                        <div className="flex items-center space-x-4 mt-2">
                          <div className={`px-2 py-1 rounded-full text-xs font-medium ${getConfidenceBgColor(result.confidence_score)} ${getConfidenceColor(result.confidence_score)}`}>
                            {getConfidenceLabel(result.confidence_score)} ({Math.round(result.confidence_score * 100)}%)
                          </div>
                          <Badge variant={getStatusBadgeVariant(result.status)}>
                            {getStatusDisplayName(result.status)}
                          </Badge>
                        </div>
                      </div>
                      
                      <div className="flex items-center space-x-2">
                        <Progress 
                          value={result.confidence_score * 100} 
                          className="w-20 h-2"
                        />
                        <span className="text-sm text-gray-500 dark:text-gray-400">
                          {Math.round(result.confidence_score * 100)}%
                        </span>
                      </div>
                    </div>

                    {/* Expanded Details */}
                    {selectedResult?.id === result.id && (
                      <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                        <div className="space-y-3">
                          <div>
                            <h4 className="font-medium text-gray-900 dark:text-white mb-2">AI Reasoning</h4>
                            <p className="text-sm text-gray-600 dark:text-gray-400 bg-gray-50 dark:bg-gray-700 p-3 rounded-md">
                              {result.ai_reasoning}
                            </p>
                          </div>
                          
                          <div className="grid grid-cols-2 gap-4">
                            <div>
                              <span className="text-sm font-medium text-gray-500 dark:text-gray-400">Transaction ID</span>
                              <p className="text-sm text-gray-900 dark:text-white">{result.transaction}</p>
                            </div>
                            <div>
                              <span className="text-sm font-medium text-gray-500 dark:text-gray-400">Matched To</span>
                              <p className="text-sm text-gray-900 dark:text-white">{result.matched_to}</p>
                            </div>
                          </div>
                        </div>
                      </div>
                    )}
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        </div>

        {/* Footer Actions */}
        <div className="flex items-center justify-between pt-4 border-t border-gray-200 dark:border-gray-700">
          <div className="flex items-center space-x-2">
            <Button variant="outline" size="sm">
              <Download className="h-4 w-4 mr-2" />
              Export Results
            </Button>
            <Button variant="outline" size="sm">
              <RefreshCw className="h-4 w-4 mr-2" />
              Refresh
            </Button>
          </div>
          <Button onClick={onClose}>
            Close
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}