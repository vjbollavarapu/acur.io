import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Authentication - Acurio',
  description: 'Sign in to your Acurio account',
}

export default function AuthLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <div className="min-h-screen">
      {children}
    </div>
  )
}
