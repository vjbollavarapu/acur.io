describe('Login Flow', () => {
  beforeEach(() => {
    cy.visit('/auth/login')
  })

  it('should display login form elements', () => {
    cy.get('[data-cy="login-form"]').should('be.visible')
    cy.get('[data-cy="email-input"]').should('be.visible')
    cy.get('[data-cy="password-input"]').should('be.visible')
    cy.get('[data-cy="login-button"]').should('be.visible')
    cy.get('[data-cy="forgot-password-link"]').should('be.visible')
    cy.get('[data-cy="signup-link"]').should('be.visible')
  })

  it('should show validation errors for empty fields', () => {
    cy.get('[data-cy="login-button"]').click()
    
    cy.get('[data-cy="email-error"]').should('be.visible')
    cy.get('[data-cy="password-error"]').should('be.visible')
  })

  it('should show validation error for invalid email', () => {
    cy.get('[data-cy="email-input"]').type('invalid-email')
    cy.get('[data-cy="password-input"]').type('password123')
    cy.get('[data-cy="login-button"]').click()
    
    cy.get('[data-cy="email-error"]').should('be.visible')
    cy.get('[data-cy="email-error"]').should('contain', 'Invalid email format')
  })

  it('should show error for invalid credentials', () => {
    cy.get('[data-cy="email-input"]').type('invalid@example.com')
    cy.get('[data-cy="password-input"]').type('wrongpassword')
    cy.get('[data-cy="login-button"]').click()
    
    cy.get('[data-cy="error-message"]').should('be.visible')
    cy.get('[data-cy="error-message"]').should('contain', 'Invalid credentials')
  })

  it('should successfully login with valid credentials', () => {
    cy.userLogin()
    
    cy.url().should('include', '/dashboard')
    cy.get('[data-cy="user-menu"]').should('be.visible')
    cy.get('[data-cy="dashboard-title"]').should('contain', 'Dashboard')
  })

  it('should redirect to dashboard after successful login', () => {
    cy.get('[data-cy="email-input"]').type(Cypress.env('TEST_USER_EMAIL'))
    cy.get('[data-cy="password-input"]').type(Cypress.env('TEST_USER_PASSWORD'))
    cy.get('[data-cy="login-button"]').click()
    
    cy.url().should('include', '/dashboard')
    cy.get('[data-cy="welcome-message"]').should('be.visible')
  })

  it('should persist login state on page refresh', () => {
    cy.userLogin()
    
    cy.reload()
    cy.url().should('include', '/dashboard')
    cy.get('[data-cy="user-menu"]').should('be.visible')
  })

  it('should logout successfully', () => {
    cy.userLogin()
    
    cy.get('[data-cy="user-menu"]').click()
    cy.get('[data-cy="logout-button"]').click()
    
    cy.url().should('include', '/auth/login')
    cy.get('[data-cy="login-form"]').should('be.visible')
  })

  it('should redirect to login when accessing protected route without authentication', () => {
    cy.visit('/dashboard')
    
    cy.url().should('include', '/auth/login')
    cy.get('[data-cy="login-form"]').should('be.visible')
  })

  it('should show loading state during login', () => {
    cy.intercept('POST', '**/api/public/auth/login/', {
      delay: 1000,
      statusCode: 200,
      body: {
        access: 'mock-access-token',
        refresh: 'mock-refresh-token'
      }
    }).as('loginRequest')

    cy.get('[data-cy="email-input"]').type(Cypress.env('TEST_USER_EMAIL'))
    cy.get('[data-cy="password-input"]').type(Cypress.env('TEST_USER_PASSWORD'))
    cy.get('[data-cy="login-button"]').click()
    
    cy.get('[data-cy="login-button"]').should('be.disabled')
    cy.get('[data-cy="loading-spinner"]').should('be.visible')
    
    cy.wait('@loginRequest')
    cy.url().should('include', '/dashboard')
  })

  it('should handle network errors gracefully', () => {
    cy.intercept('POST', '**/api/public/auth/login/', {
      statusCode: 500,
      body: { error: 'Internal server error' }
    }).as('loginError')

    cy.get('[data-cy="email-input"]').type(Cypress.env('TEST_USER_EMAIL'))
    cy.get('[data-cy="password-input"]').type(Cypress.env('TEST_USER_PASSWORD'))
    cy.get('[data-cy="login-button"]').click()
    
    cy.wait('@loginError')
    cy.get('[data-cy="error-message"]').should('be.visible')
    cy.get('[data-cy="error-message"]').should('contain', 'Something went wrong')
  })

  it('should navigate to forgot password page', () => {
    cy.get('[data-cy="forgot-password-link"]').click()
    
    cy.url().should('include', '/auth/forgot-password')
    cy.get('[data-cy="forgot-password-form"]').should('be.visible')
  })

  it('should navigate to signup page', () => {
    cy.get('[data-cy="signup-link"]').click()
    
    cy.url().should('include', '/auth/signup')
    cy.get('[data-cy="signup-form"]').should('be.visible')
  })

  it('should support keyboard navigation', () => {
    cy.get('[data-cy="email-input"]').focus()
    cy.get('[data-cy="email-input"]').type(Cypress.env('TEST_USER_EMAIL'))
    cy.get('[data-cy="email-input"]').type('{tab}')
    cy.get('[data-cy="password-input"]').should('have.focus')
    cy.get('[data-cy="password-input"]').type(Cypress.env('TEST_USER_PASSWORD'))
    cy.get('[data-cy="password-input"]').type('{enter}')
    
    cy.url().should('include', '/dashboard')
  })

  it('should check page performance', () => {
    cy.checkPerformance()
  })

  it('should be accessible', () => {
    cy.get('[data-cy="email-input"]').should('have.attr', 'aria-label')
    cy.get('[data-cy="password-input"]').should('have.attr', 'aria-label')
    cy.get('[data-cy="login-button"]').should('have.attr', 'type', 'submit')
    
    // Check for proper heading structure
    cy.get('h1').should('exist')
    
    // Check for proper form labels
    cy.get('label[for]').should('exist')
  })
})
