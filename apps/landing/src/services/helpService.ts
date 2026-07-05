import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Create axios instance with default config
const api = axios.create({
  baseURL: `${API_BASE_URL}/api/tenant/help`,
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

export interface HelpArticle {
  id: number
  title: string
  slug: string
  content: string
  summary: string
  category: string
  meta_description: string
  keywords: string[]
  view_count: number
  helpful_count: number
  not_helpful_count: number
  author: string
  created_at: string
  updated_at: string
  published_at: string
}

export interface HelpTooltip {
  id: number
  element_id: string
  title: string
  content: string
  trigger_type: 'hover' | 'click' | 'focus' | 'auto'
  position: 'top' | 'bottom' | 'left' | 'right'
  placement: 'auto' | 'start' | 'end'
  show_delay: number
  hide_delay: number
  max_width: number
  page_url: string
  is_active: boolean
}

export interface DemoData {
  id: number
  name: string
  description: string
  data_type: 'transactions' | 'reconciliations' | 'compliance' | 'users' | 'tenants'
  data_json: any
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Language {
  code: string
  name: string
  native_name: string
  is_default: boolean
  is_active: boolean
  date_format: string
  time_format: string
  currency_code: string
  currency_symbol: string
}

export interface Translation {
  key: string
  text: string
  context: string
  language: string
}

export interface UserPreference {
  language: string
  show_tooltips: boolean
  show_demo_mode: boolean
  help_level: 'beginner' | 'intermediate' | 'advanced'
  theme: 'light' | 'dark' | 'auto'
}

export const helpService = {
  // Help Articles
  async getArticles(): Promise<HelpArticle[]> {
    try {
      const response = await api.get('/articles/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch help articles:', error)
      throw error
    }
  },

  async getArticle(slug: string): Promise<HelpArticle> {
    try {
      const response = await api.get(`/articles/${slug}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch help article:', error)
      throw error
    }
  },

  async searchArticles(query: string): Promise<HelpArticle[]> {
    try {
      const response = await api.get('/articles/search/', {
        params: { q: query }
      })
      return response.data
    } catch (error) {
      console.error('Failed to search help articles:', error)
      throw error
    }
  },

  // Tooltips
  async getTooltips(): Promise<HelpTooltip[]> {
    try {
      const response = await api.get('/tooltips/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch tooltips:', error)
      throw error
    }
  },

  async getTooltip(elementId: string): Promise<HelpTooltip> {
    try {
      const response = await api.get(`/tooltips/${elementId}/`)
      return response.data
    } catch (error) {
      console.error('Failed to fetch tooltip:', error)
      throw error
    }
  },

  // Demo Data
  async getDemoData(): Promise<DemoData[]> {
    try {
      const response = await api.get('/demo-data/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch demo data:', error)
      throw error
    }
  },

  async loadDemoData(dataId: number): Promise<{ message: string; data_type: string; record_count: number }> {
    try {
      const response = await api.post(`/demo-data/${dataId}/load/`)
      return response.data
    } catch (error) {
      console.error('Failed to load demo data:', error)
      throw error
    }
  },

  async resetDemoData(): Promise<{ message: string }> {
    try {
      const response = await api.post('/demo-data/reset/')
      return response.data
    } catch (error) {
      console.error('Failed to reset demo data:', error)
      throw error
    }
  },

  // Languages
  async getLanguages(): Promise<Language[]> {
    try {
      const response = await api.get('/languages/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch languages:', error)
      throw error
    }
  },

  // Translations
  async getTranslations(languageCode: string = 'en'): Promise<Record<string, string>> {
    try {
      const response = await api.get('/translations/', {
        params: { language: languageCode }
      })
      return response.data
    } catch (error) {
      console.error('Failed to fetch translations:', error)
      throw error
    }
  },

  async getTranslation(key: string, languageCode: string = 'en'): Promise<Translation> {
    try {
      const response = await api.get(`/translations/${key}/`, {
        params: { language: languageCode }
      })
      return response.data
    } catch (error) {
      console.error('Failed to fetch translation:', error)
      throw error
    }
  },

  // User Preferences
  async getPreferences(): Promise<UserPreference> {
    try {
      const response = await api.get('/preferences/')
      return response.data
    } catch (error) {
      console.error('Failed to fetch user preferences:', error)
      throw error
    }
  },

  async updatePreferences(preferences: Partial<UserPreference>): Promise<{ message: string; preferences: UserPreference }> {
    try {
      const response = await api.post('/preferences/update/', preferences)
      return response.data
    } catch (error) {
      console.error('Failed to update user preferences:', error)
      throw error
    }
  }
}
