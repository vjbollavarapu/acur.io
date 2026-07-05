/// <reference types="cypress" />

describe('Dashboard', () => {
  beforeEach(() => {
    cy.fixture('test-data').then((data) => {
      cy.login(data.users.client.email, data.users.client.password)
    })
    cy.visit('/dashboard')
  })

  it('should display dashboard header and navigation', () => {
    cy.get('[data-cy=dashboard-header]').should('be.visible')
    cy.get('[data-cy=user-menu]').should('be.visible')
    cy.get('[data-cy=sidebar-navigation]').should('be.visible')
  })

  it('should display key metrics and statistics', () => {
    cy.get('[data-cy=metrics-container]').should('be.visible')
    cy.get('[data-cy=total-transactions]').should('be.visible')
    cy.get('[data-cy=total-amount]').should('be.visible')
    cy.get('[data-cy=pending-items]').should('be.visible')
    cy.get('[data-cy=compliance-score]').should('be.visible')
  })

  it('should display recent transactions table', () => {
    cy.get('[data-cy=recent-transactions]').should('be.visible')
    cy.get('[data-cy=transactions-table]').should('be.visible')
    cy.get('[data-cy=transaction-row]').should('have.length.at.least', 1)
  })

  it('should display charts and visualizations', () => {
    cy.get('[data-cy=charts-container]').should('be.visible')
    cy.get('[data-cy=revenue-chart]').should('be.visible')
    cy.get('[data-cy=expense-chart]').should('be.visible')
    cy.get('[data-cy=compliance-chart]').should('be.visible')
  })

  it('should allow filtering and searching transactions', () => {
    cy.get('[data-cy=search-input]').should('be.visible')
    cy.get('[data-cy=filter-dropdown]').should('be.visible')
    
    // Test search functionality
    cy.get('[data-cy=search-input]').type('test transaction')
    cy.get('[data-cy=search-button]').click()
    
    // Test filter functionality
    cy.get('[data-cy=filter-dropdown]').click()
    cy.get('[data-cy=filter-option]').first().click()
  })

  it('should display quick action buttons', () => {
    cy.get('[data-cy=quick-actions]').should('be.visible')
    cy.get('[data-cy=upload-button]').should('be.visible')
    cy.get('[data-cy=reconcile-button]').should('be.visible')
    cy.get('[data-cy=report-button]').should('be.visible')
  })

  it('should show notifications panel', () => {
    cy.get('[data-cy=notifications-icon]').should('be.visible')
    cy.get('[data-cy=notifications-icon]').click()
    cy.get('[data-cy=notifications-panel]').should('be.visible')
  })

  it('should be responsive on different screen sizes', () => {
    // Test desktop view
    cy.setViewport('desktop')
    cy.get('[data-cy=dashboard-header]').should('be.visible')
    cy.get('[data-cy=sidebar-navigation]').should('be.visible')
    
    // Test tablet view
    cy.setViewport('tablet')
    cy.get('[data-cy=dashboard-header]').should('be.visible')
    cy.get('[data-cy=mobile-menu-button]').should('be.visible')
    
    // Test mobile view
    cy.setViewport('mobile')
    cy.get('[data-cy=dashboard-header]').should('be.visible')
    cy.get('[data-cy=mobile-menu-button]').should('be.visible')
    cy.get('[data-cy=sidebar-navigation]').should('not.be.visible')
  })

  it('should handle data loading states', () => {
    // Intercept API calls to simulate loading
    cy.intercept('GET', '/api/tenant/dashboard/**', { delay: 1000 }).as('dashboardData')
    
    cy.visit('/dashboard')
    cy.get('[data-cy=loading-spinner]').should('be.visible')
    
    cy.wait('@dashboardData')
    cy.get('[data-cy=loading-spinner]').should('not.exist')
    cy.get('[data-cy=metrics-container]').should('be.visible')
  })

  it('should handle API errors gracefully', () => {
    // Intercept API calls to simulate error
    cy.intercept('GET', '/api/tenant/dashboard/**', { statusCode: 500 }).as('dashboardError')
    
    cy.visit('/dashboard')
    cy.wait('@dashboardError')
    
    cy.get('[data-cy=error-message]').should('be.visible')
    cy.get('[data-cy=retry-button]').should('be.visible')
  })

  it('should allow user to logout', () => {
    cy.get('[data-cy=user-menu]').click()
    cy.get('[data-cy=logout-button]').click()
    
    cy.url().should('include', '/auth/login')
  })

  it('should display role-specific content', () => {
    // Test different user roles
    cy.fixture('test-data').then((data) => {
      // Test admin user
      cy.login(data.users.admin.email, data.users.admin.password)
      cy.visit('/dashboard')
      cy.get('[data-cy=admin-panel]').should('be.visible')
      
      // Test client user
      cy.login(data.users.client.email, data.users.client.password)
      cy.visit('/dashboard')
      cy.get('[data-cy=admin-panel]').should('not.exist')
    })
  })

  it('should update data in real-time', () => {
    // Test real-time updates (if implemented)
    cy.get('[data-cy=last-updated]').should('be.visible')
    
    // Simulate data update
    cy.intercept('GET', '/api/tenant/dashboard/**').as('dashboardUpdate')
    cy.wait('@dashboardUpdate')
    
    cy.get('[data-cy=last-updated]').should('contain', 'Updated')
  })
})
