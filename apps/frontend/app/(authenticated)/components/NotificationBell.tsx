"use client";

import { useState, useEffect } from 'react'
import { Bell, Check, X } from 'lucide-react'
import { Button } from '@/components/ui/button'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
  DropdownMenuSeparator,
} from "@/components/ui/dropdown-menu"
import { Badge } from '@/components/ui/badge'
import { apiClient } from '@/lib/api-client'
import { toast } from 'sonner'

interface Notification {
  id: string
  title: string
  body: string
  level: 'INFO' | 'WARN' | 'ALERT'
  is_read: boolean
  created_at: string
  time_ago: string
  metadata: any
}

interface NotificationResponse {
  results: Notification[]
  count: number
}

export function NotificationBell() {
  const [notifications, setNotifications] = useState<Notification[]>([])
  const [unreadCount, setUnreadCount] = useState(0)
  const [isLoading, setIsLoading] = useState(false)
  const [isOpen, setIsOpen] = useState(false)

  // Fetch notifications
  const fetchNotifications = async () => {
    try {
      setIsLoading(true)
      const response = await apiClient.get<NotificationResponse>('/notifications/')
      setNotifications(response.data.results || [])
      setUnreadCount(response.data.results?.filter(n => !n.is_read).length || 0)
    } catch (error) {
      console.error('Failed to fetch notifications:', error)
      toast.error('Failed to load notifications')
    } finally {
      setIsLoading(false)
    }
  }

  // Fetch unread count only
  const fetchUnreadCount = async () => {
    try {
      const response = await apiClient.get<{ unread_count: number }>('/notifications/unread-count/')
      setUnreadCount(response.data.unread_count)
    } catch (error) {
      console.error('Failed to fetch unread count:', error)
    }
  }

  // Mark notifications as read
  const markAsRead = async (notificationIds: string[]) => {
    try {
      await apiClient.post('/notifications/mark-read/', {
        ids: notificationIds
      })
      
      // Update local state
      setNotifications(prev => 
        prev.map(notification => 
          notificationIds.includes(notification.id) 
            ? { ...notification, is_read: true }
            : notification
        )
      )
      
      // Update unread count
      setUnreadCount(prev => Math.max(0, prev - notificationIds.length))
      
      toast.success(`${notificationIds.length} notification(s) marked as read`)
    } catch (error) {
      console.error('Failed to mark notifications as read:', error)
      toast.error('Failed to mark notifications as read')
    }
  }

  // Mark all as read
  const markAllAsRead = async () => {
    const unreadIds = notifications
      .filter(n => !n.is_read)
      .map(n => n.id)
    
    if (unreadIds.length > 0) {
      await markAsRead(unreadIds)
    }
  }

  // Get level color
  const getLevelColor = (level: string) => {
    switch (level) {
      case 'ALERT':
        return 'bg-red-100 text-red-800 border-red-200'
      case 'WARN':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200'
      case 'INFO':
      default:
        return 'bg-blue-100 text-blue-800 border-blue-200'
    }
  }

  // Format notification body for display
  const formatBody = (body: string, maxLength: number = 100) => {
    if (body.length <= maxLength) return body
    return body.substring(0, maxLength) + '...'
  }

  // Load notifications on mount
  useEffect(() => {
    fetchNotifications()
  }, [])

  // Poll for new notifications every 60 seconds
  useEffect(() => {
    const interval = setInterval(() => {
      if (!isOpen) {
        fetchUnreadCount()
      }
    }, 60000) // 60 seconds

    return () => clearInterval(interval)
  }, [isOpen])

  return (
    <DropdownMenu open={isOpen} onOpenChange={setIsOpen}>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="sm" className="relative">
          <Bell className="h-5 w-5" />
          {unreadCount > 0 && (
            <Badge 
              variant="destructive" 
              className="absolute -top-1 -right-1 h-5 w-5 flex items-center justify-center p-0 text-xs"
            >
              {unreadCount > 99 ? '99+' : unreadCount}
            </Badge>
          )}
        </Button>
      </DropdownMenuTrigger>
      
      <DropdownMenuContent align="end" className="w-80 max-h-96 overflow-y-auto">
        <div className="flex items-center justify-between p-3 border-b">
          <h3 className="font-semibold">Notifications</h3>
          {unreadCount > 0 && (
            <Button
              variant="ghost"
              size="sm"
              onClick={markAllAsRead}
              className="text-xs"
            >
              Mark all read
            </Button>
          )}
        </div>
        
        {isLoading ? (
          <div className="p-4 text-center text-sm text-muted-foreground">
            Loading notifications...
          </div>
        ) : notifications.length === 0 ? (
          <div className="p-4 text-center text-sm text-muted-foreground">
            No notifications
          </div>
        ) : (
          <div className="max-h-80 overflow-y-auto">
            {notifications.map((notification) => (
              <DropdownMenuItem
                key={notification.id}
                className="flex flex-col items-start p-3 space-y-2 cursor-pointer"
                onClick={() => {
                  if (!notification.is_read) {
                    markAsRead([notification.id])
                  }
                }}
              >
                <div className="flex items-start justify-between w-full">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-2 mb-1">
                      <span className="font-medium text-sm truncate">
                        {notification.title}
                      </span>
                      <Badge 
                        variant="outline" 
                        className={`text-xs ${getLevelColor(notification.level)}`}
                      >
                        {notification.level}
                      </Badge>
                    </div>
                    <p className="text-xs text-muted-foreground mb-1">
                      {formatBody(notification.body)}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {notification.time_ago}
                    </p>
                  </div>
                  {!notification.is_read && (
                    <div className="w-2 h-2 bg-blue-500 rounded-full flex-shrink-0 ml-2" />
                  )}
                </div>
              </DropdownMenuItem>
            ))}
          </div>
        )}
        
        {notifications.length > 0 && (
          <>
            <DropdownMenuSeparator />
            <div className="p-2">
              <Button
                variant="ghost"
                size="sm"
                className="w-full text-xs"
                onClick={() => {
                  // Navigate to full notifications page if it exists
                  window.location.href = '/notifications'
                }}
              >
                View all notifications
              </Button>
            </div>
          </>
        )}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}