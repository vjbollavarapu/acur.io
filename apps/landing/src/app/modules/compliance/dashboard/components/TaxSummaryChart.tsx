"use client"

import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend, 
  ResponsiveContainer,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  Area,
  AreaChart
} from 'recharts'
import { TrendingUp, TrendingDown, DollarSign, FileText } from "lucide-react"

interface TaxSummaryChartProps {
  data: any[]
  period: string
}

export function TaxSummaryChart({ data, period }: TaxSummaryChartProps) {
  const [chartType, setChartType] = useState<'bar' | 'line' | 'pie' | 'area'>('bar')

  // Sample data structure - replace with actual data from props
  const chartData = [
    { month: 'Jan', gstCollected: 24000, gstPaid: 18000, netLiability: 6000 },
    { month: 'Feb', gstCollected: 26000, gstPaid: 19000, netLiability: 7000 },
    { month: 'Mar', gstCollected: 28000, gstPaid: 20000, netLiability: 8000 },
    { month: 'Apr', gstCollected: 25000, gstPaid: 18500, netLiability: 6500 },
    { month: 'May', gstCollected: 30000, gstPaid: 22000, netLiability: 8000 },
    { month: 'Jun', gstCollected: 32000, gstPaid: 24000, netLiability: 8000 },
  ]

  const pieData = [
    { name: 'GST Collected', value: 165000, color: '#8884d8' },
    { name: 'GST Paid', value: 121500, color: '#82ca9d' },
    { name: 'Net Liability', value: 43500, color: '#ffc658' },
  ]

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-3 border rounded-lg shadow-lg">
          <p className="font-medium">{label}</p>
          {payload.map((entry: any, index: number) => (
            <p key={index} style={{ color: entry.color }}>
              {entry.dataKey}: ${entry.value.toLocaleString()}
            </p>
          ))}
        </div>
      )
    }
    return null
  }

  return (
    <div className="space-y-6">
      {/* Chart Controls */}
      <div className="flex justify-between items-center">
        <div className="flex space-x-2">
          <Button
            variant={chartType === 'bar' ? 'default' : 'outline'}
            size="sm"
            onClick={() => setChartType('bar')}
          >
            Bar Chart
          </Button>
          <Button
            variant={chartType === 'line' ? 'default' : 'outline'}
            size="sm"
            onClick={() => setChartType('line')}
          >
            Line Chart
          </Button>
          <Button
            variant={chartType === 'area' ? 'default' : 'outline'}
            size="sm"
            onClick={() => setChartType('area')}
          >
            Area Chart
          </Button>
          <Button
            variant={chartType === 'pie' ? 'default' : 'outline'}
            size="sm"
            onClick={() => setChartType('pie')}
          >
            Pie Chart
          </Button>
        </div>
        <Badge variant="secondary">
          Period: {period}
        </Badge>
      </div>

      {/* Main Chart */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <DollarSign className="h-5 w-5" />
            <span>GST Summary - {period}</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              {chartType === 'bar' && (
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend />
                  <Bar dataKey="gstCollected" fill="#8884d8" name="GST Collected" />
                  <Bar dataKey="gstPaid" fill="#82ca9d" name="GST Paid" />
                  <Bar dataKey="netLiability" fill="#ffc658" name="Net Liability" />
                </BarChart>
              )}

              {chartType === 'line' && (
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend />
                  <Line type="monotone" dataKey="gstCollected" stroke="#8884d8" strokeWidth={2} name="GST Collected" />
                  <Line type="monotone" dataKey="gstPaid" stroke="#82ca9d" strokeWidth={2} name="GST Paid" />
                  <Line type="monotone" dataKey="netLiability" stroke="#ffc658" strokeWidth={2} name="Net Liability" />
                </LineChart>
              )}

              {chartType === 'area' && (
                <AreaChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend />
                  <Area type="monotone" dataKey="gstCollected" stackId="1" stroke="#8884d8" fill="#8884d8" name="GST Collected" />
                  <Area type="monotone" dataKey="gstPaid" stackId="1" stroke="#82ca9d" fill="#82ca9d" name="GST Paid" />
                  <Area type="monotone" dataKey="netLiability" stackId="1" stroke="#ffc658" fill="#ffc658" name="Net Liability" />
                </AreaChart>
              )}

              {chartType === 'pie' && (
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {pieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value) => [`$${value.toLocaleString()}`, 'Amount']} />
                </PieChart>
              )}
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total GST Collected</CardTitle>
            <TrendingUp className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">
              ${chartData.reduce((sum, item) => sum + item.gstCollected, 0).toLocaleString()}
            </div>
            <p className="text-xs text-muted-foreground">
              +12.5% from last period
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total GST Paid</CardTitle>
            <TrendingDown className="h-4 w-4 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-600">
              ${chartData.reduce((sum, item) => sum + item.gstPaid, 0).toLocaleString()}
            </div>
            <p className="text-xs text-muted-foreground">
              +8.2% from last period
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Net GST Liability</CardTitle>
            <FileText className="h-4 w-4 text-orange-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-orange-600">
              ${chartData.reduce((sum, item) => sum + item.netLiability, 0).toLocaleString()}
            </div>
            <p className="text-xs text-muted-foreground">
              Outstanding amount
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Detailed Breakdown */}
      <Card>
        <CardHeader>
          <CardTitle>Monthly Breakdown</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-2">Month</th>
                  <th className="text-right py-2">GST Collected</th>
                  <th className="text-right py-2">GST Paid</th>
                  <th className="text-right py-2">Net Liability</th>
                  <th className="text-center py-2">Status</th>
                </tr>
              </thead>
              <tbody>
                {chartData.map((item, index) => (
                  <tr key={index} className="border-b">
                    <td className="py-2 font-medium">{item.month}</td>
                    <td className="text-right py-2 text-green-600">
                      ${item.gstCollected.toLocaleString()}
                    </td>
                    <td className="text-right py-2 text-blue-600">
                      ${item.gstPaid.toLocaleString()}
                    </td>
                    <td className="text-right py-2 text-orange-600">
                      ${item.netLiability.toLocaleString()}
                    </td>
                    <td className="text-center py-2">
                      <Badge variant={item.netLiability > 0 ? 'default' : 'secondary'}>
                        {item.netLiability > 0 ? 'Outstanding' : 'Paid'}
                      </Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
