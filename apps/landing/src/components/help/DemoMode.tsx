'use client'

import React, { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Switch } from '@/components/ui/switch'
import { 
  Play, 
  Pause, 
  RotateCcw, 
  Download, 
  Upload,
  Database,
  Users,
  FileText,
  TrendingUp,
  Info
} from 'lucide-react'

interface DemoData {
  id: string
  name: string
  description: string
  dataType: 'transactions' | 'reconciliations' | 'compliance' | 'users' | 'tenants'
  recordCount: number
  lastUpdated: string
}

interface DemoModeProps {
  isActive: boolean
  onToggle: (active: boolean) => void
  onLoadDemoData: (dataType: string) => void
  onResetDemoData: () => void
}

export function DemoMode({ isActive, onToggle, onLoadDemoData, onResetDemoData }: DemoModeProps) {
  const [demoData, setDemoData] = useState<DemoData[]>([])
  const [isLoading, setIsLoading] = useState(false)

  useEffect(() => {
    if (isActive) {
      loadDemoDataList()
    }
  }, [isActive])

  const loadDemoDataList = async () => {
    setIsLoading(true)
    try {
      // Simulate API call to get demo data
      const mockData: DemoData[] = [
        {
          id: '1',
          name: 'Sample Bank Transactions',
          description: 'Realistic bank transaction data for testing reconciliation',
          dataType: 'transactions',
          recordCount: 1250,
          lastUpdated: '2024-01-15'
        },
        {
          id: '2',
          name: 'Reconciliation Examples',
          description: 'Pre-matched and unmatched transaction pairs',
          dataType: 'reconciliations',
          recordCount: 850,
          lastUpdated: '2024-01-15'
        },
        {
          id: '3',
          name: 'Compliance Test Data',
          description: 'Tax compliance scenarios and test cases',
          dataType: 'compliance',
          recordCount: 320,
          lastUpdated: '2024-01-15'
        },
        {
          id: '4',
          name: 'User Accounts',
          description: 'Sample user accounts with different roles',
          dataType: 'users',
          recordCount: 15,
          lastUpdated: '2024-01-15'
        },
        {
          id: '5',
          name: 'Tenant Organizations',
          description: 'Sample tenant organizations and structures',
          dataType: 'tenants',
          recordCount: 8,
          lastUpdated: '2024-01-15'
        }
      ]
      setDemoData(mockData)
    } catch (error) {
      console.error('Failed to load demo data:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleLoadDemoData = async (dataType: string) => {
    setIsLoading(true)
    try {
      await onLoadDemoData(dataType)
      // Refresh demo data list
      await loadDemoDataList()
    } catch (error) {
      console.error('Failed to load demo data:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const getDataTypeIcon = (dataType: string) => {
    switch (dataType) {
      case 'transactions':
        return <Database className="h-5 w-5" />
      case 'reconciliations':
        return <TrendingUp className="h-5 w-5" />
      case 'compliance':
        return <FileText className="h-5 w-5" />
      case 'users':
        return <Users className="h-5 w-5" />
      case 'tenants':
        return <Database className="h-5 w-5" />
      default:
        return <Database className="h-5 w-5" />
    }
  }

  const getDataTypeColor = (dataType: string) => {
    switch (dataType) {
      case 'transactions':
        return 'bg-blue-100 text-blue-800'
      case 'reconciliations':
        return 'bg-green-100 text-green-800'
      case 'compliance':
        return 'bg-purple-100 text-purple-800'
      case 'users':
        return 'bg-orange-100 text-orange-800'
      case 'tenants':
        return 'bg-gray-100 text-gray-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  if (!isActive) {
    return (
      <Card className="border-dashed border-2 border-gray-300">
        <CardContent className="p-6 text-center">
          <div className="flex items-center justify-center mb-4">
            <Play className="h-8 w-8 text-gray-400" />
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Demo Mode</h3>
          <p className="text-gray-600 mb-4">
            Enable demo mode to load sample data and explore Acurio's features
          </p>
          <Button onClick={() => onToggle(true)} className="w-full">
            <Play className="h-4 w-4 mr-2" />
            Enable Demo Mode
          </Button>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="space-y-6">
      {/* Demo Mode Header */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle className="flex items-center gap-2">
                <Play className="h-5 w-5 text-green-600" />
                Demo Mode Active
              </CardTitle>
              <CardDescription>
                Explore Acurio with sample data and realistic scenarios
              </CardDescription>
            </div>
            <div className="flex items-center gap-2">
              <Switch
                checked={isActive}
                onCheckedChange={onToggle}
              />
              <Button
                variant="outline"
                size="sm"
                onClick={onResetDemoData}
                disabled={isLoading}
              >
                <RotateCcw className="h-4 w-4 mr-2" />
                Reset All
              </Button>
            </div>
          </div>
        </CardHeader>
      </Card>

      {/* Demo Data List */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {demoData.map((data) => (
          <Card key={data.id} className="hover:shadow-md transition-shadow">
            <CardHeader className="pb-3">
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-2">
                  {getDataTypeIcon(data.dataType)}
                  <div>
                    <CardTitle className="text-base">{data.name}</CardTitle>
                    <Badge className={getDataTypeColor(data.dataType)}>
                      {data.dataType}
                    </Badge>
                  </div>
                </div>
              </div>
            </CardHeader>
            <CardContent className="pt-0">
              <p className="text-sm text-gray-600 mb-3">{data.description}</p>
              <div className="flex items-center justify-between text-sm text-gray-500 mb-4">
                <span>{data.recordCount.toLocaleString()} records</span>
                <span>Updated {data.lastUpdated}</span>
              </div>
              <Button
                onClick={() => handleLoadDemoData(data.dataType)}
                disabled={isLoading}
                className="w-full"
                size="sm"
              >
                <Upload className="h-4 w-4 mr-2" />
                Load Data
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Demo Mode Info */}
      <Card className="bg-blue-50 border-blue-200">
        <CardContent className="p-4">
          <div className="flex items-start gap-3">
            <Info className="h-5 w-5 text-blue-600 mt-0.5" />
            <div>
              <h4 className="font-semibold text-blue-900 mb-1">Demo Mode Features</h4>
              <ul className="text-sm text-blue-800 space-y-1">
                <li>• Load realistic sample data for testing</li>
                <li>• Explore all features without affecting real data</li>
                <li>• Reset demo data anytime to start fresh</li>
                <li>• Perfect for training and demonstrations</li>
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
