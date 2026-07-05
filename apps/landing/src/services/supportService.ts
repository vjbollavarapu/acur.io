import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Create axios instance with default config
const api = axios.create({
  baseURL: `${API_BASE_URL}/api/tenant/support`,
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

export interface SupportTicket {
  id: number
  title: string
  description: string
  status: 'open' | 'in_progress' | 'resolved' | 'closed'
  priority: 'low' | 'medium' | 'high' | 'urgent'
  category: string
  assigned_to?: string
  created_by: string
  created_at: string
  updated_at: string
  resolved_at?: string
  sla_deadline?: string
  tags: string[]
  attachments: string[]
}

export interface TicketComment {
  id: number
  ticket: number
  content: string
  author: string
  is_internal: boolean
  created_at: string
  updated_at: string
}

export interface SupportTeam {
  id: number
  name: string
  description: string
  members: string[]
  specializations: string[]
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface SupportSurvey {
  id: number
  ticket: number
  satisfaction_score: number
  response_time_score: number
  resolution_quality_score: number
  comments: string
  submitted_at: string
}

export interface SupportSLA {
  id: number
  name: string
  description: string
  priority: 'low' | 'medium' | 'high' | 'urgent'
  response_time_hours: number
  resolution_time_hours: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface SupportFAQ {
  id: number
  question: string
  answer: string
  category: string
  tags: string[]
  view_count: number
  helpful_count: number
  is_published: boolean
  created_at: string
  updated_at: string
}

export interface KnowledgeBaseArticle {
  id: number
  title: string
  content: string
  category: string
  tags: string[]
  status: 'draft' | 'published' | 'archived'
  view_count: number
  helpful_count: number
  author: string
  created_at: string
  updated_at: string
  published_at?: string
}

export const supportService = {
  // Support Tickets
  async getTickets(): Promise<SupportTicket[]> {
    try {
      const response = await api.get('/tickets/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch support tickets:', error)
      throw error
    }
  },

  async getTicket(ticketId: number): Promise<SupportTicket> {
    try {
      const response = await api.get(`/tickets/${ticketId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch support ticket:', error)
      throw error
    }
  },

  async createTicket(ticket: Partial<SupportTicket>): Promise<SupportTicket> {
    try {
      const response = await api.post('/tickets/', ticket)
      return response.data
    } catch (error) {
      console.error('Failed to create support ticket:', error)
      throw error
    }
  },

  async updateTicket(ticketId: number, updates: Partial<SupportTicket>): Promise<SupportTicket> {
    try {
      const response = await api.put(`/tickets/${ticketId}/`, updates)
      return response.data
    } catch (error) {
      console.error('Failed to update support ticket:', error)
      throw error
    }
  },

  async closeTicket(ticketId: number): Promise<{ message: string }> {
    try {
      const response = await api.post(`/tickets/${ticketId}/close/`)
      return response.data
    } catch (error) {
      console.error('Failed to close support ticket:', error)
      throw error
    }
  },

  // Ticket Comments
  async getTicketComments(ticketId: number): Promise<TicketComment[]> {
    try {
      const response = await api.get(`/tickets/${ticketId}/comments/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch ticket comments:', error)
      throw error
    }
  },

  async addTicketComment(ticketId: number, comment: Partial<TicketComment>): Promise<TicketComment> {
    try {
      const response = await api.post(`/tickets/${ticketId}/comments/`, comment)
      return response.data
    } catch (error) {
      console.error('Failed to add ticket comment:', error)
      throw error
    }
  },

  // Support Teams
  async getTeams(): Promise<SupportTeam[]> {
    try {
      const response = await api.get('/teams/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch support teams:', error)
      throw error
    }
  },

  async getTeam(teamId: number): Promise<SupportTeam> {
    try {
      const response = await api.get(`/teams/${teamId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch support team:', error)
      throw error
    }
  },

  // Support Surveys
  async getSurveys(): Promise<SupportSurvey[]> {
    try {
      const response = await api.get('/surveys/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch support surveys:', error)
      throw error
    }
  },

  async submitSurvey(survey: Partial<SupportSurvey>): Promise<SupportSurvey> {
    try {
      const response = await api.post('/surveys/', survey)
      return response.data
    } catch (error) {
      console.error('Failed to submit support survey:', error)
      throw error
    }
  },

  // SLA Management
  async getSLAs(): Promise<SupportSLA[]> {
    try {
      const response = await api.get('/slas/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch support SLAs:', error)
      throw error
    }
  },

  async getSLA(slaId: number): Promise<SupportSLA> {
    try {
      const response = await api.get(`/slas/${slaId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch support SLA:', error)
      throw error
    }
  },

  // FAQ Management
  async getFAQs(): Promise<SupportFAQ[]> {
    try {
      const response = await api.get('/faqs/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch support FAQs:', error)
      throw error
    }
  },

  async getFAQ(faqId: number): Promise<SupportFAQ> {
    try {
      const response = await api.get(`/faqs/${faqId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch support FAQ:', error)
      throw error
    }
  },

  async searchFAQs(query: string): Promise<SupportFAQ[]> {
    try {
      const response = await api.get('/faqs/search/', {
        params: { q: query }
      })
      return response.data
    } catch (error) {
      console.error('Failed to search support FAQs:', error)
      throw error
    }
  },

  // Knowledge Base
  async getKnowledgeBaseArticles(): Promise<KnowledgeBaseArticle[]> {
    try {
      const response = await api.get('/kb/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch knowledge base articles:', error)
      throw error
    }
  },

  async getKnowledgeBaseArticle(articleId: number): Promise<KnowledgeBaseArticle> {
    try {
      const response = await api.get(`/kb/${articleId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch knowledge base article:', error)
      throw error
    }
  },

  async searchKnowledgeBase(query: string): Promise<KnowledgeBaseArticle[]> {
    try {
      const response = await api.get('/kb/search/', {
        params: { q: query }
      })
      return response.data
    } catch (error) {
      console.error('Failed to search knowledge base:', error)
      throw error
    }
  },

  // Dashboard Data
  async getDashboardData(): Promise<{
    tickets: SupportTicket[]
    recent_comments: TicketComment[]
    team_performance: any[]
    sla_metrics: any[]
  }> {
    try {
      const response = await api.get('/dashboard/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch support dashboard data:', error)
      throw error
    }
  }
}
