/// <reference types="cypress" />

describe('File Upload', () => {
  beforeEach(() => {
    cy.fixture('test-data').then((data) => {
      cy.login(data.users.client.email, data.users.client.password)
    })
    cy.visit('/dashboard')
  })

  it('should display upload interface', () => {
    cy.get('[data-cy=upload-button]').click()
    cy.get('[data-cy=upload-modal]').should('be.visible')
    cy.get('[data-cy=file-input]').should('be.visible')
    cy.get('[data-cy=upload-form]').should('be.visible')
  })

  it('should accept CSV file upload', () => {
    cy.get('[data-cy=upload-button]').click()
    cy.get('[data-cy=file-input]').selectFile('cypress/fixtures/test-transactions.csv', { force: true })
    
    cy.get('[data-cy=file-preview]').should('be.visible')
    cy.get('[data-cy=file-preview]').should('contain', 'test-transactions.csv')
    cy.get('[data-cy=upload-submit]').should('be.enabled')
  })

  it('should show file validation errors', () => {
    cy.get('[data-cy=upload-button]').click()
    
    // Try to upload invalid file type
    cy.get('[data-cy=file-input]').selectFile('cypress/fixtures/test-data.json', { force: true })
    
    cy.get('[data-cy=file-error]').should('be.visible')
    cy.get('[data-cy=file-error]').should('contain', 'Invalid file type')
  })

  it('should show file size validation', () => {
    cy.get('[data-cy=upload-button]').click()
    
    // Create a large file (simulate)
    cy.get('[data-cy=file-input]').then(($input) => {
      const file = new File(['x'.repeat(10 * 1024 * 1024)], 'large-file.csv', { type: 'text/csv' })
      const dataTransfer = new DataTransfer()
      dataTransfer.items.add(file)
      $input[0].files = dataTransfer.files
      $input.trigger('change')
    })
    
    cy.get('[data-cy=file-error]').should('be.visible')
    cy.get('[data-cy=file-error]').should('contain', 'File too large')
  })

  it('should display upload progress', () => {
    cy.get('[data-cy=upload-button]').click()
    cy.get('[data-cy=file-input]').selectFile('cypress/fixtures/test-transactions.csv', { force: true })
    
    // Intercept upload request to simulate progress
    cy.intercept('POST', '/api/tenant/transactions/upload/**', { delay: 2000 }).as('uploadRequest')
    
    cy.get('[data-cy=upload-submit]').click()
    cy.get('[data-cy=upload-progress]').should('be.visible')
    
    cy.wait('@uploadRequest')
    cy.get('[data-cy=upload-success]').should('be.visible')
  })

  it('should handle upload errors gracefully', () => {
    cy.get('[data-cy=upload-button]').click()
    cy.get('[data-cy=file-input]').selectFile('cypress/fixtures/test-transactions.csv', { force: true })
    
    // Intercept upload request to simulate error
    cy.intercept('POST', '/api/tenant/transactions/upload/**', { statusCode: 500 }).as('uploadError')
    
    cy.get('[data-cy=upload-submit]').click()
    cy.wait('@uploadError')
    
    cy.get('[data-cy=upload-error]').should('be.visible')
    cy.get('[data-cy=retry-button]').should('be.visible')
  })

  it('should show file mapping interface', () => {
    cy.get('[data-cy=upload-button]').click()
    cy.get('[data-cy=file-input]').selectFile('cypress/fixtures/test-transactions.csv', { force: true })
    cy.get('[data-cy=upload-submit]').click()
    
    // Should show field mapping interface
    cy.get('[data-cy=field-mapping]').should('be.visible')
    cy.get('[data-cy=date-field]').should('be.visible')
    cy.get('[data-cy=amount-field]').should('be.visible')
    cy.get('[data-cy=description-field]').should('be.visible')
  })

  it('should allow field mapping configuration', () => {
    cy.get('[data-cy=upload-button]').click()
    cy.get('[data-cy=file-input]').selectFile('cypress/fixtures/test-transactions.csv', { force: true })
    cy.get('[data-cy=upload-submit]').click()
    
    // Configure field mapping
    cy.get('[data-cy=date-field]').select('Date')
    cy.get('[data-cy=amount-field]').select('Amount')
    cy.get('[data-cy=description-field]').select('Description')
    
    cy.get('[data-cy=confirm-mapping]').click()
    cy.get('[data-cy=mapping-success]').should('be.visible')
  })

  it('should show data preview before import', () => {
    cy.get('[data-cy=upload-button]').click()
    cy.get('[data-cy=file-input]').selectFile('cypress/fixtures/test-transactions.csv', { force: true })
    cy.get('[data-cy=upload-submit]').click()
    
    // Should show data preview
    cy.get('[data-cy=data-preview]').should('be.visible')
    cy.get('[data-cy=preview-table]').should('be.visible')
    cy.get('[data-cy=preview-row]').should('have.length.at.least', 1)
  })

  it('should handle batch import', () => {
    cy.get('[data-cy=upload-button]').click()
    cy.get('[data-cy=file-input]').selectFile('cypress/fixtures/test-transactions.csv', { force: true })
    cy.get('[data-cy=upload-submit]').click()
    
    // Configure and confirm import
    cy.get('[data-cy=date-field]').select('Date')
    cy.get('[data-cy=amount-field]').select('Amount')
    cy.get('[data-cy=description-field]').select('Description')
    cy.get('[data-cy=confirm-mapping]').click()
    
    // Start batch import
    cy.get('[data-cy=start-import]').click()
    cy.get('[data-cy=import-progress]').should('be.visible')
    
    // Wait for completion
    cy.get('[data-cy=import-complete]').should('be.visible')
    cy.get('[data-cy=imported-count]').should('be.visible')
  })

  it('should show import results and statistics', () => {
    cy.get('[data-cy=upload-button]').click()
    cy.get('[data-cy=file-input]').selectFile('cypress/fixtures/test-transactions.csv', { force: true })
    cy.get('[data-cy=upload-submit]').click()
    
    // Complete import process
    cy.get('[data-cy=date-field]').select('Date')
    cy.get('[data-cy=amount-field]').select('Amount')
    cy.get('[data-cy=description-field]').select('Description')
    cy.get('[data-cy=confirm-mapping]').click()
    cy.get('[data-cy=start-import]').click()
    
    // Check results
    cy.get('[data-cy=import-results]').should('be.visible')
    cy.get('[data-cy=success-count]').should('be.visible')
    cy.get('[data-cy=error-count]').should('be.visible')
    cy.get('[data-cy=duplicate-count]').should('be.visible')
  })

  it('should allow drag and drop upload', () => {
    cy.get('[data-cy=upload-button]').click()
    
    // Test drag and drop
    cy.get('[data-cy=drop-zone]').should('be.visible')
    
    cy.get('[data-cy=drop-zone]').selectFile('cypress/fixtures/test-transactions.csv', { 
      action: 'drag-drop',
      force: true 
    })
    
    cy.get('[data-cy=file-preview]').should('be.visible')
  })

  it('should support multiple file upload', () => {
    cy.get('[data-cy=upload-button]').click()
    
    // Upload multiple files
    cy.get('[data-cy=file-input]').selectFile([
      'cypress/fixtures/test-transactions.csv',
      'cypress/fixtures/test-transactions.json'
    ], { force: true })
    
    cy.get('[data-cy=file-list]').should('be.visible')
    cy.get('[data-cy=file-item]').should('have.length', 2)
  })

  it('should be responsive on mobile devices', () => {
    cy.setViewport('mobile')
    
    cy.get('[data-cy=upload-button]').click()
    cy.get('[data-cy=upload-modal]').should('be.visible')
    cy.get('[data-cy=file-input]').should('be.visible')
    
    // Test mobile file selection
    cy.get('[data-cy=file-input]').selectFile('cypress/fixtures/test-transactions.csv', { force: true })
    cy.get('[data-cy=file-preview]').should('be.visible')
  })
})
