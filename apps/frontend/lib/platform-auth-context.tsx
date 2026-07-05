"use client"

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import { apiClient } from './api-client'

interface PlatformUser {
  id: string
  email: string
  name: string
  role: 'admin' | 'super_admin' | 'platform_manager'
  permissions: string[]
  last_login: string
  is_active: boolean
}

interface PlatformAuthContextType {
  user: PlatformUser | null
  token: string | null
  isLoading: boolean
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  logout: () => void
  refreshToken: () => Promise<void>
  setToken: (token: string) => void
}

const PlatformAuthContext = createContext<PlatformAuthContextType | undefined>(undefined)

export const usePlatformAuth = () => {
  const context = useContext(PlatformAuthContext)
  if (context === undefined) {
    throw new Error('usePlatformAuth must be used within a PlatformAuthProvider')
  }
  return context
}

interface PlatformAuthProviderProps {
  children: ReactNode
}

export const PlatformAuthProvider: React.FC<PlatformAuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<PlatformUser | null>(null)
  const [token, setTokenState] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  // Initialize token from localStorage
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const storedToken = localStorage.getItem('platform_access_token')
      if (storedToken) {
        setTokenState(storedToken)
        apiClient.setToken(storedToken)
      }
    }
    setIsLoading(false)
  }, [])

  const setToken = (newToken: string) => {
    setTokenState(newToken)
    if (typeof window !== 'undefined') {
      localStorage.setItem('platform_access_token', newToken)
      // Set cookie for server-side access
      document.cookie = `platform_access_token=${newToken}; path=/; max-age=${7 * 24 * 60 * 60}; secure; samesite=strict`
    }
    apiClient.setToken(newToken)
  }

  const login = async (email: string, password: string) => {
    try {
      const response = await apiClient.post('/api/v1/platform/auth/login/', {
        email,
        password
      })

      const { access_token, user: userData } = response.data
      setToken(access_token)
      setUser(userData)
    } catch (error) {
      console.error('Platform login error:', error)
      throw error
    }
  }

  const logout = () => {
    setUser(null)
    setTokenState(null)
    if (typeof window !== 'undefined') {
      localStorage.removeItem('platform_access_token')
      // Remove cookie
      document.cookie = 'platform_access_token=; path=/; max-age=0'
    }
    apiClient.setToken(null)
  }

  const refreshToken = async () => {
    if (!token) return

    try {
      const response = await apiClient.post('/api/v1/platform/auth/refresh/', {
        refresh_token: token
      })

      const { access_token } = response.data
      setToken(access_token)
    } catch (error) {
      console.error('Token refresh error:', error)
      logout()
    }
  }

  // Fetch user data when token is available
  useEffect(() => {
    if (token && !user) {
      const fetchUser = async () => {
        try {
          const response = await apiClient.get('/api/v1/platform/auth/me/')
          setUser(response.data)
        } catch (error) {
          console.error('Failed to fetch user data:', error)
          logout()
        }
      }
      fetchUser()
    }
  }, [token, user])

  const isAuthenticated = !!user && !!token

  const value: PlatformAuthContextType = {
    user,
    token,
    isLoading,
    isAuthenticated,
    login,
    logout,
    refreshToken,
    setToken
  }

  return (
    <PlatformAuthContext.Provider value={value}>
      {children}
    </PlatformAuthContext.Provider>
  )
}
