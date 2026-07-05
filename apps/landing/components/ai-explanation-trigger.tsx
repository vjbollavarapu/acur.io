"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { ExplainableAIModal } from "@/components/explainable-ai-modal"
import { Brain } from "lucide-react"

interface AIExplanationTriggerProps {
  decision: {
    id: string
    type: string
    description: string
    confidence: number
    outcome: string
    timestamp: string
  }
  variant?: "default" | "outline" | "ghost"
  size?: "sm" | "default" | "lg"
}

export function AIExplanationTrigger({ decision, variant = "outline", size = "sm" }: AIExplanationTriggerProps) {
  const [isModalOpen, setIsModalOpen] = useState(false)

  return (
    <>
      <Button
        variant={variant}
        size={size}
        onClick={() => setIsModalOpen(true)}
        className="flex items-center space-x-1"
      >
        <Brain className="h-4 w-4" />
        <span>Explain AI</span>
      </Button>

      <ExplainableAIModal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} decision={decision} />
    </>
  )
}
