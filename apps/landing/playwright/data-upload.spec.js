const { test, expect } = require('@playwright/test')

test.describe('Data Upload & Reconciliation - Cross Browser', () => {
  test.beforeEach(async ({ page }) => {
    // Login first
    await page.goto('/auth/login')
    await page.fill('[data-cy="email-input"]', process.env.TEST_USER_EMAIL || 'test@example.com')
    await page.fill('[data-cy="password-input"]', process.env.TEST_USER_PASSWORD || 'testpass123')
    await page.click('[data-cy="login-button"]')
    
    // Navigate to data upload
    await page.goto('/modules/integrations')
  })

  test('should display data import interface consistently', async ({ page, browserName }) => {
    await expect(page.locator('[data-cy="data-import-tabs"]')).toBeVisible()
    await expect(page.locator('[data-cy="csv-upload-tab"]')).toBeVisible()
    await expect(page.locator('[data-cy="excel-upload-tab"]')).toBeVisible()
    await expect(page.locator('[data-cy="json-upload-tab"]')).toBeVisible()
    await expect(page.locator('[data-cy="pdf-upload-tab"]')).toBeVisible()
  })

  test('should upload CSV file successfully on all browsers', async ({ page }) => {
    // Create test CSV data
    const csvData = `Date,Description,Amount,Account,Category
2024-01-01,Test Transaction 1,100.00,Checking,Income
2024-01-02,Test Transaction 2,-50.00,Checking,Expense
2024-01-03,Test Transaction 3,25.50,Savings,Income`

    await page.click('[data-cy="csv-upload-tab"]')
    await expect(page.locator('[data-cy="file-upload-dropzone"]')).toBeVisible()
    
    // Upload file using file input
    const fileInput = page.locator('[data-cy="file-upload-input"]')
    await fileInput.setInputFiles({
      name: 'test-data.csv',
      mimeType: 'text/csv',
      buffer: Buffer.from(csvData)
    })
    
    // Check file preview
    await expect(page.locator('[data-cy="file-preview"]')).toBeVisible()
    await expect(page.locator('[data-cy="file-preview"]')).toContainText('3 records found')
    
    // Start import
    await page.click('[data-cy="start-import-button"]')
    
    // Check import progress
    await expect(page.locator('[data-cy="import-progress"]')).toBeVisible()
    await expect(page.locator('[data-cy="import-progress"]')).toContainText('Importing')
    
    // Wait for completion
    await expect(page.locator('[data-cy="import-success"]')).toBeVisible({ timeout: 10000 })
    await expect(page.locator('[data-cy="import-success"]')).toContainText('Successfully imported 3 records')
  })

  test('should handle file upload errors consistently', async ({ page }) => {
    await page.click('[data-cy="csv-upload-tab"]')
    
    // Upload invalid file
    const invalidCsvData = `Invalid,Headers
invalid-data,more-invalid-data`

    const fileInput = page.locator('[data-cy="file-upload-input"]')
    await fileInput.setInputFiles({
      name: 'invalid-data.csv',
      mimeType: 'text/csv',
      buffer: Buffer.from(invalidCsvData)
    })
    
    await expect(page.locator('[data-cy="file-preview"]')).toBeVisible()
    await expect(page.locator('[data-cy="validation-errors"]')).toBeVisible()
    await expect(page.locator('[data-cy="validation-errors"]')).toContainText('Missing required headers')
    
    await expect(page.locator('[data-cy="start-import-button"]')).toBeDisabled()
  })

  test('should validate file size limits across browsers', async ({ page }) => {
    await page.click('[data-cy="csv-upload-tab"]')
    
    // Mock large file
    const largeData = 'x'.repeat(10 * 1024 * 1024) // 10MB
    
    const fileInput = page.locator('[data-cy="file-upload-input"]')
    await fileInput.setInputFiles({
      name: 'large-file.csv',
      mimeType: 'text/csv',
      buffer: Buffer.from(largeData)
    })
    
    await expect(page.locator('[data-cy="file-size-error"]')).toBeVisible()
    await expect(page.locator('[data-cy="file-size-error"]')).toContainText('File size exceeds limit')
    await expect(page.locator('[data-cy="start-import-button"]')).toBeDisabled()
  })

  test('should run reconciliation process consistently', async ({ page }) => {
    // First upload some data
    const csvData = `Date,Description,Amount,Account,Category
2024-01-01,Test Transaction 1,100.00,Checking,Income
2024-01-02,Test Transaction 2,-50.00,Checking,Expense`

    await page.click('[data-cy="csv-upload-tab"]')
    const fileInput = page.locator('[data-cy="file-upload-input"]')
    await fileInput.setInputFiles({
      name: 'test-data.csv',
      mimeType: 'text/csv',
      buffer: Buffer.from(csvData)
    })
    
    await page.click('[data-cy="start-import-button"]')
    await expect(page.locator('[data-cy="import-success"]')).toBeVisible({ timeout: 10000 })
    
    // Navigate to reconciliation
    await page.click('[data-cy="go-to-reconciliation-button"]')
    await expect(page).toHaveURL(/.*modules\/reconciliation/)
    
    // Start reconciliation
    await page.click('[data-cy="start-reconciliation-button"]')
    
    // Configure reconciliation settings
    await page.fill('[data-cy="date-range-start"]', '2024-01-01')
    await page.fill('[data-cy="date-range-end"]', '2024-12-31')
    
    await page.check('[data-cy="exact-match-checkbox"]')
    await page.check('[data-cy="tolerance-match-checkbox"]')
    await page.check('[data-cy="fuzzy-match-checkbox"]')
    
    await page.click('[data-cy="run-reconciliation-button"]')
    
    // Check reconciliation progress
    await expect(page.locator('[data-cy="reconciliation-progress"]')).toBeVisible()
    await expect(page.locator('[data-cy="reconciliation-progress"]')).toContainText('Processing')
    
    // Wait for completion
    await expect(page.locator('[data-cy="reconciliation-complete"]')).toBeVisible({ timeout: 15000 })
    
    // Check results
    await expect(page.locator('[data-cy="matched-transactions"]')).toBeVisible()
    await expect(page.locator('[data-cy="unmatched-transactions"]')).toBeVisible()
    await expect(page.locator('[data-cy="match-rate"]')).toBeVisible()
  })

  test('should generate reconciliation report consistently', async ({ page }) => {
    // Navigate to reconciliation
    await page.goto('/modules/reconciliation')
    
    // Run reconciliation first
    await page.click('[data-cy="start-reconciliation-button"]')
    await page.click('[data-cy="run-reconciliation-button"]')
    await expect(page.locator('[data-cy="reconciliation-complete"]')).toBeVisible({ timeout: 15000 })
    
    // Generate report
    await page.click('[data-cy="generate-report-button"]')
    
    await expect(page.locator('[data-cy="report-options"]')).toBeVisible()
    await page.check('[data-cy="report-format-pdf"]')
    await page.check('[data-cy="include-summary"]')
    await page.check('[data-cy="include-details"]')
    
    await page.click('[data-cy="generate-report-confirm"]')
    
    // Check report generation progress
    await expect(page.locator('[data-cy="report-progress"]')).toBeVisible()
    
    // Wait for completion and download
    await expect(page.locator('[data-cy="report-ready"]')).toBeVisible({ timeout: 10000 })
    await expect(page.locator('[data-cy="download-report-button"]')).toBeVisible()
  })

  test('should handle drag and drop file upload', async ({ page }) => {
    await page.click('[data-cy="csv-upload-tab"]')
    
    const csvData = `Date,Description,Amount,Account,Category
2024-01-01,Test Transaction,100.00,Checking,Income`

    const dropZone = page.locator('[data-cy="file-upload-dropzone"]')
    
    // Create a file buffer
    const fileBuffer = Buffer.from(csvData)
    
    // Simulate drag and drop
    await dropZone.dispatchEvent('dragover')
    await dropZone.dispatchEvent('drop', {
      dataTransfer: {
        files: [{
          name: 'test-data.csv',
          type: 'text/csv',
          buffer: fileBuffer
        }]
      }
    })
    
    await expect(page.locator('[data-cy="file-preview"]')).toBeVisible()
    await expect(page.locator('[data-cy="start-import-button"]')).toBeEnabled()
  })

  test('should show import history consistently', async ({ page }) => {
    await page.click('[data-cy="import-history-tab"]')
    
    await expect(page.locator('[data-cy="import-history-list"]')).toBeVisible()
    
    // Check if there are any import history items
    const historyItems = page.locator('[data-cy="import-history-item"]')
    const count = await historyItems.count()
    
    if (count > 0) {
      await expect(historyItems.first()).toBeVisible()
      await expect(page.locator('[data-cy="import-status-completed"]')).toBeVisible()
    }
  })

  test('should handle mobile file upload', async ({ page, browserName }) => {
    test.skip(browserName !== 'Mobile Chrome' && browserName !== 'Mobile Safari')
    
    await page.click('[data-cy="csv-upload-tab"]')
    
    // On mobile, file upload should still work
    const csvData = `Date,Description,Amount,Account,Category
2024-01-01,Test Transaction,100.00,Checking,Income`

    const fileInput = page.locator('[data-cy="file-upload-input"]')
    await fileInput.setInputFiles({
      name: 'test-data.csv',
      mimeType: 'text/csv',
      buffer: Buffer.from(csvData)
    })
    
    await expect(page.locator('[data-cy="file-preview"]')).toBeVisible()
    await expect(page.locator('[data-cy="start-import-button"]')).toBeEnabled()
  })

  test('should maintain responsive design on mobile', async ({ page, browserName }) => {
    test.skip(browserName !== 'Mobile Chrome' && browserName !== 'Mobile Safari')
    
    await expect(page.locator('[data-cy="data-import-tabs"]')).toBeVisible()
    
    // Check that tabs are properly sized for mobile
    const tabsBox = await page.locator('[data-cy="data-import-tabs"]').boundingBox()
    expect(tabsBox.width).toBeLessThanOrEqual(400)
    
    // Check that file upload area is properly sized
    const dropZoneBox = await page.locator('[data-cy="file-upload-dropzone"]').boundingBox()
    expect(dropZoneBox.width).toBeLessThanOrEqual(400)
  })

  test('should handle network errors gracefully', async ({ page }) => {
    // Mock API error
    await page.route('**/api/tenant/integrations/import/csv/', route => {
      route.fulfill({
        status: 500,
        body: JSON.stringify({ error: 'Internal server error' })
      })
    })
    
    await page.click('[data-cy="csv-upload-tab"]')
    
    const csvData = `Date,Description,Amount,Account,Category
2024-01-01,Test Transaction,100.00,Checking,Income`

    const fileInput = page.locator('[data-cy="file-upload-input"]')
    await fileInput.setInputFiles({
      name: 'test-data.csv',
      mimeType: 'text/csv',
      buffer: Buffer.from(csvData)
    })
    
    await page.click('[data-cy="start-import-button"]')
    
    await expect(page.locator('[data-cy="error-message"]')).toBeVisible()
    await expect(page.locator('[data-cy="error-message"]')).toContainText('Import failed')
  })

  test('should be accessible across browsers', async ({ page }) => {
    // Check for proper form labels
    await expect(page.locator('[data-cy="file-upload-dropzone"]')).toHaveAttribute('role', 'button')
    await expect(page.locator('[data-cy="file-upload-dropzone"]')).toHaveAttribute('aria-label')
    
    // Check for proper heading structure
    await expect(page.locator('h1, h2, h3')).toHaveCount({ min: 1 })
    
    // Check for proper button labels
    const buttons = page.locator('button')
    const buttonCount = await buttons.count()
    
    for (let i = 0; i < Math.min(buttonCount, 5); i++) {
      const button = buttons.nth(i)
      await expect(button).toHaveAttribute('aria-label')
    }
  })

  test('should check performance across browsers', async ({ page }) => {
    // Measure page load time
    const startTime = Date.now()
    await page.goto('/modules/integrations')
    await page.waitForLoadState('networkidle')
    const loadTime = Date.now() - startTime
    
    // Page should load within 3 seconds
    expect(loadTime).toBeLessThan(3000)
    
    // Check for console errors
    const errors = []
    page.on('console', msg => {
      if (msg.type() === 'error') {
        errors.push(msg.text())
      }
    })
    
    await page.reload()
    await page.waitForLoadState('networkidle')
    
    // Should not have critical console errors
    expect(errors.length).toBeLessThan(5)
  })
})
