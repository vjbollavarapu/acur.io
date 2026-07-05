"use client"

import { useEffect, useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Button } from "@/components/ui/button"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"
import { Badge } from "@/components/ui/badge"
import { Separator } from "@/components/ui/separator"
import { Skeleton } from "@/components/ui/skeleton"
import { useToast } from "@/components/ui/use-toast"
import { useUserProfile } from "@/lib/hooks"
import { Edit2, Save, Building2, Calendar, CreditCard, RefreshCw } from "lucide-react"

export default function SettingsPage() {
  const [isEditingProfile, setIsEditingProfile] = useState(false)
  const [isEditingPassword, setIsEditingPassword] = useState(false)
  const { user, error, isLoading, mutate } = useUserProfile()
  const { toast } = useToast()

  useEffect(() => {
    if (error) {
      toast({
        title: "Error loading profile",
        description: "Failed to load user profile. Please try again.",
        variant: "destructive",
      })
    }
  }, [error, toast])

  const handleRefresh = () => {
    mutate()
    toast({
      title: "Refreshing profile",
      description: "Loading latest profile data...",
    })
  }

  const handleSaveProfile = () => {
    toast({
      title: "Profile updated",
      description: "Your profile has been updated successfully.",
    })
    setIsEditingProfile(false)
  }

  const handleSavePassword = () => {
    toast({
      title: "Password updated",
      description: "Your password has been updated successfully.",
    })
    setIsEditingPassword(false)
  }

  return (
    <div className="max-w-4xl space-y-6">
          {/* Page Header */}
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-foreground">Settings</h1>
              <p className="text-muted-foreground mt-1">Manage your account settings and preferences</p>
            </div>
            <Button variant="outline" onClick={handleRefresh} disabled={isLoading}>
              <RefreshCw className={`h-4 w-4 mr-2 ${isLoading ? 'animate-spin' : ''}`} />
              Refresh
            </Button>
          </div>

          {/* Profile Info Section */}
          <Card className="border-border">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle>Profile Information</CardTitle>
                  <CardDescription>Update your personal details and profile picture</CardDescription>
                </div>
                <Button variant="ghost" size="icon" onClick={() => setIsEditingProfile(!isEditingProfile)}>
                  {isEditingProfile ? <Save className="h-4 w-4" /> : <Edit2 className="h-4 w-4" />}
                </Button>
              </div>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="flex items-center gap-6">
                {isLoading ? (
                  <Skeleton className="h-20 w-20 rounded-full" />
                ) : (
                  <Avatar className="h-20 w-20">
                    <AvatarImage src={user?.avatar || "/professional-avatar.png"} alt="Profile" />
                    <AvatarFallback className="bg-primary text-primary-foreground text-xl">
                      {user?.first_name?.[0] || 'U'}{user?.last_name?.[0] || ''}
                    </AvatarFallback>
                  </Avatar>
                )}
                {isEditingProfile && (
                  <Button variant="outline" size="sm">
                    Change Photo
                  </Button>
                )}
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-2">
                  <Label htmlFor="firstName">First Name</Label>
                  {isLoading ? (
                    <Skeleton className="h-10 w-full" />
                  ) : (
                    <Input
                      id="firstName"
                      defaultValue={user?.first_name || "John"}
                      disabled={!isEditingProfile}
                      className={!isEditingProfile ? "bg-muted" : ""}
                    />
                  )}
                </div>
                <div className="space-y-2">
                  <Label htmlFor="lastName">Last Name</Label>
                  {isLoading ? (
                    <Skeleton className="h-10 w-full" />
                  ) : (
                    <Input
                      id="lastName"
                      defaultValue={user?.last_name || "Doe"}
                      disabled={!isEditingProfile}
                      className={!isEditingProfile ? "bg-muted" : ""}
                    />
                  )}
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="email">Email Address</Label>
                {isLoading ? (
                  <Skeleton className="h-10 w-full" />
                ) : (
                  <Input
                    id="email"
                    type="email"
                    defaultValue={user?.email || "john.doe@acurio.com"}
                    disabled={!isEditingProfile}
                    className={!isEditingProfile ? "bg-muted" : ""}
                  />
                )}
              </div>

              <div className="space-y-2">
                <Label htmlFor="phone">Phone Number</Label>
                {isLoading ? (
                  <Skeleton className="h-10 w-full" />
                ) : (
                  <Input
                    id="phone"
                    type="tel"
                    defaultValue={user?.phone || "+1 (555) 123-4567"}
                    disabled={!isEditingProfile}
                    className={!isEditingProfile ? "bg-muted" : ""}
                  />
                )}
              </div>

              {isEditingProfile && (
                <div className="flex justify-end gap-3">
                  <Button variant="outline" onClick={() => setIsEditingProfile(false)}>
                    Cancel
                  </Button>
                  <Button onClick={handleSaveProfile}>Save Changes</Button>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Change Password Section */}
          <Card className="border-border">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle>Change Password</CardTitle>
                  <CardDescription>Update your password to keep your account secure</CardDescription>
                </div>
                <Button variant="ghost" size="icon" onClick={() => setIsEditingPassword(!isEditingPassword)}>
                  {isEditingPassword ? <Save className="h-4 w-4" /> : <Edit2 className="h-4 w-4" />}
                </Button>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="currentPassword">Current Password</Label>
                <Input
                  id="currentPassword"
                  type="password"
                  placeholder="Enter current password"
                  disabled={!isEditingPassword}
                  className={!isEditingPassword ? "bg-muted" : ""}
                />
              </div>

              <Separator />

              <div className="space-y-2">
                <Label htmlFor="newPassword">New Password</Label>
                <Input
                  id="newPassword"
                  type="password"
                  placeholder="Enter new password"
                  disabled={!isEditingPassword}
                  className={!isEditingPassword ? "bg-muted" : ""}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="confirmPassword">Confirm New Password</Label>
                <Input
                  id="confirmPassword"
                  type="password"
                  placeholder="Confirm new password"
                  disabled={!isEditingPassword}
                  className={!isEditingPassword ? "bg-muted" : ""}
                />
              </div>

              {isEditingPassword && (
                <div className="flex justify-end gap-3">
                  <Button variant="outline" onClick={() => setIsEditingPassword(false)}>
                    Cancel
                  </Button>
                  <Button onClick={handleSavePassword}>Update Password</Button>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Tenant Memberships Section */}
          <Card className="border-border">
            <CardHeader>
              <CardTitle>Tenant Memberships</CardTitle>
              <CardDescription>Organizations and workspaces you belong to</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Primary Tenant */}
              <div className="rounded-lg border border-border p-4 space-y-4">
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-3">
                    <div className="rounded-lg bg-primary/10 p-2.5">
                      <Building2 className="h-5 w-5 text-primary" />
                    </div>
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <h3 className="font-semibold text-foreground">
                          {isLoading ? <Skeleton className="h-5 w-48" /> : (user?.primary_tenant?.name || "Acurio Compliance Intelligence")}
                        </h3>
                        <Badge className="bg-primary text-primary-foreground">Primary</Badge>
                      </div>
                      <p className="text-sm text-muted-foreground">
                        {isLoading ? <Skeleton className="h-4 w-32" /> : `${user?.primary_tenant?.role || "Owner"} • ${user?.email || "john.doe@acurio.com"}`}
                      </p>
                    </div>
                  </div>
                  <Button variant="ghost" size="icon">
                    <Edit2 className="h-4 w-4" />
                  </Button>
                </div>

                <Separator />

                <div className="grid gap-4 sm:grid-cols-2">
                  <div className="flex items-center gap-3">
                    <div className="rounded-lg bg-accent/10 p-2">
                      <CreditCard className="h-4 w-4 text-accent" />
                    </div>
                    <div>
                      <p className="text-xs text-muted-foreground">Plan Type</p>
                      {isLoading ? (
                        <Skeleton className="h-4 w-20" />
                      ) : (
                        <p className="text-sm font-medium text-foreground">
                          {user?.primary_tenant?.plan_type || "Enterprise"}
                        </p>
                      )}
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="rounded-lg bg-accent/10 p-2">
                      <Calendar className="h-4 w-4 text-accent" />
                    </div>
                    <div>
                      <p className="text-xs text-muted-foreground">Expiry Date</p>
                      {isLoading ? (
                        <Skeleton className="h-4 w-24" />
                      ) : (
                        <p className="text-sm font-medium text-foreground">
                          {user?.primary_tenant?.expiry_date || "Dec 31, 2025"}
                        </p>
                      )}
                    </div>
                  </div>
                </div>
              </div>

              {/* Secondary Tenant */}
              <div className="rounded-lg border border-border p-4 space-y-4">
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-3">
                    <div className="rounded-lg bg-muted p-2.5">
                      <Building2 className="h-5 w-5 text-muted-foreground" />
                    </div>
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <h3 className="font-semibold text-foreground">TaxPro Solutions</h3>
                        <Badge variant="outline">Member</Badge>
                      </div>
                      <p className="text-sm text-muted-foreground">Collaborator • john.doe@taxpro.com</p>
                    </div>
                  </div>
                  <Button variant="ghost" size="icon">
                    <Edit2 className="h-4 w-4" />
                  </Button>
                </div>

                <Separator />

                <div className="grid gap-4 sm:grid-cols-2">
                  <div className="flex items-center gap-3">
                    <div className="rounded-lg bg-muted p-2">
                      <CreditCard className="h-4 w-4 text-muted-foreground" />
                    </div>
                    <div>
                      <p className="text-xs text-muted-foreground">Plan Type</p>
                      <p className="text-sm font-medium text-foreground">Professional</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="rounded-lg bg-muted p-2">
                      <Calendar className="h-4 w-4 text-muted-foreground" />
                    </div>
                    <div>
                      <p className="text-xs text-muted-foreground">Expiry Date</p>
                      <p className="text-sm font-medium text-foreground">Jun 15, 2026</p>
                    </div>
                  </div>
                </div>
              </div>

              <Button variant="outline" className="w-full bg-transparent">
                Join Another Organization
              </Button>
            </CardContent>
          </Card>
        </div>
  )
}