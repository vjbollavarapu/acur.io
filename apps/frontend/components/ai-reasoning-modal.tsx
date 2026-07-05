"use client"

import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { Badge } from "@/components/ui/badge"
import { Separator } from "@/components/ui/separator"
import { Brain, TrendingUp, DollarSign, Building2 } from "lucide-react"

interface Transaction {
  id: string
  referenceNo: string
  source: string
  amount: number
  status: "matched" | "pending" | "unmatched"
  confidenceScore: number
  aiReasoning: string
}

interface AIReasoningModalProps {
  transaction: Transaction | null
  open: boolean
  onOpenChange: (open: boolean) => void
}

export function AIReasoningModal({ transaction, open, onOpenChange }: AIReasoningModalProps) {
  if (!transaction) return null

  const getConfidenceBadge = (score: number) => {
    if (score >= 90) {
      return <Badge className="bg-accent text-accent-foreground text-base px-3 py-1">{score}%</Badge>
    } else if (score >= 70) {
      return <Badge className="bg-yellow-500 text-white text-base px-3 py-1">{score}%</Badge>
    } else {
      return <Badge className="bg-destructive text-destructive-foreground text-base px-3 py-1">{score}%</Badge>
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <div className="flex items-center gap-2">
            <div className="rounded-lg bg-primary/10 p-2">
              <Brain className="h-5 w-5 text-primary" />
            </div>
            <DialogTitle className="text-xl">AI Matching Analysis</DialogTitle>
          </div>
          <DialogDescription>Detailed reasoning for transaction {transaction.referenceNo}</DialogDescription>
        </DialogHeader>

        <div className="space-y-6">
          {/* Transaction Details */}
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-1">
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Building2 className="h-4 w-4" />
                <span>Source</span>
              </div>
              <p className="font-medium">{transaction.source}</p>
            </div>
            <div className="space-y-1">
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <DollarSign className="h-4 w-4" />
                <span>Amount</span>
              </div>
              <p className="font-medium font-mono">
                ${transaction.amount.toLocaleString("en-US", { minimumFractionDigits: 2 })}
              </p>
            </div>
          </div>

          <Separator />

          {/* Confidence Score */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <TrendingUp className="h-5 w-5 text-primary" />
                <h3 className="font-semibold">Confidence Score</h3>
              </div>
              {getConfidenceBadge(transaction.confidenceScore)}
            </div>
            <div className="h-2 w-full rounded-full bg-muted overflow-hidden">
              <div
                className={`h-full transition-all ${
                  transaction.confidenceScore >= 90
                    ? "bg-accent"
                    : transaction.confidenceScore >= 70
                      ? "bg-yellow-500"
                      : "bg-destructive"
                }`}
                style={{ width: `${transaction.confidenceScore}%` }}
              />
            </div>
          </div>

          <Separator />

          {/* AI Reasoning */}
          <div className="space-y-3">
            <h3 className="font-semibold flex items-center gap-2">
              <Brain className="h-5 w-5 text-primary" />
              AI Reasoning
            </h3>
            <div className="rounded-lg bg-muted/50 p-4">
              <p className="text-sm leading-relaxed text-foreground">{transaction.aiReasoning}</p>
            </div>
          </div>

          {/* Matching Factors */}
          <div className="space-y-3">
            <h3 className="font-semibold">Matching Factors</h3>
            <div className="grid grid-cols-2 gap-3">
              <div className="rounded-lg border border-border bg-card p-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">Amount Match</span>
                  <Badge variant="outline" className="bg-accent/10 text-accent border-accent/20">
                    Exact
                  </Badge>
                </div>
              </div>
              <div className="rounded-lg border border-border bg-card p-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">Date Match</span>
                  <Badge variant="outline" className="bg-accent/10 text-accent border-accent/20">
                    Exact
                  </Badge>
                </div>
              </div>
              <div className="rounded-lg border border-border bg-card p-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">Reference Match</span>
                  <Badge variant="outline" className="bg-yellow-500/10 text-yellow-600 border-yellow-500/20">
                    Partial
                  </Badge>
                </div>
              </div>
              <div className="rounded-lg border border-border bg-card p-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">Vendor Match</span>
                  <Badge variant="outline" className="bg-accent/10 text-accent border-accent/20">
                    Confirmed
                  </Badge>
                </div>
              </div>
            </div>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  )
}
