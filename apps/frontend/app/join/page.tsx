"use client"

import { useState, useEffect, Suspense } from "react"
import { useRouter, useSearchParams } from "next/navigation"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import { useToast } from "@/components/ui/use-toast"
import { apiClient } from "@/lib/api-client"
import { 
  Shield, 
  Mail, 
  Lock, 
  CheckCircle, 
  XCircle, 
  Loader2,
  ArrowRight,
  Building2,
  User,
  Calendar
} from "lucide-react"

interface InvitationDetails {
  email: string
  tenant_name: string
  expiry: string
  status: "valid" | "expired" | "accepted"
}

function JoinPageContent() {
  const [token, setToken] = useState<string | null>(null)
  const [invitationDetails, setInvitationDetails] = useState<InvitationDetails | null>(null)
  const [isValidating, setIsValidating] = useState(true)
  const [isAccepting, setIsAccepting] = useState(false)
  const [formData, setFormData] = useState({
    password: "",
    confirmPassword: ""
  })
  const [errors, setErrors] = useState({
    password: "",
    confirmPassword: ""
  })
  
  const router = useRouter()
  const searchParams = useSearchParams()
  const { toast } = useToast()

  // Get token from URL query params on mount
  useEffect(() => {
    const tokenParam = searchParams.get('token')
    if (tokenParam) {
      setToken(tokenParam)
      validateInvitation(tokenParam)
    } else {
      setIsValidating(false)
    }
  }, [searchParams])

  const validateInvitation = async (invitationToken: string) => {
    try {
      setIsValidating(true)
      const response = await apiClient.get(`/api/v1/accounts/validate-invite/?token=${invitationToken}`)
      const data = response.data
      
      // Check if invitation is valid
      if (data.status === "valid") {
        setInvitationDetails(data)
      } else if (data.status === "accepted") {
        toast({
          title: "Invitation Already Accepted",
          description: "This invitation has already been accepted.",
          variant: "destructive",
        })
      } else if (data.status === "expired") {
        toast({
          title: "Invitation Expired",
          description: "This invitation has expired. Please request a new one.",
          variant: "destructive",
        })
      }
    } catch (error: any) {
      console.error('Error validating invitation:', error)
      const errorMessage = error.details?.detail || error.message || "Invalid invitation token"
      toast({
        title: "Invalid Invitation",
        description: errorMessage,
        variant: "destructive",
      })
    } finally {
      setIsValidating(false)
    }
  }

  const validateForm = () => {
    let valid = true
    let newErrors = { password: "", confirmPassword: "" }

    // Password is optional for existing users
    if (formData.password) {
      if (formData.password.length < 8) {
        newErrors.password = "Password must be at least 8 characters"
        valid = false
      }

      if (!formData.confirmPassword) {
        newErrors.confirmPassword = "Confirm password is required"
        valid = false
      } else if (formData.password !== formData.confirmPassword) {
        newErrors.confirmPassword = "Passwords do not match"
        valid = false
      }
    }

    setErrors(newErrors)
    return valid
  }

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target
    setFormData(prev => ({ ...prev, [name]: value }))
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: "" }))
    }
  }

  const handleAcceptInvitation = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!token) {
      toast({
        title: "Error",
        description: "No invitation token found",
        variant: "destructive",
      })
      return
    }

    // For existing users, password is optional
    if (formData.password && !validateForm()) {
      return
    }

    setIsAccepting(true)
    
    try {
      const payload: any = { token: token }
      
      // Only include password if provided (for new users)
      if (formData.password) {
        payload.password = formData.password
      }

      const response = await apiClient.post('/api/v1/accounts/accept-invite/', payload)

      // Store JWT tokens
      if (response.data.access) {
        localStorage.setItem('access_token', response.data.access)
        apiClient.setToken(response.data.access)
      }

      toast({
        title: "Welcome to AcurIO!",
        description: "You have successfully joined the organization. Redirecting to dashboard...",
      })

      // Redirect to dashboard
      router.push('/dashboard')
      
    } catch (error: any) {
      console.error('Error accepting invitation:', error)
      const errorMessage = error.details?.detail || error.message || "Failed to accept invitation"
      toast({
        title: "Failed to Accept Invitation",
        description: errorMessage,
        variant: "destructive",
      })
    } finally {
      setIsAccepting(false)
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'valid':
        return "bg-green-100 text-green-800"
      case 'expired':
        return "bg-red-100 text-red-800"
      case 'accepted':
        return "bg-blue-100 text-blue-800"
      default:
        return "bg-gray-100 text-gray-800"
    }
  }

  if (isValidating) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardContent className="p-6">
            <div className="text-center">
              <div className="flex items-center justify-center gap-2 mb-4">
                <Shield className="h-8 w-8 text-primary" />
                <span className="text-2xl font-bold text-gray-900">AcurIO</span>
              </div>
              <div className="flex items-center justify-center mb-4">
                <Loader2 className="h-8 w-8 animate-spin text-primary" />
              </div>
              <h1 className="text-xl font-semibold text-gray-900 mb-2">Validating Invitation</h1>
              <p className="text-gray-600">Please wait while we verify your invitation...</p>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  if (!token) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardContent className="p-6">
            <div className="text-center">
              <div className="flex items-center justify-center gap-2 mb-4">
                <Shield className="h-8 w-8 text-primary" />
                <span className="text-2xl font-bold text-gray-900">AcurIO</span>
              </div>
              <XCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
              <h1 className="text-xl font-semibold text-gray-900 mb-2">Invalid Invitation Link</h1>
              <p className="text-gray-600 mb-4">No invitation token found in the URL.</p>
              <Button onClick={() => router.push('/auth/login')} className="w-full">
                Go to Login
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  if (!invitationDetails) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardContent className="p-6">
            <div className="text-center">
              <div className="flex items-center justify-center gap-2 mb-4">
                <Shield className="h-8 w-8 text-primary" />
                <span className="text-2xl font-bold text-gray-900">AcurIO</span>
              </div>
              <XCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
              <h1 className="text-xl font-semibold text-gray-900 mb-2">Invitation Expired or Invalid</h1>
              <p className="text-gray-600 mb-4">This invitation link is no longer valid.</p>
              <Button onClick={() => router.push('/auth/login')} className="w-full">
                Go to Login
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center p-4">
      <Card className="w-full max-w-md">
        <CardContent className="p-6">
          <div className="text-center mb-6">
            <div className="flex items-center justify-center gap-2 mb-4">
              <Shield className="h-8 w-8 text-primary" />
              <span className="text-2xl font-bold text-gray-900">AcurIO</span>
            </div>
            <CheckCircle className="h-12 w-12 text-green-500 mx-auto mb-4" />
            <h1 className="text-2xl font-bold text-gray-900 mb-2">You're Invited!</h1>
            <p className="text-gray-600">Join <strong>{invitationDetails.tenant_name}</strong> on AcurIO</p>
          </div>

          {/* Invitation Details */}
          <div className="bg-muted/50 rounded-lg p-4 mb-6 space-y-3">
            <div className="flex items-center gap-3">
              <Mail className="h-4 w-4 text-muted-foreground" />
              <div>
                <p className="text-sm text-muted-foreground">Email</p>
                <p className="font-medium">{invitationDetails.email}</p>
              </div>
            </div>
            
            <div className="flex items-center gap-3">
              <Building2 className="h-4 w-4 text-muted-foreground" />
              <div>
                <p className="text-sm text-muted-foreground">Organization</p>
                <p className="font-medium">{invitationDetails.tenant_name}</p>
              </div>
            </div>
            
            <div className="flex items-center gap-3">
              <User className="h-4 w-4 text-muted-foreground" />
              <div>
                <p className="text-sm text-muted-foreground">Status</p>
                <Badge className={getStatusColor(invitationDetails.status)}>
                  {invitationDetails.status}
                </Badge>
              </div>
            </div>
            
            <div className="flex items-center gap-3">
              <Calendar className="h-4 w-4 text-muted-foreground" />
              <div>
                <p className="text-sm text-muted-foreground">Expires</p>
                <p className="font-medium">{formatDate(invitationDetails.expiry)}</p>
              </div>
            </div>
          </div>

          {/* Accept Invitation Form */}
          <form onSubmit={handleAcceptInvitation} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="email">Email Address</Label>
              <Input
                id="email"
                type="email"
                value={invitationDetails.email}
                disabled
                className="bg-muted"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="password">Password (Optional)</Label>
              <Input
                id="password"
                name="password"
                type="password"
                placeholder="Create a secure password (only if creating new account)"
                value={formData.password}
                onChange={handleInputChange}
                className={errors.password ? "border-red-500" : ""}
              />
              {errors.password && <p className="text-red-500 text-xs">{errors.password}</p>}
              <p className="text-xs text-muted-foreground">
                If you already have an account, you can leave this blank.
              </p>
            </div>

            {formData.password && (
              <div className="space-y-2">
                <Label htmlFor="confirmPassword">Confirm Password</Label>
                <Input
                  id="confirmPassword"
                  name="confirmPassword"
                  type="password"
                  placeholder="Confirm your password"
                  value={formData.confirmPassword}
                  onChange={handleInputChange}
                  className={errors.confirmPassword ? "border-red-500" : ""}
                />
                {errors.confirmPassword && <p className="text-red-500 text-xs">{errors.confirmPassword}</p>}
              </div>
            )}

            <Button type="submit" className="w-full" disabled={isAccepting}>
              {isAccepting ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  Creating Account...
                </>
              ) : (
                <>
                  <ArrowRight className="h-4 w-4 mr-2" />
                  Accept Invitation
                </>
              )}
            </Button>
          </form>

        </CardContent>
      </Card>
    </div>
  )
}

export default function JoinPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4" />
          <p className="text-muted-foreground">Loading invitation...</p>
        </div>
      </div>
    }>
      <JoinPageContent />
    </Suspense>
  )
}
