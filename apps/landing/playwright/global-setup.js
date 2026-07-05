const { chromium } = require('@playwright/test')

async function globalSetup(config) {
  const browser = await chromium.launch()
  const page = await browser.newPage()
  
  try {
    // Set up test user if needed
    await page.goto(`${config.projects[0].use.baseURL}/auth/login`)
    
    // Create test user if it doesn't exist
    const response = await page.request.post(`${process.env.API_URL || 'http://localhost:8000'}/api/public/auth/register/`, {
      data: {
        email: process.env.TEST_USER_EMAIL || 'test@example.com',
        password: process.env.TEST_USER_PASSWORD || 'testpass123',
        first_name: 'Test',
        last_name: 'User'
      }
    })
    
    if (response.status() === 201) {
      console.log('Test user created successfully')
    } else if (response.status() === 400) {
      console.log('Test user already exists')
    }
    
    // Create admin user if it doesn't exist
    const adminResponse = await page.request.post(`${process.env.API_URL || 'http://localhost:8000'}/api/public/auth/register/`, {
      data: {
        email: process.env.ADMIN_USER_EMAIL || 'admin@example.com',
        password: process.env.ADMIN_USER_PASSWORD || 'adminpass123',
        first_name: 'Admin',
        last_name: 'User'
      }
    })
    
    if (adminResponse.status() === 201) {
      console.log('Admin user created successfully')
    } else if (adminResponse.status() === 400) {
      console.log('Admin user already exists')
    }
    
  } catch (error) {
    console.log('Global setup error:', error.message)
  } finally {
    await browser.close()
  }
}

module.exports = globalSetup
