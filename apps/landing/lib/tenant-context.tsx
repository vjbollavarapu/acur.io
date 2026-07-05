'use client';

import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
// import { useAuth } from './auth-context';

interface TenantInfo {
  id: string;
  name: string;
  type: 'Partner' | 'Firm' | 'Client';
  logo?: string;
  brand_name?: string;
  primary_color?: string;
  secondary_color?: string;
  background_color?: string;
  text_color?: string;
  custom_css?: string;
  features: {
    reconciliation: boolean;
    compliance: boolean;
    reporting: boolean;
    integrations: boolean;
    white_label: boolean;
  };
  settings: {
    allow_user_registration: boolean;
    require_mfa: boolean;
    session_timeout: number;
    max_file_size: number;
    allowed_file_types: string[];
  };
}

interface TenantContextType {
  tenant: TenantInfo | null;
  isLoading: boolean;
  updateTenant: (updates: Partial<TenantInfo>) => void;
  getBrandName: () => string;
  getLogo: () => string | null;
  getThemeColors: () => {
    primary: string;
    secondary: string;
    background: string;
    text: string;
  };
  hasFeature: (feature: keyof TenantInfo['features']) => boolean;
}

const TenantContext = createContext<TenantContextType | undefined>(undefined);

interface TenantProviderProps {
  children: ReactNode;
}

// Default theme colors
const DEFAULT_THEME = {
  primary: '#3b82f6',
  secondary: '#64748b',
  background: '#ffffff',
  text: '#1f2937',
};

export function TenantProvider({ children }: TenantProviderProps) {
  // const { user, tenantTheme } = useAuth();
  const [tenant, setTenant] = useState<TenantInfo | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Load tenant information
  useEffect(() => {
    const loadTenantInfo = async () => {
      // Skip if no user context available
      setIsLoading(false);
      return;

      try {
        // Create default tenant info
        const mockTenant: TenantInfo = {
          id: 'default-tenant',
          name: 'Default Tenant',
          type: 'Client',
          logo: undefined,
          brand_name: 'Acurio',
          primary_color: DEFAULT_THEME.primary,
          secondary_color: DEFAULT_THEME.secondary,
          background_color: DEFAULT_THEME.background,
          text_color: DEFAULT_THEME.text,
          features: {
            reconciliation: true,
            compliance: true,
            reporting: true,
            integrations: true,
            white_label: false,
          },
          settings: {
            allow_user_registration: true,
            require_mfa: false,
            session_timeout: 3600, // 1 hour
            max_file_size: 10 * 1024 * 1024, // 10MB
            allowed_file_types: ['csv', 'xlsx', 'xls', 'json'],
          },
        };

        setTenant(mockTenant);
      } catch (error) {
        console.error('Error loading tenant info:', error);
      } finally {
        setIsLoading(false);
      }
    };

    loadTenantInfo();
  }, []);

  // Update tenant information
  const updateTenant = (updates: Partial<TenantInfo>) => {
    setTenant(prev => prev ? { ...prev, ...updates } : null);
  };

  // Get brand name
  const getBrandName = () => {
    return tenant?.brand_name || 'Acurio';
  };

  // Get logo
  const getLogo = () => {
    return tenant?.logo || null;
  };

  // Get theme colors
  const getThemeColors = () => {
    if (!tenant) return DEFAULT_THEME;
    
    return {
      primary: tenant.primary_color || DEFAULT_THEME.primary,
      secondary: tenant.secondary_color || DEFAULT_THEME.secondary,
      background: tenant.background_color || DEFAULT_THEME.background,
      text: tenant.text_color || DEFAULT_THEME.text,
    };
  };

  // Check if tenant has a specific feature
  const hasFeature = (feature: keyof TenantInfo['features']) => {
    return tenant?.features[feature] || false;
  };

  // Apply custom CSS
  useEffect(() => {
    if (tenant?.custom_css) {
      const styleId = 'tenant-custom-css';
      let styleElement = document.getElementById(styleId) as HTMLStyleElement;
      
      if (!styleElement) {
        styleElement = document.createElement('style');
        styleElement.id = styleId;
        document.head.appendChild(styleElement);
      }
      
      styleElement.textContent = tenant.custom_css;
    }
  }, [tenant?.custom_css]);

  // Apply theme colors to CSS variables
  useEffect(() => {
    if (tenant) {
      const root = document.documentElement;
      const colors = getThemeColors();
      
      root.style.setProperty('--primary', colors.primary);
      root.style.setProperty('--secondary', colors.secondary);
      root.style.setProperty('--background', colors.background);
      root.style.setProperty('--foreground', colors.text);
    }
  }, [tenant]);

  const value: TenantContextType = {
    tenant,
    isLoading,
    updateTenant,
    getBrandName,
    getLogo,
    getThemeColors,
    hasFeature,
  };

  return (
    <TenantContext.Provider value={value}>
      {children}
    </TenantContext.Provider>
  );
}

export function useTenant() {
  const context = useContext(TenantContext);
  if (context === undefined) {
    throw new Error('useTenant must be used within a TenantProvider');
  }
  return context;
}

// White-label components
export function BrandLogo({ className = "h-8 w-8" }: { className?: string }) {
  const { getLogo, getBrandName } = useTenant();
  const logo = getLogo();
  const brandName = getBrandName();

  if (logo) {
    return (
      <img 
        src={logo} 
        alt={`${brandName} logo`} 
        className={className}
      />
    );
  }

  return (
    <div className={`${className} flex items-center justify-center bg-primary text-primary-foreground rounded font-bold text-lg`}>
      {brandName.charAt(0)}
    </div>
  );
}

export function BrandName({ className = "text-xl font-bold" }: { className?: string }) {
  const { getBrandName } = useTenant();
  const brandName = getBrandName();

  return (
    <span className={className}>
      {brandName}
    </span>
  );
}

export function ThemedButton({ 
  children, 
  className = "", 
  variant = "default",
  ...props 
}: React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "default" | "secondary" | "outline";
}) {
  const { getThemeColors } = useTenant();
  const colors = getThemeColors();

  const getVariantStyles = () => {
    switch (variant) {
      case "secondary":
        return `bg-[${colors.secondary}] text-white hover:opacity-90`;
      case "outline":
        return `border-[${colors.primary}] text-[${colors.primary}] hover:bg-[${colors.primary}] hover:text-white`;
      default:
        return `bg-[${colors.primary}] text-white hover:opacity-90`;
    }
  };

  return (
    <button
      className={`px-4 py-2 rounded-md font-medium transition-colors ${getVariantStyles()} ${className}`}
      style={{
        backgroundColor: variant === "default" ? colors.primary : undefined,
        borderColor: variant === "outline" ? colors.primary : undefined,
        color: variant === "outline" ? colors.primary : undefined,
      }}
      {...props}
    >
      {children}
    </button>
  );
}
