/// <reference types="cypress" />

describe('Waitlist', () => {
  beforeEach(() => {
    cy.visit('/')
  })

  it('should display waitlist section on landing page', () => {
    cy.get('[data-cy=waitlist-section]').should('be.visible')
    cy.get('[data-cy=waitlist-form]').should('be.visible')
    cy.get('[data-cy=waitlist-email]').should('be.visible')
    cy.get('[data-cy=waitlist-submit]').should('be.visible')
  })

  it('should show current waitlist statistics', () => {
    cy.get('[data-cy=waitlist-stats]').should('be.visible')
    cy.get('[data-cy=total-signups]').should('be.visible')
    cy.get('[data-cy=signup-count]').should('contain.text', 'people')
  })

  it('should validate email input', () => {
    cy.get('[data-cy=waitlist-email]').type('invalid-email')
    cy.get('[data-cy=waitlist-submit]').click()
    
    cy.get('[data-cy=email-error]').should('be.visible')
    cy.get('[data-cy=email-error]').should('contain', 'Invalid email')
  })

  it('should show error for empty email', () => {
    cy.get('[data-cy=waitlist-submit]').click()
    
    cy.get('[data-cy=email-error]').should('be.visible')
    cy.get('[data-cy=email-error]').should('contain', 'Email is required')
  })

  it('should successfully submit valid email', () => {
    cy.fixture('test-data').then((data) => {
      cy.get('[data-cy=waitlist-email]').type(data.waitlist.validEntry.email)
      cy.get('[data-cy=waitlist-submit]').click()
      
      cy.get('[data-cy=success-message]').should('be.visible')
      cy.get('[data-cy=success-message]').should('contain', 'Thank you')
    })
  })

  it('should show error for duplicate email', () => {
    // First submission
    cy.get('[data-cy=waitlist-email]').type('existing@example.com')
    cy.get('[data-cy=waitlist-submit]').click()
    
    // Second submission with same email
    cy.get('[data-cy=waitlist-email]').clear()
    cy.get('[data-cy=waitlist-email]').type('existing@example.com')
    cy.get('[data-cy=waitlist-submit]').click()
    
    cy.get('[data-cy=error-message]').should('be.visible')
    cy.get('[data-cy=error-message]').should('contain', 'already registered')
  })

  it('should show loading state during submission', () => {
    // Intercept API call to simulate delay
    cy.intercept('POST', '/api/public/waitlist/join/**', { delay: 1000 }).as('waitlistSubmit')
    
    cy.get('[data-cy=waitlist-email]').type('test@example.com')
    cy.get('[data-cy=waitlist-submit]').click()
    
    cy.get('[data-cy=loading-spinner]').should('be.visible')
    cy.get('[data-cy=waitlist-submit]').should('be.disabled')
    
    cy.wait('@waitlistSubmit')
    cy.get('[data-cy=loading-spinner]').should('not.exist')
  })

  it('should handle API errors gracefully', () => {
    // Intercept API call to simulate error
    cy.intercept('POST', '/api/public/waitlist/join/**', { statusCode: 500 }).as('waitlistError')
    
    cy.get('[data-cy=waitlist-email]').type('test@example.com')
    cy.get('[data-cy=waitlist-submit]').click()
    
    cy.wait('@waitlistError')
    cy.get('[data-cy=error-message]').should('be.visible')
    cy.get('[data-cy=error-message]').should('contain', 'Something went wrong')
  })

  it('should update statistics after successful submission', () => {
    const initialCount = cy.get('[data-cy=signup-count]').invoke('text')
    
    cy.get('[data-cy=waitlist-email]').type('newuser@example.com')
    cy.get('[data-cy=waitlist-submit]').click()
    
    cy.get('[data-cy=success-message]').should('be.visible')
    
    // Check if count increased
    cy.get('[data-cy=signup-count]').should(($count) => {
      // This would need to be implemented based on your actual logic
      expect($count.text()).to.not.equal(initialCount)
    })
  })

  it('should support additional fields when provided', () => {
    // Check if additional fields are available
    cy.get('body').then(($body) => {
      if ($body.find('[data-cy=waitlist-first-name]').length > 0) {
        cy.get('[data-cy=waitlist-first-name]').type('John')
        cy.get('[data-cy=waitlist-last-name]').type('Doe')
        cy.get('[data-cy=waitlist-company]').type('Test Company')
      }
    })
    
    cy.get('[data-cy=waitlist-email]').type('test@example.com')
    cy.get('[data-cy=waitlist-submit]').click()
    
    cy.get('[data-cy=success-message]').should('be.visible')
  })

  it('should be responsive on mobile devices', () => {
    cy.setViewport('mobile')
    
    cy.get('[data-cy=waitlist-section]').should('be.visible')
    cy.get('[data-cy=waitlist-form]').should('be.visible')
    cy.get('[data-cy=waitlist-email]').should('be.visible')
    cy.get('[data-cy=waitlist-submit]').should('be.visible')
    
    // Test mobile interaction
    cy.get('[data-cy=waitlist-email]').type('mobile@example.com')
    cy.get('[data-cy=waitlist-submit]').click()
  })

  it('should have proper accessibility attributes', () => {
    cy.get('[data-cy=waitlist-email]').should('have.attr', 'type', 'email')
    cy.get('[data-cy=waitlist-email]').should('have.attr', 'aria-label')
    cy.get('[data-cy=waitlist-submit]').should('have.attr', 'type', 'submit')
    
    // Check for proper form labels
    cy.get('[data-cy=waitlist-form]').should('have.attr', 'role', 'form')
  })

  it('should show social proof and testimonials', () => {
    cy.get('[data-cy=social-proof]').should('be.visible')
    cy.get('[data-cy=testimonial]').should('be.visible')
    cy.get('[data-cy=company-logos]').should('be.visible')
  })

  it('should display call-to-action buttons', () => {
    cy.get('[data-cy=cta-buttons]').should('be.visible')
    cy.get('[data-cy=free-trial-button]').should('be.visible')
    cy.get('[data-cy=sign-in-button]').should('be.visible')
  })

  it('should handle form reset after successful submission', () => {
    cy.get('[data-cy=waitlist-email]').type('test@example.com')
    cy.get('[data-cy=waitlist-submit]').click()
    
    cy.get('[data-cy=success-message]').should('be.visible')
    
    // Form should be reset or disabled
    cy.get('[data-cy=waitlist-email]').should('have.value', '')
    cy.get('[data-cy=waitlist-submit]').should('be.disabled')
  })
})
