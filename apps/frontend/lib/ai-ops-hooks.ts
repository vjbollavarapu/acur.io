import useSWR from 'swr'
import { apiClient } from './api-client'

const fetcher = (url: string) => apiClient.get(url).then(res => res.data)

// AI Models hooks
export const useAIModels = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/ai-ops/models/',
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    models: data,
    error,
    isLoading,
    mutate,
  }
}

export const useAIModelStats = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/ai-ops/models/stats/',
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    stats: data,
    error,
    isLoading,
    mutate,
  }
}

// AI Feedback hooks
export const useAIFeedback = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/ai-ops/feedback/',
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    feedback: data,
    error,
    isLoading,
    mutate,
  }
}

export const useAIFeedbackStats = () => {
  const { data, error, isLoading, mutate } = useSWR(
    '/api/v1/ai-ops/feedback/stats/',
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    stats: data,
    error,
    isLoading,
    mutate,
  }
}

// AI Model Performance hooks
export const useAIModelPerformance = (modelId?: string) => {
  const url = modelId 
    ? `/api/v1/ai-ops/performance/?model_id=${modelId}`
    : '/api/v1/ai-ops/performance/'
    
  const { data, error, isLoading, mutate } = useSWR(
    url,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: true,
    }
  )

  return {
    performance: data,
    error,
    isLoading,
    mutate,
  }
}

// AI Model actions
export const useAIModelActions = () => {
  const retrainModel = async (modelId: string) => {
    try {
      const response = await apiClient.post(`/api/v1/ai-ops/models/${modelId}/retrain/`)
      return response.data
    } catch (error) {
      throw error
    }
  }

  const activateModel = async (modelId: string) => {
    try {
      const response = await apiClient.post(`/api/v1/ai-ops/models/${modelId}/activate/`)
      return response.data
    } catch (error) {
      throw error
    }
  }

  const deactivateModel = async (modelId: string) => {
    try {
      const response = await apiClient.post(`/api/v1/ai-ops/models/${modelId}/deactivate/`)
      return response.data
    } catch (error) {
      throw error
    }
  }

  return {
    retrainModel,
    activateModel,
    deactivateModel,
  }
}

// AI Feedback actions
export const useAIFeedbackActions = () => {
  const resolveFeedback = async (feedbackId: string, resolutionNotes: string) => {
    try {
      const response = await apiClient.post(`/api/v1/ai-ops/feedback/${feedbackId}/resolve/`, {
        resolution_notes: resolutionNotes
      })
      return response.data
    } catch (error) {
      throw error
    }
  }

  return {
    resolveFeedback,
  }
}
