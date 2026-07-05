const { test, expect } = require('@playwright/test')

test.describe('Authentication Flow - Cross Browser', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/auth/login')
  })

  test('should login successfully on Chrome', async ({ page, browserName }) => {
    test.skip(browserName !== 'chromium')
    
    await page.fill('[data-cy="email-input"]', process.env.TEST_USER_EMAIL || 'test@example.com')
    await page.fill('[data-cy="password-input"]', process.env.TEST_USER_PASSWORD || 'testpass123')
    await page.click('[data-cy="login-button"]')
    
    await expect(page).toHaveURL(/.*dashboard/)
    await expect(page.locator('[data-cy="user-menu"]')).toBeVisible()
  })

  test('should login successfully on Firefox', async ({ page, browserName }) => {
    test.skip(browserName !== 'firefox')
    
    await page.fill('[data-cy="email-input"]', process.env.TEST_USER_EMAIL || 'test@example.com')
    await page.fill('[data-cy="password-input"]', process.env.TEST_USER_PASSWORD || 'testpass123')
    await page.click('[data-cy="login-button"]')
    
    await expect(page).toHaveURL(/.*dashboard/)
    await expect(page.locator('[data-cy="user-menu"]')).toBeVisible()
  })

  test('should login successfully on Safari', async ({ page, browserName }) => {
    test.skip(browserName !== 'webkit')
    
    await page.fill('[data-cy="email-input"]', process.env.TEST_USER_EMAIL || 'test@example.com')
    await page.fill('[data-cy="password-input"]', process.env.TEST_USER_PASSWORD || 'testpass123')
    await page.click('[data-cy="login-button"]')
    
    await expect(page).toHaveURL(/.*dashboard/)
    await expect(page.locator('[data-cy="user-menu"]')).toBeVisible()
  })

  test('should login successfully on mobile Chrome', async ({ page, browserName }) => {
    test.skip(browserName !== 'Mobile Chrome')
    
    await page.fill('[data-cy="email-input"]', process.env.TEST_USER_EMAIL || 'test@example.com')
    await page.fill('[data-cy="password-input"]', process.env.TEST_USER_PASSWORD || 'testpass123')
    await page.click('[data-cy="login-button"]')
    
    await expect(page).toHaveURL(/.*dashboard/)
    await expect(page.locator('[data-cy="user-menu"]')).toBeVisible()
  })

  test('should show validation errors consistently across browsers', async ({ page }) => {
    await page.click('[data-cy="login-button"]')
    
    await expect(page.locator('[data-cy="email-error"]')).toBeVisible()
    await expect(page.locator('[data-cy="password-error"]')).toBeVisible()
  })

  test('should handle invalid credentials consistently', async ({ page }) => {
    await page.fill('[data-cy="email-input"]', 'invalid@example.com')
    await page.fill('[data-cy="password-input"]', 'wrongpassword')
    await page.click('[data-cy="login-button"]')
    
    await expect(page.locator('[data-cy="error-message"]')).toBeVisible()
    await expect(page.locator('[data-cy="error-message"]')).toContainText('Invalid credentials')
  })

  test('should maintain responsive design on mobile', async ({ page, browserName }) => {
    test.skip(browserName !== 'Mobile Chrome' && browserName !== 'Mobile Safari')
    
    await expect(page.locator('[data-cy="login-form"]')).toBeVisible()
    await expect(page.locator('[data-cy="email-input"]')).toBeVisible()
    await expect(page.locator('[data-cy="password-input"]')).toBeVisible()
    await expect(page.locator('[data-cy="login-button"]')).toBeVisible()
    
    // Check that form is properly sized for mobile
    const formBox = await page.locator('[data-cy="login-form"]').boundingBox()
    expect(formBox.width).toBeLessThanOrEqual(400)
  })

  test('should support keyboard navigation', async ({ page }) => {
    await page.focus('[data-cy="email-input"]')
    await page.fill('[data-cy="email-input"]', process.env.TEST_USER_EMAIL || 'test@example.com')
    await page.keyboard.press('Tab')
    
    await expect(page.locator('[data-cy="password-input"]')).toBeFocused()
    
    await page.fill('[data-cy="password-input"]', process.env.TEST_USER_PASSWORD || 'testpass123')
    await page.keyboard.press('Enter')
    
    await expect(page).toHaveURL(/.*dashboard/)
  })

  test('should handle form submission with Enter key', async ({ page }) => {
    await page.fill('[data-cy="email-input"]', process.env.TEST_USER_EMAIL || 'test@example.com')
    await page.fill('[data-cy="password-input"]', process.env.TEST_USER_PASSWORD || 'testpass123')
    await page.keyboard.press('Enter')
    
    await expect(page).toHaveURL(/.*dashboard/)
  })

  test('should show loading state during login', async ({ page }) => {
    // Mock slow API response
    await page.route('**/api/public/auth/login/', async route => {
      await new Promise(resolve => setTimeout(resolve, 1000))
      await route.continue()
    })
    
    await page.fill('[data-cy="email-input"]', process.env.TEST_USER_EMAIL || 'test@example.com')
    await page.fill('[data-cy="password-input"]', process.env.TEST_USER_PASSWORD || 'testpass123')
    await page.click('[data-cy="login-button"]')
    
    await expect(page.locator('[data-cy="login-button"]')).toBeDisabled()
    await expect(page.locator('[data-cy="loading-spinner"]')).toBeVisible()
  })

  test('should handle network errors gracefully', async ({ page }) => {
    // Mock network error
    await page.route('**/api/public/auth/login/', route => {
      route.abort('failed')
    })
    
    await page.fill('[data-cy="email-input"]', process.env.TEST_USER_EMAIL || 'test@example.com')
    await page.fill('[data-cy="password-input"]', process.env.TEST_USER_PASSWORD || 'testpass123')
    await page.click('[data-cy="login-button"]')
    
    await expect(page.locator('[data-cy="error-message"]')).toBeVisible()
    await expect(page.locator('[data-cy="error-message"]')).toContainText('Network error')
  })

  test('should persist login state across page refreshes', async ({ page }) => {
    // Login first
    await page.fill('[data-cy="email-input"]', process.env.TEST_USER_EMAIL || 'test@example.com')
    await page.fill('[data-cy="password-input"]', process.env.TEST_USER_PASSWORD || 'testpass123')
    await page.click('[data-cy="login-button"]')
    
    await expect(page).toHaveURL(/.*dashboard/)
    
    // Refresh page
    await page.reload()
    
    await expect(page).toHaveURL(/.*dashboard/)
    await expect(page.locator('[data-cy="user-menu"]')).toBeVisible()
  })

  test('should logout successfully', async ({ page }) => {
    // Login first
    await page.fill('[data-cy="email-input"]', process.env.TEST_USER_EMAIL || 'test@example.com')
    await page.fill('[data-cy="password-input"]', process.env.TEST_USER_PASSWORD || 'testpass123')
    await page.click('[data-cy="login-button"]')
    
    await expect(page).toHaveURL(/.*dashboard/)
    
    // Logout
    await page.click('[data-cy="user-menu"]')
    await page.click('[data-cy="logout-button"]')
    
    await expect(page).toHaveURL(/.*auth\/login/)
    await expect(page.locator('[data-cy="login-form"]')).toBeVisible()
  })

  test('should redirect unauthenticated users to login', async ({ page }) => {
    await page.goto('/dashboard')
    
    await expect(page).toHaveURL(/.*auth\/login/)
    await expect(page.locator('[data-cy="login-form"]')).toBeVisible()
  })

  test('should be accessible across browsers', async ({ page }) => {
    // Check for proper form labels
    await expect(page.locator('[data-cy="email-input"]')).toHaveAttribute('aria-label')
    await expect(page.locator('[data-cy="password-input"]')).toHaveAttribute('aria-label')
    
    // Check for proper heading structure
    await expect(page.locator('h1')).toBeVisible()
    
    // Check for proper form structure
    await expect(page.locator('form')).toBeVisible()
    await expect(page.locator('[data-cy="login-button"]')).toHaveAttribute('type', 'submit')
  })
})
