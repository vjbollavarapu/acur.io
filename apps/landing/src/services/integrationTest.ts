import { helpService } from './helpService'
import { pilotService } from './pilotService'
import { monitoringService } from './monitoringService'
import { supportService } from './supportService'

export interface IntegrationTestResult {
  service: string
  endpoint: string
  status: 'success' | 'error'
  response_time: number
  error?: string
  data?: any
}

export class IntegrationTester {
  private results: IntegrationTestResult[] = []

  async testAllServices(): Promise<IntegrationTestResult[]> {
    console.log('🧪 Starting Frontend-Backend Integration Tests...')
    
    // Test Help Service
    await this.testHelpService()
    
    // Test Pilot Service
    await this.testPilotService()
    
    // Test Monitoring Service
    await this.testMonitoringService()
    
    // Test Support Service
    await this.testSupportService()
    
    this.printResults()
    return this.results
  }

  private async testHelpService() {
    console.log('📚 Testing Help Service...')
    
    // Test getArticles
    await this.testEndpoint('Help Service', 'getArticles', () => helpService.getArticles())
    
    // Test getLanguages
    await this.testEndpoint('Help Service', 'getLanguages', () => helpService.getLanguages())
    
    // Test getTooltips
    await this.testEndpoint('Help Service', 'getTooltips', () => helpService.getTooltips())
    
    // Test getDemoData
    await this.testEndpoint('Help Service', 'getDemoData', () => helpService.getDemoData())
    
    // Test getPreferences
    await this.testEndpoint('Help Service', 'getPreferences', () => helpService.getPreferences())
  }

  private async testPilotService() {
    console.log('🎓 Testing Pilot Service...')
    
    // Test getPrograms
    await this.testEndpoint('Pilot Service', 'getPrograms', () => pilotService.getPrograms())
    
    // Test getCaseStudies
    await this.testEndpoint('Pilot Service', 'getCaseStudies', () => pilotService.getCaseStudies())
    
    // Test getSuccessStories
    await this.testEndpoint('Pilot Service', 'getSuccessStories', () => pilotService.getSuccessStories())
    
    // Test getMetrics
    await this.testEndpoint('Pilot Service', 'getMetrics', () => pilotService.getMetrics())
  }

  private async testMonitoringService() {
    console.log('📊 Testing Monitoring Service...')
    
    // Test getSystemMetrics
    await this.testEndpoint('Monitoring Service', 'getSystemMetrics', () => monitoringService.getSystemMetrics())
    
    // Test getPerformanceMetrics
    await this.testEndpoint('Monitoring Service', 'getPerformanceMetrics', () => monitoringService.getPerformanceMetrics())
    
    // Test getHealthChecks
    await this.testEndpoint('Monitoring Service', 'getHealthChecks', () => monitoringService.getHealthChecks())
    
    // Test getBusinessMetrics
    await this.testEndpoint('Monitoring Service', 'getBusinessMetrics', () => monitoringService.getBusinessMetrics())
    
    // Test getAlerts
    await this.testEndpoint('Monitoring Service', 'getAlerts', () => monitoringService.getAlerts())
  }

  private async testSupportService() {
    console.log('🎧 Testing Support Service...')
    
    // Test getTickets
    await this.testEndpoint('Support Service', 'getTickets', () => supportService.getTickets())
    
    // Test getTeams
    await this.testEndpoint('Support Service', 'getTeams', () => supportService.getTeams())
    
    // Test getFAQs
    await this.testEndpoint('Support Service', 'getFAQs', () => supportService.getFAQs())
    
    // Test getKnowledgeBaseArticles
    await this.testEndpoint('Support Service', 'getKnowledgeBaseArticles', () => supportService.getKnowledgeBaseArticles())
    
    // Test getSLAs
    await this.testEndpoint('Support Service', 'getSLAs', () => supportService.getSLAs())
  }

  private async testEndpoint(service: string, endpoint: string, testFunction: () => Promise<any>) {
    const startTime = Date.now()
    
    try {
      const data = await testFunction()
      const responseTime = Date.now() - startTime
      
      this.results.push({
        service,
        endpoint,
        status: 'success',
        response_time: responseTime,
        data: Array.isArray(data) ? `${data.length} items` : 'Object'
      })
      
      console.log(`✅ ${service} - ${endpoint}: ${responseTime}ms`)
    } catch (error: any) {
      const responseTime = Date.now() - startTime
      
      this.results.push({
        service,
        endpoint,
        status: 'error',
        response_time: responseTime,
        error: error.message || 'Unknown error'
      })
      
      console.log(`❌ ${service} - ${endpoint}: ${error.message}`)
    }
  }

  private printResults() {
    console.log('\n📋 Integration Test Results:')
    console.log('=' .repeat(50))
    
    const successCount = this.results.filter(r => r.status === 'success').length
    const errorCount = this.results.filter(r => r.status === 'error').length
    const totalTests = this.results.length
    
    console.log(`Total Tests: ${totalTests}`)
    console.log(`✅ Successful: ${successCount}`)
    console.log(`❌ Failed: ${errorCount}`)
    console.log(`Success Rate: ${((successCount / totalTests) * 100).toFixed(1)}%`)
    
    if (errorCount > 0) {
      console.log('\n❌ Failed Tests:')
      this.results
        .filter(r => r.status === 'error')
        .forEach(result => {
          console.log(`  - ${result.service} - ${result.endpoint}: ${result.error}`)
        })
    }
    
    console.log('\n✅ Successful Tests:')
    this.results
      .filter(r => r.status === 'success')
      .forEach(result => {
        console.log(`  - ${result.service} - ${result.endpoint}: ${result.response_time}ms`)
      })
  }

  // Quick connectivity test
  async testConnectivity(): Promise<boolean> {
    try {
      console.log('🔗 Testing basic connectivity...')
      
      // Test a simple endpoint that should always work
      await helpService.getLanguages()
      
      console.log('✅ Backend connectivity confirmed')
      return true
    } catch (error) {
      console.log('❌ Backend connectivity failed:', error)
      return false
    }
  }

  // Test specific service
  async testService(serviceName: string): Promise<IntegrationTestResult[]> {
    console.log(`🧪 Testing ${serviceName}...`)
    
    switch (serviceName.toLowerCase()) {
      case 'help':
        await this.testHelpService()
        break
      case 'pilot':
        await this.testPilotService()
        break
      case 'monitoring':
        await this.testMonitoringService()
        break
      case 'support':
        await this.testSupportService()
        break
      default:
        console.log(`❌ Unknown service: ${serviceName}`)
        return []
    }
    
    return this.results.filter(r => r.service === serviceName)
  }
}

// Export singleton instance
export const integrationTester = new IntegrationTester()

// Export convenience functions
export const testIntegration = () => integrationTester.testAllServices()
export const testConnectivity = () => integrationTester.testConnectivity()
export const testService = (serviceName: string) => integrationTester.testService(serviceName)
