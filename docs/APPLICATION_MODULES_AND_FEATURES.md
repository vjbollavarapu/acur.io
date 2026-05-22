# Application Modules and Features Documentation

## Overview

Acurio is an AI-powered reconciliation and compliance platform designed for accounting firms and their clients. The application provides comprehensive financial reconciliation, tax compliance management, multi-tenant architecture, and advanced reporting capabilities.

**Tech Stack:**
- Backend: Django 4.2.7 with Django REST Framework
- Database: PostgreSQL
- Authentication: JWT (JSON Web Tokens) with MFA support
- Task Queue: Celery with Redis
- Payment Processing: Stripe
- API Documentation: drf-spectacular (OpenAPI/Swagger)

---

## Table of Contents

1. [Core Modules](#core-modules)
2. [Feature Matrix](#feature-matrix)
3. [Architecture Overview](#architecture-overview)
4. [Detailed Module Descriptions](#detailed-module-descriptions)

---

## Core Modules

### 1. **Multi-Tenant Management** (`tenants`)

**Purpose:** Manages hierarchical organization structure with Partners, Firms, and Clients.

**Key Models:**
- `Tenant` - Core organization entity with hierarchical structure
- `TenantUser` - User-tenant relationship with roles
- `TenantInvitation` - Invitation system for onboarding
- `TenantSettings` - Tenant-specific configurations
- `Partner` - Partner entities with commission tracking
- `PartnerSubscription` - Subscriptions created under partners
- `PartnerEarning` - Commission earnings ledger
- `PartnerCommissionReport` - Monthly commission reports

**Key Features:**
- **Hierarchical Structure:** Three-tier system (Partner → Firm → Client)
- **Tenant Types:** Partner, Firm, and Client organizations
- **Subscription Plans:** Basic, Professional, Enterprise, Custom
- **Trial Management:** Automatic trial expiration tracking
- **Commission System:**
  - Percentage-based commission
  - Fixed fee commission
  - Hybrid commission (percentage + fixed)
  - Min/max commission limits
  - Automated commission calculation
- **Multi-currency Support:** Default USD with configurable currency
- **Status Management:** Active, Suspended, Trial, Cancelled
- **Access Control:** Tenant-level permissions and settings

---

### 2. **User Management & Authentication** (`users`)

**Purpose:** Comprehensive user authentication, authorization, and security features.

**Key Models:**
- `User` - Custom user model extending Django's AbstractUser
- `Role` - Role-based access control
- `UserProfile` - Extended user profile information
- `UserSession` - Session tracking for security
- `AuditLog` - Comprehensive audit trail

**Key Features:**
- **Authentication:**
  - JWT-based authentication with token rotation
  - Email-based login (username optional)
  - Password reset functionality
  - Session management with configurable timeout
- **Multi-Factor Authentication (MFA):**
  - TOTP (Time-based One-Time Password)
  - MFA setup and verification
  - MFA disable with security checks
- **Role-Based Access Control:**
  - SuperAdmin - Platform-wide access
  - PartnerAdmin - Partner and descendant access
  - FirmAdmin - Firm and client access
  - ClientUser - Client-level access
  - Additional roles: Manager, Analyst, Viewer, Auditor
- **Security Features:**
  - Audit logging for all user actions
  - IP address tracking
  - User agent logging
  - Last login tracking
  - Password policy enforcement
  - Two-factor authentication requirement (configurable)
- **User Profile:**
  - Department and job title
  - Timezone and language preferences
  - Notification preferences
  - Avatar support

---

### 3. **AI-Powered Reconciliation** (`reconciliation`)

**Purpose:** Advanced AI-driven transaction matching and reconciliation engine.

**Key Models:**
- `Transaction` - Individual transaction records
- `TransactionImport` - Batch import management
- `ReconciliationJob` - AI reconciliation jobs
- `ReconciliationResult` - Match results
- `ReconciliationRule` - Custom matching rules
- `AIModel` - AI model management
- `AIMatch` - AI-generated matches
- `AIExplanation` - Explanations for unmatched transactions
- `ReconciliationReport` - Generated reports
- `ReconciliationVersion` - Version history
- `MatchRule` - Configurable matching rules

**Key Features:**
- **Data Import:**
  - CSV, Excel, JSON file support
  - Custom field mapping configuration
  - Validation and error handling
  - Batch processing
- **AI Matching Engine:**
  - Exact matching (amount + date)
  - Fuzzy matching (description similarity)
  - Tolerance-based matching (amount/date ranges)
  - ML-based predictions
  - Configurable confidence thresholds (default: 0.8)
  - Multiple AI model support
- **Matching Types:**
  - Exact Match: Perfect amount and date match
  - Tolerance Match: Within configured tolerance
  - Fuzzy Match: Description similarity
  - ML Suggested: AI-recommended matches
  - Manual Match: User-verified matches
- **Transaction Management:**
  - Multiple source systems (Bank, ERP, Manual)
  - Transaction types: Debit, Credit, Transfer, Fee, Interest
  - Status tracking: Pending, Matched, Unmatched, Flagged, Reconciled
  - Flagging system with reasons
  - Notes and annotations
- **AI Explanations:**
  - Automatic explanation generation for unmatched transactions
  - Anomaly detection
  - Suggested actions for resolution
  - Severity levels (Low, Medium, High, Critical)
- **Reconciliation Reports:**
  - Standard, Detailed, Summary, Anomaly reports
  - PDF, Excel, CSV, JSON export formats
  - Version history tracking
  - Automated report generation
- **Configurable Rules:**
  - Custom matching rules
  - Priority-based rule execution
  - Weight-based scoring
  - Performance tracking (usage count, success rate)

---

### 4. **Tax Compliance & Regulatory** (`compliance`)

**Purpose:** Comprehensive tax compliance management with AI-powered insights.

**Key Models:**
- `ComplianceFramework` - Tax compliance frameworks (SOX, GDPR, etc.)
- `ComplianceWorkflow` - Workflow management
- `ComplianceDocument` - Document management
- `ComplianceCheck` - Automated compliance checks
- `ComplianceAuditLog` - Audit trail
- `TaxJurisdiction` - Tax jurisdiction management
- `TaxRule` - Configurable tax rules
- `TaxReport` - Tax reports and filings
- `TaxCalculation` - Tax calculations
- `TaxRuleEngine` - Rule engine configuration
- `PreFilingCheck` - Pre-filing compliance checks
- `PreFilingCheckResult` - Check results
- `TaxCode` - Tax code management
- `AIComplianceReport` - AI-generated reports
- `ComplianceRiskScore` - Risk assessment
- `FilingChecklist` - Filing management

**Key Features:**
- **Compliance Frameworks:**
  - Multiple framework support (SOX, GDPR, etc.)
  - Version management
  - Jurisdiction-specific requirements
  - Effective and expiry dates
- **Tax Jurisdictions:**
  - Multi-level hierarchy (Country, State, City, Special Zone)
  - Configurable tax rates and brackets
  - Exemptions and deductions
  - Thresholds and limits
  - Filing deadlines by tax type
- **Tax Rules Engine:**
  - Rule types: Rate, Threshold, Exemption, Deduction, Calculation, Validation
  - Tax types: Income, VAT, GST, Sales, Payroll, Property, Corporate
  - Priority-based execution
  - Conditional logic
  - Formula-based calculations
- **Workflow Management:**
  - Multi-step workflows
  - Approval requirements
  - Auto-approval options
  - Status tracking (Draft, Active, Paused, Completed, Cancelled)
  - Priority levels (Low, Normal, High, Critical)
- **Document Management:**
  - Document types: Tax Return, Audit Report, Compliance Certificate, Regulatory Filing
  - Version control
  - Status tracking (Draft, Review, Approved, Submitted, Rejected)
  - File storage with metadata
  - Approval workflow
- **Pre-Filing Checks:**
  - Missing invoice detection
  - Tax code validation
  - Amount validation
  - Threshold checks
  - Deadline checks
  - Consistency checks
  - Completeness checks
- **AI-Powered Features:**
  - VAT/GST summaries
  - Income tax estimation
  - Filing checklists
  - Risk assessment
  - Compliance scorecard
  - Confidence scoring
  - Automated recommendations
- **Tax Reporting:**
  - Multiple report types (VAT, GST, Income, Payroll, Corporate, Sales Tax)
  - Calculation breakdown
  - Supporting document tracking
  - Filing status tracking
  - Authority response handling
- **Risk Management:**
  - Risk categories: Tax Liability, Filing Compliance, Audit, Penalty, Interest, Documentation, Calculation
  - Risk scoring (0-100)
  - Risk levels (Low, Medium, High, Critical)
  - Mitigation action suggestions
- **Audit Logging:**
  - Complete audit trail
  - Action tracking (Create, Update, Delete, Approve, Reject, Submit, View, Download)
  - IP address and user agent tracking
  - Old/new value comparison

---

### 5. **System Integrations** (`integrations`)

**Purpose:** Connect with external accounting, banking, and ERP systems.

**Key Models:**
- `Connector` - Integration connectors
- `ApiKey` - API key management
- `SyncLog` - Synchronization logs
- `DataMapping` - Field mapping configuration
- `IntegrationWebhook` - Webhook endpoints
- `WebhookLog` - Webhook execution logs
- `DataImport` - File-based imports
- `StagingRecord` - Import staging area
- `OAuthToken` - OAuth2 token management
- `ApiCredential` - API credentials storage
- `DataSync` - Data synchronization sessions

**Key Features:**
- **Supported Connectors:**
  - ERP Systems (SAP, Oracle NetSuite)
  - Banking Systems
  - Accounting Software (QuickBooks, Xero, MYOB)
  - Payment Gateways
  - CRM Systems
  - HR Systems
  - Inventory Management
  - File-based (CSV, Excel, PDF)
- **Connection Management:**
  - Health score monitoring (0-100)
  - Status tracking (Connected, Disconnected, Error, Syncing, Maintenance)
  - Sync frequency configuration (Real-time, Hourly, Daily, Weekly, Monthly)
  - Last sync and next sync tracking
  - Error handling and logging
- **Authentication Support:**
  - API Key authentication
  - OAuth2 flow
  - Basic authentication
  - Bearer token
  - Custom authentication
- **Data Synchronization:**
  - Full sync
  - Incremental sync
  - Delta sync
  - Manual sync
  - Scheduled sync
  - Real-time webhook sync
- **Field Mapping:**
  - Custom field transformations
  - Required field validation
  - Mapping types: Transaction, Customer, Vendor, Product, Account
  - Validation rules
- **Import Processing:**
  - File upload and parsing
  - Data validation
  - Staging area for review
  - Bulk import processing
  - Error detection and reporting
  - Progress tracking
- **Webhook Support:**
  - Real-time event notifications
  - Custom headers and authentication
  - Retry logic
  - Success/failure tracking
  - Event filtering
- **OAuth2 Support:**
  - Token management (Access, Refresh, ID tokens)
  - Automatic token refresh
  - Scope management
  - Expiration tracking

---

### 6. **Billing & Subscription Management** (`billing`)

**Purpose:** Comprehensive subscription, billing, and usage tracking.

**Key Models:**
- `SubscriptionPlan` - Subscription plan definitions
- `TenantSubscription` - Active subscriptions
- `BillingTransaction` - Transaction records
- `Commission` - Commission tracking
- `UsageMetrics` - Usage analytics
- `SystemAnalytics` - System-wide analytics
- `BillingWebhook` - Stripe webhook events

**Key Features:**
- **Subscription Plans:**
  - Plan types: Basic, Professional, Enterprise, Custom
  - Billing cycles: Monthly, Quarterly, Yearly
  - Feature-based pricing
  - Usage limits (users, tenants, integrations, reports, data storage)
  - Stripe integration
- **Billing Management:**
  - Subscription tracking
  - Current period management
  - Billing cycle automation
  - Payment method management
  - Invoice generation
- **Usage Tracking:**
  - API calls
  - Reports generated
  - Data processed
  - Storage used
  - Active users
  - Integrations synced
- **Commission Management:**
  - Recurring commissions
  - One-time commissions
  - Bonus tracking
  - Payment status (Pending, Approved, Paid, Cancelled)
  - Commission calculation with percentage/flat fee
- **Stripe Integration:**
  - Customer management
  - Subscription management
  - Payment processing
  - Webhook handling
  - Invoice management
  - Payment intent tracking
- **Analytics:**
  - User activity tracking
  - System performance monitoring
  - Error log collection
  - Security event tracking
  - API usage analytics
  - Feature usage tracking

---

### 7. **Advanced Reporting** (`reporting`)

**Purpose:** Comprehensive reporting engine with AI-powered insights.

**Key Models:**
- `ReportTemplate` - Report templates
- `ScheduledReport` - Scheduled report configurations
- `GeneratedReport` - Generated report instances
- `ReportExport` - Export management
- `AIReportMetrics` - AI-driven metrics
- `ReportSubscription` - User subscriptions
- `ReportDeliveryLog` - Delivery tracking

**Key Features:**
- **Report Types:**
  - Tax Health Score
  - Reconciliation Completeness
  - Compliance Anomalies
  - Financial Summary
  - Custom Reports
- **Report Scheduling:**
  - Frequency options: Daily, Weekly, Monthly, Quarterly, Yearly
  - Configurable time and day
  - Automatic execution
  - Multiple recipients
  - Email delivery
- **AI-Powered Metrics:**
  - Tax health scoring (0-100)
  - Reconciliation completeness percentage
  - Compliance anomaly detection
  - Risk scoring
  - AI-generated insights and recommendations
  - Improvement suggestions
- **Export Formats:**
  - PDF
  - Excel
  - JSON
  - CSV
- **Report Management:**
  - Template-based generation
  - Version control
  - Archive management
  - Download tracking
  - Delivery status monitoring
- **Subscription System:**
  - User-based subscriptions
  - Automatic delivery
  - Unsubscribe functionality
- **Delivery Tracking:**
  - Email delivery logs
  - Webhook delivery
  - Download tracking
  - Retry logic for failed deliveries

---

### 8. **Admin Management** (`admin_management`)

**Purpose:** Platform administration and super admin features.

**Key Models:**
- `SubscriptionPlan` - Admin-managed subscription plans
- `TenantSubscription` - Subscription management
- `UsageAnalytics` - Usage tracking
- `SystemLog` - System-wide logging
- `BillingTransaction` - Payment tracking
- `SystemMetrics` - Performance metrics
- `FeatureFlag` - Feature toggles
- `AdminAuditLog` - Admin action audit trail

**Key Features:**
- **Subscription Management:**
  - Plan creation and management
  - Pricing configuration (monthly/yearly)
  - Feature limits (clients, users, AI runs, reports, transactions)
  - Setup fees
  - Stripe product/price synchronization
- **Usage Analytics:**
  - Resource tracking (Transactions, AI Runs, Reports, API Calls, Storage)
  - Billing period tracking
  - Metadata collection
- **System Monitoring:**
  - Log levels: Debug, Info, Warning, Error, Critical
  - Log categories: Auth, API, Billing, System, User, Admin, Integration
  - Request tracing with request ID
  - IP address and user agent tracking
- **Performance Metrics:**
  - CPU usage
  - Memory usage
  - Disk usage
  - Database connections
  - API response time
  - Error rate
  - Active users
  - Requests per minute
- **Feature Flags:**
  - AI Features toggle
  - Advanced Reporting
  - API Access
  - White Labeling
  - Custom Integrations
  - Priority Support
- **Billing Transactions:**
  - Transaction types: Subscription, Setup Fee, Usage, Refund, Adjustment
  - Status tracking: Pending, Succeeded, Failed, Canceled, Refunded
  - Tax calculation
  - Stripe integration (Charge, Invoice, Payment Intent)
- **Admin Audit Trail:**
  - Action types: Create, Update, Delete, Login, Logout, Permission Change, Subscription Change, Feature Toggle
  - Old/new value tracking
  - IP address and user agent logging
  - Resource tracking

---

### 9. **API Layer** (`api`)

**Purpose:** RESTful API with public and tenant-scoped endpoints.

**Key Features:**
- **API Architecture:**
  - Public API (no authentication required)
  - Tenant API (authentication + tenant context required)
  - Admin API (admin access required)
- **Authentication:**
  - JWT Bearer token authentication
  - Session authentication (for Django admin)
  - Token refresh mechanism
- **API Documentation:**
  - OpenAPI/Swagger specification
  - drf-spectacular integration
  - Interactive API documentation
  - Schema validation
- **Features:**
  - Health check endpoint
  - API info endpoint
  - RESTful resource management
  - Pagination (20 items per page)
  - Filtering with django-filters
  - Search functionality
  - Ordering capabilities
- **CORS Configuration:**
  - Configurable allowed origins
  - Credentials support
  - Development-friendly defaults

---

### 10. **Waitlist Management** (`waitlist`)

**Purpose:** Manage product waitlist and user onboarding pipeline.

**Key Models:**
- `WaitlistEntry` - Waitlist registrations

**Key Features:**
- **Entry Management:**
  - Email capture
  - Company information
  - Contact details (name, title, phone)
  - Position tracking
- **Status Management:**
  - Pending - Initial signup
  - Confirmed - Email confirmed
  - Invited - Invitation sent
  - Converted - Became a customer
- **Marketing Features:**
  - Source tracking ("How did you find us?")
  - Referral code system
  - Custom notes
  - Metadata collection
- **Automation:**
  - Automatic position assignment
  - Timestamp tracking (created, confirmed, invited)
  - Count tracking (total, pending)

---

## Feature Matrix

### By User Role

| Feature | SuperAdmin | PartnerAdmin | FirmAdmin | ClientUser |
|---------|-----------|--------------|-----------|------------|
| Manage Platform Settings | ✓ | ✗ | ✗ | ✗ |
| View All Tenants | ✓ | ✗ | ✗ | ✗ |
| Manage Partner Commissions | ✓ | ✓ | ✗ | ✗ |
| Manage Subscriptions | ✓ | ✓ | ✗ | ✗ |
| Create/Manage Firms | ✓ | ✓ | ✗ | ✗ |
| Create/Manage Clients | ✓ | ✓ | ✓ | ✗ |
| Manage Users | ✓ | ✓ | ✓ | ✗ |
| View Usage Analytics | ✓ | ✓ | ✓ | ✗ |
| Run Reconciliations | ✓ | ✓ | ✓ | ✓ |
| Generate Reports | ✓ | ✓ | ✓ | ✓ |
| Manage Integrations | ✓ | ✓ | ✓ | ✓ (limited) |
| View Compliance Reports | ✓ | ✓ | ✓ | ✓ |
| Manage Tax Rules | ✓ | ✓ | ✓ | ✗ |

### By Subscription Plan

| Feature | Basic | Professional | Enterprise | Custom |
|---------|-------|--------------|------------|--------|
| Max Users | 5 | 25 | 100 | Unlimited |
| Max Tenants | 1 | 5 | 20 | Unlimited |
| Max Integrations | 10 | 25 | 50 | Unlimited |
| Max Reports/Month | 100 | 500 | 2000 | Unlimited |
| Data Storage | 10 GB | 100 GB | 500 GB | Custom |
| AI Features | Basic | Advanced | Advanced | Custom |
| API Access | Limited | Full | Full | Full |
| White Labeling | ✗ | ✗ | ✓ | ✓ |
| Custom Integrations | ✗ | Limited | ✓ | ✓ |
| Priority Support | ✗ | ✓ | ✓ | ✓ |
| Advanced Reporting | ✗ | ✓ | ✓ | ✓ |

---

## Architecture Overview

### Database Schema

The application uses PostgreSQL with the following key characteristics:

- **Multi-tenancy:** Tenant-scoped data isolation
- **Soft Deletes:** Audit trail preservation
- **JSON Fields:** Flexible metadata storage
- **UUID Primary Keys:** Distributed system compatibility
- **Indexes:** Optimized for common queries
- **Foreign Keys:** Referential integrity
- **Constraints:** Data validation at database level

### Middleware Stack

1. **CORS Middleware** - Cross-origin request handling
2. **Security Middleware** - Security headers
3. **WhiteNoise Middleware** - Static file serving
4. **Session Middleware** - Session management
5. **CSRF Middleware** - CSRF protection
6. **Authentication Middleware** - User authentication
7. **Tenant Middleware** - Tenant context injection
8. **Role-Based Permissions Middleware** - Authorization
9. **Audit Logging Middleware** - Activity tracking
10. **MFA Middleware** - Multi-factor authentication enforcement

### Security Features

- **Authentication:** JWT with token rotation
- **MFA:** TOTP-based two-factor authentication
- **Session Management:** Configurable timeout and tracking
- **Audit Logging:** Comprehensive activity tracking
- **Password Policies:** Configurable complexity requirements
- **IP Tracking:** Login and activity monitoring
- **Role-Based Access Control:** Fine-grained permissions
- **Tenant Isolation:** Data segregation
- **API Rate Limiting:** Configurable per tenant
- **Secure Storage:** Encrypted sensitive data (credentials, tokens)

### AI/ML Integration

- **Models:** Transformer-based matching
- **Training:** Continuous learning from user feedback
- **Metrics:** Accuracy, Precision, Recall, F1 Score tracking
- **Confidence Scoring:** 0-1 scale for match suggestions
- **Explainability:** AI-generated explanations
- **Model Versioning:** Multiple model support
- **Performance Tracking:** Model effectiveness monitoring

### External Integrations

- **Stripe:** Payment processing and subscription management
- **Celery:** Asynchronous task processing
- **Redis:** Caching and message broker
- **Email:** SMTP for notifications
- **OAuth2:** Third-party authentication
- **Webhooks:** Real-time event notifications

---

## API Endpoints Structure

### Public API (`/api/public/`)
- Health check
- Waitlist registration
- Public information

### Tenant API (`/api/tenant/`)
- Reconciliation management
- Transaction management
- Compliance workflows
- Report generation
- Integration management
- User management (tenant-scoped)

### Admin API (`/api/admin/`)
- Platform administration
- Subscription management
- Usage analytics
- System metrics
- Feature flags
- Audit logs

---

## Deployment Considerations

### Environment Variables

Key environment variables required:

- `SECRET_KEY` - Django secret key
- `DEBUG` - Debug mode (True/False)
- `ALLOWED_HOSTS` - Comma-separated list of allowed hosts
- `POSTGRES_DB` - Database name
- `POSTGRES_USER` - Database user
- `POSTGRES_PASSWORD` - Database password
- `POSTGRES_HOST` - Database host
- `POSTGRES_PORT` - Database port
- `REDIS_URL` - Redis connection URL
- `STRIPE_SECRET_KEY` - Stripe secret key
- `STRIPE_PUBLISHABLE_KEY` - Stripe publishable key
- `STRIPE_WEBHOOK_SECRET` - Stripe webhook secret
- `EMAIL_HOST` - SMTP host
- `EMAIL_PORT` - SMTP port
- `EMAIL_HOST_USER` - SMTP username
- `EMAIL_HOST_PASSWORD` - SMTP password
- `FRONTEND_URL` - Frontend application URL

### Database Migrations

The application includes migrations for all modules:
- API
- Users
- Tenants
- Reconciliation
- Compliance
- Integrations
- Billing
- Reporting
- Admin Management
- Waitlist

### Static Files

- **Static URL:** `/static/`
- **Static Root:** `staticfiles/`
- **Media URL:** `/media/`
- **Media Root:** `media/`
- **WhiteNoise:** Enabled for efficient static file serving

---

## Performance Optimization

### Caching Strategy

- Redis-based caching
- Query result caching
- Session caching
- API response caching

### Database Optimization

- Indexes on frequently queried fields
- Composite indexes for multi-field queries
- Foreign key optimization
- Query optimization with select_related/prefetch_related

### Asynchronous Processing

- Celery for long-running tasks
- Background job processing
- Scheduled tasks
- Report generation
- Email delivery
- Data synchronization

---

## Monitoring & Analytics

### System Metrics

- CPU usage
- Memory usage
- Disk usage
- Database connections
- API response times
- Error rates
- Active users
- Requests per minute

### Business Metrics

- Total tenants
- Active subscriptions
- Revenue tracking
- Commission calculations
- Usage by resource type
- Report generation count
- Integration health scores
- Reconciliation match rates

### Logging

- Application logs (Debug, Info, Warning, Error, Critical)
- Access logs
- Security event logs
- Audit logs
- Integration logs
- Payment transaction logs

---

## Future Enhancements

### Planned Features

1. **Machine Learning Improvements:**
   - Enhanced anomaly detection
   - Predictive analytics for cash flow
   - Automated categorization
   - Fraud detection

2. **Additional Integrations:**
   - More ERP systems
   - Banking APIs
   - Payment processors
   - Tax authority integrations

3. **Advanced Reporting:**
   - Custom report builder
   - Interactive dashboards
   - Real-time analytics
   - Predictive reporting

4. **Collaboration Features:**
   - Team collaboration tools
   - Shared workspaces
   - Comments and annotations
   - Approval workflows

5. **Mobile Application:**
   - iOS and Android apps
   - Mobile reconciliation review
   - Push notifications
   - Offline support

---

## Support & Documentation

### API Documentation

- OpenAPI/Swagger documentation available at `/api/schema/`
- Interactive API explorer at `/api/docs/`
- Postman collections available

### Developer Resources

- See `docs/API_DOCUMENTATION.md` for detailed API reference
- See `docs/AUTHENTICATION_GUIDE.md` for authentication details
- See `docs/MULTI_TENANT.md` for multi-tenancy architecture
- See `docs/INTEGRATIONS_APP.md` for integration development

### Contact

For technical support or questions about the platform, please refer to the main `README.md` or contact the development team.

---

**Document Version:** 1.0
**Last Updated:** October 2025
**Maintained By:** Acurio Development Team

