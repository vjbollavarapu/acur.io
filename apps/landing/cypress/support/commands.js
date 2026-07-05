// ***********************************************
// This example commands.js shows you how to
// create various custom commands and overwrite
// existing commands.
//
// For more comprehensive examples of custom
// commands please read more here:
// https://on.cypress.io/custom-commands
// ***********************************************

// Custom command for login
Cypress.Commands.add('login', (email, password) => {
  cy.session([email, password], () => {
    cy.visit('/auth/login')
    cy.get('[data-cy="email-input"]').type(email)
    cy.get('[data-cy="password-input"]').type(password)
    cy.get('[data-cy="login-button"]').click()
    cy.url().should('include', '/dashboard')
  })
})

// Custom command for admin login
Cypress.Commands.add('adminLogin', () => {
  cy.login(Cypress.env('ADMIN_USER_EMAIL'), Cypress.env('ADMIN_USER_PASSWORD'))
})

// Custom command for regular user login
Cypress.Commands.add('userLogin', () => {
  cy.login(Cypress.env('TEST_USER_EMAIL'), Cypress.env('TEST_USER_PASSWORD'))
})

// Custom command for API login (for API testing)
Cypress.Commands.add('apiLogin', (email, password) => {
  cy.request({
    method: 'POST',
    url: `${Cypress.env('API_URL')}/api/public/auth/login/`,
    body: {
      email: email,
      password: password
    }
  }).then((response) => {
    expect(response.status).to.eq(200)
    window.localStorage.setItem('access_token', response.body.access)
    window.localStorage.setItem('refresh_token', response.body.refresh)
  })
})

// Custom command for API logout
Cypress.Commands.add('apiLogout', () => {
  cy.request({
    method: 'POST',
    url: `${Cypress.env('API_URL')}/api/public/auth/logout/`,
    body: {
      refresh: window.localStorage.getItem('refresh_token')
    }
  }).then(() => {
    window.localStorage.removeItem('access_token')
    window.localStorage.removeItem('refresh_token')
  })
})

// Custom command for file upload
Cypress.Commands.add('uploadFile', (selector, filePath, mimeType = 'text/csv') => {
  cy.get(selector).then(input => {
    const file = new File([Cypress.Blob.binaryStringToBlob('test,data,here')], filePath, { type: mimeType })
    const dataTransfer = new DataTransfer()
    dataTransfer.items.add(file)
    input[0].files = dataTransfer.files
    input.trigger('change', { dataTransfer })
  })
})

// Custom command for drag and drop file upload
Cypress.Commands.add('dragAndDropFile', (selector, filePath, mimeType = 'text/csv') => {
  cy.get(selector).then(dropZone => {
    const file = new File([Cypress.Blob.binaryStringToBlob('test,data,here')], filePath, { type: mimeType })
    const dataTransfer = new DataTransfer()
    dataTransfer.items.add(file)
    
    const event = new DragEvent('drop', {
      dataTransfer: dataTransfer,
      bubbles: true,
      cancelable: true
    })
    
    dropZone[0].dispatchEvent(event)
  })
})

// Custom command for waiting for API response
Cypress.Commands.add('waitForApiResponse', (method, url, alias) => {
  cy.intercept(method, url).as(alias)
  cy.wait(`@${alias}`)
})

// Custom command for checking notification
Cypress.Commands.add('checkNotification', (message, type = 'success') => {
  cy.get('[data-cy="notification"]').should('be.visible')
  cy.get('[data-cy="notification"]').should('contain', message)
  cy.get(`[data-cy="notification-${type}"]`).should('be.visible')
})

// Custom command for navigating to module
Cypress.Commands.add('navigateToModule', (moduleName) => {
  cy.get(`[data-cy="nav-${moduleName}"]`).click()
  cy.url().should('include', `/modules/${moduleName}`)
})

// Custom command for creating test data
Cypress.Commands.add('createTestTenant', (tenantName = 'Test Tenant') => {
  cy.apiLogin(Cypress.env('TEST_USER_EMAIL'), Cypress.env('TEST_USER_PASSWORD'))
  cy.request({
    method: 'POST',
    url: `${Cypress.env('API_URL')}/api/tenant/tenants/`,
    headers: {
      'Authorization': `Bearer ${window.localStorage.getItem('access_token')}`
    },
    body: {
      name: tenantName,
      description: 'Test tenant for E2E testing'
    }
  }).then((response) => {
    expect(response.status).to.eq(201)
    return response.body
  })
})

// Custom command for cleaning up test data
Cypress.Commands.add('cleanupTestData', () => {
  cy.apiLogin(Cypress.env('ADMIN_USER_EMAIL'), Cypress.env('ADMIN_USER_PASSWORD'))
  
  // Clean up test tenants
  cy.request({
    method: 'GET',
    url: `${Cypress.env('API_URL')}/api/admin/tenants/`,
    headers: {
      'Authorization': `Bearer ${window.localStorage.getItem('access_token')}`
    }
  }).then((response) => {
    if (response.body && response.body.length > 0) {
      response.body.forEach(tenant => {
        if (tenant.name.includes('Test Tenant')) {
          cy.request({
            method: 'DELETE',
            url: `${Cypress.env('API_URL')}/api/admin/tenants/${tenant.id}/`,
            headers: {
              'Authorization': `Bearer ${window.localStorage.getItem('access_token')}`
            }
          })
        }
      })
    }
  })
})

// Custom command for taking screenshot with custom name
Cypress.Commands.add('takeScreenshot', (name) => {
  cy.screenshot(name, { capture: 'fullPage' })
})

// Custom command for checking page performance
Cypress.Commands.add('checkPerformance', () => {
  cy.window().then((win) => {
    const performance = win.performance
    const navigation = performance.getEntriesByType('navigation')[0]
    
    expect(navigation.loadEventEnd - navigation.loadEventStart).to.be.lessThan(3000) // Load time < 3s
    expect(navigation.domContentLoadedEventEnd - navigation.domContentLoadedEventStart).to.be.lessThan(1000) // DOM ready < 1s
  })
})

// Override existing commands
Cypress.Commands.overwrite('visit', (originalFn, url, options) => {
  return originalFn(url, {
    ...options,
    onBeforeLoad: (win) => {
      // Disable service workers
      delete win.navigator.serviceWorker
      
      // Mock geolocation
      const mockGeolocation = {
        getCurrentPosition: cy.stub().as('getCurrentPosition'),
        watchPosition: cy.stub().as('watchPosition'),
        clearWatch: cy.stub().as('clearWatch')
      }
      cy.stub(win.navigator, 'geolocation').value(mockGeolocation)
      
      // Call original onBeforeLoad if provided
      if (options && options.onBeforeLoad) {
        options.onBeforeLoad(win)
      }
    }
  })
})
