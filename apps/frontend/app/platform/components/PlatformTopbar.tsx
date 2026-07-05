"use client"

import { useState } from "react"
import { Menu, Shield } from "lucide-react"
import { Button } from "@/components/ui/button"
import { NotificationBell } from "../../../app/(authenticated)/components/NotificationBell"
import { ProfileMenu } from "../../../app/(authenticated)/components/ProfileMenu"

interface PlatformTopbarProps {
  onMenuClick: () => void
}

export function PlatformTopbar({ onMenuClick }: PlatformTopbarProps) {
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
            <Shield className="h-8 w-8 text-primary" />
            <div>
              <h1 className="text-lg font-semibold text-foreground">AcurIO Platform</h1>
              <p className="text-xs text-muted-foreground">Administration Console</p>
            </div>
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
