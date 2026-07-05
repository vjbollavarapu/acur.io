"use client"

import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet"
import { SidebarNav } from "./SidebarNav"
import { TenantSwitcher } from "@/components/tenant-switcher"

interface DrawerMenuProps {
  isOpen: boolean
  onClose: () => void
}

export function DrawerMenu({ isOpen, onClose }: DrawerMenuProps) {
  return (
    <Sheet open={isOpen} onOpenChange={onClose}>
      <SheetContent side="left" className="w-64 p-0">
        <SheetHeader className="p-4 border-b">
          <SheetTitle className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary">
              <span className="font-semibold text-sm text-primary-foreground">AC</span>
            </div>
            <span className="text-lg font-semibold">AcurIO</span>
          </SheetTitle>
        </SheetHeader>
        
        <div className="flex flex-col h-full">
          {/* Tenant Switcher for mobile */}
          <div className="p-4 border-b">
            <TenantSwitcher />
          </div>
          
          {/* Navigation */}
          <div className="flex-1 overflow-y-auto">
            <SidebarNav />
          </div>
        </div>
      </SheetContent>
    </Sheet>
  )
}
