'use client'

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ComposedChart, Line } from 'recharts'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

interface PartnerRevenueData {
  partner: string
  revenue: number
  commissions: number
  firms_onboarded: number
}

interface PartnerRevenueChartProps {
  data: PartnerRevenueData[]
}

export function PartnerRevenueChart({ data }: PartnerRevenueChartProps) {
  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0]?.payload
      return (
        <div className="bg-white p-3 border rounded-lg shadow-lg">
          <p className="font-semibold">{label}</p>
          <p className="text-blue-600">
            Revenue: <span className="font-bold">${data?.revenue?.toLocaleString()}</span>
          </p>
          <p className="text-green-600">
            Commissions: <span className="font-bold">${data?.commissions?.toLocaleString()}</span>
          </p>
          <p className="text-purple-600">
            Firms: <span className="font-bold">{data?.firms_onboarded}</span>
          </p>
        </div>
      )
    }
    return null
  }

  return (
    <div className="h-96">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={data} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" className="opacity-30" />
          <XAxis 
            dataKey="partner" 
            fontSize={12}
            tickLine={false}
            axisLine={false}
            angle={-45}
            textAnchor="end"
            height={80}
          />
          <YAxis 
            yAxisId="left"
            fontSize={12}
            tickLine={false}
            axisLine={false}
            tickFormatter={(value) => `$${(value / 1000).toFixed(0)}k`}
          />
          <YAxis 
            yAxisId="right" 
            orientation="right"
            fontSize={12}
            tickLine={false}
            axisLine={false}
          />
          <Tooltip content={<CustomTooltip />} />
          
          {/* Bar chart for revenue */}
          <Bar 
            yAxisId="left"
            dataKey="revenue" 
            fill="#3b82f6" 
            radius={[4, 4, 0, 0]}
            name="Revenue"
          />
          
          {/* Bar chart for commissions */}
          <Bar 
            yAxisId="left"
            dataKey="commissions" 
            fill="#10b981" 
            radius={[4, 4, 0, 0]}
            name="Commissions"
          />
          
          {/* Line chart for firms onboarded */}
          <Line 
            yAxisId="right"
            type="monotone" 
            dataKey="firms_onboarded" 
            stroke="#8b5cf6" 
            strokeWidth={3}
            dot={{ fill: '#8b5cf6', strokeWidth: 2, r: 4 }}
            name="Firms Onboarded"
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  )
}
