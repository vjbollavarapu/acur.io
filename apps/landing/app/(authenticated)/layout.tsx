'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { AuthenticatedHeader } from '@/components/authenticated-header';
import { DashboardSidebar } from '@/components/dashboard-sidebar';
import { ThemeProvider } from '@/components/theme-provider';
import { AuthProvider } from '@/lib/auth-context';
import { TenantProvider } from '@/context/TenantContext';
import { QueryProvider } from '@/lib/query-client';
import { Toaster } from 'sonner';

interface AuthenticatedLayoutProps {
  children: React.ReactNode;
}

export default function AuthenticatedLayout({ children }: AuthenticatedLayoutProps) {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    // Check authentication status
    const checkAuth = () => {
      const token = localStorage.getItem('access_token');
      if (token) {
        setIsAuthenticated(true);
      } else {
        router.push('/login');
      }
      setIsLoading(false);
    };

    checkAuth();
  }, [router]);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600 dark:text-gray-400">Loading...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return null; // Will redirect to login
  }

  return (
    <ThemeProvider defaultTheme="system" storageKey="acurio-ui-theme">
      <QueryProvider>
        <AuthProvider>
          <TenantProvider>
            <div className="min-h-screen bg-gray-50 dark:bg-gray-900 transition-colors">
              <AuthenticatedHeader />
              <div className="flex">
                <DashboardSidebar />
                <main className="flex-1 p-6 w-full bg-gray-50 dark:bg-gray-900">
                  {children}
                </main>
              </div>
              <Toaster />
            </div>
          </TenantProvider>
        </AuthProvider>
      </QueryProvider>
    </ThemeProvider>
  );
}
