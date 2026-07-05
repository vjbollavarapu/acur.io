"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import { useToast } from "@/components/ui/use-toast"
import { useTenant } from "@/lib/tenant-context"
import { 
  Building2, 
  Users, 
  Settings, 
  Shield, 
  DollarSign,
  Calendar,
  Mail,
  Phone,
  MapPin,
  Save,
  Edit,
  Plus,
  Trash2
} from "lucide-react"

export default function OrganizationSettingsPage() {
  const { activeTenant } = useTenant()
  const [isEditing, setIsEditing] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const { toast } = useToast()

  const [organizationData, setOrganizationData] = useState({
    name: activeTenant?.name || "Demo Company",
    domain: activeTenant?.domain || "demo.com",
    plan: activeTenant?.plan || "Standard",
    status: "active",
    address: "123 Business St, Suite 100, New York, NY 10001",
    phone: "+1 (555) 123-4567",
    email: "contact@demo.com",
    taxId: "12-3456789",
    establishedDate: "2020-01-15",
    industry: "Technology",
    size: "50-100 employees"
  })

  const [members, setMembers] = useState([
    {
      id: "1",
      name: "John Doe",
      email: "john@demo.com",
      role: "Admin",
      status: "active",
      lastActive: "2024-01-15T10:30:00Z"
    },
    {
      id: "2",
      name: "Jane Smith",
      email: "jane@demo.com",
      role: "User",
      status: "active",
      lastActive: "2024-01-14T15:45:00Z"
    },
    {
      id: "3",
      name: "Mike Johnson",
      email: "mike@demo.com",
      role: "User",
      status: "pending",
      lastActive: null
    }
  ])

  const handleSave = async () => {
    setIsLoading(true)
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000))
      
      toast({
        title: "Organization updated",
        description: "Organization settings have been saved successfully.",
      })
      setIsEditing(false)
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to save organization settings. Please try again.",
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleInviteMember = () => {
    toast({
      title: "Invite sent",
      description: "Invitation email has been sent to the new member.",
    })
  }

  const handleRemoveMember = (memberId: string) => {
    setMembers(prev => prev.filter(member => member.id !== memberId))
    toast({
      title: "Member removed",
      description: "Member has been removed from the organization.",
    })
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Organization Settings</h1>
          <p className="text-gray-600 mt-1">Manage your organization details and members</p>
        </div>
        <div className="flex gap-2">
          {isEditing ? (
            <>
              <Button variant="outline" onClick={() => setIsEditing(false)}>
                Cancel
              </Button>
              <Button onClick={handleSave} disabled={isLoading}>
                <Save className="h-4 w-4 mr-2" />
                {isLoading ? "Saving..." : "Save Changes"}
              </Button>
            </>
          ) : (
            <Button onClick={() => setIsEditing(true)}>
              <Edit className="h-4 w-4 mr-2" />
              Edit Organization
            </Button>
          )}
        </div>
      </div>

      {/* Organization Details */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Building2 className="h-5 w-5 text-blue-600" />
            Organization Information
          </CardTitle>
          <CardDescription>
            Basic information about your organization
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid gap-4 md:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="name">Organization Name</Label>
              <Input
                id="name"
                value={organizationData.name}
                onChange={(e) => setOrganizationData(prev => ({ ...prev, name: e.target.value }))}
                disabled={!isEditing}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="domain">Domain</Label>
              <Input
                id="domain"
                value={organizationData.domain}
                onChange={(e) => setOrganizationData(prev => ({ ...prev, domain: e.target.value }))}
                disabled={!isEditing}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="email">Contact Email</Label>
              <Input
                id="email"
                type="email"
                value={organizationData.email}
                onChange={(e) => setOrganizationData(prev => ({ ...prev, email: e.target.value }))}
                disabled={!isEditing}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="phone">Phone Number</Label>
              <Input
                id="phone"
                value={organizationData.phone}
                onChange={(e) => setOrganizationData(prev => ({ ...prev, phone: e.target.value }))}
                disabled={!isEditing}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="taxId">Tax ID</Label>
              <Input
                id="taxId"
                value={organizationData.taxId}
                onChange={(e) => setOrganizationData(prev => ({ ...prev, taxId: e.target.value }))}
                disabled={!isEditing}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="industry">Industry</Label>
              <Input
                id="industry"
                value={organizationData.industry}
                onChange={(e) => setOrganizationData(prev => ({ ...prev, industry: e.target.value }))}
                disabled={!isEditing}
              />
            </div>
          </div>
          
          <div className="space-y-2">
            <Label htmlFor="address">Address</Label>
            <Input
              id="address"
              value={organizationData.address}
              onChange={(e) => setOrganizationData(prev => ({ ...prev, address: e.target.value }))}
              disabled={!isEditing}
            />
          </div>
        </CardContent>
      </Card>

      {/* Organization Status */}
      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Plan</CardTitle>
            <DollarSign className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{organizationData.plan}</div>
            <p className="text-xs text-muted-foreground">
              Current subscription plan
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Status</CardTitle>
            <Shield className="h-4 w-4 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <Badge variant="default" className="capitalize">
                {organizationData.status}
              </Badge>
            </div>
            <p className="text-xs text-muted-foreground mt-1">
              Organization status
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Established</CardTitle>
            <Calendar className="h-4 w-4 text-purple-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {new Date(organizationData.establishedDate).getFullYear()}
            </div>
            <p className="text-xs text-muted-foreground">
              Years in business
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Team Members */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Users className="h-5 w-5 text-green-600" />
            Team Members
          </CardTitle>
          <CardDescription>
            Manage your organization's team members and their roles
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between mb-4">
            <p className="text-sm text-gray-600">
              {members.length} members in your organization
            </p>
            <Button onClick={handleInviteMember}>
              <Plus className="h-4 w-4 mr-2" />
              Invite Member
            </Button>
          </div>

          <div className="space-y-4">
            {members.map((member) => (
              <div key={member.id} className="flex items-center justify-between p-4 border rounded-lg">
                <div className="flex items-center gap-4">
                  <div className="h-10 w-10 rounded-full bg-blue-100 flex items-center justify-center">
                    <Users className="h-5 w-5 text-blue-600" />
                  </div>
                  <div>
                    <p className="font-medium">{member.name}</p>
                    <p className="text-sm text-gray-500">{member.email}</p>
                    <div className="flex items-center gap-2 mt-1">
                      <Badge 
                        variant={member.role === "Admin" ? "default" : "secondary"}
                        className="text-xs"
                      >
                        {member.role}
                      </Badge>
                      <Badge 
                        variant={member.status === "active" ? "default" : "secondary"}
                        className="text-xs"
                      >
                        {member.status}
                      </Badge>
                    </div>
                  </div>
                </div>
                
                <div className="flex items-center gap-2">
                  {member.lastActive && (
                    <span className="text-xs text-gray-500">
                      Last active: {new Date(member.lastActive).toLocaleDateString()}
                    </span>
                  )}
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleRemoveMember(member.id)}
                    className="text-red-600 hover:text-red-700"
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
        </div>
  )
}
