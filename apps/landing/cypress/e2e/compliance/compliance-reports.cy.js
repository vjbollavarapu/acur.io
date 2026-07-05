describe('Compliance Report Generation', () => {
  beforeEach(() => {
    cy.userLogin()
    cy.navigateToModule('compliance')
  })

  it('should display compliance dashboard', () => {
    cy.get('[data-cy="compliance-dashboard"]').should('be.visible')
    cy.get('[data-cy="compliance-summary-cards"]').should('be.visible')
    cy.get('[data-cy="compliance-rules-list"]').should('be.visible')
    cy.get('[data-cy="recent-checks"]').should('be.visible')
  })

  it('should show compliance summary metrics', () => {
    cy.get('[data-cy="total-checks"]').should('be.visible')
    cy.get('[data-cy="passed-checks"]').should('be.visible')
    cy.get('[data-cy="failed-checks"]').should('be.visible')
    cy.get('[data-cy="compliance-rate"]').should('be.visible')
    
    // Check that metrics are numeric
    cy.get('[data-cy="total-checks"]').should('contain.text', /\d+/)
    cy.get('[data-cy="compliance-rate"]').should('contain.text', '%')
  })

  it('should run compliance check on transaction', () => {
    cy.get('[data-cy="run-compliance-check"]').click()
    
    // Select transaction
    cy.get('[data-cy="transaction-selector"]').click()
    cy.get('[data-cy="transaction-item"]').first().click()
    
    // Configure check options
    cy.get('[data-cy="check-all-rules"]').check()
    cy.get('[data-cy="include-ai-analysis"]').check()
    
    cy.get('[data-cy="start-check-button"]').click()
    
    // Check progress
    cy.get('[data-cy="compliance-progress"]').should('be.visible')
    cy.get('[data-cy="compliance-progress"]').should('contain', 'Checking compliance')
    
    // Wait for completion
    cy.get('[data-cy="compliance-results"]', { timeout: 10000 }).should('be.visible')
    
    // Check results
    cy.get('[data-cy="compliance-status"]').should('be.visible')
    cy.get('[data-cy="failed-rules"]').should('be.visible')
    cy.get('[data-cy="ai-recommendations"]').should('be.visible')
  })

  it('should generate tax summary report', () => {
    cy.get('[data-cy="generate-report-button"]').click()
    
    cy.get('[data-cy="report-type-selector"]').click()
    cy.get('[data-cy="tax-summary-report"]').click()
    
    // Configure report settings
    cy.get('[data-cy="report-period-start"]').type('2024-01-01')
    cy.get('[data-cy="report-period-end"]').type('2024-12-31')
    
    cy.get('[data-cy="include-breakdown"]').check()
    cy.get('[data-cy="include-recommendations"]').check()
    cy.get('[data-cy="include-charts"]').check()
    
    // Select format
    cy.get('[data-cy="report-format-pdf"]').check()
    
    cy.get('[data-cy="generate-report-confirm"]').click()
    
    // Check generation progress
    cy.get('[data-cy="report-generation-progress"]').should('be.visible')
    
    // Wait for completion
    cy.get('[data-cy="report-ready"]', { timeout: 15000 }).should('be.visible')
    cy.get('[data-cy="download-report-button"]').should('be.visible')
    cy.get('[data-cy="report-preview"]').should('be.visible')
  })

  it('should generate compliance health score report', () => {
    cy.get('[data-cy="generate-report-button"]').click()
    
    cy.get('[data-cy="report-type-selector"]').click()
    cy.get('[data-cy="health-score-report"]').click()
    
    // Configure settings
    cy.get('[data-cy="report-period-start"]').type('2024-01-01')
    cy.get('[data-cy="report-period-end"]').type('2024-12-31')
    
    cy.get('[data-cy="include-trends"]').check()
    cy.get('[data-cy="include-benchmarks"]').check()
    cy.get('[data-cy="include-recommendations"]').check()
    
    cy.get('[data-cy="report-format-excel"]').check()
    
    cy.get('[data-cy="generate-report-confirm"]').click()
    
    cy.get('[data-cy="report-generation-progress"]').should('be.visible')
    cy.get('[data-cy="report-ready"]', { timeout: 15000 }).should('be.visible')
    
    // Check report content
    cy.get('[data-cy="health-score"]').should('be.visible')
    cy.get('[data-cy="compliance-trends"]').should('be.visible')
    cy.get('[data-cy="risk-factors"]').should('be.visible')
  })

  it('should generate filing checklist report', () => {
    cy.get('[data-cy="generate-report-button"]').click()
    
    cy.get('[data-cy="report-type-selector"]').click()
    cy.get('[data-cy="filing-checklist-report"]').click()
    
    // Configure checklist
    cy.get('[data-cy="tax-type-vat"]').check()
    cy.get('[data-cy="tax-type-income"]').check()
    cy.get('[data-cy="tax-type-payroll"]').check()
    
    cy.get('[data-cy="include-deadlines"]').check()
    cy.get('[data-cy="include-documents"]').check()
    cy.get('[data-cy="include-status"]').check()
    
    cy.get('[data-cy="report-format-pdf"]').check()
    
    cy.get('[data-cy="generate-report-confirm"]').click()
    
    cy.get('[data-cy="report-generation-progress"]').should('be.visible')
    cy.get('[data-cy="report-ready"]', { timeout: 15000 }).should('be.visible')
    
    // Check checklist content
    cy.get('[data-cy="filing-checklist"]').should('be.visible')
    cy.get('[data-cy="deadline-items"]').should('be.visible')
    cy.get('[data-cy="document-requirements"]').should('be.visible')
  })

  it('should export reports in multiple formats', () => {
    // Generate a report first
    cy.get('[data-cy="generate-report-button"]').click()
    cy.get('[data-cy="report-type-selector"]').click()
    cy.get('[data-cy="tax-summary-report"]').click()
    cy.get('[data-cy="generate-report-confirm"]').click()
    cy.get('[data-cy="report-ready"]', { timeout: 15000 }).should('be.visible')
    
    // Test PDF export
    cy.get('[data-cy="download-pdf-button"]').click()
    cy.checkNotification('PDF report downloaded successfully')
    
    // Test Excel export
    cy.get('[data-cy="download-excel-button"]').click()
    cy.checkNotification('Excel report downloaded successfully')
    
    // Test JSON export
    cy.get('[data-cy="download-json-button"]').click()
    cy.checkNotification('JSON report downloaded successfully')
  })

  it('should schedule recurring reports', () => {
    cy.get('[data-cy="schedule-report-button"]').click()
    
    cy.get('[data-cy="report-type-selector"]').click()
    cy.get('[data-cy="tax-summary-report"]').click()
    
    // Configure schedule
    cy.get('[data-cy="schedule-frequency"]').select('Monthly')
    cy.get('[data-cy="schedule-day"]').select('1')
    cy.get('[data-cy="schedule-time"]').type('09:00')
    
    // Configure recipients
    cy.get('[data-cy="email-recipients"]').type('admin@example.com,finance@example.com')
    
    // Configure report settings
    cy.get('[data-cy="auto-generate"]').check()
    cy.get('[data-cy="include-summary"]').check()
    
    cy.get('[data-cy="save-schedule-button"]').click()
    
    cy.checkNotification('Report schedule created successfully')
    
    // Check scheduled reports list
    cy.get('[data-cy="scheduled-reports"]').should('be.visible')
    cy.get('[data-cy="scheduled-report-item"]').should('contain', 'Tax Summary Report')
    cy.get('[data-cy="scheduled-report-item"]').should('contain', 'Monthly')
  })

  it('should manage compliance rules', () => {
    cy.get('[data-cy="manage-rules-button"]').click()
    
    // Create new rule
    cy.get('[data-cy="create-rule-button"]').click()
    
    cy.get('[data-cy="rule-name"]').type('Test VAT Rule')
    cy.get('[data-cy="rule-description"]').type('Test rule for VAT compliance')
    cy.get('[data-cy="rule-condition"]').type('amount > 100 and tax_code == "VAT"')
    cy.get('[data-cy="rule-action"]').select('require_invoice')
    cy.get('[data-cy="rule-severity"]').select('error')
    
    cy.get('[data-cy="save-rule-button"]').click()
    
    cy.checkNotification('Compliance rule created successfully')
    
    // Check rule in list
    cy.get('[data-cy="rules-list"]').should('contain', 'Test VAT Rule')
    
    // Edit rule
    cy.get('[data-cy="rule-item"]').contains('Test VAT Rule').click()
    cy.get('[data-cy="edit-rule-button"]').click()
    
    cy.get('[data-cy="rule-severity"]').select('warning')
    cy.get('[data-cy="save-rule-button"]').click()
    
    cy.checkNotification('Compliance rule updated successfully')
    
    // Delete rule
    cy.get('[data-cy="rule-item"]').contains('Test VAT Rule').click()
    cy.get('[data-cy="delete-rule-button"]').click()
    cy.get('[data-cy="confirm-delete"]').click()
    
    cy.checkNotification('Compliance rule deleted successfully')
  })

  it('should show compliance analytics', () => {
    cy.get('[data-cy="compliance-analytics-tab"]').click()
    
    cy.get('[data-cy="compliance-trend-chart"]').should('be.visible')
    cy.get('[data-cy="rule-performance-chart"]').should('be.visible')
    cy.get('[data-cy="risk-distribution-chart"]').should('be.visible')
    
    // Check chart interactions
    cy.get('[data-cy="compliance-trend-chart"]').click()
    cy.get('[data-cy="chart-tooltip"]').should('be.visible')
    
    // Test date range filter
    cy.get('[data-cy="date-range-filter"]').click()
    cy.get('[data-cy="last-30-days"]').click()
    
    cy.get('[data-cy="compliance-trend-chart"]').should('be.visible')
  })

  it('should handle AI-powered compliance analysis', () => {
    cy.get('[data-cy="ai-analysis-button"]').click()
    
    // Select transactions for AI analysis
    cy.get('[data-cy="transaction-selector"]').click()
    cy.get('[data-cy="transaction-item"]').check({ multiple: true })
    
    cy.get('[data-cy="start-ai-analysis"]').click()
    
    // Check AI analysis progress
    cy.get('[data-cy="ai-analysis-progress"]').should('be.visible')
    cy.get('[data-cy="ai-analysis-progress"]').should('contain', 'Analyzing')
    
    // Wait for completion
    cy.get('[data-cy="ai-analysis-results"]', { timeout: 20000 }).should('be.visible')
    
    // Check AI recommendations
    cy.get('[data-cy="ai-recommendations"]').should('be.visible')
    cy.get('[data-cy="ai-risk-assessment"]').should('be.visible')
    cy.get('[data-cy="ai-compliance-score"]').should('be.visible')
    
    // Check recommendation details
    cy.get('[data-cy="ai-recommendation-item"]').first().click()
    cy.get('[data-cy="recommendation-details"]').should('be.visible')
    cy.get('[data-cy="recommendation-actions"]').should('be.visible')
  })

  it('should handle compliance errors gracefully', () => {
    // Mock API error
    cy.intercept('POST', '**/api/tenant/compliance/check/', {
      statusCode: 500,
      body: { error: 'Internal server error' }
    }).as('complianceError')
    
    cy.get('[data-cy="run-compliance-check"]').click()
    cy.get('[data-cy="start-check-button"]').click()
    
    cy.wait('@complianceError')
    cy.get('[data-cy="error-message"]').should('be.visible')
    cy.get('[data-cy="error-message"]').should('contain', 'Compliance check failed')
  })

  it('should support bulk compliance operations', () => {
    // Select multiple transactions
    cy.get('[data-cy="transaction-checkbox"]').check({ multiple: true })
    
    cy.get('[data-cy="bulk-actions"]').should('be.visible')
    cy.get('[data-cy="bulk-compliance-check"]').should('be.visible')
    cy.get('[data-cy="bulk-export"]').should('be.visible')
    
    // Test bulk compliance check
    cy.get('[data-cy="bulk-compliance-check"]').click()
    
    cy.get('[data-cy="bulk-check-dialog"]').should('be.visible')
    cy.get('[data-cy="check-all-rules"]').check()
    cy.get('[data-cy="confirm-bulk-check"]').click()
    
    cy.get('[data-cy="bulk-check-progress"]').should('be.visible')
    cy.get('[data-cy="bulk-check-results"]', { timeout: 15000 }).should('be.visible')
  })

  it('should check page performance', () => {
    cy.checkPerformance()
  })

  it('should be accessible', () => {
    // Check for proper form labels
    cy.get('label[for]').should('exist')
    
    // Check for proper heading structure
    cy.get('h1, h2, h3').should('exist')
    
    // Check for proper button labels
    cy.get('button').should('have.attr', 'aria-label')
    
    // Check for proper table headers
    cy.get('table th').should('exist')
    
    // Check for proper form validation
    cy.get('input[required]').should('have.attr', 'aria-required', 'true')
  })
})
