// ***********************************************************
// This example support/e2e.ts is processed and
// loaded automatically before your test files.
//
// This is a great place to put global configuration and
// behavior that modifies Cypress.
//
// You can change the location of this file or turn off
// automatically serving support files with the
// 'supportFile' configuration option.
//
// You can read more here:
// https://on.cypress.io/configuration
// ***********************************************************

// Import commands.js using ES2015 syntax:
import './commands'

// Alternatively you can use CommonJS syntax:
// require('./commands')

// Import code coverage support
import '@cypress/code-coverage/support'

// Global configuration
Cypress.on('uncaught:exception', (err, runnable) => {
  // Prevent Cypress from failing on uncaught exceptions
  // that are not related to the test
  if (err.message.includes('ResizeObserver loop limit exceeded')) {
    return false
  }
  return true
})

// Custom viewport sizes for responsive testing
Cypress.Commands.add('setViewport', (size: 'mobile' | 'tablet' | 'desktop') => {
  const viewports = {
    mobile: { width: 375, height: 667 },
    tablet: { width: 768, height: 1024 },
    desktop: { width: 1280, height: 720 }
  }
  
  cy.viewport(viewports[size].width, viewports[size].height)
})

// Wait for API calls to complete
Cypress.Commands.add('waitForApiCalls', () => {
  cy.intercept('GET', '/api/**').as('apiCalls')
  cy.wait('@apiCalls', { timeout: 10000 })
})

// Custom assertion for API responses
Cypress.Commands.add('shouldHaveValidApiResponse', (alias: string) => {
  cy.get(alias).then((interception) => {
    expect(interception.response?.statusCode).to.be.oneOf([200, 201, 204])
    expect(interception.response?.body).to.not.be.null
  })
})
