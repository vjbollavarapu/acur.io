import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl
  
  // Public routes that don't require authentication
  const publicRoutes = [
    '/',
    '/auth/login',
    '/auth/register',
    '/auth/forgot-password',
    '/terms',
    '/privacy'
  ]
  
  // Platform routes that require platform authentication
  const platformRoutes = [
    '/platform',
    '/platform/tenants',
    '/platform/finance',
    '/platform/ai-ops',
    '/platform/analytics',
    '/platform/system',
    '/platform/security',
    '/platform/settings'
  ]
  
  // Tenant routes that require tenant authentication
  const tenantRoutes = [
    '/dashboard',
    '/compliance',
    '/reconciliation',
    '/advisory',
    '/diagnostics',
    '/admin',
    '/monitoring',
    '/finance',
    '/support',
    '/settings',
    '/subscription'
  ]

  // Check if the route is public
  if (publicRoutes.some(route => pathname === route || pathname.startsWith(route + '/'))) {
    return NextResponse.next()
  }

  // Check for platform routes
  if (platformRoutes.some(route => pathname === route || pathname.startsWith(route + '/'))) {
    // Skip platform login page
    if (pathname === '/platform/login') {
      return NextResponse.next()
    }
    
    // Check for platform token
    const platformToken = request.cookies.get('platform_access_token')?.value || 
                         request.headers.get('authorization')?.replace('Bearer ', '')
    
    if (!platformToken) {
      return NextResponse.redirect(new URL('/platform/login', request.url))
    }
    
    return NextResponse.next()
  }

  // Check for tenant routes
  if (tenantRoutes.some(route => pathname === route || pathname.startsWith(route + '/'))) {
    // Check for tenant token
    const tenantToken = request.cookies.get('access_token')?.value || 
                       request.headers.get('authorization')?.replace('Bearer ', '')
    
    if (!tenantToken) {
      return NextResponse.redirect(new URL('/auth/login', request.url))
    }
    
    return NextResponse.next()
  }

  return NextResponse.next()
}

export const config = {
  matcher: [
    /*
     * Match all request paths except for the ones starting with:
     * - api (API routes)
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     */
    '/((?!api|_next/static|_next/image|favicon.ico).*)',
  ],
}
