describe('Data Upload & Reconciliation', () => {
  beforeEach(() => {
    cy.userLogin()
    cy.navigateToModule('integrations')
  })

  it('should display data import interface', () => {
    cy.get('[data-cy="data-import-tabs"]').should('be.visible')
    cy.get('[data-cy="csv-upload-tab"]').should('be.visible')
    cy.get('[data-cy="excel-upload-tab"]').should('be.visible')
    cy.get('[data-cy="json-upload-tab"]').should('be.visible')
    cy.get('[data-cy="pdf-upload-tab"]').should('be.visible')
  })

  it('should upload CSV file successfully', () => {
    // Create test CSV data
    const csvData = `Date,Description,Amount,Account,Category
2024-01-01,Test Transaction 1,100.00,Checking,Income
2024-01-02,Test Transaction 2,-50.00,Checking,Expense
2024-01-03,Test Transaction 3,25.50,Savings,Income`

    cy.get('[data-cy="csv-upload-tab"]').click()
    cy.get('[data-cy="file-upload-dropzone"]').should('be.visible')
    
    // Upload file using drag and drop
    cy.dragAndDropFile('[data-cy="file-upload-dropzone"]', 'test-data.csv', 'text/csv')
    
    // Check file preview
    cy.get('[data-cy="file-preview"]').should('be.visible')
    cy.get('[data-cy="file-preview"]').should('contain', '3 records found')
    
    // Start import
    cy.get('[data-cy="start-import-button"]').click()
    
    // Check import progress
    cy.get('[data-cy="import-progress"]').should('be.visible')
    cy.get('[data-cy="import-progress"]').should('contain', 'Importing')
    
    // Wait for completion
    cy.get('[data-cy="import-success"]', { timeout: 10000 }).should('be.visible')
    cy.get('[data-cy="import-success"]').should('contain', 'Successfully imported 3 records')
  })

  it('should handle CSV upload errors gracefully', () => {
    // Create invalid CSV data
    const invalidCsvData = `Invalid,Headers
invalid-data,more-invalid-data`

    cy.get('[data-cy="csv-upload-tab"]').click()
    
    cy.dragAndDropFile('[data-cy="file-upload-dropzone"]', 'invalid-data.csv', 'text/csv')
    
    cy.get('[data-cy="file-preview"]').should('be.visible')
    cy.get('[data-cy="validation-errors"]').should('be.visible')
    cy.get('[data-cy="validation-errors"]').should('contain', 'Missing required headers')
    
    cy.get('[data-cy="start-import-button"]').should('be.disabled')
  })

  it('should upload Excel file successfully', () => {
    cy.get('[data-cy="excel-upload-tab"]').click()
    cy.get('[data-cy="file-upload-dropzone"]').should('be.visible')
    
    // Mock Excel file upload
    cy.fixture('test-data.xlsx', 'binary').then((fileContent) => {
      const blob = new Blob([fileContent], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
      const file = new File([blob], 'test-data.xlsx', { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
      
      cy.get('[data-cy="file-upload-input"]').then(input => {
        const dataTransfer = new DataTransfer()
        dataTransfer.items.add(file)
        input[0].files = dataTransfer.files
        input.trigger('change', { dataTransfer })
      })
    })
    
    cy.get('[data-cy="file-preview"]').should('be.visible')
    cy.get('[data-cy="start-import-button"]').click()
    
    cy.get('[data-cy="import-success"]', { timeout: 10000 }).should('be.visible')
  })

  it('should upload JSON file successfully', () => {
    cy.get('[data-cy="json-upload-tab"]').click()
    cy.get('[data-cy="file-upload-dropzone"]').should('be.visible')
    
    // Create test JSON data
    const jsonData = [
      {
        date: '2024-01-01',
        description: 'Test Transaction 1',
        amount: 100.00,
        account: 'Checking',
        category: 'Income'
      },
      {
        date: '2024-01-02',
        description: 'Test Transaction 2',
        amount: -50.00,
        account: 'Checking',
        category: 'Expense'
      }
    ]
    
    cy.dragAndDropFile('[data-cy="file-upload-dropzone"]', 'test-data.json', 'application/json')
    
    cy.get('[data-cy="file-preview"]').should('be.visible')
    cy.get('[data-cy="start-import-button"]').click()
    
    cy.get('[data-cy="import-success"]', { timeout: 10000 }).should('be.visible')
  })

  it('should validate file size limits', () => {
    cy.get('[data-cy="csv-upload-tab"]').click()
    
    // Mock large file
    const largeData = 'x'.repeat(10 * 1024 * 1024) // 10MB
    cy.dragAndDropFile('[data-cy="file-upload-dropzone"]', 'large-file.csv', 'text/csv')
    
    cy.get('[data-cy="file-size-error"]').should('be.visible')
    cy.get('[data-cy="file-size-error"]').should('contain', 'File size exceeds limit')
    cy.get('[data-cy="start-import-button"]').should('be.disabled')
  })

  it('should show import history', () => {
    cy.get('[data-cy="import-history-tab"]').click()
    
    cy.get('[data-cy="import-history-list"]').should('be.visible')
    cy.get('[data-cy="import-history-item"]').should('have.length.greaterThan', 0)
    
    // Check import status
    cy.get('[data-cy="import-status-completed"]').should('exist')
  })

  it('should navigate to reconciliation after import', () => {
    // First import some data
    cy.get('[data-cy="csv-upload-tab"]').click()
    cy.dragAndDropFile('[data-cy="file-upload-dropzone"]', 'test-data.csv', 'text/csv')
    cy.get('[data-cy="start-import-button"]').click()
    cy.get('[data-cy="import-success"]', { timeout: 10000 }).should('be.visible')
    
    // Navigate to reconciliation
    cy.get('[data-cy="go-to-reconciliation-button"]').click()
    
    cy.url().should('include', '/modules/reconciliation')
    cy.get('[data-cy="reconciliation-dashboard"]').should('be.visible')
  })

  it('should run reconciliation process', () => {
    cy.navigateToModule('reconciliation')
    
    cy.get('[data-cy="start-reconciliation-button"]').click()
    
    // Configure reconciliation settings
    cy.get('[data-cy="date-range-start"]').type('2024-01-01')
    cy.get('[data-cy="date-range-end"]').type('2024-12-31')
    
    cy.get('[data-cy="exact-match-checkbox"]').check()
    cy.get('[data-cy="tolerance-match-checkbox"]').check()
    cy.get('[data-cy="fuzzy-match-checkbox"]').check()
    
    cy.get('[data-cy="run-reconciliation-button"]').click()
    
    // Check reconciliation progress
    cy.get('[data-cy="reconciliation-progress"]').should('be.visible')
    cy.get('[data-cy="reconciliation-progress"]').should('contain', 'Processing')
    
    // Wait for completion
    cy.get('[data-cy="reconciliation-complete"]', { timeout: 15000 }).should('be.visible')
    
    // Check results
    cy.get('[data-cy="matched-transactions"]').should('be.visible')
    cy.get('[data-cy="unmatched-transactions"]').should('be.visible')
    cy.get('[data-cy="match-rate"]').should('be.visible')
  })

  it('should handle unmatched transactions', () => {
    cy.navigateToModule('reconciliation')
    
    // Run reconciliation first
    cy.get('[data-cy="start-reconciliation-button"]').click()
    cy.get('[data-cy="run-reconciliation-button"]').click()
    cy.get('[data-cy="reconciliation-complete"]', { timeout: 15000 }).should('be.visible')
    
    // Check unmatched transactions
    cy.get('[data-cy="unmatched-transactions"]').click()
    
    cy.get('[data-cy="unmatched-transaction-item"]').should('have.length.greaterThan', 0)
    
    // Try manual matching
    cy.get('[data-cy="unmatched-transaction-item"]').first().click()
    cy.get('[data-cy="manual-match-button"]').click()
    
    cy.get('[data-cy="match-candidates"]').should('be.visible')
    cy.get('[data-cy="match-candidate"]').first().click()
    cy.get('[data-cy="confirm-match-button"]').click()
    
    cy.checkNotification('Transaction matched successfully')
  })

  it('should generate reconciliation report', () => {
    cy.navigateToModule('reconciliation')
    
    // Run reconciliation first
    cy.get('[data-cy="start-reconciliation-button"]').click()
    cy.get('[data-cy="run-reconciliation-button"]').click()
    cy.get('[data-cy="reconciliation-complete"]', { timeout: 15000 }).should('be.visible')
    
    // Generate report
    cy.get('[data-cy="generate-report-button"]').click()
    
    cy.get('[data-cy="report-options"]').should('be.visible')
    cy.get('[data-cy="report-format-pdf"]').check()
    cy.get('[data-cy="include-summary"]').check()
    cy.get('[data-cy="include-details"]').check()
    
    cy.get('[data-cy="generate-report-confirm"]').click()
    
    // Check report generation progress
    cy.get('[data-cy="report-progress"]').should('be.visible')
    
    // Wait for completion and download
    cy.get('[data-cy="report-ready"]', { timeout: 10000 }).should('be.visible')
    cy.get('[data-cy="download-report-button"]').should('be.visible')
  })

  it('should show reconciliation analytics', () => {
    cy.navigateToModule('reconciliation')
    
    cy.get('[data-cy="reconciliation-analytics"]').should('be.visible')
    cy.get('[data-cy="match-rate-chart"]').should('be.visible')
    cy.get('[data-cy="transaction-trend-chart"]').should('be.visible')
    cy.get('[data-cy="reconciliation-summary"]').should('be.visible')
    
    // Check summary metrics
    cy.get('[data-cy="total-transactions"]').should('be.visible')
    cy.get('[data-cy="matched-transactions"]').should('be.visible')
    cy.get('[data-cy="unmatched-transactions"]').should('be.visible')
    cy.get('[data-cy="match-percentage"]').should('be.visible')
  })

  it('should handle reconciliation errors gracefully', () => {
    cy.navigateToModule('reconciliation')
    
    // Mock API error
    cy.intercept('POST', '**/api/tenant/reconciliation/run/', {
      statusCode: 500,
      body: { error: 'Internal server error' }
    }).as('reconciliationError')
    
    cy.get('[data-cy="start-reconciliation-button"]').click()
    cy.get('[data-cy="run-reconciliation-button"]').click()
    
    cy.wait('@reconciliationError')
    cy.get('[data-cy="error-message"]').should('be.visible')
    cy.get('[data-cy="error-message"]').should('contain', 'Reconciliation failed')
  })

  it('should support batch operations', () => {
    cy.navigateToModule('reconciliation')
    
    // Select multiple transactions
    cy.get('[data-cy="transaction-checkbox"]').check({ multiple: true })
    
    cy.get('[data-cy="batch-actions"]').should('be.visible')
    cy.get('[data-cy="batch-match-button"]').should('be.visible')
    cy.get('[data-cy="batch-export-button"]').should('be.visible')
    
    // Test batch matching
    cy.get('[data-cy="batch-match-button"]').click()
    cy.get('[data-cy="batch-match-dialog"]').should('be.visible')
    cy.get('[data-cy="confirm-batch-match"]').click()
    
    cy.checkNotification('Batch matching completed')
  })

  it('should check page performance', () => {
    cy.checkPerformance()
  })

  it('should be accessible', () => {
    cy.get('[data-cy="file-upload-dropzone"]').should('have.attr', 'role', 'button')
    cy.get('[data-cy="file-upload-dropzone"]').should('have.attr', 'aria-label')
    
    // Check for proper form labels
    cy.get('label[for]').should('exist')
    
    // Check for proper heading structure
    cy.get('h1, h2, h3').should('exist')
  })
})
