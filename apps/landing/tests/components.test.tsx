/**
 * Component Tests for Acurio Frontend
 * 
 * Tests React components including authentication forms,
 * dashboard components, and data display components.
 */

import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

// Mock API client
vi.mock('../lib/api', () => ({
  authApi: {
    login: vi.fn(),
    logout: vi.fn(),
    refresh: vi.fn()
  },
  tenantApiMethods: {
    getCurrentUser: vi.fn(),
    getTransactions: vi.fn(),
    getTaxRules: vi.fn(),
    getInsights: vi.fn()
  }
}));

// Mock components (you'll need to create these)
const MockLoginForm = () => {
  const [email, setEmail] = React.useState('');
  const [password, setPassword] = React.useState('');
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      // Mock login call
      const response = await import('../lib/api').then(m => m.authApi.login({
        email,
        password
      }));
      
      if (response.status === 200) {
        // Handle successful login
        console.log('Login successful');
      }
    } catch (err) {
      setError('Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} data-testid="login-form">
      <div>
        <label htmlFor="email">Email:</label>
        <input
          id="email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          data-testid="email-input"
          required
        />
      </div>
      <div>
        <label htmlFor="password">Password:</label>
        <input
          id="password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          data-testid="password-input"
          required
        />
      </div>
      {error && <div data-testid="error-message">{error}</div>}
      <button type="submit" disabled={loading} data-testid="submit-button">
        {loading ? 'Logging in...' : 'Login'}
      </button>
    </form>
  );
};

const MockDashboard = () => {
  const [user, setUser] = React.useState(null);
  const [transactions, setTransactions] = React.useState([]);
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    const loadData = async () => {
      try {
        const [userResponse, transactionsResponse] = await Promise.all([
          import('../lib/api').then(m => m.tenantApiMethods.getCurrentUser()),
          import('../lib/api').then(m => m.tenantApiMethods.getTransactions())
        ]);

        setUser(userResponse.data);
        setTransactions(transactionsResponse.data.results || []);
      } catch (error) {
        console.error('Failed to load dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, []);

  if (loading) {
    return <div data-testid="loading">Loading dashboard...</div>;
  }

  return (
    <div data-testid="dashboard">
      <h1>Dashboard</h1>
      {user && (
        <div data-testid="user-info">
          <p>Welcome, {user.first_name} {user.last_name}</p>
          <p>Email: {user.email}</p>
        </div>
      )}
      <div data-testid="transactions-section">
        <h2>Recent Transactions</h2>
        {transactions.length > 0 ? (
          <ul data-testid="transactions-list">
            {transactions.map((txn: any) => (
              <li key={txn.id} data-testid={`transaction-${txn.id}`}>
                {txn.reference_no} - ${txn.amount} ({txn.status})
              </li>
            ))}
          </ul>
        ) : (
          <p data-testid="no-transactions">No transactions found</p>
        )}
      </div>
    </div>
  );
};

const MockTransactionCard = ({ transaction }: { transaction: any }) => {
  const [isReconciling, setIsReconciling] = React.useState(false);

  const handleReconcile = async () => {
    setIsReconciling(true);
    try {
      await import('../lib/api').then(m => 
        m.tenantApiMethods.runAIReconciliation(transaction.id)
      );
      // Handle success
    } catch (error) {
      console.error('Reconciliation failed:', error);
    } finally {
      setIsReconciling(false);
    }
  };

  return (
    <div data-testid={`transaction-card-${transaction.id}`} className="transaction-card">
      <div>
        <strong>{transaction.reference_no}</strong>
        <span>${transaction.amount}</span>
        <span className={`status ${transaction.status}`}>{transaction.status}</span>
      </div>
      <button
        onClick={handleReconcile}
        disabled={isReconciling || transaction.status === 'matched'}
        data-testid={`reconcile-button-${transaction.id}`}
      >
        {isReconciling ? 'Reconciling...' : 'Reconcile'}
      </button>
    </div>
  );
};

// Test wrapper component
const TestWrapper = ({ children }: { children: React.ReactNode }) => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
    },
  });

  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        {children}
      </BrowserRouter>
    </QueryClientProvider>
  );
};

describe('Component Tests', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('LoginForm Component', () => {
    it('should render login form with email and password fields', () => {
      render(
        <TestWrapper>
          <MockLoginForm />
        </TestWrapper>
      );

      expect(screen.getByTestId('login-form')).toBeInTheDocument();
      expect(screen.getByTestId('email-input')).toBeInTheDocument();
      expect(screen.getByTestId('password-input')).toBeInTheDocument();
      expect(screen.getByTestId('submit-button')).toBeInTheDocument();
    });

    it('should update form fields when user types', () => {
      render(
        <TestWrapper>
          <MockLoginForm />
        </TestWrapper>
      );

      const emailInput = screen.getByTestId('email-input');
      const passwordInput = screen.getByTestId('password-input');

      fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
      fireEvent.change(passwordInput, { target: { value: 'password123' } });

      expect(emailInput).toHaveValue('test@example.com');
      expect(passwordInput).toHaveValue('password123');
    });

    it('should show loading state when submitting', async () => {
      const { authApi } = await import('../lib/api');
      vi.mocked(authApi.login).mockImplementation(
        () => new Promise(resolve => setTimeout(() => resolve({ status: 200, data: {} }), 100))
      );

      render(
        <TestWrapper>
          <MockLoginForm />
        </TestWrapper>
      );

      const emailInput = screen.getByTestId('email-input');
      const passwordInput = screen.getByTestId('password-input');
      const submitButton = screen.getByTestId('submit-button');

      fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
      fireEvent.change(passwordInput, { target: { value: 'password123' } });
      fireEvent.click(submitButton);

      expect(screen.getByText('Logging in...')).toBeInTheDocument();
      expect(submitButton).toBeDisabled();

      await waitFor(() => {
        expect(screen.queryByText('Logging in...')).not.toBeInTheDocument();
      });
    });

    it('should show error message on login failure', async () => {
      const { authApi } = await import('../lib/api');
      vi.mocked(authApi.login).mockRejectedValue(new Error('Login failed'));

      render(
        <TestWrapper>
          <MockLoginForm />
        </TestWrapper>
      );

      const emailInput = screen.getByTestId('email-input');
      const passwordInput = screen.getByTestId('password-input');
      const submitButton = screen.getByTestId('submit-button');

      fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
      fireEvent.change(passwordInput, { target: { value: 'password123' } });
      fireEvent.click(submitButton);

      await waitFor(() => {
        expect(screen.getByTestId('error-message')).toBeInTheDocument();
        expect(screen.getByText('Login failed')).toBeInTheDocument();
      });
    });
  });

  describe('Dashboard Component', () => {
    it('should show loading state initially', () => {
      render(
        <TestWrapper>
          <MockDashboard />
        </TestWrapper>
      );

      expect(screen.getByTestId('loading')).toBeInTheDocument();
    });

    it('should display user information when loaded', async () => {
      const { tenantApiMethods } = await import('../lib/api');
      vi.mocked(tenantApiMethods.getCurrentUser).mockResolvedValue({
        status: 200,
        data: {
          id: 'user-123',
          email: 'test@example.com',
          first_name: 'Test',
          last_name: 'User'
        }
      });
      vi.mocked(tenantApiMethods.getTransactions).mockResolvedValue({
        status: 200,
        data: { results: [] }
      });

      render(
        <TestWrapper>
          <MockDashboard />
        </TestWrapper>
      );

      await waitFor(() => {
        expect(screen.getByTestId('user-info')).toBeInTheDocument();
        expect(screen.getByText('Welcome, Test User')).toBeInTheDocument();
        expect(screen.getByText('Email: test@example.com')).toBeInTheDocument();
      });
    });

    it('should display transactions when available', async () => {
      const { tenantApiMethods } = await import('../lib/api');
      vi.mocked(tenantApiMethods.getCurrentUser).mockResolvedValue({
        status: 200,
        data: { id: 'user-123', email: 'test@example.com', first_name: 'Test', last_name: 'User' }
      });
      vi.mocked(tenantApiMethods.getTransactions).mockResolvedValue({
        status: 200,
        data: {
          results: [
            { id: 'txn-1', reference_no: 'TXN-001', amount: '100.00', status: 'unmatched' },
            { id: 'txn-2', reference_no: 'TXN-002', amount: '200.00', status: 'matched' }
          ]
        }
      });

      render(
        <TestWrapper>
          <MockDashboard />
        </TestWrapper>
      );

      await waitFor(() => {
        expect(screen.getByTestId('transactions-list')).toBeInTheDocument();
        expect(screen.getByTestId('transaction-txn-1')).toBeInTheDocument();
        expect(screen.getByTestId('transaction-txn-2')).toBeInTheDocument();
      });
    });

    it('should show no transactions message when empty', async () => {
      const { tenantApiMethods } = await import('../lib/api');
      vi.mocked(tenantApiMethods.getCurrentUser).mockResolvedValue({
        status: 200,
        data: { id: 'user-123', email: 'test@example.com', first_name: 'Test', last_name: 'User' }
      });
      vi.mocked(tenantApiMethods.getTransactions).mockResolvedValue({
        status: 200,
        data: { results: [] }
      });

      render(
        <TestWrapper>
          <MockDashboard />
        </TestWrapper>
      );

      await waitFor(() => {
        expect(screen.getByTestId('no-transactions')).toBeInTheDocument();
        expect(screen.getByText('No transactions found')).toBeInTheDocument();
      });
    });
  });

  describe('TransactionCard Component', () => {
    const mockTransaction = {
      id: 'txn-1',
      reference_no: 'TXN-001',
      amount: '100.00',
      status: 'unmatched'
    };

    it('should render transaction information', () => {
      render(
        <TestWrapper>
          <MockTransactionCard transaction={mockTransaction} />
        </TestWrapper>
      );

      expect(screen.getByTestId(`transaction-card-${mockTransaction.id}`)).toBeInTheDocument();
      expect(screen.getByText(mockTransaction.reference_no)).toBeInTheDocument();
      expect(screen.getByText(`$${mockTransaction.amount}`)).toBeInTheDocument();
      expect(screen.getByText(mockTransaction.status)).toBeInTheDocument();
    });

    it('should show reconcile button for unmatched transactions', () => {
      render(
        <TestWrapper>
          <MockTransactionCard transaction={mockTransaction} />
        </TestWrapper>
      );

      const reconcileButton = screen.getByTestId(`reconcile-button-${mockTransaction.id}`);
      expect(reconcileButton).toBeInTheDocument();
      expect(reconcileButton).not.toBeDisabled();
    });

    it('should disable reconcile button for matched transactions', () => {
      const matchedTransaction = { ...mockTransaction, status: 'matched' };
      
      render(
        <TestWrapper>
          <MockTransactionCard transaction={matchedTransaction} />
        </TestWrapper>
      );

      const reconcileButton = screen.getByTestId(`reconcile-button-${matchedTransaction.id}`);
      expect(reconcileButton).toBeDisabled();
    });

    it('should show loading state during reconciliation', async () => {
      const { tenantApiMethods } = await import('../lib/api');
      vi.mocked(tenantApiMethods.runAIReconciliation).mockImplementation(
        () => new Promise(resolve => setTimeout(() => resolve({ status: 200, data: {} }), 100))
      );

      render(
        <TestWrapper>
          <MockTransactionCard transaction={mockTransaction} />
        </TestWrapper>
      );

      const reconcileButton = screen.getByTestId(`reconcile-button-${mockTransaction.id}`);
      fireEvent.click(reconcileButton);

      expect(screen.getByText('Reconciling...')).toBeInTheDocument();
      expect(reconcileButton).toBeDisabled();

      await waitFor(() => {
        expect(screen.queryByText('Reconciling...')).not.toBeInTheDocument();
      });
    });
  });
});
