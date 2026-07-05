'use client';

import { useState, useRef } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { 
  User, 
  Shield, 
  Key, 
  Camera,
  CheckCircle,
  AlertTriangle,
  Loader2,
  Building2,
  Crown,
  Edit,
  Save,
  Upload
} from 'lucide-react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { toast } from 'sonner';

// Types
interface UserInfo {
  id: string;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  is_active: boolean;
  date_joined: string;
  last_login?: string;
  profile_picture?: string;
}

interface Membership {
  id: string;
  tenant: {
    id: string;
    name: string;
    domain: string;
  };
  role: string;
  is_primary: boolean;
  joined_at: string;
  permissions: string[];
}

interface UserResponse {
  user: UserInfo;
  memberships: Membership[];
}

interface PasswordChangeRequest {
  old_password: string;
  new_password: string;
  confirm_password: string;
}

// Query keys
const QUERY_KEYS = {
  userInfo: ['user', 'info'] as const,
  memberships: ['user', 'memberships'] as const,
};

// API functions
const fetchUserInfo = async (): Promise<UserResponse> => {
  try {
    const response = await api.get<UserResponse>('/accounts/whoami/');
    return response.data;
  } catch (error: any) {
    console.error('Failed to fetch user info:', error);
    throw new Error(error.message || 'Failed to fetch user info');
  }
};

const setPrimaryTenant = async (membershipId: string): Promise<void> => {
  try {
    await api.post(`/accounts/memberships/${membershipId}/set_primary/`);
  } catch (error: any) {
    console.error('Failed to set primary tenant:', error);
    throw new Error(error.message || 'Failed to set primary tenant');
  }
};

const changePassword = async (passwordData: PasswordChangeRequest): Promise<void> => {
  try {
    await api.post('/accounts/change_password/', passwordData);
  } catch (error: any) {
    console.error('Failed to change password:', error);
    throw new Error(error.message || 'Failed to change password');
  }
};

// Main Settings Component
export default function SettingsPage() {
  const queryClient = useQueryClient();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [activeSection, setActiveSection] = useState('profile');
  const [passwordData, setPasswordData] = useState<PasswordChangeRequest>({
    old_password: '',
    new_password: '',
    confirm_password: '',
  });
  const [isChangingPassword, setIsChangingPassword] = useState(false);
  const [isSettingPrimary, setIsSettingPrimary] = useState<string | null>(null);
  const [profilePreview, setProfilePreview] = useState<string | null>(null);

  // Fetch user info with TanStack Query
  const {
    data: userData,
    isLoading,
    isError,
    error,
    refetch,
  } = useQuery({
    queryKey: QUERY_KEYS.userInfo,
    queryFn: fetchUserInfo,
    staleTime: 5 * 60 * 1000, // 5 minutes
    gcTime: 10 * 60 * 1000, // 10 minutes
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });

  // Handle password change
  const handlePasswordChange = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (passwordData.new_password !== passwordData.confirm_password) {
      toast.error('New passwords do not match');
      return;
    }

    if (passwordData.new_password.length < 8) {
      toast.error('New password must be at least 8 characters long');
      return;
    }

    setIsChangingPassword(true);
    try {
      await changePassword(passwordData);
      setPasswordData({ old_password: '', new_password: '', confirm_password: '' });
      toast.success('Password changed successfully');
    } catch (error: any) {
      toast.error(error.message || 'Failed to change password');
    } finally {
      setIsChangingPassword(false);
    }
  };

  // Handle set primary tenant
  const handleSetPrimary = async (membershipId: string) => {
    setIsSettingPrimary(membershipId);
    try {
      await setPrimaryTenant(membershipId);
      await queryClient.invalidateQueries({ queryKey: QUERY_KEYS.userInfo });
      toast.success('Primary tenant updated successfully');
    } catch (error: any) {
      toast.error(error.message || 'Failed to set primary tenant');
    } finally {
      setIsSettingPrimary(null);
    }
  };

  // Handle profile photo upload
  const handlePhotoUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) { // 5MB limit
        toast.error('File size must be less than 5MB');
        return;
      }
      
      if (!file.type.startsWith('image/')) {
        toast.error('Please select an image file');
        return;
      }

      const reader = new FileReader();
      reader.onload = (e) => {
        setProfilePreview(e.target?.result as string);
      };
      reader.readAsDataURL(file);
    }
  };

  // Get role badge variant
  const getRoleBadgeVariant = (role: string) => {
    switch (role.toLowerCase()) {
      case 'admin': return 'destructive';
      case 'owner': return 'default';
      case 'manager': return 'secondary';
      case 'member': return 'outline';
      default: return 'outline';
    }
  };

  // Get role icon
  const getRoleIcon = (role: string) => {
    switch (role.toLowerCase()) {
      case 'admin': return <Shield className="h-4 w-4" />;
      case 'owner': return <Crown className="h-4 w-4" />;
      case 'manager': return <User className="h-4 w-4" />;
      case 'member': return <User className="h-4 w-4" />;
      default: return <User className="h-4 w-4" />;
    }
  };

  // Format date
  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'long',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  // Get initials
  const getInitials = (firstName: string, lastName: string) => {
    return `${firstName.charAt(0)}${lastName.charAt(0)}`.toUpperCase();
  };

  if (isLoading) {
    return (
      <div className="w-full">
        <div className="flex items-center justify-center py-12">
          <div className="text-center">
            <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4" />
            <p className="text-gray-500">Loading settings...</p>
          </div>
        </div>
      </div>
    );
  }

  if (isError) {
    return (
      <div className="w-full">
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            {error?.message || 'Failed to load settings. Please try again.'}
          </AlertDescription>
        </Alert>
      </div>
    );
  }

  return (
    <div className="w-full space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
          <p className="text-gray-600 mt-1">
            Manage your account settings and preferences
          </p>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="flex space-x-1 bg-gray-100 p-1 rounded-lg w-fit">
        {[
          { id: 'profile', label: 'Profile', icon: User },
          { id: 'tenants', label: 'Tenants', icon: Building2 },
          { id: 'security', label: 'Security', icon: Shield },
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveSection(tab.id)}
            className={`flex items-center space-x-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              activeSection === tab.id
                ? 'bg-white text-gray-900 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            <tab.icon className="h-4 w-4" />
            <span>{tab.label}</span>
          </button>
        ))}
      </div>

      {/* Profile Section */}
      {activeSection === 'profile' && userData && (
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <User className="h-5 w-5" />
                <span>Profile Information</span>
              </CardTitle>
              <CardDescription>
                Your personal information and account details
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Profile Photo */}
              <div className="flex items-center space-x-4">
                <div className="relative">
                  <Avatar className="h-20 w-20">
                    <AvatarImage 
                      src={profilePreview || userData.user.profile_picture || ''} 
                      alt={userData.user.first_name} 
                    />
                    <AvatarFallback className="text-lg">
                      {getInitials(userData.user.first_name, userData.user.last_name)}
                    </AvatarFallback>
                  </Avatar>
                  <Button
                    size="sm"
                    className="absolute -bottom-2 -right-2 h-8 w-8 rounded-full p-0"
                    onClick={() => fileInputRef.current?.click()}
                  >
                    <Camera className="h-4 w-4" />
                  </Button>
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept="image/*"
                    onChange={handlePhotoUpload}
                    className="hidden"
                  />
                </div>
                <div>
                  <h3 className="text-lg font-semibold">
                    {userData.user.first_name} {userData.user.last_name}
                  </h3>
                  <p className="text-gray-600">{userData.user.email}</p>
                  <Badge variant={userData.user.is_active ? 'default' : 'secondary'}>
                    {userData.user.is_active ? 'Active' : 'Inactive'}
                  </Badge>
                </div>
              </div>

              {/* User Details */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="username">Username</Label>
                  <Input
                    id="username"
                    value={userData.user.username}
                    disabled
                    className="bg-gray-50"
                  />
                </div>
                <div>
                  <Label htmlFor="email">Email</Label>
                  <Input
                    id="email"
                    value={userData.user.email}
                    disabled
                    className="bg-gray-50"
                  />
                </div>
                <div>
                  <Label htmlFor="first_name">First Name</Label>
                  <Input
                    id="first_name"
                    value={userData.user.first_name}
                    disabled
                    className="bg-gray-50"
                  />
                </div>
                <div>
                  <Label htmlFor="last_name">Last Name</Label>
                  <Input
                    id="last_name"
                    value={userData.user.last_name}
                    disabled
                    className="bg-gray-50"
                  />
                </div>
                <div>
                  <Label htmlFor="date_joined">Member Since</Label>
                  <Input
                    id="date_joined"
                    value={formatDate(userData.user.date_joined)}
                    disabled
                    className="bg-gray-50"
                  />
                </div>
                <div>
                  <Label htmlFor="last_login">Last Login</Label>
                  <Input
                    id="last_login"
                    value={userData.user.last_login ? formatDate(userData.user.last_login) : 'Never'}
                    disabled
                    className="bg-gray-50"
                  />
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Tenants Section */}
      {activeSection === 'tenants' && userData && (
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Building2 className="h-5 w-5" />
                <span>Tenant Memberships</span>
              </CardTitle>
              <CardDescription>
                Your memberships across different tenants and organizations
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {userData.memberships.map((membership) => (
                  <div
                    key={membership.id}
                    className="flex items-center justify-between p-4 border rounded-lg"
                  >
                    <div className="flex items-center space-x-4">
                      <div className="h-10 w-10 bg-blue-100 rounded-full flex items-center justify-center">
                        <Building2 className="h-5 w-5 text-blue-600" />
                      </div>
                      <div>
                        <h3 className="font-semibold">{membership.tenant.name}</h3>
                        <p className="text-sm text-gray-600">{membership.tenant.domain}</p>
                        <div className="flex items-center space-x-2 mt-1">
                          {getRoleIcon(membership.role)}
                          <Badge variant={getRoleBadgeVariant(membership.role)}>
                            {membership.role}
                          </Badge>
                          {membership.is_primary && (
                            <Badge variant="default">
                              <Crown className="h-3 w-3 mr-1" />
                              Primary
                            </Badge>
                          )}
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <span className="text-sm text-gray-500">
                        Joined {formatDate(membership.joined_at)}
                      </span>
                      {!membership.is_primary && (
                        <Button
                          size="sm"
                          onClick={() => handleSetPrimary(membership.id)}
                          disabled={isSettingPrimary === membership.id}
                        >
                          {isSettingPrimary === membership.id ? (
                            <Loader2 className="h-4 w-4 animate-spin" />
                          ) : (
                            <CheckCircle className="h-4 w-4" />
                          )}
                          Set Primary
                        </Button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Security Section */}
      {activeSection === 'security' && (
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Key className="h-5 w-5" />
                <span>Change Password</span>
              </CardTitle>
              <CardDescription>
                Update your password to keep your account secure
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handlePasswordChange} className="space-y-4">
                <div>
                  <Label htmlFor="old_password">Current Password</Label>
                  <Input
                    id="old_password"
                    type="password"
                    value={passwordData.old_password}
                    onChange={(e) => setPasswordData(prev => ({ ...prev, old_password: e.target.value }))}
                    placeholder="Enter your current password"
                    required
                  />
                </div>
                <div>
                  <Label htmlFor="new_password">New Password</Label>
                  <Input
                    id="new_password"
                    type="password"
                    value={passwordData.new_password}
                    onChange={(e) => setPasswordData(prev => ({ ...prev, new_password: e.target.value }))}
                    placeholder="Enter your new password"
                    required
                    minLength={8}
                  />
                </div>
                <div>
                  <Label htmlFor="confirm_password">Confirm New Password</Label>
                  <Input
                    id="confirm_password"
                    type="password"
                    value={passwordData.confirm_password}
                    onChange={(e) => setPasswordData(prev => ({ ...prev, confirm_password: e.target.value }))}
                    placeholder="Confirm your new password"
                    required
                    minLength={8}
                  />
                </div>
                <div className="flex items-center space-x-2">
                  <Button
                    type="submit"
                    disabled={isChangingPassword}
                  >
                    {isChangingPassword ? (
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    ) : (
                      <Save className="mr-2 h-4 w-4" />
                    )}
                    Change Password
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => setPasswordData({ old_password: '', new_password: '', confirm_password: '' })}
                  >
                    Clear
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
