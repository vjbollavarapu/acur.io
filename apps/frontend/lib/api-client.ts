const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface ApiResponse<T> {
  data: T
  message?: string
  status: number
}

interface ApiError {
  message: string
  status: number
  details?: any
}

class ApiClient {
  private baseURL: string
  private token: string | null = null
  private tenantId: string | null = null

  constructor(baseURL: string) {
    this.baseURL = baseURL
    // Initialize token from localStorage if available
    if (typeof window !== 'undefined') {
      this.token = localStorage.getItem('access_token')
      this.tenantId = localStorage.getItem('active_tenant_id')
    }
  }

  setToken(token: string | null) {
    this.token = token
    if (typeof window !== 'undefined') {
      if (token) {
        localStorage.setItem('access_token', token)
        // Set cookie for server-side access
        document.cookie = `access_token=${token}; path=/; max-age=${7 * 24 * 60 * 60}; secure; samesite=strict`
      } else {
        localStorage.removeItem('access_token')
        // Remove cookie
        document.cookie = 'access_token=; path=/; max-age=0'
      }
    }
  }

  setTenantId(tenantId: string | null) {
    this.tenantId = tenantId
    if (typeof window !== 'undefined') {
      if (tenantId) {
        localStorage.setItem('active_tenant_id', tenantId)
      } else {
        localStorage.removeItem('active_tenant_id')
      }
    }
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<ApiResponse<T>> {
    const url = `${this.baseURL}${endpoint}`
    
    console.log('API Client making request:', {
      url,
      baseURL: this.baseURL,
      endpoint,
      method: options.method || 'GET'
    })
    
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options.headers,
    }

    if (this.token) {
      headers.Authorization = `Bearer ${this.token}`
    }

    if (this.tenantId) {
      headers['X-Tenant-ID'] = this.tenantId
    }

    try {
      console.log('Making fetch request to:', url)
      console.log('Request headers:', headers)
      console.log('Request options:', options)
      
      const response = await fetch(url, {
        ...options,
        headers,
        mode: 'cors',
        credentials: 'include'
      })

      console.log('Response status:', response.status)
      console.log('Response headers:', Object.fromEntries(response.headers.entries()))

      const responseData = await response.json()
      console.log('Response data:', responseData)

      if (!response.ok) {
        throw new ApiError(
          responseData.message || responseData.detail || 'An error occurred',
          response.status,
          responseData
        )
      }

      return {
        data: responseData,
        status: response.status,
      }
    } catch (error) {
      console.error('API Client error:', {
        url,
        error: error.message,
        type: error.constructor.name,
        stack: error.stack
      })
      
      if (error instanceof ApiError) {
        throw error
      }
      
      // Handle network errors more gracefully
      if (error instanceof TypeError && error.message.includes('fetch')) {
        throw new ApiError(
          'Network connection failed. Please check your internet connection.',
          0,
          error
        )
      }
      
      // Handle any other errors
      throw new ApiError(
        error.message || 'Network error occurred',
        0,
        error
      )
    }
  }

  async get<T>(endpoint: string, options?: RequestInit): Promise<ApiResponse<T>> {
    return this.request<T>(endpoint, {
      method: 'GET',
      ...options,
    })
  }

  async post<T>(endpoint: string, data?: any, options?: RequestInit): Promise<ApiResponse<T>> {
    return this.request<T>(endpoint, {
      method: 'POST',
      body: data ? JSON.stringify(data) : undefined,
      ...options,
    })
  }

  async put<T>(endpoint: string, data?: any, options?: RequestInit): Promise<ApiResponse<T>> {
    return this.request<T>(endpoint, {
      method: 'PUT',
      body: data ? JSON.stringify(data) : undefined,
      ...options,
    })
  }

  async delete<T>(endpoint: string, options?: RequestInit): Promise<ApiResponse<T>> {
    return this.request<T>(endpoint, {
      method: 'DELETE',
      ...options,
    })
  }
}

class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public details?: any
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

export const apiClient = new ApiClient(API_BASE_URL)
export { ApiError }
