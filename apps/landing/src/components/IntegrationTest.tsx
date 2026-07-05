'use client'

import React, { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { 
  CheckCircle, 
  XCircle, 
  Clock, 
  RefreshCw,
  Server,
  Database,
  Users,
  HelpCircle,
  TrendingUp,
  MessageSquare
} from 'lucide-react'
import { testIntegration, testConnectivity, IntegrationTestResult } from '@/src/services/integrationTest'

interface TestStatus {
  isRunning: boolean
  isConnected: boolean
  results: IntegrationTestResult[]
  successRate: number
  totalTests: number
  successfulTests: number
  failedTests: number
}

export function IntegrationTest() {
  const [status, setStatus] = useState<TestStatus>({
    isRunning: false,
    isConnected: false,
    results: [],
    successRate: 0,
    totalTests: 0,
    successfulTests: 0,
    failedTests: 0
  })

  const runConnectivityTest = async () => {
    setStatus(prev => ({ ...prev, isRunning: true }))
    
    try {
      const isConnected = await testConnectivity()
      setStatus(prev => ({ 
        ...prev, 
        isConnected,
        isRunning: false 
      }))
    } catch (error) {
      console.error('Connectivity test failed:', error)
      setStatus(prev => ({ 
        ...prev, 
        isConnected: false,
        isRunning: false 
      }))
    }
  }

  const runFullTest = async () => {
    setStatus(prev => ({ ...prev, isRunning: true }))
    
    try {
      const results = await testIntegration()
      
      const successfulTests = results.filter(r => r.status === 'success').length
      const failedTests = results.filter(r => r.status === 'error').length
      const totalTests = results.length
      const successRate = totalTests > 0 ? (successfulTests / totalTests) * 100 : 0
      
      setStatus(prev => ({
        ...prev,
        results,
        successRate,
        totalTests,
        successfulTests,
        failedTests,
        isRunning: false
      }))
    } catch (error) {
      console.error('Integration test failed:', error)
      setStatus(prev => ({ ...prev, isRunning: false }))
    }
  }

  const getServiceIcon = (service: string) => {
    switch (service.toLowerCase()) {
      case 'help service':
        return <HelpCircle className="h-4 w-4" />
      case 'pilot service':
        return <Users className="h-4 w-4" />
      case 'monitoring service':
        return <TrendingUp className="h-4 w-4" />
      case 'support service':
        return <MessageSquare className="h-4 w-4" />
      default:
        return <Server className="h-4 w-4" />
    }
  }

  const getStatusIcon = (testStatus: string) => {
    return testStatus === 'success' ? 
      <CheckCircle className="h-4 w-4 text-green-600" /> : 
      <XCircle className="h-4 w-4 text-red-600" />
  }

  const getStatusColor = (testStatus: string) => {
    return testStatus === 'success' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Database className="h-5 w-5" />
            Frontend-Backend Integration Test
          </CardTitle>
          <CardDescription>
            Test the integration between frontend and backend services
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-4">
            <Button
              onClick={runConnectivityTest}
              disabled={status.isRunning}
              variant="outline"
            >
              <Server className="h-4 w-4 mr-2" />
              Test Connectivity
            </Button>
            <Button
              onClick={runFullTest}
              disabled={status.isRunning}
            >
              {status.isRunning ? (
                <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
              ) : (
                <Database className="h-4 w-4 mr-2" />
              )}
              Run Full Test
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Connectivity Status */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Connectivity Status</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-2">
            {status.isConnected ? (
              <CheckCircle className="h-5 w-5 text-green-600" />
            ) : (
              <XCircle className="h-5 w-5 text-red-600" />
            )}
            <span className={status.isConnected ? 'text-green-600' : 'text-red-600'}>
              {status.isConnected ? 'Connected to Backend' : 'Not Connected to Backend'}
            </span>
          </div>
        </CardContent>
      </Card>

      {/* Test Results Summary */}
      {status.totalTests > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Test Results Summary</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="text-center">
                <div className="text-2xl font-bold">{status.totalTests}</div>
                <div className="text-sm text-gray-600">Total Tests</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">{status.successfulTests}</div>
                <div className="text-sm text-gray-600">Successful</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-red-600">{status.failedTests}</div>
                <div className="text-sm text-gray-600">Failed</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold">{status.successRate.toFixed(1)}%</div>
                <div className="text-sm text-gray-600">Success Rate</div>
              </div>
            </div>
            
            <div>
              <div className="flex justify-between text-sm mb-1">
                <span>Success Rate</span>
                <span>{status.successRate.toFixed(1)}%</span>
              </div>
              <Progress value={status.successRate} className="h-2" />
            </div>
          </CardContent>
        </Card>
      )}

      {/* Detailed Test Results */}
      {status.results.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Detailed Test Results</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {status.results.map((result, index) => (
                <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-3">
                    {getServiceIcon(result.service)}
                    <div>
                      <div className="font-medium">{result.endpoint}</div>
                      <div className="text-sm text-gray-600">{result.service}</div>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge className={getStatusColor(result.status)}>
                      {result.status}
                    </Badge>
                    <div className="flex items-center gap-1 text-sm text-gray-600">
                      <Clock className="h-3 w-3" />
                      {result.response_time}ms
                    </div>
                    {getStatusIcon(result.status)}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Service Status Overview */}
      {status.results.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Service Status Overview</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {['Help Service', 'Pilot Service', 'Monitoring Service', 'Support Service'].map(service => {
                const serviceResults = status.results.filter(r => r.service === service)
                const serviceSuccess = serviceResults.filter(r => r.status === 'success').length
                const serviceTotal = serviceResults.length
                const serviceRate = serviceTotal > 0 ? (serviceSuccess / serviceTotal) * 100 : 0
                
                return (
                  <div key={service} className="p-4 border rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      {getServiceIcon(service)}
                      <span className="font-medium">{service}</span>
                    </div>
                    <div className="text-2xl font-bold">{serviceRate.toFixed(1)}%</div>
                    <div className="text-sm text-gray-600">
                      {serviceSuccess}/{serviceTotal} tests passed
                    </div>
                  </div>
                )
              })}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
