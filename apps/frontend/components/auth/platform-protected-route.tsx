"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { Skeleton } from "@/components/ui/skeleton"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Shield, ArrowLeft, Lock } from "lucide-react"
import Link from "next/link"

interface PlatformProtectedRouteProps {
  children: React.ReactNode
}

export function PlatformProtectedRoute({ children }: PlatformProtectedRouteProps) {
  const [isAuthenticated, setIsAuthenticated] = useState<boolean | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [userRole, setUserRole] = useState<string | null>(null)
  const router = useRouter()

  useEffect(() => {
    const checkAuth = async () => {
      try {
        // Check for platform access token
        const token = localStorage.getItem('platform_access_token')
        
        if (!token) {
          setIsAuthenticated(false)
          setIsLoading(false)
          return
        }

        // For development, check if it's a mock token
        if (token.startsWith('mock_platform_token_')) {
          setUserRole('admin')
          setIsAuthenticated(true)
          setIsLoading(false)
          return
        }

        // Verify token with backend
        const response = await fetch('/api/v1/platform/auth/me/', {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        })

        if (response.ok) {
          const userData = await response.json()
          setUserRole(userData.role)
          setIsAuthenticated(true)
        } else {
          // Token is invalid, remove it
          localStorage.removeItem('platform_access_token')
          setIsAuthenticated(false)
        }
      } catch (error) {
        console.error('Platform auth check failed:', error)
        // In development, if API is not available, check for mock token
        const token = localStorage.getItem('platform_access_token')
        if (token && token.startsWith('mock_platform_token_')) {
          setUserRole('admin')
          setIsAuthenticated(true)
        } else {
          localStorage.removeItem('platform_access_token')
          setIsAuthenticated(false)
        }
      } finally {
        setIsLoading(false)
      }
    }

    checkAuth()
  }, [])

  // Show loading state
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="flex items-center justify-center h-screen">
          <Card className="w-96">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Shield className="h-5 w-5 text-blue-600" />
                Verifying Platform Access
              </CardTitle>
              <CardDescription>
                Checking your platform authentication status...
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-3/4" />
                <Skeleton className="h-4 w-1/2" />
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    )
  }

  // Redirect to login if not authenticated
  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <div className="flex items-center justify-center gap-2 mb-4">
              <Lock className="h-8 w-8 text-red-600" />
              <span className="text-2xl font-bold text-gray-900">Platform Access</span>
            </div>
            <CardTitle>Platform Authentication Required</CardTitle>
            <CardDescription>
              You need platform administrator access to view this area. Please sign in with your platform credentials.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex flex-col gap-2">
              <Link href="/platform/login">
                <Button className="w-full">
                  Platform Sign In
                </Button>
              </Link>
              <Link href="/auth/login">
                <Button variant="outline" className="w-full">
                  Tenant Sign In
                </Button>
              </Link>
            </div>
            <div className="text-center">
              <Link 
                href="/" 
                className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground transition-colors"
              >
                <ArrowLeft className="h-4 w-4" />
                Back to Home
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  // Check for proper platform role
  if (userRole && !['admin', 'super_admin', 'platform_manager'].includes(userRole)) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <div className="flex items-center justify-center gap-2 mb-4">
              <Lock className="h-8 w-8 text-red-600" />
              <span className="text-2xl font-bold text-gray-900">Access Denied</span>
            </div>
            <CardTitle>Insufficient Permissions</CardTitle>
            <CardDescription>
              You don't have the required platform administrator permissions to access this area.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="text-center">
              <p className="text-sm text-muted-foreground mb-4">
                Your role: <span className="font-medium">{userRole}</span>
              </p>
              <p className="text-sm text-muted-foreground mb-4">
                Required roles: Platform Administrator, Super Admin, or Platform Manager
              </p>
            </div>
            <div className="flex flex-col gap-2">
              <Link href="/auth/login">
                <Button className="w-full">
                  Switch to Tenant Area
                </Button>
              </Link>
              <Link href="/">
                <Button variant="outline" className="w-full">
                  Back to Home
                </Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  // Render protected content
  return <>{children}</>
}
