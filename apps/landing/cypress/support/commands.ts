/// <reference types="cypress" />

// ***********************************************
// This example commands.ts shows you how to
// create various custom commands and overwrite
// existing commands.
//
// For more comprehensive examples of custom
// commands please read more here:
// https://on.cypress.io/custom-commands
// ***********************************************

declare global {
  namespace Cypress {
    interface Chainable {
      /**
       * Custom command to select DOM element by data-cy attribute.
       * @example cy.dataCy('greeting')
       */
      dataCy(value: string): Chainable<JQuery<HTMLElement>>
      
      /**
       * Login with email and password
       * @example cy.login('user@example.com', 'password123')
       */
      login(email: string, password: string): Chainable<void>
      
      /**
       * Logout current user
       * @example cy.logout()
       */
      logout(): Chainable<void>
      
      /**
       * Wait for page to be fully loaded
       * @example cy.waitForPageLoad()
       */
      waitForPageLoad(): Chainable<void>
      
      /**
       * Upload file to file input
       * @example cy.uploadFile('[data-cy=file-input]', 'test-file.csv')
       */
      uploadFile(selector: string, fileName: string): Chainable<void>
      
      /**
       * Check if element is visible in viewport
       * @example cy.isInViewport('[data-cy=element]')
       */
      isInViewport(selector: string): Chainable<boolean>
      
      /**
       * Set viewport size
       * @example cy.setViewport('mobile')
       */
      setViewport(size: 'mobile' | 'tablet' | 'desktop'): Chainable<void>
      
      /**
       * Wait for API calls to complete
       * @example cy.waitForApiCalls()
       */
      waitForApiCalls(): Chainable<void>
      
      /**
       * Check API response validity
       * @example cy.shouldHaveValidApiResponse('@apiCall')
       */
      shouldHaveValidApiResponse(alias: string): Chainable<void>
    }
  }
}

// Custom command to select by data-cy attribute
Cypress.Commands.add('dataCy', (value: string) => {
  return cy.get(`[data-cy=${value}]`)
})

// Login command
Cypress.Commands.add('login', (email: string, password: string) => {
  cy.session([email, password], () => {
    cy.visit('/auth/login')
    cy.get('[data-cy=email-input]').type(email)
    cy.get('[data-cy=password-input]').type(password)
    cy.get('[data-cy=login-button]').click()
    cy.url().should('include', '/dashboard')
  })
})

// Logout command
Cypress.Commands.add('logout', () => {
  cy.get('[data-cy=user-menu]').click()
  cy.get('[data-cy=logout-button]').click()
  cy.url().should('include', '/auth/login')
})

// Wait for page load
Cypress.Commands.add('waitForPageLoad', () => {
  cy.get('body').should('be.visible')
  cy.get('[data-cy=loading]').should('not.exist')
})

// Upload file command
Cypress.Commands.add('uploadFile', (selector: string, fileName: string) => {
  cy.get(selector).selectFile(`cypress/fixtures/${fileName}`, { force: true })
})

// Check if element is in viewport
Cypress.Commands.add('isInViewport', (selector: string) => {
  return cy.get(selector).then(($el) => {
    const rect = $el[0].getBoundingClientRect()
    const isInViewport = rect.top >= 0 && rect.left >= 0 && 
                        rect.bottom <= Cypress.config('viewportHeight') && 
                        rect.right <= Cypress.config('viewportWidth')
    return cy.wrap(isInViewport)
  })
})

// Set viewport size
Cypress.Commands.add('setViewport', (size: 'mobile' | 'tablet' | 'desktop') => {
  const viewports = {
    mobile: { width: 375, height: 667 },
    tablet: { width: 768, height: 1024 },
    desktop: { width: 1280, height: 720 }
  }
  
  cy.viewport(viewports[size].width, viewports[size].height)
})

// Wait for API calls
Cypress.Commands.add('waitForApiCalls', () => {
  cy.intercept('GET', '/api/**').as('apiCalls')
  cy.wait('@apiCalls', { timeout: 10000 })
})

// Check API response validity
Cypress.Commands.add('shouldHaveValidApiResponse', (alias: string) => {
  cy.get(alias).then((interception) => {
    expect(interception.response?.statusCode).to.be.oneOf([200, 201, 204])
    expect(interception.response?.body).to.not.be.null
  })
})
