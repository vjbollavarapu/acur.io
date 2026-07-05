const { chromium } = require('@playwright/test')

async function globalTeardown(config) {
  const browser = await chromium.launch()
  const page = await browser.newPage()
  
  try {
    // Clean up test data
    console.log('Cleaning up test data...')
    
    // Login as admin to clean up
    const loginResponse = await page.request.post(`${process.env.API_URL || 'http://localhost:8000'}/api/public/auth/login/`, {
      data: {
        email: process.env.ADMIN_USER_EMAIL || 'admin@example.com',
        password: process.env.ADMIN_USER_PASSWORD || 'adminpass123'
      }
    })
    
    if (loginResponse.status() === 200) {
      const loginData = await loginResponse.json()
      const token = loginData.access
      
      // Clean up test tenants
      const tenantsResponse = await page.request.get(`${process.env.API_URL || 'http://localhost:8000'}/api/admin/tenants/`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })
      
      if (tenantsResponse.status() === 200) {
        const tenants = await tenantsResponse.json()
        
        for (const tenant of tenants) {
          if (tenant.name.includes('Test Tenant')) {
            await page.request.delete(`${process.env.API_URL || 'http://localhost:8000'}/api/admin/tenants/${tenant.id}/`, {
              headers: {
                'Authorization': `Bearer ${token}`
              }
            })
          }
        }
      }
      
      console.log('Test data cleanup completed')
    }
    
  } catch (error) {
    console.log('Global teardown error:', error.message)
  } finally {
    await browser.close()
  }
}

module.exports = globalTeardown
