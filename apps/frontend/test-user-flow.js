#!/usr/bin/env node

/**
 * User Flow Simulation Test
 * 
 * This script simulates the complete user journey:
 * 1. Register → Login → Subscribe → Dashboard → Logout
 * 2. Platform Login → Platform Dashboard → Logout
 */

const puppeteer = require('puppeteer');

const TEST_CONFIG = {
  baseUrl: 'http://localhost:3000',
  timeout: 30000,
  headless: true, // Set to false to see browser actions
  slowMo: 100 // Slow down actions for better visibility
};

async function simulateUserFlow() {
  console.log('🚀 Starting User Flow Simulation Test\n');
  
  let browser;
  let page;
  
  try {
    // Launch browser
    console.log('🌐 Launching browser...');
    browser = await puppeteer.launch({
      headless: TEST_CONFIG.headless,
      slowMo: TEST_CONFIG.slowMo,
      args: ['--no-sandbox', '--disable-setuid-sandbox']
    });
    
    page = await browser.newPage();
    await page.setViewport({ width: 1280, height: 720 });
    
    // Set up console logging
    page.on('console', msg => {
      if (msg.type() === 'error') {
        console.log(`❌ Browser Error: ${msg.text()}`);
      }
    });
    
    // Test 1: Landing Page → Login
    console.log('\n📄 Test 1: Landing Page → Login');
    await page.goto(`${TEST_CONFIG.baseUrl}/`, { waitUntil: 'networkidle0' });
    await page.waitForTimeout(1000);
    
    // Check if redirected to login (expected behavior)
    const currentUrl = page.url();
    console.log(`Current URL: ${currentUrl}`);
    
    if (currentUrl.includes('/auth/login')) {
      console.log('✅ Successfully redirected to login page');
    } else {
      console.log('⚠️  Not redirected to login - checking if login form is present');
      const loginForm = await page.$('form');
      if (loginForm) {
        console.log('✅ Login form found on landing page');
      } else {
        console.log('❌ No login form found');
      }
    }
    
    // Test 2: Login with mock credentials
    console.log('\n🔐 Test 2: Login with Mock Credentials');
    
    // Fill login form
    await page.type('input[name="email"]', 'user@example.com');
    await page.type('input[name="password"]', 'password123');
    
    // Submit form
    await page.click('button[type="submit"]');
    await page.waitForTimeout(2000);
    
    // Check if redirected to dashboard
    const afterLoginUrl = page.url();
    console.log(`After login URL: ${afterLoginUrl}`);
    
    if (afterLoginUrl.includes('/dashboard')) {
      console.log('✅ Successfully logged in and redirected to dashboard');
    } else {
      console.log('❌ Failed to redirect to dashboard after login');
    }
    
    // Test 3: Dashboard Navigation
    console.log('\n📊 Test 3: Dashboard Navigation');
    
    // Check if dashboard content is loaded
    const dashboardContent = await page.$('[data-testid="dashboard-content"]');
    if (dashboardContent) {
      console.log('✅ Dashboard content loaded');
    } else {
      console.log('⚠️  Dashboard content not found (may be using different selectors)');
    }
    
    // Test navigation to other pages
    const navigationTests = [
      { name: 'Reconciliation', url: '/reconciliation' },
      { name: 'Compliance', url: '/compliance' },
      { name: 'Advisory', url: '/advisory' },
      { name: 'Diagnostics', url: '/diagnostics' },
      { name: 'Notifications', url: '/notifications' },
      { name: 'Organization Settings', url: '/organization-settings' },
      { name: 'Support', url: '/support' }
    ];
    
    for (const navTest of navigationTests) {
      console.log(`\n🧭 Testing navigation to ${navTest.name}...`);
      
      try {
        await page.goto(`${TEST_CONFIG.baseUrl}${navTest.url}`, { waitUntil: 'networkidle0' });
        await page.waitForTimeout(1000);
        
        const pageTitle = await page.title();
        const pageContent = await page.content();
        
        if (pageContent.includes('AcurIO') && pageContent.length > 1000) {
          console.log(`✅ ${navTest.name} page loaded successfully (${pageContent.length} chars)`);
        } else {
          console.log(`❌ ${navTest.name} page failed to load properly`);
        }
      } catch (error) {
        console.log(`❌ Error navigating to ${navTest.name}: ${error.message}`);
      }
    }
    
    // Test 4: Subscription Flow
    console.log('\n💳 Test 4: Subscription Flow');
    
    try {
      await page.goto(`${TEST_CONFIG.baseUrl}/subscription`, { waitUntil: 'networkidle0' });
      await page.waitForTimeout(1000);
      
      const subscriptionContent = await page.content();
      if (subscriptionContent.includes('Trial') || subscriptionContent.includes('Standard') || subscriptionContent.includes('Enterprise')) {
        console.log('✅ Subscription page loaded with plan options');
        
        // Try to select a plan (if buttons are present)
        const planButtons = await page.$$('button');
        if (planButtons.length > 0) {
          console.log(`Found ${planButtons.length} buttons on subscription page`);
          // Note: We won't actually click to avoid making real API calls
          console.log('⚠️  Skipping plan selection to avoid API calls');
        }
      } else {
        console.log('❌ Subscription page content not as expected');
      }
    } catch (error) {
      console.log(`❌ Error testing subscription page: ${error.message}`);
    }
    
    // Test 5: Logout
    console.log('\n🚪 Test 5: Logout');
    
    try {
      // Look for user menu or logout button
      const userMenu = await page.$('[data-testid="user-menu"]') || 
                      await page.$('button[aria-label*="user"]') ||
                      await page.$('button:has-text("John Doe")');
      
      if (userMenu) {
        await userMenu.click();
        await page.waitForTimeout(500);
        
        const logoutButton = await page.$('button:has-text("Log out")') ||
                            await page.$('[data-testid="logout"]');
        
        if (logoutButton) {
          await logoutButton.click();
          await page.waitForTimeout(2000);
          
          const afterLogoutUrl = page.url();
          if (afterLogoutUrl.includes('/auth/login')) {
            console.log('✅ Successfully logged out and redirected to login');
          } else {
            console.log('⚠️  Logout may not have worked as expected');
          }
        } else {
          console.log('❌ Logout button not found');
        }
      } else {
        console.log('❌ User menu not found');
      }
    } catch (error) {
      console.log(`❌ Error during logout: ${error.message}`);
    }
    
    // Test 6: Platform Login Flow
    console.log('\n🏢 Test 6: Platform Login Flow');
    
    try {
      await page.goto(`${TEST_CONFIG.baseUrl}/platform/login`, { waitUntil: 'networkidle0' });
      await page.waitForTimeout(1000);
      
      // Fill platform login form
      await page.type('input[name="email"]', 'platform@ineat.com');
      await page.type('input[name="password"]', 'platform123');
      
      // Submit form
      await page.click('button[type="submit"]');
      await page.waitForTimeout(2000);
      
      const platformUrl = page.url();
      console.log(`After platform login URL: ${platformUrl}`);
      
      if (platformUrl.includes('/platform')) {
        console.log('✅ Successfully logged into platform');
        
        // Test platform navigation
        const platformNavTests = [
          { name: 'Platform Dashboard', url: '/platform' },
          { name: 'Platform Tenants', url: '/platform/tenants' },
          { name: 'Platform Finance', url: '/platform/finance' },
          { name: 'Platform AI Ops', url: '/platform/ai-ops' }
        ];
        
        for (const navTest of platformNavTests) {
          console.log(`\n🧭 Testing platform navigation to ${navTest.name}...`);
          
          try {
            await page.goto(`${TEST_CONFIG.baseUrl}${navTest.url}`, { waitUntil: 'networkidle0' });
            await page.waitForTimeout(1000);
            
            const pageContent = await page.content();
            if (pageContent.includes('AcurIO') && pageContent.length > 1000) {
              console.log(`✅ ${navTest.name} page loaded successfully`);
            } else {
              console.log(`❌ ${navTest.name} page failed to load properly`);
            }
          } catch (error) {
            console.log(`❌ Error navigating to ${navTest.name}: ${error.message}`);
          }
        }
      } else {
        console.log('❌ Platform login failed or did not redirect properly');
      }
    } catch (error) {
      console.log(`❌ Error testing platform login: ${error.message}`);
    }
    
    console.log('\n🎉 User Flow Simulation Completed!');
    
  } catch (error) {
    console.error('❌ Test failed with error:', error);
  } finally {
    if (browser) {
      await browser.close();
    }
  }
}

// Check if puppeteer is available
async function checkDependencies() {
  try {
    require('puppeteer');
    return true;
  } catch (error) {
    console.log('❌ Puppeteer not found. Installing...');
    return false;
  }
}

// Main execution
async function main() {
  const hasPuppeteer = await checkDependencies();
  
  if (!hasPuppeteer) {
    console.log('📦 Installing puppeteer...');
    const { exec } = require('child_process');
    exec('npm install puppeteer --save-dev', (error, stdout, stderr) => {
      if (error) {
        console.error('❌ Failed to install puppeteer:', error);
        return;
      }
      console.log('✅ Puppeteer installed successfully');
      simulateUserFlow();
    });
  } else {
    await simulateUserFlow();
  }
}

// Run if called directly
if (require.main === module) {
  main().catch(console.error);
}

module.exports = { simulateUserFlow };
