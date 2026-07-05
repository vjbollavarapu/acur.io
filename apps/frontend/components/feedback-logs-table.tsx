"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"

interface FeedbackLog {
  id: string
  tenant: string
  type: "positive" | "negative" | "neutral"
  reasoning: string
  timestamp: string
  confidenceScore: number
}

const feedbackLogs: FeedbackLog[] = [
  {
    id: "1",
    tenant: "Acme Corp",
    type: "positive",
    reasoning: "Accurate match on complex multi-currency transaction with correct exchange rate application",
    timestamp: "2025-03-26 14:32",
    confidenceScore: 94,
  },
  {
    id: "2",
    tenant: "TechStart Inc",
    type: "negative",
    reasoning: "Failed to identify duplicate transaction despite matching amount and vendor",
    timestamp: "2025-03-26 13:15",
    confidenceScore: 68,
  },
  {
    id: "3",
    tenant: "Global Logistics",
    type: "positive",
    reasoning: "Successfully reconciled batch of 150+ transactions with 98% accuracy",
    timestamp: "2025-03-26 11:48",
    confidenceScore: 96,
  },
  {
    id: "4",
    tenant: "Retail Solutions",
    type: "neutral",
    reasoning: "Partial match requiring manual review - date offset by 2 business days",
    timestamp: "2025-03-26 10:22",
    confidenceScore: 75,
  },
  {
    id: "5",
    tenant: "Finance Pro",
    type: "positive",
    reasoning: "Correctly classified transaction category using semantic analysis of description",
    timestamp: "2025-03-26 09:05",
    confidenceScore: 91,
  },
  {
    id: "6",
    tenant: "Manufacturing Co",
    type: "negative",
    reasoning: "Incorrect vendor matching due to similar company names in different jurisdictions",
    timestamp: "2025-03-25 16:40",
    confidenceScore: 62,
  },
  {
    id: "7",
    tenant: "Consulting Group",
    type: "positive",
    reasoning: "Identified and flagged potential duplicate entry before processing",
    timestamp: "2025-03-25 15:18",
    confidenceScore: 89,
  },
  {
    id: "8",
    tenant: "E-commerce Plus",
    type: "neutral",
    reasoning: "Low confidence match on amount variance - possible fee adjustment needed",
    timestamp: "2025-03-25 14:02",
    confidenceScore: 71,
  },
]

export function FeedbackLogsTable() {
  const getTypeBadge = (type: string) => {
    switch (type) {
      case "positive":
        return (
          <Badge className="bg-emerald-500/10 text-emerald-400 border-emerald-500/20 hover:bg-emerald-500/20">
            Positive
          </Badge>
        )
      case "negative":
        return <Badge className="bg-red-500/10 text-red-400 border-red-500/20 hover:bg-red-500/20">Negative</Badge>
      case "neutral":
        return (
          <Badge className="bg-slate-500/10 text-slate-400 border-slate-500/20 hover:bg-slate-500/20">Neutral</Badge>
        )
      default:
        return <Badge variant="outline">{type}</Badge>
    }
  }

  const getConfidenceBadge = (score: number) => {
    if (score >= 90) {
      return <Badge className="bg-emerald-500/10 text-emerald-400 border-emerald-500/20 font-mono">{score}%</Badge>
    } else if (score >= 70) {
      return <Badge className="bg-yellow-500/10 text-yellow-400 border-yellow-500/20 font-mono">{score}%</Badge>
    } else {
      return <Badge className="bg-red-500/10 text-red-400 border-red-500/20 font-mono">{score}%</Badge>
    }
  }

  return (
    <Card className="border-slate-800 bg-slate-900">
      <CardHeader>
        <CardTitle className="text-white">Feedback Samples</CardTitle>
        <CardDescription className="text-slate-400">
          Recent AI performance feedback from {feedbackLogs.length} tenant interactions
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="rounded-md border border-slate-800 bg-slate-950/50">
          <Table>
            <TableHeader>
              <TableRow className="border-slate-800 hover:bg-slate-900/50">
                <TableHead className="text-slate-300">Tenant</TableHead>
                <TableHead className="text-slate-300">Type</TableHead>
                <TableHead className="text-slate-300">Reasoning</TableHead>
                <TableHead className="text-slate-300">Confidence</TableHead>
                <TableHead className="text-slate-300">Timestamp</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {feedbackLogs.map((log) => (
                <TableRow key={log.id} className="border-slate-800 hover:bg-slate-900/50">
                  <TableCell className="font-medium text-white">{log.tenant}</TableCell>
                  <TableCell>{getTypeBadge(log.type)}</TableCell>
                  <TableCell className="max-w-md">
                    <p className="text-sm text-slate-300 line-clamp-2">{log.reasoning}</p>
                  </TableCell>
                  <TableCell>{getConfidenceBadge(log.confidenceScore)}</TableCell>
                  <TableCell className="text-slate-400 font-mono text-xs">{log.timestamp}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </CardContent>
    </Card>
  )
}
