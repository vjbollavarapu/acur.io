'use client'

import { useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { 
  Calendar,
  Clock,
  AlertTriangle,
  CheckCircle,
  FileText,
  Bell,
  Filter,
  SortAsc,
  SortDesc
} from "lucide-react"
import { type FilingDeadline } from '@/services/reportingService'

interface FilingDeadlinesProps {
  deadlines: FilingDeadline[]
}

export function FilingDeadlines({ deadlines }: FilingDeadlinesProps) {
  const [sortBy, setSortBy] = useState<'date' | 'priority'>('date')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc')
  const [filterStatus, setFilterStatus] = useState<'all' | 'pending' | 'overdue' | 'submitted'>('all')

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'bg-red-100 text-red-800 border-red-200'
      case 'medium':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200'
      case 'low':
        return 'bg-green-100 text-green-800 border-green-200'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200'
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending':
        return 'bg-blue-100 text-blue-800'
      case 'overdue':
        return 'bg-red-100 text-red-800'
      case 'submitted':
        return 'bg-green-100 text-green-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const getDaysRemainingColor = (days: number) => {
    if (days < 0) return 'text-red-600'
    if (days <= 7) return 'text-orange-600'
    if (days <= 30) return 'text-yellow-600'
    return 'text-green-600'
  }

  const sortedAndFilteredDeadlines = deadlines
    .filter(deadline => {
      if (filterStatus === 'all') return true
      return deadline.status === filterStatus
    })
    .sort((a, b) => {
      let comparison = 0
      
      if (sortBy === 'date') {
        comparison = new Date(a.deadline_date).getTime() - new Date(b.deadline_date).getTime()
      } else if (sortBy === 'priority') {
        const priorityOrder = { 'high': 3, 'medium': 2, 'low': 1 }
        comparison = priorityOrder[b.priority as keyof typeof priorityOrder] - priorityOrder[a.priority as keyof typeof priorityOrder]
      }
      
      return sortOrder === 'asc' ? comparison : -comparison
    })

  const overdueCount = deadlines.filter(d => d.status === 'overdue').length
  const pendingCount = deadlines.filter(d => d.status === 'pending').length
  const upcomingCount = deadlines.filter(d => d.days_remaining <= 7 && d.status !== 'submitted').length

  return (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="border-red-200 bg-red-50">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-red-800">Overdue</p>
                <p className="text-2xl font-bold text-red-600">{overdueCount}</p>
              </div>
              <AlertTriangle className="h-8 w-8 text-red-600" />
            </div>
          </CardContent>
        </Card>

        <Card className="border-orange-200 bg-orange-50">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-orange-800">Upcoming (7 days)</p>
                <p className="text-2xl font-bold text-orange-600">{upcomingCount}</p>
              </div>
              <Clock className="h-8 w-8 text-orange-600" />
            </div>
          </CardContent>
        </Card>

        <Card className="border-blue-200 bg-blue-50">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-blue-800">Pending</p>
                <p className="text-2xl font-bold text-blue-600">{pendingCount}</p>
              </div>
              <Calendar className="h-8 w-8 text-blue-600" />
            </div>
          </CardContent>
        </Card>

        <Card className="border-green-200 bg-green-50">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-green-800">Submitted</p>
                <p className="text-2xl font-bold text-green-600">
                  {deadlines.filter(d => d.status === 'submitted').length}
                </p>
              </div>
              <CheckCircle className="h-8 w-8 text-green-600" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Alerts */}
      {overdueCount > 0 && (
        <Alert className="border-red-200 bg-red-50">
          <AlertTriangle className="h-4 w-4 text-red-600" />
          <AlertDescription className="text-red-800">
            <strong>Urgent:</strong> You have {overdueCount} overdue filing deadline(s). Please submit them immediately to avoid penalties.
          </AlertDescription>
        </Alert>
      )}

      {upcomingCount > 0 && (
        <Alert className="border-orange-200 bg-orange-50">
          <Bell className="h-4 w-4 text-orange-600" />
          <AlertDescription className="text-orange-800">
            <strong>Reminder:</strong> You have {upcomingCount} filing deadline(s) due within the next 7 days.
          </AlertDescription>
        </Alert>
      )}

      {/* Filters and Controls */}
      <Card>
        <CardHeader>
          <div className="flex justify-between items-center">
            <div>
              <CardTitle>Filing Deadlines</CardTitle>
              <CardDescription>Track and manage your tax filing deadlines</CardDescription>
            </div>
            <div className="flex gap-2">
              <select
                value={filterStatus}
                onChange={(e) => setFilterStatus(e.target.value as any)}
                className="px-3 py-2 border rounded-md text-sm"
              >
                <option value="all">All Status</option>
                <option value="pending">Pending</option>
                <option value="overdue">Overdue</option>
                <option value="submitted">Submitted</option>
              </select>
              
              <select
                value={`${sortBy}-${sortOrder}`}
                onChange={(e) => {
                  const [field, order] = e.target.value.split('-')
                  setSortBy(field as 'date' | 'priority')
                  setSortOrder(order as 'asc' | 'desc')
                }}
                className="px-3 py-2 border rounded-md text-sm"
              >
                <option value="date-asc">Date (Earliest First)</option>
                <option value="date-desc">Date (Latest First)</option>
                <option value="priority-desc">Priority (High to Low)</option>
                <option value="priority-asc">Priority (Low to High)</option>
              </select>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {sortedAndFilteredDeadlines.length === 0 ? (
            <div className="text-center py-8">
              <Calendar className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
              <h3 className="text-lg font-semibold mb-2">No deadlines found</h3>
              <p className="text-muted-foreground">
                {filterStatus === 'all' 
                  ? 'No filing deadlines have been configured yet.'
                  : `No deadlines with status "${filterStatus}" found.`
                }
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              {sortedAndFilteredDeadlines.map((deadline) => (
                <div key={deadline.id} className="border rounded-lg p-4 hover:bg-gray-50 transition-colors">
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-3 mb-2">
                        <h3 className="font-semibold text-lg">{deadline.title}</h3>
                        <Badge className={getPriorityColor(deadline.priority)}>
                          {deadline.priority.toUpperCase()}
                        </Badge>
                        <Badge variant="secondary" className={getStatusColor(deadline.status)}>
                          {deadline.status.toUpperCase()}
                        </Badge>
                      </div>
                      
                      <p className="text-muted-foreground mb-3">{deadline.description}</p>
                      
                      <div className="flex items-center space-x-4 text-sm">
                        <div className="flex items-center space-x-1">
                          <Calendar className="h-4 w-4 text-gray-500" />
                          <span>
                            Due: {new Date(deadline.deadline_date).toLocaleDateString()}
                          </span>
                        </div>
                        
                        <div className="flex items-center space-x-1">
                          <Clock className="h-4 w-4 text-gray-500" />
                          <span className={getDaysRemainingColor(deadline.days_remaining)}>
                            {deadline.days_remaining < 0 
                              ? `${Math.abs(deadline.days_remaining)} days overdue`
                              : deadline.days_remaining === 0
                              ? 'Due today'
                              : `${deadline.days_remaining} days remaining`
                            }
                          </span>
                        </div>
                      </div>
                    </div>
                    
                    <div className="flex items-center space-x-2">
                      {deadline.status === 'pending' && (
                        <Button size="sm">
                          <FileText className="h-4 w-4 mr-2" />
                          Prepare Filing
                        </Button>
                      )}
                      
                      {deadline.status === 'overdue' && (
                        <Button size="sm" variant="destructive">
                          <AlertTriangle className="h-4 w-4 mr-2" />
                          Submit Now
                        </Button>
                      )}
                      
                      {deadline.status === 'submitted' && (
                        <Button size="sm" variant="outline" disabled>
                          <CheckCircle className="h-4 w-4 mr-2" />
                          Submitted
                        </Button>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
