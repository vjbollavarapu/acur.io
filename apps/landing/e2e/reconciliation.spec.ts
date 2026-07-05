/**
 * End-to-End Tests for Reconciliation Flow
 * 
 * Tests the complete transaction reconciliation workflow including
 * viewing transactions, running AI reconciliation, and managing matches.
 */

import { test, expect } from '@playwright/test';

test.describe('Transaction Reconciliation', () => {
  test.beforeEach(async ({ page }) => {
    // Mock authentication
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

    // Mock user info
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

    // Login first
    await page.goto('/login');
    await page.getByTestId('email-input').fill('test@example.com');
    await page.getByTestId('password-input').fill('password123');
    await page.getByTestId('submit-button').click();
  });

  test('should display transactions list', async ({ page }) => {
    // Mock transactions API
    await page.route('**/api/v1/reconciliation/transactions/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          count: 3,
          results: [
            {
              id: 'txn-1',
              reference_no: 'TXN-001',
              amount: '100.00',
              currency: 'USD',
              status: 'unmatched',
              txn_date: '2024-01-01',
              source: 'BANK'
            },
            {
              id: 'txn-2',
              reference_no: 'TXN-002',
              amount: '200.00',
              currency: 'USD',
              status: 'matched',
              txn_date: '2024-01-02',
              source: 'INVOICE'
            },
            {
              id: 'txn-3',
              reference_no: 'TXN-003',
              amount: '150.00',
              currency: 'USD',
              status: 'unmatched',
              txn_date: '2024-01-03',
              source: 'BANK'
            }
          ]
        })
      });
    });

    // Navigate to transactions page
    await page.goto('/reconciliation/transactions');

    // Check that transactions are displayed
    await expect(page.getByTestId('transaction-txn-1')).toBeVisible();
    await expect(page.getByTestId('transaction-txn-2')).toBeVisible();
    await expect(page.getByTestId('transaction-txn-3')).toBeVisible();

    // Check transaction details
    await expect(page.getByText('TXN-001')).toBeVisible();
    await expect(page.getByText('$100.00')).toBeVisible();
    await expect(page.getByText('unmatched')).toBeVisible();
  });

  test('should filter transactions by status', async ({ page }) => {
    // Mock transactions API with filtering
    await page.route('**/api/v1/reconciliation/transactions/', async route => {
      const url = new URL(route.request().url());
      const status = url.searchParams.get('status');
      
      let results = [
        {
          id: 'txn-1',
          reference_no: 'TXN-001',
          amount: '100.00',
          status: 'unmatched'
        },
        {
          id: 'txn-2',
          reference_no: 'TXN-002',
          amount: '200.00',
          status: 'matched'
        }
      ];

      if (status) {
        results = results.filter(txn => txn.status === status);
      }

      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          count: results.length,
          results
        })
      });
    });

    await page.goto('/reconciliation/transactions');

    // Filter by unmatched status
    await page.getByTestId('status-filter').selectOption('unmatched');
    await page.getByTestId('apply-filter').click();

    // Should only show unmatched transactions
    await expect(page.getByTestId('transaction-txn-1')).toBeVisible();
    await expect(page.getByTestId('transaction-txn-2')).not.toBeVisible();
  });

  test('should create new transaction', async ({ page }) => {
    // Mock transaction creation API
    await page.route('**/api/v1/reconciliation/transactions/', async route => {
      if (route.request().method() === 'POST') {
        const data = await route.request().postDataJSON();
        await route.fulfill({
          status: 201,
          contentType: 'application/json',
          body: JSON.stringify({
            id: 'txn-new',
            ...data,
            status: 'unmatched'
          })
        });
      } else {
        // GET request for listing
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({
            count: 0,
            results: []
          })
        });
      }
    });

    await page.goto('/reconciliation/transactions');

    // Click create transaction button
    await page.getByTestId('create-transaction-button').click();

    // Fill in transaction form
    await page.getByTestId('transaction-source').selectOption('BANK');
    await page.getByTestId('transaction-reference').fill('TXN-NEW');
    await page.getByTestId('transaction-amount').fill('250.00');
    await page.getByTestId('transaction-currency').selectOption('USD');
    await page.getByTestId('transaction-date').fill('2024-01-04');

    // Submit form
    await page.getByTestId('submit-transaction').click();

    // Should show success message and new transaction
    await expect(page.getByText('Transaction created successfully')).toBeVisible();
    await expect(page.getByTestId('transaction-txn-new')).toBeVisible();
  });

  test('should run AI reconciliation on single transaction', async ({ page }) => {
    // Mock transactions API
    await page.route('**/api/v1/reconciliation/transactions/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          count: 1,
          results: [
            {
              id: 'txn-1',
              reference_no: 'TXN-001',
              amount: '100.00',
              status: 'unmatched'
            }
          ]
        })
      });
    });

    // Mock AI reconciliation API
    await page.route('**/api/v1/reconciliation/transactions/txn-1/run_ai_reconciliation/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          task_id: 'task-123',
          status: 'PENDING',
          message: 'Reconciliation task started'
        })
      });
    });

    await page.goto('/reconciliation/transactions');

    // Click reconcile button for the transaction
    await page.getByTestId('reconcile-button-txn-1').click();

    // Should show loading state
    await expect(page.getByText('Reconciling...')).toBeVisible();

    // Should show success message
    await expect(page.getByText('Reconciliation started')).toBeVisible();
  });

  test('should run bulk AI reconciliation', async ({ page }) => {
    // Mock transactions API
    await page.route('**/api/v1/reconciliation/transactions/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          count: 2,
          results: [
            {
              id: 'txn-1',
              reference_no: 'TXN-001',
              amount: '100.00',
              status: 'unmatched'
            },
            {
              id: 'txn-2',
              reference_no: 'TXN-002',
              amount: '200.00',
              status: 'unmatched'
            }
          ]
        })
      });
    });

    // Mock bulk reconciliation API
    await page.route('**/api/v1/reconciliation/transactions/run_bulk_ai_reconciliation/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          task_id: 'bulk-task-123',
          status: 'PENDING',
          message: 'Bulk reconciliation started'
        })
      });
    });

    await page.goto('/reconciliation/transactions');

    // Select multiple transactions
    await page.getByTestId('select-transaction-txn-1').check();
    await page.getByTestId('select-transaction-txn-2').check();

    // Click bulk reconcile button
    await page.getByTestId('bulk-reconcile-button').click();

    // Should show confirmation dialog
    await expect(page.getByText('Reconcile 2 transactions?')).toBeVisible();
    await page.getByTestId('confirm-bulk-reconcile').click();

    // Should show success message
    await expect(page.getByText('Bulk reconciliation started')).toBeVisible();
  });

  test('should display match results', async ({ page }) => {
    // Mock match results API
    await page.route('**/api/v1/reconciliation/match-results/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          count: 2,
          results: [
            {
              id: 'match-1',
              transaction: {
                id: 'txn-1',
                reference_no: 'TXN-001',
                amount: '100.00'
              },
              matched_to: 'INV-001',
              confidence_score: 0.95,
              ai_reasoning: 'Amount and date match perfectly',
              status: 'APPROVED'
            },
            {
              id: 'match-2',
              transaction: {
                id: 'txn-2',
                reference_no: 'TXN-002',
                amount: '200.00'
              },
              matched_to: 'INV-002',
              confidence_score: 0.75,
              ai_reasoning: 'Amount matches but date is slightly off',
              status: 'PENDING'
            }
          ]
        })
      });
    });

    await page.goto('/reconciliation/matches');

    // Check that match results are displayed
    await expect(page.getByTestId('match-match-1')).toBeVisible();
    await expect(page.getByTestId('match-match-2')).toBeVisible();

    // Check match details
    await expect(page.getByText('TXN-001')).toBeVisible();
    await expect(page.getByText('INV-001')).toBeVisible();
    await expect(page.getByText('95%')).toBeVisible();
    await expect(page.getByText('APPROVED')).toBeVisible();
  });

  test('should approve match result', async ({ page }) => {
    // Mock match results API
    await page.route('**/api/v1/reconciliation/match-results/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          count: 1,
          results: [
            {
              id: 'match-1',
              transaction: {
                id: 'txn-1',
                reference_no: 'TXN-001',
                amount: '100.00'
              },
              matched_to: 'INV-001',
              confidence_score: 0.95,
              status: 'PENDING'
            }
          ]
        })
      });
    });

    // Mock approve API
    await page.route('**/api/v1/reconciliation/match-results/match-1/approve/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          id: 'match-1',
          status: 'APPROVED'
        })
      });
    });

    await page.goto('/reconciliation/matches');

    // Click approve button
    await page.getByTestId('approve-button-match-1').click();

    // Should show success message
    await expect(page.getByText('Match approved')).toBeVisible();
  });

  test('should display review queue for low confidence matches', async ({ page }) => {
    // Mock review queue API
    await page.route('**/api/v1/reconciliation/review-queue/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          count: 1,
          results: [
            {
              id: 'review-1',
              match: {
                id: 'match-1',
                transaction: {
                  id: 'txn-1',
                  reference_no: 'TXN-001',
                  amount: '100.00'
                },
                matched_to: 'INV-001',
                confidence_score: 0.45,
                ai_reasoning: 'Amount matches but date is off'
              },
              decision: 'PENDING',
              created_at: '2024-01-01T00:00:00Z'
            }
          ]
        })
      });
    });

    await page.goto('/reconciliation/review');

    // Check that review items are displayed
    await expect(page.getByTestId('review-review-1')).toBeVisible();
    await expect(page.getByText('TXN-001')).toBeVisible();
    await expect(page.getByText('INV-001')).toBeVisible();
    await expect(page.getByText('45%')).toBeVisible();
    await expect(page.getByText('PENDING')).toBeVisible();
  });

  test('should handle reconciliation errors gracefully', async ({ page }) => {
    // Mock transactions API
    await page.route('**/api/v1/reconciliation/transactions/', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          count: 1,
          results: [
            {
              id: 'txn-1',
              reference_no: 'TXN-001',
              amount: '100.00',
              status: 'unmatched'
            }
          ]
        })
      });
    });

    // Mock AI reconciliation API to return error
    await page.route('**/api/v1/reconciliation/transactions/txn-1/run_ai_reconciliation/', async route => {
      await route.fulfill({
        status: 500,
        contentType: 'application/json',
        body: JSON.stringify({
          error: 'AI Engine unavailable'
        })
      });
    });

    await page.goto('/reconciliation/transactions');

    // Click reconcile button
    await page.getByTestId('reconcile-button-txn-1').click();

    // Should show error message
    await expect(page.getByText('Reconciliation failed')).toBeVisible();
    await expect(page.getByText('AI Engine unavailable')).toBeVisible();
  });
});
