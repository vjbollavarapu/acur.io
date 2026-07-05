"use client"

import { useState } from "react"
import { Menu } from "lucide-react"
import { Button } from "@/components/ui/button"
import { TenantSwitcher } from "@/components/tenant-switcher"
import { NotificationBell } from "./NotificationBell"
import { ProfileMenu } from "./ProfileMenu"

interface TopbarProps {
  onMenuClick: () => void
}

export function Topbar({ onMenuClick }: TopbarProps) {
  return (
    <header className="sticky top-0 z-50 border-b border-border bg-card/95 backdrop-blur supports-[backdrop-filter]:bg-card/60">
      <div className="flex h-16 items-center justify-between px-4 lg:px-6">
        {/* Left side - Menu button and logo */}
        <div className="flex items-center gap-4">
          <Button
            variant="ghost"
            size="icon"
            className="lg:hidden"
            onClick={onMenuClick}
          >
            <Menu className="h-5 w-5" />
          </Button>
          
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary">
              <span className="font-semibold text-sm text-primary-foreground">AC</span>
            </div>
            <h1 className="text-lg font-semibold text-foreground">AcurIO</h1>
          </div>

          {/* Tenant Switcher - Hidden on mobile */}
          <div className="hidden md:block">
            <TenantSwitcher />
          </div>
        </div>

        {/* Right side - Notifications and Profile */}
        <div className="flex items-center gap-2">
          <NotificationBell />
          <ProfileMenu />
        </div>
      </div>
    </header>
  )
}
