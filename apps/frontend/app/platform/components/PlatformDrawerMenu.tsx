"use client"

import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet"
import { PlatformSidebarNav } from "./PlatformSidebarNav"
import { Shield } from "lucide-react"

interface PlatformDrawerMenuProps {
  isOpen: boolean
  onClose: () => void
}

export function PlatformDrawerMenu({ isOpen, onClose }: PlatformDrawerMenuProps) {
  return (
    <Sheet open={isOpen} onOpenChange={onClose}>
      <SheetContent side="left" className="w-64 p-0">
        <SheetHeader className="p-4 border-b">
          <SheetTitle className="flex items-center gap-3">
            <Shield className="h-8 w-8 text-primary" />
            <div>
              <span className="text-lg font-semibold">AcurIO Platform</span>
              <p className="text-xs text-muted-foreground">Administration Console</p>
            </div>
          </SheetTitle>
        </SheetHeader>
        
        <div className="flex flex-col h-full">
          {/* Navigation */}
          <div className="flex-1 overflow-y-auto">
            <PlatformSidebarNav />
          </div>
        </div>
      </SheetContent>
    </Sheet>
  )
}
