/**
 * End-to-End Tests for Authentication Flow
 * 
 * Tests the complete user authentication journey including
 * login, logout, token refresh, and protected routes.
 */

import { test, expect } from '@playwright/test';

test.describe('Authentication Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the login page
    await page.goto('/login');
  });

  test('should display login form', async ({ page }) => {
    // Check that login form elements are present
    await expect(page.getByTestId('email-input')).toBeVisible();
    await expect(page.getByTestId('password-input')).toBeVisible();
    await expect(page.getByTestId('submit-button')).toBeVisible();
    
    // Check form labels
    await expect(page.getByText('Email:')).toBeVisible();
    await expect(page.getByText('Password:')).toBeVisible();
  });

  test('should show validation errors for empty form', async ({ page }) => {
    // Try to submit empty form
    await page.getByTestId('submit-button').click();
    
    // Check for HTML5 validation or custom validation messages
    const emailInput = page.getByTestId('email-input');
    const passwordInput = page.getByTestId('password-input');
    
    await expect(emailInput).toHaveAttribute('required');
    await expect(passwordInput).toHaveAttribute('required');
  });

  test('should show error message for invalid credentials', async ({ page }) => {
    // Mock API response for invalid credentials
    await page.route('**/api/v1/accounts/auth/login/', async route => {
      await route.fulfill({
        status: 400,
        contentType: 'application/json',
        body: JSON.stringify({
          non_field_errors: ['Invalid credentials.']
        })
      });
    });

    // Fill in invalid credentials
    await page.getByTestId('email-input').fill('invalid@example.com');
    await page.getByTestId('password-input').fill('wrongpassword');
    await page.getByTestId('submit-button').click();

    // Check for error message
    await expect(page.getByTestId('error-message')).toBeVisible();
    await expect(page.getByText('Invalid credentials.')).toBeVisible();
  });

  test('should successfully login with valid credentials', async ({ page }) => {
    // Mock successful API response
    await page.route('**/api/v1/accounts/auth/login/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          access: 'mock-access-token',
          refresh: 'mock-refresh-token',
          user: {
            id: 'user-123',
            email: 'test@example.com',
            username: 'testuser',
            first_name: 'Test',
            last_name: 'User',
            tenant_id: 'tenant-123'
          }
        })
      });
    });

    // Fill in valid credentials
    await page.getByTestId('email-input').fill('test@example.com');
    await page.getByTestId('password-input').fill('password123');
    await page.getByTestId('submit-button').click();

    // Should redirect to dashboard
    await expect(page).toHaveURL('/dashboard');
    
    // Check that user info is displayed
    await expect(page.getByText('Welcome, Test User')).toBeVisible();
  });

  test('should show loading state during login', async ({ page }) => {
    // Mock delayed API response
    await page.route('**/api/v1/accounts/auth/login/', async route => {
      await new Promise(resolve => setTimeout(resolve, 1000)); // 1 second delay
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          access: 'mock-access-token',
          refresh: 'mock-refresh-token',
          user: { id: 'user-123', email: 'test@example.com' }
        })
      });
    });

    // Fill in credentials and submit
    await page.getByTestId('email-input').fill('test@example.com');
    await page.getByTestId('password-input').fill('password123');
    await page.getByTestId('submit-button').click();

    // Check loading state
    await expect(page.getByText('Logging in...')).toBeVisible();
    await expect(page.getByTestId('submit-button')).toBeDisabled();
  });

  test('should handle network errors gracefully', async ({ page }) => {
    // Mock network error
    await page.route('**/api/v1/accounts/auth/login/', async route => {
      await route.abort('failed');
    });

    // Fill in credentials and submit
    await page.getByTestId('email-input').fill('test@example.com');
    await page.getByTestId('password-input').fill('password123');
    await page.getByTestId('submit-button').click();

    // Check for error message
    await expect(page.getByTestId('error-message')).toBeVisible();
  });
});

test.describe('Protected Routes', () => {
  test('should redirect to login when accessing protected route without authentication', async ({ page }) => {
    // Try to access dashboard without being logged in
    await page.goto('/dashboard');
    
    // Should redirect to login page
    await expect(page).toHaveURL('/login');
  });

  test('should allow access to protected routes when authenticated', async ({ page }) => {
    // Mock successful login
    await page.route('**/api/v1/accounts/auth/login/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          access: 'mock-access-token',
          refresh: 'mock-refresh-token',
          user: {
            id: 'user-123',
            email: 'test@example.com',
            first_name: 'Test',
            last_name: 'User',
            tenant_id: 'tenant-123'
          }
        })
      });
    });

    // Mock authenticated API calls
    await page.route('**/api/v1/accounts/users/me/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          id: 'user-123',
          email: 'test@example.com',
          first_name: 'Test',
          last_name: 'User'
        })
      });
    });

    await page.route('**/api/v1/reconciliation/transactions/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          count: 0,
          results: []
        })
      });
    });

    // Login first
    await page.goto('/login');
    await page.getByTestId('email-input').fill('test@example.com');
    await page.getByTestId('password-input').fill('password123');
    await page.getByTestId('submit-button').click();

    // Should be able to access dashboard
    await expect(page).toHaveURL('/dashboard');
    await expect(page.getByText('Welcome, Test User')).toBeVisible();
  });
});

test.describe('Logout Flow', () => {
  test('should logout successfully', async ({ page }) => {
    // Mock successful login
    await page.route('**/api/v1/accounts/auth/login/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          access: 'mock-access-token',
          refresh: 'mock-refresh-token',
          user: {
            id: 'user-123',
            email: 'test@example.com',
            first_name: 'Test',
            last_name: 'User',
            tenant_id: 'tenant-123'
          }
        })
      });
    });

    // Mock logout API call
    await page.route('**/api/v1/accounts/auth/logout/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({})
      });
    });

    // Login first
    await page.goto('/login');
    await page.getByTestId('email-input').fill('test@example.com');
    await page.getByTestId('password-input').fill('password123');
    await page.getByTestId('submit-button').click();

    // Should be on dashboard
    await expect(page).toHaveURL('/dashboard');

    // Click logout button (assuming it exists)
    await page.getByTestId('logout-button').click();

    // Should redirect to login page
    await expect(page).toHaveURL('/login');
  });
});

test.describe('Token Refresh', () => {
  test('should automatically refresh token when expired', async ({ page }) => {
    // Mock initial login
    await page.route('**/api/v1/accounts/auth/login/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          access: 'mock-access-token',
          refresh: 'mock-refresh-token',
          user: {
            id: 'user-123',
            email: 'test@example.com',
            first_name: 'Test',
            last_name: 'User',
            tenant_id: 'tenant-123'
          }
        })
      });
    });

    // Mock token refresh
    await page.route('**/api/v1/accounts/auth/refresh/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          access: 'new-access-token',
          refresh: 'new-refresh-token'
        })
      });
    });

    // Mock API call that returns 401 (token expired)
    let apiCallCount = 0;
    await page.route('**/api/v1/accounts/users/me/', async route => {
      apiCallCount++;
      if (apiCallCount === 1) {
        // First call returns 401
        await route.fulfill({
          status: 401,
          contentType: 'application/json',
          body: JSON.stringify({ detail: 'Token expired' })
        });
      } else {
        // Second call (after refresh) returns success
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({
            id: 'user-123',
            email: 'test@example.com',
            first_name: 'Test',
            last_name: 'User'
          })
        });
      }
    });

    // Login first
    await page.goto('/login');
    await page.getByTestId('email-input').fill('test@example.com');
    await page.getByTestId('password-input').fill('password123');
    await page.getByTestId('submit-button').click();

    // Should be on dashboard and user info should load
    await expect(page).toHaveURL('/dashboard');
    await expect(page.getByText('Welcome, Test User')).toBeVisible();
  });
});
