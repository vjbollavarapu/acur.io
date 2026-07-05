import type { Metadata } from 'next'
import { GeistSans } from 'geist/font/sans'
import { GeistMono } from 'geist/font/mono'
import { Analytics } from '@vercel/analytics/next'
import { AuthProvider } from '@/lib/auth-context'
import { QueryProvider } from '@/lib/query-client'
import { Toaster } from 'sonner'
import './globals.css'

export const metadata: Metadata = {
  title: 'Acurio - AI-Powered Reconciliation & Compliance',
  description: 'AI-powered reconciliation and tax compliance platform for modern businesses',
  generator: 'Acurio',
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="en">
      <body className={`font-sans ${GeistSans.variable} ${GeistMono.variable}`}>
        <QueryProvider>
          <AuthProvider>
            {children}
            <Analytics />
            <Toaster />
          </AuthProvider>
        </QueryProvider>
      </body>
    </html>
  )
}
