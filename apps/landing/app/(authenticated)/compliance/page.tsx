'use client';

import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { 
  Shield, 
  FileText, 
  Scale, 
  Calendar,
  TrendingUp,
  AlertTriangle,
  CheckCircle,
  ArrowRight
} from 'lucide-react';
import Link from 'next/link';

export default function CompliancePage() {
  const complianceModules = [
    {
      title: 'Tax Rules',
      description: 'Manage tax rules and regulations for different jurisdictions',
      href: '/app/compliance/rules',
      icon: Scale,
      color: 'bg-blue-100 text-blue-600',
      stats: 'Active rules and regulations',
      features: ['Jurisdiction management', 'Rate configuration', 'Effective dates', 'Rule validation']
    },
    {
      title: 'Tax Filings',
      description: 'Create and manage tax filings and submissions',
      href: '/app/compliance/filings',
      icon: FileText,
      color: 'bg-green-100 text-green-600',
      stats: 'Filing submissions and tracking',
      features: ['Period management', 'Liability tracking', 'Status monitoring', 'Due date alerts']
    },
    {
      title: 'Compliance Dashboard',
      description: 'Overview of compliance status and key metrics',
      href: '/app/compliance/dashboard',
      icon: Shield,
      color: 'bg-purple-100 text-purple-600',
      stats: 'Compliance overview and analytics',
      features: ['Status monitoring', 'Key metrics', 'Alert management', 'Trend analysis']
    }
  ];

  const quickActions = [
    {
      title: 'Add Tax Rule',
      description: 'Create a new tax rule for a jurisdiction',
      href: '/app/compliance/rules',
      icon: Scale,
      color: 'bg-blue-50 border-blue-200'
    },
    {
      title: 'Create Filing',
      description: 'Start a new tax filing',
      href: '/app/compliance/filings',
      icon: FileText,
      color: 'bg-green-50 border-green-200'
    },
    {
      title: 'View Analytics',
      description: 'Check compliance metrics',
      href: '/app/compliance/dashboard',
      icon: TrendingUp,
      color: 'bg-purple-50 border-purple-200'
    }
  ];

  return (
    <div className="w-full space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Compliance Management</h1>
          <p className="text-gray-600 mt-1">
            Manage tax rules, filings, and compliance requirements
          </p>
        </div>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Active Rules</p>
                <p className="text-2xl font-bold text-blue-600">12</p>
              </div>
              <div className="h-8 w-8 bg-blue-100 rounded-full flex items-center justify-center">
                <Scale className="h-4 w-4 text-blue-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Pending Filings</p>
                <p className="text-2xl font-bold text-yellow-600">3</p>
              </div>
              <div className="h-8 w-8 bg-yellow-100 rounded-full flex items-center justify-center">
                <AlertTriangle className="h-4 w-4 text-yellow-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Due This Month</p>
                <p className="text-2xl font-bold text-red-600">2</p>
              </div>
              <div className="h-8 w-8 bg-red-100 rounded-full flex items-center justify-center">
                <Calendar className="h-4 w-4 text-red-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Compliance Score</p>
                <p className="text-2xl font-bold text-green-600">95%</p>
              </div>
              <div className="h-8 w-8 bg-green-100 rounded-full flex items-center justify-center">
                <CheckCircle className="h-4 w-4 text-green-600" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Compliance Modules */}
      <div className="space-y-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Compliance Modules</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {complianceModules.map((module) => (
              <Card key={module.title} className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="flex items-center space-x-3">
                    <div className={`p-2 rounded-lg ${module.color}`}>
                      <module.icon className="h-6 w-6" />
                    </div>
                    <div>
                      <CardTitle className="text-lg">{module.title}</CardTitle>
                      <CardDescription>{module.stats}</CardDescription>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <p className="text-gray-600 mb-4">{module.description}</p>
                  <div className="space-y-2 mb-4">
                    {module.features.map((feature, index) => (
                      <div key={index} className="flex items-center space-x-2">
                        <div className="w-1.5 h-1.5 bg-gray-400 rounded-full"></div>
                        <span className="text-sm text-gray-600">{feature}</span>
                      </div>
                    ))}
                  </div>
                  <Link href={module.href}>
                    <Button className="w-full">
                      Access Module
                      <ArrowRight className="ml-2 h-4 w-4" />
                    </Button>
                  </Link>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>

        {/* Quick Actions */}
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Quick Actions</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {quickActions.map((action) => (
              <Card key={action.title} className={`${action.color} hover:shadow-md transition-shadow`}>
                <CardContent className="p-4">
                  <div className="flex items-center space-x-3">
                    <action.icon className="h-5 w-5" />
                    <div>
                      <h3 className="font-semibold">{action.title}</h3>
                      <p className="text-sm text-gray-600">{action.description}</p>
                    </div>
                  </div>
                  <Link href={action.href}>
                    <Button variant="outline" size="sm" className="w-full mt-3">
                      Go to {action.title}
                    </Button>
                  </Link>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>

        {/* Recent Activity */}
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Recent Activity</h2>
          <Card>
            <CardContent className="p-6">
              <div className="space-y-4">
                <div className="flex items-center space-x-3">
                  <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                  <span className="text-sm">Tax rule "California Sales Tax" updated</span>
                  <Badge variant="outline" className="ml-auto">2 hours ago</Badge>
                </div>
                <div className="flex items-center space-x-3">
                  <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                  <span className="text-sm">Q1 2024 filing submitted for review</span>
                  <Badge variant="outline" className="ml-auto">1 day ago</Badge>
                </div>
                <div className="flex items-center space-x-3">
                  <div className="w-2 h-2 bg-yellow-500 rounded-full"></div>
                  <span className="text-sm">New tax rule "Federal Income Tax" created</span>
                  <Badge variant="outline" className="ml-auto">3 days ago</Badge>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
