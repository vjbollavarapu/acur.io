'use client'

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from 'recharts'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

interface ReconciliationTrendData {
  date: string
  completeness: number
  total_transactions: number
  matched_transactions: number
}

interface ReconciliationTrendsChartProps {
  data: ReconciliationTrendData[]
}

export function ReconciliationTrendsChart({ data }: ReconciliationTrendsChartProps) {
  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0]?.payload
      return (
        <div className="bg-white p-3 border rounded-lg shadow-lg">
          <p className="font-semibold">{new Date(label).toLocaleDateString()}</p>
          <p className="text-purple-600">
            Completeness: <span className="font-bold">{data?.completeness}%</span>
          </p>
          <p className="text-blue-600">
            Matched: <span className="font-bold">{data?.matched_transactions?.toLocaleString()}</span>
          </p>
          <p className="text-gray-600">
            Total: <span className="font-bold">{data?.total_transactions?.toLocaleString()}</span>
          </p>
        </div>
      )
    }
    return null
  }

  return (
    <div className="h-80">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
          <defs>
            <linearGradient id="completenessGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.3}/>
              <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0.05}/>
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" className="opacity-30" />
          <XAxis 
            dataKey="date" 
            fontSize={12}
            tickLine={false}
            axisLine={false}
            tickFormatter={(value) => new Date(value).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
          />
          <YAxis 
            fontSize={12}
            tickLine={false}
            axisLine={false}
            domain={[0, 100]}
          />
          <Tooltip content={<CustomTooltip />} />
          
          <Area
            type="monotone"
            dataKey="completeness"
            stroke="#8b5cf6"
            strokeWidth={3}
            fill="url(#completenessGradient)"
            name="Reconciliation Completeness (%)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  )
}
