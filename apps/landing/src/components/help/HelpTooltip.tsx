'use client'

import React, { useState, useRef, useEffect } from 'react'
import { HelpCircle, X } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

interface HelpTooltipProps {
  elementId: string
  title: string
  content: string
  triggerType?: 'hover' | 'click' | 'focus' | 'auto'
  position?: 'top' | 'bottom' | 'left' | 'right'
  showDelay?: number
  hideDelay?: number
  maxWidth?: number
  children: React.ReactNode
}

export function HelpTooltip({
  elementId,
  title,
  content,
  triggerType = 'hover',
  position = 'top',
  showDelay = 0,
  hideDelay = 0,
  maxWidth = 300,
  children
}: HelpTooltipProps) {
  const [isVisible, setIsVisible] = useState(false)
  const [tooltipPosition, setTooltipPosition] = useState({ top: 0, left: 0 })
  const triggerRef = useRef<HTMLDivElement>(null)
  const tooltipRef = useRef<HTMLDivElement>(null)
  const timeoutRef = useRef<NodeJS.Timeout>()

  const showTooltip = () => {
    if (timeoutRef.current) {
      clearTimeout(timeoutRef.current)
    }
    
    timeoutRef.current = setTimeout(() => {
      if (triggerRef.current) {
        const rect = triggerRef.current.getBoundingClientRect()
        const scrollTop = window.pageYOffset || document.documentElement.scrollTop
        const scrollLeft = window.pageXOffset || document.documentElement.scrollLeft
        
        let top = 0
        let left = 0
        
        switch (position) {
          case 'top':
            top = rect.top + scrollTop - 10
            left = rect.left + scrollLeft + rect.width / 2
            break
          case 'bottom':
            top = rect.bottom + scrollTop + 10
            left = rect.left + scrollLeft + rect.width / 2
            break
          case 'left':
            top = rect.top + scrollTop + rect.height / 2
            left = rect.left + scrollLeft - 10
            break
          case 'right':
            top = rect.top + scrollTop + rect.height / 2
            left = rect.right + scrollLeft + 10
            break
        }
        
        setTooltipPosition({ top, left })
        setIsVisible(true)
      }
    }, showDelay)
  }

  const hideTooltip = () => {
    if (timeoutRef.current) {
      clearTimeout(timeoutRef.current)
    }
    
    timeoutRef.current = setTimeout(() => {
      setIsVisible(false)
    }, hideDelay)
  }

  const handleMouseEnter = () => {
    if (triggerType === 'hover' || triggerType === 'auto') {
      showTooltip()
    }
  }

  const handleMouseLeave = () => {
    if (triggerType === 'hover' || triggerType === 'auto') {
      hideTooltip()
    }
  }

  const handleClick = () => {
    if (triggerType === 'click') {
      setIsVisible(!isVisible)
    }
  }

  const handleFocus = () => {
    if (triggerType === 'focus') {
      showTooltip()
    }
  }

  const handleBlur = () => {
    if (triggerType === 'focus') {
      hideTooltip()
    }
  }

  useEffect(() => {
    if (triggerType === 'auto') {
      showTooltip()
    }
    
    return () => {
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current)
      }
    }
  }, [triggerType])

  return (
    <>
      <div
        ref={triggerRef}
        onMouseEnter={handleMouseEnter}
        onMouseLeave={handleMouseLeave}
        onClick={handleClick}
        onFocus={handleFocus}
        onBlur={handleBlur}
        className="inline-block"
      >
        {children}
      </div>
      
      {isVisible && (
        <div
          ref={tooltipRef}
          className="fixed z-50"
          style={{
            top: `${tooltipPosition.top}px`,
            left: `${tooltipPosition.left}px`,
            maxWidth: `${maxWidth}px`,
            transform: position === 'top' || position === 'bottom' ? 'translateX(-50%)' : 
                      position === 'left' ? 'translateX(-100%)' : 'translateX(0)'
          }}
        >
          <Card className="bg-white shadow-lg border border-gray-200">
            <CardContent className="p-4">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <h4 className="font-semibold text-gray-900 mb-2">{title}</h4>
                  <p className="text-sm text-gray-600">{content}</p>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setIsVisible(false)}
                  className="ml-2 h-6 w-6 p-0"
                >
                  <X className="h-4 w-4" />
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </>
  )
}

interface HelpTriggerProps {
  elementId: string
  children: React.ReactNode
}

export function HelpTrigger({ elementId, children }: HelpTriggerProps) {
  return (
    <div className="relative inline-block">
      {children}
      <div className="absolute -top-1 -right-1">
        <HelpCircle className="h-4 w-4 text-blue-500" />
      </div>
    </div>
  )
}
