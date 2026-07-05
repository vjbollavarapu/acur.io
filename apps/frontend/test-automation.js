#!/usr/bin/env node

/**
 * Automated Frontend-Backend Integration Test
 * 
 * This script performs comprehensive testing of:
 * 1. API endpoint availability and JSON responses
 * 2. Frontend page rendering without errors
 * 3. Complete user flow simulation
 * 4. Error handling and fallbacks
 */

const fs = require('fs');
const path = require('path');

// Test configuration
const TEST_CONFIG = {
  baseUrl: 'http://localhost:3000',
  apiBaseUrl: 'http://localhost:8000',
  testCredentials: {
    tenant: { email: 'user@example.com', password: 'password123' },
    platform: { email: 'platform@ineat.com', password: 'platform123' }
  },
  timeout: 10000
};

// API endpoints to test
const API_ENDPOINTS = {
  // Authentication endpoints
  auth: [
    '/api/v1/accounts/auth/login/',
    '/api/v1/accounts/users/register/',
    '/api/v1/accounts/users/me/',
    '/api/v1/accounts/tenants/',
    '/api/v1/platform/auth/login/',
    '/api/v1/platform/auth/me/',
    '/api/v1/platform/auth/refresh/'
  ],
  
  // Tenant endpoints
  tenant: [
    '/api/v1/advisory/insights/',
    '/api/v1/reconciliation/transactions/',
    '/api/v1/compliance/tax/filings/',
    '/api/v1/compliance/tax/rules/',
    '/api/v1/accounts/tenants/',
    '/api/v1/accounts/tenants/'
  ],
  
  // Platform endpoints
  platform: [
    '/api/v1/platform/tenants/',
    '/api/v1/platform/finance/',
    '/api/v1/platform/finance/revenue/',
    '/api/v1/platform/ai-ops/',
    '/api/v1/platform/ai-ops/insights/',
    '/api/v1/platform/analytics/'
  ]
};

// Frontend pages to test
const FRONTEND_PAGES = {
  public: [
    '/',
    '/auth/login',
    '/auth/register',
    '/platform/login'
  ],
  
  tenant: [
    '/dashboard',
    '/reconciliation',
    '/compliance',
    '/advisory',
    '/diagnostics',
    '/notifications',
    '/organization-settings',
    '/support',
    '/settings',
    '/subscription'
  ],
  
  platform: [
    '/platform',
    '/platform/tenants',
    '/platform/finance',
    '/platform/ai-ops'
  ]
};

// Test results storage
const testResults = {
  apiTests: [],
  pageTests: [],
  userFlowTests: [],
  errors: [],
  summary: {
    total: 0,
    passed: 0,
    failed: 0,
    skipped: 0
  }
};

/**
 * Utility function to make HTTP requests
 */
async function makeRequest(url, options = {}) {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), TEST_CONFIG.timeout);
  
  try {
    const response = await fetch(url, {
      ...options,
      signal: controller.signal
    });
    clearTimeout(timeoutId);
    return response;
  } catch (error) {
    clearTimeout(timeoutId);
    throw error;
  }
}

/**
 * Test API endpoint availability and JSON response
 */
async function testApiEndpoint(endpoint, category) {
  const testName = `API Test: ${endpoint}`;
  console.log(`Testing ${testName}...`);
  
  try {
    const response = await makeRequest(`${TEST_CONFIG.apiBaseUrl}${endpoint}`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json'
      }
    });
    
    const result = {
      endpoint,
      category,
      status: response.status,
      success: response.ok,
      contentType: response.headers.get('content-type'),
      isJson: response.headers.get('content-type')?.includes('application/json'),
      timestamp: new Date().toISOString()
    };
    
    if (response.ok) {
      try {
        const data = await response.json();
        result.data = data;
        result.hasValidJson = true;
        console.log(`✅ ${testName} - Status: ${response.status}, JSON: Valid`);
      } catch (jsonError) {
        result.hasValidJson = false;
        result.jsonError = jsonError.message;
        console.log(`⚠️  ${testName} - Status: ${response.status}, JSON: Invalid`);
      }
    } else {
      console.log(`❌ ${testName} - Status: ${response.status}`);
    }
    
    testResults.apiTests.push(result);
    testResults.summary.total++;
    testResults.summary[response.ok ? 'passed' : 'failed']++;
    
  } catch (error) {
    const result = {
      endpoint,
      category,
      success: false,
      error: error.message,
      timestamp: new Date().toISOString()
    };
    
    console.log(`❌ ${testName} - Error: ${error.message}`);
    testResults.apiTests.push(result);
    testResults.summary.total++;
    testResults.summary.failed++;
  }
}

/**
 * Test frontend page rendering
 */
async function testFrontendPage(page, category) {
  const testName = `Page Test: ${page}`;
  console.log(`Testing ${testName}...`);
  
  try {
    const response = await makeRequest(`${TEST_CONFIG.baseUrl}${page}`, {
      method: 'GET',
      headers: {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
      }
    });
    
    const result = {
      page,
      category,
      status: response.status,
      success: response.ok,
      contentType: response.headers.get('content-type'),
      timestamp: new Date().toISOString()
    };
    
    if (response.ok) {
      const html = await response.text();
      result.hasContent = html.length > 0;
      result.hasTitle = html.includes('<title>');
      result.hasReactRoot = html.includes('id="__next"') || html.includes('id="root"');
      
      console.log(`✅ ${testName} - Status: ${response.status}, Content: ${html.length} chars`);
    } else {
      console.log(`❌ ${testName} - Status: ${response.status}`);
    }
    
    testResults.pageTests.push(result);
    testResults.summary.total++;
    testResults.summary[response.ok ? 'passed' : 'failed']++;
    
  } catch (error) {
    const result = {
      page,
      category,
      success: false,
      error: error.message,
      timestamp: new Date().toISOString()
    };
    
    console.log(`❌ ${testName} - Error: ${error.message}`);
    testResults.pageTests.push(result);
    testResults.summary.total++;
    testResults.summary.failed++;
  }
}

/**
 * Simulate complete user flow
 */
async function simulateUserFlow() {
  console.log('\n🔄 Simulating User Flow...');
  
  const flowSteps = [
    { name: 'Landing Page', url: '/', expected: 200 },
    { name: 'Registration Page', url: '/auth/register', expected: 200 },
    { name: 'Login Page', url: '/auth/login', expected: 200 },
    { name: 'Dashboard (Protected)', url: '/dashboard', expected: 302 }, // Should redirect to login
    { name: 'Platform Login', url: '/platform/login', expected: 200 },
    { name: 'Platform Dashboard (Protected)', url: '/platform', expected: 302 } // Should redirect to platform login
  ];
  
  for (const step of flowSteps) {
    try {
      const response = await makeRequest(`${TEST_CONFIG.baseUrl}${step.url}`);
      const result = {
        step: step.name,
        url: step.url,
        expectedStatus: step.expected,
        actualStatus: response.status,
        success: response.status === step.expected,
        timestamp: new Date().toISOString()
      };
      
      if (result.success) {
        console.log(`✅ ${step.name} - Status: ${response.status} (Expected: ${step.expected})`);
      } else {
        console.log(`⚠️  ${step.name} - Status: ${response.status} (Expected: ${step.expected})`);
      }
      
      testResults.userFlowTests.push(result);
      testResults.summary.total++;
      testResults.summary[result.success ? 'passed' : 'failed']++;
      
    } catch (error) {
      console.log(`❌ ${step.name} - Error: ${error.message}`);
      testResults.userFlowTests.push({
        step: step.name,
        url: step.url,
        success: false,
        error: error.message,
        timestamp: new Date().toISOString()
      });
      testResults.summary.total++;
      testResults.summary.failed++;
    }
  }
}

/**
 * Generate comprehensive test report
 */
function generateReport() {
  const report = {
    timestamp: new Date().toISOString(),
    config: TEST_CONFIG,
    summary: testResults.summary,
    apiTests: testResults.apiTests,
    pageTests: testResults.pageTests,
    userFlowTests: testResults.userFlowTests,
    recommendations: []
  };
  
  // Generate recommendations based on test results
  const failedApiTests = testResults.apiTests.filter(test => !test.success);
  const failedPageTests = testResults.pageTests.filter(test => !test.success);
  
  if (failedApiTests.length > 0) {
    report.recommendations.push({
      type: 'API Issues',
      message: `${failedApiTests.length} API endpoints failed. Check backend server status.`,
      endpoints: failedApiTests.map(test => test.endpoint)
    });
  }
  
  if (failedPageTests.length > 0) {
    report.recommendations.push({
      type: 'Frontend Issues',
      message: `${failedPageTests.length} pages failed to load. Check Next.js server status.`,
      pages: failedPageTests.map(test => test.page)
    });
  }
  
  // Check for missing JSON responses
  const invalidJsonTests = testResults.apiTests.filter(test => test.success && !test.hasValidJson);
  if (invalidJsonTests.length > 0) {
    report.recommendations.push({
      type: 'API Response Issues',
      message: `${invalidJsonTests.length} API endpoints return invalid JSON.`,
      endpoints: invalidJsonTests.map(test => test.endpoint)
    });
  }
  
  return report;
}

/**
 * Main test execution function
 */
async function runAutomatedCheck() {
  console.log('🚀 Starting Automated Frontend-Backend Integration Test\n');
  console.log('=' * 60);
  
  // Test API endpoints
  console.log('\n📡 Testing API Endpoints...');
  for (const [category, endpoints] of Object.entries(API_ENDPOINTS)) {
    console.log(`\nTesting ${category} endpoints:`);
    for (const endpoint of endpoints) {
      await testApiEndpoint(endpoint, category);
      // Small delay to avoid overwhelming the server
      await new Promise(resolve => setTimeout(resolve, 100));
    }
  }
  
  // Test frontend pages
  console.log('\n🌐 Testing Frontend Pages...');
  for (const [category, pages] of Object.entries(FRONTEND_PAGES)) {
    console.log(`\nTesting ${category} pages:`);
    for (const page of pages) {
      await testFrontendPage(page, category);
      // Small delay to avoid overwhelming the server
      await new Promise(resolve => setTimeout(resolve, 100));
    }
  }
  
  // Simulate user flow
  await simulateUserFlow();
  
  // Generate and save report
  const report = generateReport();
  const reportPath = path.join(__dirname, 'test-report.json');
  fs.writeFileSync(reportPath, JSON.stringify(report, null, 2));
  
  // Print summary
  console.log('\n' + '=' * 60);
  console.log('📊 TEST SUMMARY');
  console.log('=' * 60);
  console.log(`Total Tests: ${report.summary.total}`);
  console.log(`✅ Passed: ${report.summary.passed}`);
  console.log(`❌ Failed: ${report.summary.failed}`);
  console.log(`⏭️  Skipped: ${report.summary.skipped}`);
  console.log(`Success Rate: ${((report.summary.passed / report.summary.total) * 100).toFixed(1)}%`);
  
  if (report.recommendations.length > 0) {
    console.log('\n💡 RECOMMENDATIONS:');
    report.recommendations.forEach((rec, index) => {
      console.log(`${index + 1}. ${rec.type}: ${rec.message}`);
    });
  }
  
  console.log(`\n📄 Detailed report saved to: ${reportPath}`);
  console.log('\n🎉 Automated check completed!');
  
  return report;
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { runAutomatedCheck, testApiEndpoint, testFrontendPage, simulateUserFlow };
}

// Run if called directly
if (require.main === module) {
  runAutomatedCheck().catch(console.error);
}
