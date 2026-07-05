import { PartnerSidebar } from '@/components/partner-sidebar'

export default function PartnerLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <div className="flex h-screen bg-background">
      <PartnerSidebar />
      <main className="flex-1 overflow-auto">
        {children}
      </main>
    </div>
  )
}
