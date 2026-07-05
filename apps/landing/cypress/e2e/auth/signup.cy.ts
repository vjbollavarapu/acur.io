/// <reference types="cypress" />

describe('Authentication - Signup', () => {
  beforeEach(() => {
    cy.visit('/auth/signup')
  })

  it('should display signup form elements', () => {
    cy.get('[data-cy=email-input]').should('be.visible')
    cy.get('[data-cy=password-input]').should('be.visible')
    cy.get('[data-cy=password-confirm-input]').should('be.visible')
    cy.get('[data-cy=first-name-input]').should('be.visible')
    cy.get('[data-cy=last-name-input]').should('be.visible')
    cy.get('[data-cy=signup-button]').should('be.visible')
    cy.get('[data-cy=login-link]').should('be.visible')
  })

  it('should show validation errors for empty fields', () => {
    cy.get('[data-cy=signup-button]').click()
    
    cy.get('[data-cy=email-error]').should('be.visible')
    cy.get('[data-cy=password-error]').should('be.visible')
    cy.get('[data-cy=first-name-error]').should('be.visible')
    cy.get('[data-cy=last-name-error]').should('be.visible')
  })

  it('should show validation error for invalid email', () => {
    cy.get('[data-cy=email-input]').type('invalid-email')
    cy.get('[data-cy=password-input]').type('password123')
    cy.get('[data-cy=password-confirm-input]').type('password123')
    cy.get('[data-cy=first-name-input]').type('John')
    cy.get('[data-cy=last-name-input]').type('Doe')
    cy.get('[data-cy=signup-button]').click()
    
    cy.get('[data-cy=email-error]').should('be.visible')
  })

  it('should show error for password mismatch', () => {
    cy.get('[data-cy=email-input]').type('test@example.com')
    cy.get('[data-cy=password-input]').type('password123')
    cy.get('[data-cy=password-confirm-input]').type('differentpassword')
    cy.get('[data-cy=first-name-input]').type('John')
    cy.get('[data-cy=last-name-input]').type('Doe')
    cy.get('[data-cy=signup-button]').click()
    
    cy.get('[data-cy=password-confirm-error]').should('be.visible')
  })

  it('should show error for weak password', () => {
    cy.get('[data-cy=email-input]').type('test@example.com')
    cy.get('[data-cy=password-input]').type('123')
    cy.get('[data-cy=password-confirm-input]').type('123')
    cy.get('[data-cy=first-name-input]').type('John')
    cy.get('[data-cy=last-name-input]').type('Doe')
    cy.get('[data-cy=signup-button]').click()
    
    cy.get('[data-cy=password-error]').should('be.visible')
  })

  it('should show error for existing email', () => {
    cy.get('[data-cy=email-input]').type('existing@example.com')
    cy.get('[data-cy=password-input]').type('password123')
    cy.get('[data-cy=password-confirm-input]').type('password123')
    cy.get('[data-cy=first-name-input]').type('John')
    cy.get('[data-cy=last-name-input]').type('Doe')
    cy.get('[data-cy=signup-button]').click()
    
    cy.get('[data-cy=error-message]').should('be.visible')
    cy.get('[data-cy=error-message]').should('contain', 'already exists')
  })

  it('should successfully create account with valid data', () => {
    const timestamp = Date.now()
    const email = `test${timestamp}@example.com`
    
    cy.get('[data-cy=email-input]').type(email)
    cy.get('[data-cy=password-input]').type('password123')
    cy.get('[data-cy=password-confirm-input]').type('password123')
    cy.get('[data-cy=first-name-input]').type('John')
    cy.get('[data-cy=last-name-input]').type('Doe')
    cy.get('[data-cy=signup-button]').click()
    
    // Should show success message or redirect
    cy.get('[data-cy=success-message]').should('be.visible')
  })

  it('should handle role selection for different user types', () => {
    cy.get('[data-cy=role-select]').should('be.visible')
    cy.get('[data-cy=role-select]').select('client_user')
    
    cy.get('[data-cy=email-input]').type('test@example.com')
    cy.get('[data-cy=password-input]').type('password123')
    cy.get('[data-cy=password-confirm-input]').type('password123')
    cy.get('[data-cy=first-name-input]').type('John')
    cy.get('[data-cy=last-name-input]').type('Doe')
    cy.get('[data-cy=signup-button]').click()
  })

  it('should be responsive on mobile devices', () => {
    cy.setViewport('mobile')
    
    cy.get('[data-cy=email-input]').should('be.visible')
    cy.get('[data-cy=password-input]').should('be.visible')
    cy.get('[data-cy=password-confirm-input]').should('be.visible')
    cy.get('[data-cy=first-name-input]').should('be.visible')
    cy.get('[data-cy=last-name-input]').should('be.visible')
    cy.get('[data-cy=signup-button]').should('be.visible')
  })

  it('should have proper accessibility attributes', () => {
    cy.get('[data-cy=email-input]').should('have.attr', 'type', 'email')
    cy.get('[data-cy=password-input]').should('have.attr', 'type', 'password')
    cy.get('[data-cy=password-confirm-input]').should('have.attr', 'type', 'password')
    cy.get('[data-cy=signup-button]').should('have.attr', 'type', 'submit')
    
    // Check for proper labels
    cy.get('[data-cy=email-input]').should('have.attr', 'aria-label')
    cy.get('[data-cy=password-input]').should('have.attr', 'aria-label')
    cy.get('[data-cy=password-confirm-input]').should('have.attr', 'aria-label')
  })

  it('should show password strength indicator', () => {
    cy.get('[data-cy=password-input]').type('weak')
    cy.get('[data-cy=password-strength]').should('be.visible')
    cy.get('[data-cy=password-strength]').should('contain', 'Weak')
    
    cy.get('[data-cy=password-input]').clear()
    cy.get('[data-cy=password-input]').type('StrongPassword123!')
    cy.get('[data-cy=password-strength]').should('contain', 'Strong')
  })
})
