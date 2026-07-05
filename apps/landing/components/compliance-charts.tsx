"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
} from "recharts"

const monthlyData = [
  { month: "Jan", compliance: 96.2, reconciled: 1240, exceptions: 48 },
  { month: "Feb", compliance: 97.1, reconciled: 1356, exceptions: 42 },
  { month: "Mar", compliance: 98.3, reconciled: 1489, exceptions: 28 },
  { month: "Apr", compliance: 97.8, reconciled: 1523, exceptions: 35 },
  { month: "May", compliance: 98.7, reconciled: 1678, exceptions: 22 },
  { month: "Jun", compliance: 98.9, reconciled: 1734, exceptions: 19 },
]

const entityData = [
  { name: "US Operations", value: 35, color: "#0891b2" },
  { name: "EU Subsidiaries", value: 28, color: "#8b5cf6" },
  { name: "APAC Region", value: 22, color: "#22c55e" },
  { name: "Other", value: 15, color: "#f59e0b" },
]

export function ComplianceCharts() {
  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Compliance Trends</CardTitle>
          <CardDescription>Monthly compliance rates and reconciliation volumes</CardDescription>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={monthlyData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="compliance" stroke="#0891b2" strokeWidth={2} name="Compliance %" />
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <div className="grid md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Reconciliation Volume</CardTitle>
            <CardDescription>Monthly transaction processing</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={monthlyData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="reconciled" fill="#8b5cf6" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Entity Distribution</CardTitle>
            <CardDescription>Compliance coverage by region</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie data={entityData} cx="50%" cy="50%" innerRadius={40} outerRadius={80} dataKey="value">
                  {entityData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
