'use client';

import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { authApi, tokenManager } from './api';

interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  role: 'SuperAdmin' | 'PartnerAdmin' | 'FirmAdmin' | 'ClientUser';
  tenant: string;
  tenant_name?: string;
  tenant_type?: 'Partner' | 'Firm' | 'Client';
  mfa_enabled: boolean;
}

interface TenantTheme {
  logo?: string;
  primary_color?: string;
  secondary_color?: string;
  background_color?: string;
  text_color?: string;
  brand_name?: string;
}

interface AuthContextType {
  user: User | null;
  tenantTheme: TenantTheme | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string, mfaCode?: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  updateTenantTheme: (theme: TenantTheme) => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

// Role-based route mapping
const ROLE_ROUTES = {
  SuperAdmin: '/admin/superadmin',
  PartnerAdmin: '/admin/partner',
  FirmAdmin: '/dashboard',
  ClientUser: '/dashboard',
};

// Public routes that don't require authentication
const PUBLIC_ROUTES = [
  '/',
  '/login',
  '/register',
  '/signup',
  '/forgot-password',
  '/reset-password',
  '/auth/login',
  '/auth/signup',
  '/auth/forgot-password',
  '/auth/reset-password',
  '/auth/mfa',
  '/pricing',
  '/features',
  '/about',
  '/contact',
  '/health-check',
];

// Admin routes that require specific roles
const ADMIN_ROUTES = {
  '/admin/superadmin': ['SuperAdmin'],
  '/admin/partner': ['PartnerAdmin'],
};

export function AuthProvider({ children }: AuthProviderProps) {
  const router = useRouter();
  const pathname = usePathname();
  const [user, setUser] = useState<User | null>(null);
  const [tenantTheme, setTenantTheme] = useState<TenantTheme | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const isAuthenticated = !!user;

  // Check if current route is public
  const isPublicRoute = PUBLIC_ROUTES.some(route => pathname.startsWith(route));

  // Check if current route requires admin access
  const getRequiredRoles = (path: string): string[] => {
    for (const [route, roles] of Object.entries(ADMIN_ROUTES)) {
      if (path.startsWith(route)) {
        return roles;
      }
    }
    return [];
  };

  // Load user data from token
  const loadUserFromToken = async () => {
    const token = tokenManager.getAccessToken();
    if (!token) {
      setUser(null);
      return;
    }

    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      const userData: User = {
        id: payload.user_id,
        email: payload.email,
        first_name: payload.first_name,
        last_name: payload.last_name,
        role: payload.role,
        tenant: payload.tenant_id,
        tenant_name: payload.tenant_name,
        tenant_type: payload.tenant_type,
        mfa_enabled: payload.mfa_enabled,
      };
      setUser(userData);
      
      // Load tenant theme if available
      if (payload.tenant_theme) {
        setTenantTheme(payload.tenant_theme);
      }
    } catch (error) {
      console.error('Error parsing token:', error);
      tokenManager.clearTokens();
      setUser(null);
    }
  };

  // Refresh user data
  const refreshUser = async () => {
    try {
      await loadUserFromToken();
    } catch (error) {
      console.error('Error refreshing user:', error);
    }
  };

  // Login function
  const login = async (email: string, password: string, mfaCode?: string) => {
    try {
      const response = await authApi.login({ email, password, mfa_code: mfaCode });
      if (response.data) {
        await loadUserFromToken();
        
        // Redirect based on role
        const redirectPath = ROLE_ROUTES[response.data.user.role] || '/dashboard';
        router.push(redirectPath);
      }
    } catch (error) {
      throw error;
    }
  };

  // Logout function
  const logout = async () => {
    try {
      await authApi.logout();
    } catch (error) {
      console.error('Error during logout:', error);
    } finally {
      tokenManager.clearTokens();
      setUser(null);
      setTenantTheme(null);
      router.push('/auth/login');
    }
  };

  // Update tenant theme
  const updateTenantTheme = (theme: TenantTheme) => {
    setTenantTheme(theme);
  };

  // Handle route protection
  useEffect(() => {
    const handleRouteProtection = async () => {
      if (isLoading) return;

      // If not authenticated and trying to access protected route
      if (!isAuthenticated && !isPublicRoute) {
        router.push('/auth/login');
        return;
      }

      // If authenticated, check role-based access
      if (isAuthenticated && user) {
        const requiredRoles = getRequiredRoles(pathname);
        
        if (requiredRoles.length > 0 && !requiredRoles.includes(user.role)) {
          // Redirect to appropriate dashboard based on role
          const redirectPath = ROLE_ROUTES[user.role] || '/dashboard';
          router.push(redirectPath);
          return;
        }

        // If on login page but already authenticated, redirect to appropriate dashboard
        if (pathname === '/auth/login' || pathname === '/login') {
          const redirectPath = ROLE_ROUTES[user.role] || '/dashboard';
          router.push(redirectPath);
          return;
        }
      }
    };

    handleRouteProtection();
  }, [isAuthenticated, user, pathname, isLoading, router]);

  // Initialize auth state
  useEffect(() => {
    const initializeAuth = async () => {
      setIsLoading(true);
      await loadUserFromToken();
      setIsLoading(false);
    };

    initializeAuth();
  }, []);

  // Apply tenant theme to document
  useEffect(() => {
    if (tenantTheme) {
      const root = document.documentElement;
      
      if (tenantTheme.primary_color) {
        root.style.setProperty('--primary', tenantTheme.primary_color);
      }
      if (tenantTheme.secondary_color) {
        root.style.setProperty('--secondary', tenantTheme.secondary_color);
      }
      if (tenantTheme.background_color) {
        root.style.setProperty('--background', tenantTheme.background_color);
      }
      if (tenantTheme.text_color) {
        root.style.setProperty('--foreground', tenantTheme.text_color);
      }
    }
  }, [tenantTheme]);

  const value: AuthContextType = {
    user,
    tenantTheme,
    isLoading,
    isAuthenticated,
    login,
    logout,
    refreshUser,
    updateTenantTheme,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

// Higher-order component for protected routes
export function withAuth<P extends object>(
  Component: React.ComponentType<P>,
  requiredRoles?: string[]
) {
  return function AuthenticatedComponent(props: P) {
    const { user, isLoading, isAuthenticated } = useAuth();
    const router = useRouter();

    useEffect(() => {
      if (!isLoading) {
        if (!isAuthenticated) {
          router.push('/auth/login');
          return;
        }

        if (requiredRoles && user && !requiredRoles.includes(user.role)) {
          const redirectPath = ROLE_ROUTES[user.role] || '/dashboard';
          router.push(redirectPath);
          return;
        }
      }
    }, [isLoading, isAuthenticated, user, router]);

    if (isLoading) {
      return (
        <div className="flex items-center justify-center min-h-screen">
          <div className="text-center">
            <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading...</p>
          </div>
        </div>
      );
    }

    if (!isAuthenticated || (requiredRoles && user && !requiredRoles.includes(user.role))) {
      return null;
    }

    return <Component {...props} />;
  };
}
