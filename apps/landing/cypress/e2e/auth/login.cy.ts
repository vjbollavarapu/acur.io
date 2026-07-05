/// <reference types="cypress" />

describe('Authentication - Login', () => {
  beforeEach(() => {
    cy.visit('/auth/login')
  })

  it('should display login form elements', () => {
    cy.get('[data-cy=email-input]').should('be.visible')
    cy.get('[data-cy=password-input]').should('be.visible')
    cy.get('[data-cy=login-button]').should('be.visible')
    cy.get('[data-cy=forgot-password-link]').should('be.visible')
    cy.get('[data-cy=signup-link]').should('be.visible')
  })

  it('should show validation errors for empty fields', () => {
    cy.get('[data-cy=login-button]').click()
    
    cy.get('[data-cy=email-error]').should('be.visible')
    cy.get('[data-cy=password-error]').should('be.visible')
  })

  it('should show validation error for invalid email', () => {
    cy.get('[data-cy=email-input]').type('invalid-email')
    cy.get('[data-cy=password-input]').type('password123')
    cy.get('[data-cy=login-button]').click()
    
    cy.get('[data-cy=email-error]').should('be.visible')
  })

  it('should show error for invalid credentials', () => {
    cy.get('[data-cy=email-input]').type('nonexistent@example.com')
    cy.get('[data-cy=password-input]').type('wrongpassword')
    cy.get('[data-cy=login-button]').click()
    
    cy.get('[data-cy=error-message]').should('be.visible')
    cy.get('[data-cy=error-message]').should('contain', 'Invalid credentials')
  })

  it('should successfully login with valid credentials', () => {
    cy.fixture('test-data').then((data) => {
      cy.get('[data-cy=email-input]').type(data.users.client.email)
      cy.get('[data-cy=password-input]').type(data.users.client.password)
      cy.get('[data-cy=login-button]').click()
      
      // Should redirect to dashboard
      cy.url().should('include', '/dashboard')
      cy.get('[data-cy=dashboard-header]').should('be.visible')
    })
  })

  it('should remember login state on page refresh', () => {
    cy.fixture('test-data').then((data) => {
      cy.login(data.users.client.email, data.users.client.password)
      cy.visit('/dashboard')
      
      // Refresh page
      cy.reload()
      
      // Should still be logged in
      cy.get('[data-cy=dashboard-header]').should('be.visible')
    })
  })

  it('should redirect to intended page after login', () => {
    // Try to access protected page
    cy.visit('/dashboard')
    
    // Should redirect to login
    cy.url().should('include', '/auth/login')
    
    // Login
    cy.fixture('test-data').then((data) => {
      cy.get('[data-cy=email-input]').type(data.users.client.email)
      cy.get('[data-cy=password-input]').type(data.users.client.password)
      cy.get('[data-cy=login-button]').click()
      
      // Should redirect back to dashboard
      cy.url().should('include', '/dashboard')
    })
  })

  it('should handle MFA if enabled', () => {
    cy.fixture('test-data').then((data) => {
      cy.get('[data-cy=email-input]').type(data.users.client.email)
      cy.get('[data-cy=password-input]').type(data.users.client.password)
      cy.get('[data-cy=login-button]').click()
      
      // Check if MFA step is shown
      cy.get('body').then(($body) => {
        if ($body.find('[data-cy=mfa-input]').length > 0) {
          cy.get('[data-cy=mfa-input]').should('be.visible')
          cy.get('[data-cy=mfa-submit]').should('be.visible')
        }
      })
    })
  })

  it('should be responsive on mobile devices', () => {
    cy.setViewport('mobile')
    
    cy.get('[data-cy=email-input]').should('be.visible')
    cy.get('[data-cy=password-input]').should('be.visible')
    cy.get('[data-cy=login-button]').should('be.visible')
    
    // Test form interaction on mobile
    cy.get('[data-cy=email-input]').type('test@example.com')
    cy.get('[data-cy=password-input]').type('password123')
  })

  it('should have proper accessibility attributes', () => {
    cy.get('[data-cy=email-input]').should('have.attr', 'type', 'email')
    cy.get('[data-cy=password-input]').should('have.attr', 'type', 'password')
    cy.get('[data-cy=login-button]').should('have.attr', 'type', 'submit')
    
    // Check for proper labels
    cy.get('[data-cy=email-input]').should('have.attr', 'aria-label')
    cy.get('[data-cy=password-input]').should('have.attr', 'aria-label')
  })
})
