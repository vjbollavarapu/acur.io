"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import { useToast } from "@/components/ui/use-toast"
import { apiClient } from "@/lib/api-client"
import { 
  UserPlus, 
  Mail, 
  User, 
  Calendar, 
  Trash2, 
  RefreshCw,
  Clock,
  CheckCircle,
  XCircle
} from "lucide-react"

interface Invitation {
  id: string
  email: string
  role: string
  status: 'pending' | 'accepted' | 'expired'
  created_at: string
  expires_at: string
  invited_by: {
    name: string
    email: string
  }
}

const ROLE_OPTIONS = [
  { value: 'user', label: 'User', description: 'Basic access to tenant features' },
  { value: 'viewer', label: 'Viewer', description: 'Read-only access to tenant data' },
  { value: 'admin', label: 'Admin', description: 'Full administrative access' },
  { value: 'guest', label: 'Guest', description: 'Limited access for external users' }
]

export default function InvitePage() {
  const [formData, setFormData] = useState({
    email: "",
    role: "user"
  })
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [invitations, setInvitations] = useState<Invitation[]>([])
  const [isLoadingInvitations, setIsLoadingInvitations] = useState(true)
  const { toast } = useToast()

  // Load invitations on component mount
  useEffect(() => {
    loadInvitations()
  }, [])

  const loadInvitations = async () => {
    try {
      setIsLoadingInvitations(true)
      const response = await apiClient.get('/api/v1/accounts/invites/')
      setInvitations(response.data || [])
    } catch (error: any) {
      console.error('Error loading invitations:', error)
      toast({
        title: "Error loading invitations",
        description: "Failed to load pending invitations. Please try again.",
        variant: "destructive",
      })
    } finally {
      setIsLoadingInvitations(false)
    }
  }

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target
    setFormData(prev => ({ ...prev, [name]: value }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!formData.email || !formData.role) {
      toast({
        title: "Missing information",
        description: "Please fill in all required fields.",
        variant: "destructive",
      })
      return
    }

    setIsSubmitting(true)
    
    try {
      const response = await apiClient.post('/api/v1/accounts/invite/', {
        email: formData.email,
        role: formData.role
      })

      toast({
        title: "Invitation sent successfully",
        description: `Invitation sent to ${formData.email}`,
      })

      // Reset form
      setFormData({ email: "", role: "user" })
      
      // Reload invitations
      await loadInvitations()
      
    } catch (error: any) {
      console.error('Error sending invitation:', error)
      const errorMessage = error.details?.detail || error.message || "Failed to send invitation."
      toast({
        title: "Failed to send invitation",
        description: errorMessage,
        variant: "destructive",
      })
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleRevokeInvitation = async (invitationId: string) => {
    try {
      await apiClient.delete(`/api/v1/accounts/invites/${invitationId}/`)
      
      toast({
        title: "Invitation revoked",
        description: "The invitation has been successfully revoked.",
      })
      
      // Reload invitations
      await loadInvitations()
      
    } catch (error: any) {
      console.error('Error revoking invitation:', error)
      toast({
        title: "Failed to revoke invitation",
        description: "Could not revoke the invitation. Please try again.",
        variant: "destructive",
      })
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'pending':
        return <Clock className="h-4 w-4 text-yellow-500" />
      case 'accepted':
        return <CheckCircle className="h-4 w-4 text-green-500" />
      case 'expired':
        return <XCircle className="h-4 w-4 text-red-500" />
      default:
        return <Clock className="h-4 w-4 text-gray-500" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending':
        return "bg-yellow-100 text-yellow-800"
      case 'accepted':
        return "bg-green-100 text-green-800"
      case 'expired':
        return "bg-red-100 text-red-800"
      default:
        return "bg-gray-100 text-gray-800"
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  return (
    <div className="max-w-4xl space-y-6">
          {/* Page Header */}
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-foreground">Invite Users</h1>
              <p className="text-muted-foreground mt-1">Send invitations to join your organization</p>
            </div>
            <Button variant="outline" onClick={loadInvitations} disabled={isLoadingInvitations}>
              <RefreshCw className={`h-4 w-4 mr-2 ${isLoadingInvitations ? 'animate-spin' : ''}`} />
              Refresh
            </Button>
          </div>

          {/* Send Invitation Form */}
          <Card className="border-border">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <UserPlus className="h-5 w-5 text-primary" />
                Send Invitation
              </CardTitle>
              <CardDescription>Invite new users to join your organization</CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div className="grid gap-4 sm:grid-cols-2">
                  <div className="space-y-2">
                    <Label htmlFor="email">Email Address</Label>
                    <Input
                      id="email"
                      name="email"
                      type="email"
                      placeholder="user@example.com"
                      value={formData.email}
                      onChange={handleInputChange}
                      required
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="role">Role</Label>
                    <select
                      id="role"
                      name="role"
                      value={formData.role}
                      onChange={handleInputChange}
                      className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                      required
                    >
                      {ROLE_OPTIONS.map((option) => (
                        <option key={option.value} value={option.value}>
                          {option.label}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                {/* Role Description */}
                <div className="rounded-lg bg-muted p-3">
                  <p className="text-sm text-muted-foreground">
                    <strong>{ROLE_OPTIONS.find(r => r.value === formData.role)?.label}:</strong>{' '}
                    {ROLE_OPTIONS.find(r => r.value === formData.role)?.description}
                  </p>
                </div>

                <div className="flex justify-end">
                  <Button type="submit" disabled={isSubmitting}>
                    {isSubmitting ? (
                      <>
                        <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                        Sending...
                      </>
                    ) : (
                      <>
                        <Mail className="h-4 w-4 mr-2" />
                        Send Invitation
                      </>
                    )}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>

          {/* Pending Invitations */}
          <Card className="border-border">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <User className="h-5 w-5 text-primary" />
                Pending Invitations
              </CardTitle>
              <CardDescription>Manage sent invitations and their status</CardDescription>
            </CardHeader>
            <CardContent>
              {isLoadingInvitations ? (
                <div className="space-y-4">
                  {[1, 2, 3].map((i) => (
                    <div key={i} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center gap-3">
                        <Skeleton className="h-10 w-10 rounded-full" />
                        <div className="space-y-2">
                          <Skeleton className="h-4 w-32" />
                          <Skeleton className="h-3 w-24" />
                        </div>
                      </div>
                      <Skeleton className="h-8 w-20" />
                    </div>
                  ))}
                </div>
              ) : invitations.length === 0 ? (
                <div className="text-center py-8">
                  <User className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <h3 className="text-lg font-semibold text-foreground mb-2">No pending invitations</h3>
                  <p className="text-muted-foreground">Send your first invitation using the form above.</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {invitations.map((invitation) => (
                    <div key={invitation.id} className="flex items-center justify-between p-4 border rounded-lg hover:bg-muted/50 transition-colors">
                      <div className="flex items-center gap-3">
                        <div className="rounded-full bg-primary/10 p-2">
                          <Mail className="h-4 w-4 text-primary" />
                        </div>
                        <div className="space-y-1">
                          <div className="flex items-center gap-2">
                            <p className="font-medium text-foreground">{invitation.email}</p>
                            <Badge className={getStatusColor(invitation.status)}>
                              {getStatusIcon(invitation.status)}
                              <span className="ml-1 capitalize">{invitation.status}</span>
                            </Badge>
                          </div>
                          <div className="flex items-center gap-4 text-sm text-muted-foreground">
                            <span>Role: {invitation.role}</span>
                            <span>•</span>
                            <span>Sent: {formatDate(invitation.created_at)}</span>
                            <span>•</span>
                            <span>Expires: {formatDate(invitation.expires_at)}</span>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        {invitation.status === 'pending' && (
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => handleRevokeInvitation(invitation.id)}
                            className="text-red-600 hover:text-red-700 hover:bg-red-50"
                          >
                            <Trash2 className="h-4 w-4 mr-1" />
                            Revoke
                          </Button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
  )
}