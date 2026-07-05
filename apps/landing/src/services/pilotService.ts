import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Create axios instance with default config
const api = axios.create({
  baseURL: `${API_BASE_URL}/api/tenant/pilot`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export interface PilotProgram {
  id: number
  name: string
  description: string
  status: 'planning' | 'recruiting' | 'active' | 'completed' | 'cancelled'
  start_date: string
  end_date: string
  target_participants: number
  current_participants?: number
  success_metrics: string[]
  success_threshold: number
  created_by: string
  created_at: string
  updated_at: string
}

export interface PilotParticipant {
  id: number
  program: string
  tenant: string
  primary_contact: string
  status: 'invited' | 'accepted' | 'onboarded' | 'active' | 'completed' | 'withdrawn'
  invited_at: string
  accepted_at?: string
  onboarded_at?: string
  completed_at?: string
  feedback_score?: number
  feedback_comments?: string
  would_recommend?: boolean
  created_at: string
  updated_at: string
}

export interface PilotFeedback {
  id: number
  feedback_type: 'weekly' | 'milestone' | 'final' | 'ad_hoc'
  content: string
  ease_of_use: number
  feature_completeness: number
  performance: number
  support_quality: number
  suggestions: string
  pain_points: string
  feature_requests: string
  submitted_at: string
  submitted_by: string
}

export interface CaseStudy {
  id: number
  title: string
  subtitle: string
  content: string
  executive_summary: string
  participant: string
  industry: string
  company_size: string
  use_case: string
  time_saved: string
  cost_savings: string
  efficiency_gains: string
  before_metrics: Record<string, any>
  after_metrics: Record<string, any>
  testimonial_quote: string
  testimonial_author: string
  testimonial_title: string
  testimonial_company: string
  status: 'draft' | 'review' | 'approved' | 'published'
  approved_by?: string
  approved_at?: string
  created_at: string
  updated_at: string
  published_at?: string
}

export interface PilotMetrics {
  id: number
  participant: string
  metric_name: string
  metric_value: number
  metric_unit: string
  measurement_date: string
  baseline_value?: number
  target_value?: number
  created_at: string
}

export interface PilotOnboarding {
  id: number
  step_name: string
  step_description: string
  status: 'pending' | 'in_progress' | 'completed' | 'skipped'
  started_at?: string
  completed_at?: string
  due_date?: string
  documentation_url: string
  video_url: string
  checklist_items: string[]
  order: number
}

export interface SuccessStory {
  id: number
  title: string
  story: string
  business_impact: string
  technical_impact: string
  user_feedback: string
  screenshot_url: string
  video_url: string
  participant: string
  is_featured: boolean
  created_at: string
}

export const pilotService = {
  // Pilot Programs
  async getPrograms(): Promise<PilotProgram[]> {
    try {
      const response = await api.get('/programs/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch pilot programs:', error)
      throw error
    }
  },

  async getProgram(programId: number): Promise<PilotProgram> {
    try {
      const response = await api.get(`/programs/${programId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch pilot program:', error)
      throw error
    }
  },

  async getParticipants(programId: number): Promise<PilotParticipant[]> {
    try {
      const response = await api.get(`/programs/${programId}/participants/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch pilot participants:', error)
      throw error
    }
  },

  // Participants
  async getParticipant(participantId: number): Promise<PilotParticipant> {
    try {
      const response = await api.get(`/participants/${participantId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch pilot participant:', error)
      throw error
    }
  },

  async getFeedback(participantId: number): Promise<PilotFeedback[]> {
    try {
      const response = await api.get(`/participants/${participantId}/feedback/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch pilot feedback:', error)
      throw error
    }
  },

  async submitFeedback(participantId: number, feedback: Partial<PilotFeedback>): Promise<{ message: string; feedback_id: number }> {
    try {
      const response = await api.post(`/participants/${participantId}/feedback/submit/`, feedback)
      return response.data
    } catch (error) {
      console.error('Failed to submit pilot feedback:', error)
      throw error
    }
  },

  // Case Studies
  async getCaseStudies(): Promise<CaseStudy[]> {
    try {
      const response = await api.get('/case-studies/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch case studies:', error)
      throw error
    }
  },

  async getCaseStudy(caseStudyId: number): Promise<CaseStudy> {
    try {
      const response = await api.get(`/case-studies/${caseStudyId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch case study:', error)
      throw error
    }
  },

  async approveCaseStudy(caseStudyId: number): Promise<{ message: string; case_study_id: number }> {
    try {
      const response = await api.post(`/case-studies/${caseStudyId}/approve/`)
      return response.data
    } catch (error) {
      console.error('Failed to approve case study:', error)
      throw error
    }
  },

  // Metrics
  async getMetrics(): Promise<PilotMetrics[]> {
    try {
      const response = await api.get('/metrics/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch pilot metrics:', error)
      throw error
    }
  },

  async getParticipantMetrics(participantId: number): Promise<PilotMetrics[]> {
    try {
      const response = await api.get(`/metrics/${participantId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch participant metrics:', error)
      throw error
    }
  },

  // Onboarding
  async getOnboarding(participantId: number): Promise<PilotOnboarding[]> {
    try {
      const response = await api.get(`/onboarding/${participantId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch pilot onboarding:', error)
      throw error
    }
  },

  async completeOnboardingStep(participantId: number, stepId: number): Promise<{ message: string; step_id: number }> {
    try {
      const response = await api.post(`/onboarding/${participantId}/step/${stepId}/complete/`)
      return response.data
    } catch (error) {
      console.error('Failed to complete onboarding step:', error)
      throw error
    }
  },

  // Success Stories
  async getSuccessStories(): Promise<SuccessStory[]> {
    try {
      const response = await api.get('/success-stories/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch success stories:', error)
      throw error
    }
  },

  async getSuccessStory(storyId: number): Promise<SuccessStory> {
    try {
      const response = await api.get(`/success-stories/${storyId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch success story:', error)
      throw error
    }
  }
}
