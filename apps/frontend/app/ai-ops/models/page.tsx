"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import { useToast } from "@/components/ui/use-toast"
import { AIOpsSidebar } from "@/components/ai-ops-sidebar"
import { useAIModels, useAIModelStats, useAIModelActions } from "@/lib/ai-ops-hooks"
import {
  Brain,
  Play,
  Pause,
  Settings,
  BarChart3,
  RefreshCw,
  AlertCircle,
  CheckCircle,
  Clock
} from "lucide-react"

export default function AIOpsModelsPage() {
  const { models, error, isLoading, mutate } = useAIModels()
  const { stats } = useAIModelStats()
  const { retrainModel, activateModel, deactivateModel } = useAIModelActions()
  const { toast } = useToast()

  const handleModelAction = async (modelId: string, action: string) => {
    try {
      let response
      switch (action) {
        case 'retrain':
          response = await retrainModel(modelId)
          break
        case 'activate':
          response = await activateModel(modelId)
          break
        case 'deactivate':
          response = await deactivateModel(modelId)
          break
        default:
          return
      }
      
      toast({
        title: "Model Action",
        description: response.message || `${action} action completed successfully`,
      })
      
      // Refresh the data
      mutate()
    } catch (error: any) {
      toast({
        title: "Action Failed",
        description: error.message || `Failed to ${action} model`,
        variant: "destructive",
      })
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case "active": return "bg-green-100 text-green-800"
      case "training": return "bg-yellow-100 text-yellow-800"
      case "inactive": return "bg-gray-100 text-gray-800"
      default: return "bg-gray-100 text-gray-800"
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "active": return <CheckCircle className="h-4 w-4 text-green-600" />
      case "training": return <Clock className="h-4 w-4 text-yellow-600" />
      case "inactive": return <AlertCircle className="h-4 w-4 text-gray-600" />
      default: return <AlertCircle className="h-4 w-4 text-gray-600" />
    }
  }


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
                  <h1 className="text-3xl font-bold text-gray-900">AI Models</h1>
                  <p className="text-gray-600 mt-1">Manage and monitor AI model performance</p>
                </div>
                <div className="flex gap-2">
                  <Button variant="outline" onClick={() => {}}>
                    <RefreshCw className="h-4 w-4 mr-2" />
                    Refresh
                  </Button>
                  <Button onClick={() => {}}>
                    <Brain className="h-4 w-4 mr-2" />
                    Deploy Model
                  </Button>
                </div>
              </div>

              {/* Stats Cards */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center">
                      <div className="p-2 bg-blue-100 rounded-lg">
                        <Brain className="h-6 w-6 text-blue-600" />
                      </div>
                      <div className="ml-4">
                        <p className="text-sm font-medium text-gray-600">Total Models</p>
                        <p className="text-2xl font-bold text-gray-900">
                          {stats?.total_models || 0}
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center">
                      <div className="p-2 bg-green-100 rounded-lg">
                        <CheckCircle className="h-6 w-6 text-green-600" />
                      </div>
                      <div className="ml-4">
                        <p className="text-sm font-medium text-gray-600">Active</p>
                        <p className="text-2xl font-bold text-gray-900">
                          {stats?.active_models || 0}
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center">
                      <div className="p-2 bg-yellow-100 rounded-lg">
                        <Clock className="h-6 w-6 text-yellow-600" />
                      </div>
                      <div className="ml-4">
                        <p className="text-sm font-medium text-gray-600">Training</p>
                        <p className="text-2xl font-bold text-gray-900">
                          {stats?.training_models || 0}
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center">
                      <div className="p-2 bg-purple-100 rounded-lg">
                        <BarChart3 className="h-6 w-6 text-purple-600" />
                      </div>
                      <div className="ml-4">
                        <p className="text-sm font-medium text-gray-600">Avg Accuracy</p>
                        <p className="text-2xl font-bold text-gray-900">
                          {stats?.average_accuracy ? `${stats.average_accuracy.toFixed(1)}%` : '0%'}
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>

              {/* Models List */}
              <Card>
                <CardHeader>
                  <CardTitle>Model Management</CardTitle>
                  <CardDescription>Monitor and manage your AI models</CardDescription>
                </CardHeader>
                <CardContent>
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
                    ) : error ? (
                      <Card>
                        <CardContent className="p-6 text-center">
                          <AlertCircle className="h-8 w-8 text-red-500 mx-auto mb-2" />
                          <p className="text-red-600">Failed to load models</p>
                          <Button onClick={() => mutate()} className="mt-2">
                            <RefreshCw className="h-4 w-4 mr-2" />
                            Retry
                          </Button>
                        </CardContent>
                      </Card>
                    ) : models && models.length > 0 ? (
                      models.map((model) => (
                        <Card key={model.id}>
                          <CardContent className="p-6">
                            <div className="flex items-center justify-between">
                              <div className="flex-1">
                                <div className="flex items-center gap-3 mb-2">
                                  <Brain className="h-6 w-6 text-primary" />
                                  <h3 className="text-lg font-semibold">{model.name}</h3>
                                  <Badge className={getStatusColor(model.status)}>
                                    {getStatusIcon(model.status)}
                                    <span className="ml-1">{model.status}</span>
                                  </Badge>
                                </div>
                                <p className="text-gray-600 mb-4">{model.description}</p>
                                
                                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                                  <div>
                                    <p className="text-sm text-gray-500">Accuracy</p>
                                    <p className="text-lg font-semibold">{model.accuracy ? `${model.accuracy}%` : 'N/A'}</p>
                                  </div>
                                  <div>
                                    <p className="text-sm text-gray-500">Predictions</p>
                                    <p className="text-lg font-semibold">{model.predictions_count?.toLocaleString() || '0'}</p>
                                  </div>
                                  <div>
                                    <p className="text-sm text-gray-500">Last Trained</p>
                                    <p className="text-lg font-semibold">
                                      {model.last_trained ? new Date(model.last_trained).toLocaleDateString() : 'Never'}
                                    </p>
                                  </div>
                                </div>
                              </div>
                              
                              <div className="flex gap-2 ml-4">
                                {model.status === "active" ? (
                                  <Button
                                    variant="outline"
                                    size="sm"
                                    onClick={() => handleModelAction(model.id, "deactivate")}
                                  >
                                    <Pause className="h-4 w-4 mr-1" />
                                    Deactivate
                                  </Button>
                                ) : (
                                  <Button
                                    variant="outline"
                                    size="sm"
                                    onClick={() => handleModelAction(model.id, "activate")}
                                  >
                                    <Play className="h-4 w-4 mr-1" />
                                    Activate
                                  </Button>
                                )}
                                <Button
                                  variant="outline"
                                  size="sm"
                                  onClick={() => handleModelAction(model.id, "retrain")}
                                >
                                  <RefreshCw className="h-4 w-4 mr-1" />
                                  Retrain
                                </Button>
                              </div>
                            </div>
                          </CardContent>
                        </Card>
                      ))
                    ) : (
                      <Card>
                        <CardContent className="p-6 text-center">
                          <Brain className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                          <p className="text-gray-500">No AI models found</p>
                        </CardContent>
                      </Card>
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
