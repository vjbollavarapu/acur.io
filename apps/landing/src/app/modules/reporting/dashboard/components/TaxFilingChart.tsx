'use client'

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ComposedChart, Line } from 'recharts'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

interface TaxFilingData {
  month: string
  filings: number
  compliance_rate: number
}

interface TaxFilingChartProps {
  data: TaxFilingData[]
}

export function TaxFilingChart({ data }: TaxFilingChartProps) {
  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-3 border rounded-lg shadow-lg">
          <p className="font-semibold">{label}</p>
          <p className="text-blue-600">
            Filings: <span className="font-bold">{payload[0]?.value}</span>
          </p>
          <p className="text-green-600">
            Compliance Rate: <span className="font-bold">{payload[1]?.value}%</span>
          </p>
        </div>
      )
    }
    return null
  }

  return (
    <div className="h-80">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={data} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" className="opacity-30" />
          <XAxis 
            dataKey="month" 
            fontSize={12}
            tickLine={false}
            axisLine={false}
          />
          <YAxis 
            yAxisId="left"
            fontSize={12}
            tickLine={false}
            axisLine={false}
          />
          <YAxis 
            yAxisId="right" 
            orientation="right"
            fontSize={12}
            tickLine={false}
            axisLine={false}
            domain={[0, 100]}
          />
          <Tooltip content={<CustomTooltip />} />
          
          {/* Bar chart for number of filings */}
          <Bar 
            yAxisId="left"
            dataKey="filings" 
            fill="#3b82f6" 
            radius={[4, 4, 0, 0]}
            name="Number of Filings"
          />
          
          {/* Line chart for compliance rate */}
          <Line 
            yAxisId="right"
            type="monotone" 
            dataKey="compliance_rate" 
            stroke="#10b981" 
            strokeWidth={3}
            dot={{ fill: '#10b981', strokeWidth: 2, r: 4 }}
            name="Compliance Rate (%)"
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  )
}
