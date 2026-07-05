"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import { useToast } from "@/components/ui/use-toast"
import { AIOpsSidebar } from "@/components/ai-ops-sidebar"
import { useAIFeedback, useAIFeedbackStats, useAIFeedbackActions } from "@/lib/ai-ops-hooks"
import {
  MessageSquare,
  ThumbsUp,
  ThumbsDown,
  Star,
  Filter,
  Search,
  RefreshCw,
  TrendingUp,
  AlertCircle
} from "lucide-react"

export default function AIOpsFeedbackPage() {
  const { feedback, error, isLoading, mutate } = useAIFeedback()
  const { stats } = useAIFeedbackStats()
  const { resolveFeedback } = useAIFeedbackActions()
  const [filter, setFilter] = useState("all")
  const { toast } = useToast()

  const handleResolveFeedback = async (feedbackId: string, resolutionNotes: string) => {
    try {
      await resolveFeedback(feedbackId, resolutionNotes)
      toast({
        title: "Feedback Resolved",
        description: "Feedback has been marked as resolved",
      })
      mutate()
    } catch (error: any) {
      toast({
        title: "Resolution Failed",
        description: error.message || "Failed to resolve feedback",
        variant: "destructive",
      })
    }
  }

  const getRatingColor = (rating: number) => {
    if (rating >= 4) return "text-green-600"
    if (rating >= 3) return "text-yellow-600"
    return "text-red-600"
  }

  const getCategoryColor = (category: string) => {
    switch (category) {
      case "positive": return "bg-green-100 text-green-800"
      case "negative": return "bg-red-100 text-red-800"
      default: return "bg-yellow-100 text-yellow-800"
    }
  }

  const filteredFeedback = feedback?.filter(item => 
    filter === "all" || item.category === filter
  ) || []

  return (
    <div className="min-h-screen bg-background">
      <div className="flex">
        <AIOpsSidebar isOpen={false} onClose={() => {}} />
        <main className="flex-1 lg:ml-64">
          <div className="p-6">
            <div className="space-y-6">
              {/* Header */}
              <div className="flex items-center justify-between">
                <div>
                  <h1 className="text-3xl font-bold text-gray-900">AI Feedback</h1>
                  <p className="text-gray-600 mt-1">Monitor and analyze user feedback for AI models</p>
                </div>
                <div className="flex gap-2">
                  <Button variant="outline" onClick={() => {}}>
                    <RefreshCw className="h-4 w-4 mr-2" />
                    Refresh
                  </Button>
                </div>
              </div>

              {/* Stats Cards */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center">
                      <div className="p-2 bg-green-100 rounded-lg">
                        <ThumbsUp className="h-6 w-6 text-green-600" />
                      </div>
                      <div className="ml-4">
                        <p className="text-sm font-medium text-gray-600">Positive</p>
                        <p className="text-2xl font-bold text-gray-900">2</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center">
                      <div className="p-2 bg-red-100 rounded-lg">
                        <ThumbsDown className="h-6 w-6 text-red-600" />
                      </div>
                      <div className="ml-4">
                        <p className="text-sm font-medium text-gray-600">Negative</p>
                        <p className="text-2xl font-bold text-gray-900">2</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center">
                      <div className="p-2 bg-yellow-100 rounded-lg">
                        <Star className="h-6 w-6 text-yellow-600" />
                      </div>
                      <div className="ml-4">
                        <p className="text-sm font-medium text-gray-600">Neutral</p>
                        <p className="text-2xl font-bold text-gray-900">1</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center">
                      <div className="p-2 bg-blue-100 rounded-lg">
                        <TrendingUp className="h-6 w-6 text-blue-600" />
                      </div>
                      <div className="ml-4">
                        <p className="text-sm font-medium text-gray-600">Avg Rating</p>
                        <p className="text-2xl font-bold text-gray-900">3.2</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>

              {/* Filters */}
              <Card>
                <CardHeader>
                  <CardTitle>Feedback Analysis</CardTitle>
                  <CardDescription>Review and analyze user feedback for AI model improvements</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="flex gap-2 mb-4">
                    <Button
                      variant={filter === "all" ? "default" : "outline"}
                      onClick={() => setFilter("all")}
                    >
                      All
                    </Button>
                    <Button
                      variant={filter === "positive" ? "default" : "outline"}
                      onClick={() => setFilter("positive")}
                    >
                      Positive
                    </Button>
                    <Button
                      variant={filter === "negative" ? "default" : "outline"}
                      onClick={() => setFilter("negative")}
                    >
                      Negative
                    </Button>
                    <Button
                      variant={filter === "neutral" ? "default" : "outline"}
                      onClick={() => setFilter("neutral")}
                    >
                      Neutral
                    </Button>
                  </div>

                  {/* Feedback List */}
                  <div className="space-y-4">
                    {isLoading ? (
                      Array.from({ length: 3 }).map((_, i) => (
                        <Card key={i}>
                          <CardContent className="p-4">
                            <Skeleton className="h-4 w-full mb-2" />
                            <Skeleton className="h-3 w-3/4 mb-2" />
                            <Skeleton className="h-3 w-1/2" />
                          </CardContent>
                        </Card>
                      ))
                    ) : (
                      filteredFeedback.map((item) => (
                        <Card key={item.id}>
                          <CardContent className="p-4">
                            <div className="flex items-start justify-between">
                              <div className="flex-1">
                                <div className="flex items-center gap-2 mb-2">
                                  <h3 className="font-semibold">{item.user}</h3>
                                  <Badge className={getCategoryColor(item.category)}>
                                    {item.category}
                                  </Badge>
                                  <div className="flex">
                                    {Array.from({ length: 5 }).map((_, i) => (
                                      <Star
                                        key={i}
                                        className={`h-4 w-4 ${
                                          i < item.rating ? "text-yellow-400 fill-current" : "text-gray-300"
                                        }`}
                                      />
                                    ))}
                                  </div>
                                </div>
                                <p className="text-gray-700 mb-2">{item.comment}</p>
                                <div className="flex items-center gap-4 text-sm text-gray-500">
                                  <span>Model: {item.model}</span>
                                  <span>Date: {item.date}</span>
                                </div>
                              </div>
                              <div className="flex gap-2">
                                <Button variant="outline" size="sm">
                                  <ThumbsUp className="h-4 w-4" />
                                </Button>
                                <Button variant="outline" size="sm">
                                  <AlertCircle className="h-4 w-4" />
                                </Button>
                              </div>
                            </div>
                          </CardContent>
                        </Card>
                      ))
                    )}
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
