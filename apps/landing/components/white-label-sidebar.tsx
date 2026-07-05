'use client';

import { useRouter, usePathname } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { useAuth } from '@/lib/auth-context';
import { useTenant } from '@/lib/tenant-context';
import { 
  LayoutDashboard,
  BarChart3,
  Shield,
  FileText,
  Settings,
  Users,
  Building2,
  Activity,
  TrendingUp,
  Database,
  Zap,
  ChevronDown,
  ChevronRight
} from 'lucide-react';
import { useState } from 'react';

interface WhiteLabelSidebarProps {
  isOpen?: boolean;
  onClose?: () => void;
}

interface MenuItem {
  label: string;
  href: string;
  icon: React.ComponentType<{ className?: string }>;
  roles?: string[];
  children?: MenuItem[];
}

export default function WhiteLabelSidebar({ isOpen = true, onClose }: WhiteLabelSidebarProps) {
  const router = useRouter();
  const pathname = usePathname();
  const { user } = useAuth();
  const { tenant, hasFeature } = useTenant();
  const [expandedItems, setExpandedItems] = useState<string[]>([]);

  const toggleExpanded = (itemLabel: string) => {
    setExpandedItems(prev => 
      prev.includes(itemLabel) 
        ? prev.filter(item => item !== itemLabel)
        : [...prev, itemLabel]
    );
  };

  const menuItems: MenuItem[] = [
    {
      label: 'Dashboard',
      href: '/dashboard',
      icon: LayoutDashboard,
    },
    {
      label: 'Reconciliation',
      href: '/modules/reconciliation',
      icon: BarChart3,
      roles: ['SuperAdmin', 'PartnerAdmin', 'FirmAdmin', 'ClientUser'],
      children: [
        {
          label: 'Overview',
          href: '/modules/reconciliation',
          icon: Activity,
        },
        {
          label: 'Import Transactions',
          href: '/modules/reconciliation/import',
          icon: Database,
        },
        {
          label: 'Jobs & Results',
          href: '/modules/reconciliation/jobs',
          icon: TrendingUp,
        },
      ],
    },
    {
      label: 'Compliance',
      href: '/modules/compliance',
      icon: Shield,
      roles: ['SuperAdmin', 'PartnerAdmin', 'FirmAdmin', 'ClientUser'],
      children: [
        {
          label: 'Overview',
          href: '/modules/compliance',
          icon: Activity,
        },
        {
          label: 'Compliance Checks',
          href: '/modules/compliance/checks',
          icon: Shield,
        },
        {
          label: 'Tax Reports',
          href: '/modules/compliance/reports',
          icon: FileText,
        },
      ],
    },
    {
      label: 'Reporting',
      href: '/modules/reporting',
      icon: FileText,
      roles: ['SuperAdmin', 'PartnerAdmin', 'FirmAdmin', 'ClientUser'],
    },
    {
      label: 'Integrations',
      href: '/modules/integrations',
      icon: Zap,
      roles: ['SuperAdmin', 'PartnerAdmin', 'FirmAdmin'],
    },
  ];

  // Add admin menu items based on role
  if (user?.role === 'SuperAdmin') {
    menuItems.push({
      label: 'System Administration',
      href: '/admin/superadmin',
      icon: Settings,
      roles: ['SuperAdmin'],
      children: [
        {
          label: 'System Overview',
          href: '/admin/superadmin',
          icon: Activity,
        },
        {
          label: 'Tenant Management',
          href: '/admin/superadmin/tenants',
          icon: Building2,
        },
        {
          label: 'User Management',
          href: '/admin/superadmin/users',
          icon: Users,
        },
        {
          label: 'System Settings',
          href: '/admin/superadmin/settings',
          icon: Settings,
        },
      ],
    });
  }

  if (user?.role === 'PartnerAdmin') {
    menuItems.push({
      label: 'Partner Portal',
      href: '/admin/partner',
      icon: Building2,
      roles: ['PartnerAdmin'],
      children: [
        {
          label: 'Partner Overview',
          href: '/admin/partner',
          icon: Activity,
        },
        {
          label: 'Firm Management',
          href: '/admin/partner/firms',
          icon: Building2,
        },
        {
          label: 'Analytics',
          href: '/admin/partner/analytics',
          icon: TrendingUp,
        },
        {
          label: 'Partner Settings',
          href: '/admin/partner/settings',
          icon: Settings,
        },
      ],
    });
  }

  const isItemActive = (href: string) => {
    return pathname === href || pathname.startsWith(href + '/');
  };

  const canAccessItem = (item: MenuItem) => {
    if (!item.roles) return true;
    return user && item.roles.includes(user.role);
  };

  const hasFeatureAccess = (item: MenuItem) => {
    switch (item.label) {
      case 'Reconciliation':
        return hasFeature('reconciliation');
      case 'Compliance':
        return hasFeature('compliance');
      case 'Reporting':
        return hasFeature('reporting');
      case 'Integrations':
        return hasFeature('integrations');
      default:
        return true;
    }
  };

  const renderMenuItem = (item: MenuItem, level = 0) => {
    if (!canAccessItem(item) || !hasFeatureAccess(item)) {
      return null;
    }

    const isActive = isItemActive(item.href);
    const isExpanded = expandedItems.includes(item.label);
    const hasChildren = item.children && item.children.length > 0;

    return (
      <div key={item.href}>
        <Button
          variant={isActive ? "secondary" : "ghost"}
          className={`w-full justify-start ${level > 0 ? 'ml-4' : ''}`}
          onClick={() => {
            if (hasChildren) {
              toggleExpanded(item.label);
            } else {
              router.push(item.href);
              onClose?.();
            }
          }}
        >
          <item.icon className="mr-2 h-4 w-4" />
          <span className="flex-1 text-left">{item.label}</span>
          {hasChildren && (
            isExpanded ? (
              <ChevronDown className="h-4 w-4" />
            ) : (
              <ChevronRight className="h-4 w-4" />
            )
          )}
        </Button>
        
        {hasChildren && isExpanded && (
          <div className="mt-1 space-y-1">
            {item.children?.map(child => renderMenuItem(child, level + 1))}
          </div>
        )}
      </div>
    );
  };

  return (
    <>
      {/* Mobile overlay */}
      {isOpen && (
        <div 
          className="fixed inset-0 bg-black bg-opacity-50 z-40 md:hidden"
          onClick={onClose}
        />
      )}
      
      {/* Sidebar */}
      <div className={`
        fixed inset-y-0 left-0 z-50 w-64 bg-white border-r border-gray-200 transform transition-transform duration-200 ease-in-out
        ${isOpen ? 'translate-x-0' : '-translate-x-full'}
        md:translate-x-0 md:static md:inset-0
      `}>
        <div className="flex flex-col h-full">
          {/* Header */}
          <div className="p-4 border-b border-gray-200">
            <div className="flex items-center space-x-3">
              <div className="h-8 w-8 bg-primary rounded flex items-center justify-center">
                <span className="text-primary-foreground font-bold text-sm">
                  {tenant?.name?.charAt(0) || 'A'}
                </span>
              </div>
              <div>
                <h2 className="font-semibold text-gray-900">
                  {tenant?.name || 'Acurio'}
                </h2>
                <p className="text-xs text-gray-500">
                  {tenant?.type || 'Platform'}
                </p>
              </div>
            </div>
          </div>

          {/* Navigation */}
          <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
            {menuItems.map(item => renderMenuItem(item))}
          </nav>

          {/* Footer */}
          <div className="p-4 border-t border-gray-200">
            <div className="text-xs text-gray-500 text-center">
              <p>Powered by Acurio</p>
              <p>v1.0.0</p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
