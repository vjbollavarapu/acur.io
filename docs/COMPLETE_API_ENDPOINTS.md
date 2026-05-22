# 🚀 Complete API Endpoints Reference

## Base URL
```
http://localhost:8000/api/v1/
```

## Authentication
All protected endpoints require:
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
```

---

## 🔐 **Authentication & Authorization**

### **Login & Token Management**
- `POST /api/v1/accounts/auth/login/` - User login
- `POST /api/v1/accounts/auth/refresh/` - Refresh JWT token

---

## 👥 **User Management**

### **Users**
- `GET /api/v1/accounts/users/` - List users
- `POST /api/v1/accounts/users/` - Create user
- `GET /api/v1/accounts/users/{id}/` - Get user details
- `PUT /api/v1/accounts/users/{id}/` - Update user
- `PATCH /api/v1/accounts/users/{id}/` - Partial update user
- `DELETE /api/v1/accounts/users/{id}/` - Delete user
- `GET /api/v1/accounts/users/{id}/profile/` - Get user profile
- `PUT /api/v1/accounts/users/{id}/update_profile/` - Update user profile
- `PATCH /api/v1/accounts/users/{id}/update_profile/` - Partial update profile
- `GET /api/v1/accounts/users/me/` - Get current user
- `POST /api/v1/accounts/users/register/` - Register new user
- `GET /api/v1/accounts/users/tenants/` - Get user's tenants

### **Tenants**
- `GET /api/v1/accounts/tenants/` - List tenants
- `POST /api/v1/accounts/tenants/` - Create tenant
- `GET /api/v1/accounts/tenants/{id}/` - Get tenant details
- `PUT /api/v1/accounts/tenants/{id}/` - Update tenant
- `PATCH /api/v1/accounts/tenants/{id}/` - Partial update tenant
- `DELETE /api/v1/accounts/tenants/{id}/` - Delete tenant
- `POST /api/v1/accounts/tenants/{id}/invite_member/` - Invite member to tenant
- `GET /api/v1/accounts/tenants/{id}/members/` - Get tenant members
- `GET /api/v1/accounts/tenants/{id}/stats/` - Get tenant statistics
- `POST /api/v1/accounts/tenants/register/` - Register new tenant

### **Memberships**
- `GET /api/v1/accounts/memberships/` - List memberships
- `POST /api/v1/accounts/memberships/` - Create membership
- `GET /api/v1/accounts/memberships/{id}/` - Get membership details
- `PUT /api/v1/accounts/memberships/{id}/` - Update membership
- `PATCH /api/v1/accounts/memberships/{id}/` - Partial update membership
- `DELETE /api/v1/accounts/memberships/{id}/` - Delete membership
- `POST /api/v1/accounts/memberships/{id}/activate/` - Activate membership
- `POST /api/v1/accounts/memberships/{id}/change_role/` - Change user role
- `POST /api/v1/accounts/memberships/{id}/deactivate/` - Deactivate membership
- `POST /api/v1/accounts/memberships/{id}/grant_permission/` - Grant permission
- `POST /api/v1/accounts/memberships/{id}/revoke_permission/` - Revoke permission

---

## 💰 **Transaction Reconciliation**

### **Transactions**
- `GET /api/v1/reconciliation/transactions/` - List transactions
- `POST /api/v1/reconciliation/transactions/` - Create transaction
- `GET /api/v1/reconciliation/transactions/{id}/` - Get transaction details
- `PUT /api/v1/reconciliation/transactions/{id}/` - Update transaction
- `PATCH /api/v1/reconciliation/transactions/{id}/` - Partial update transaction
- `DELETE /api/v1/reconciliation/transactions/{id}/` - Delete transaction
- `POST /api/v1/reconciliation/transactions/{id}/mark_matched/` - Mark as matched
- `POST /api/v1/reconciliation/transactions/{id}/mark_unmatched/` - Mark as unmatched
- `POST /api/v1/reconciliation/transactions/{id}/run_ai_reconciliation/` - Run AI reconciliation
- `GET /api/v1/reconciliation/transactions/ai_processed/` - Get AI processed transactions
- `POST /api/v1/reconciliation/transactions/bulk_create/` - Bulk create transactions
- `GET /api/v1/reconciliation/transactions/high_confidence/` - Get high confidence matches
- `POST /api/v1/reconciliation/transactions/run_bulk_ai_reconciliation/` - Bulk AI reconciliation
- `POST /api/v1/reconciliation/transactions/run_reconciliation/` - Run reconciliation
- `GET /api/v1/reconciliation/transactions/statistics/` - Get transaction statistics
- `GET /api/v1/reconciliation/transactions/unmatched/` - Get unmatched transactions

### **Match Results**
- `GET /api/v1/reconciliation/match-results/` - List match results
- `POST /api/v1/reconciliation/match-results/` - Create match result
- `GET /api/v1/reconciliation/match-results/{id}/` - Get match result details
- `PUT /api/v1/reconciliation/match-results/{id}/` - Update match result
- `PATCH /api/v1/reconciliation/match-results/{id}/` - Partial update match result
- `DELETE /api/v1/reconciliation/match-results/{id}/` - Delete match result
- `POST /api/v1/reconciliation/match-results/{id}/approve/` - Approve match
- `POST /api/v1/reconciliation/match-results/{id}/reject/` - Reject match
- `GET /api/v1/reconciliation/match-results/approved/` - Get approved matches
- `POST /api/v1/reconciliation/match-results/bulk_update/` - Bulk update matches
- `GET /api/v1/reconciliation/match-results/confidence_distribution/` - Get confidence distribution
- `GET /api/v1/reconciliation/match-results/high_confidence/` - Get high confidence matches
- `GET /api/v1/reconciliation/match-results/pending_review/` - Get pending review matches
- `GET /api/v1/reconciliation/match-results/rejected/` - Get rejected matches
- `GET /api/v1/reconciliation/match-results/statistics/` - Get match statistics

### **Reconciliation Batches**
- `GET /api/v1/reconciliation/batches/` - List reconciliation batches
- `POST /api/v1/reconciliation/batches/` - Create reconciliation batch
- `GET /api/v1/reconciliation/batches/{id}/` - Get batch details
- `PUT /api/v1/reconciliation/batches/{id}/` - Update batch
- `PATCH /api/v1/reconciliation/batches/{id}/` - Partial update batch
- `DELETE /api/v1/reconciliation/batches/{id}/` - Delete batch
- `POST /api/v1/reconciliation/batches/{id}/complete_processing/` - Complete batch processing
- `GET /api/v1/reconciliation/batches/{id}/match_results/` - Get batch match results
- `POST /api/v1/reconciliation/batches/{id}/start_processing/` - Start batch processing
- `GET /api/v1/reconciliation/batches/{id}/transactions/` - Get batch transactions
- `GET /api/v1/reconciliation/batches/statistics/` - Get batch statistics

### **Review Queue**
- `GET /api/v1/reconciliation/review-queue/` - List review queue items
- `POST /api/v1/reconciliation/review-queue/` - Create review queue item
- `GET /api/v1/reconciliation/review-queue/{id}/` - Get review item details
- `PUT /api/v1/reconciliation/review-queue/{id}/` - Update review item
- `PATCH /api/v1/reconciliation/review-queue/{id}/` - Partial update review item
- `DELETE /api/v1/reconciliation/review-queue/{id}/` - Delete review item
- `POST /api/v1/reconciliation/review-queue/{id}/approve/` - Approve review item
- `POST /api/v1/reconciliation/review-queue/{id}/reject/` - Reject review item
- `GET /api/v1/reconciliation/review-queue/assigned_to_me/` - Get items assigned to me
- `POST /api/v1/reconciliation/review-queue/auto_assign/` - Auto assign items
- `POST /api/v1/reconciliation/review-queue/bulk_action/` - Bulk action on items
- `GET /api/v1/reconciliation/review-queue/high_priority/` - Get high priority items
- `GET /api/v1/reconciliation/review-queue/pending/` - Get pending items
- `GET /api/v1/reconciliation/review-queue/statistics/` - Get review statistics

---

## 📊 **Tax Compliance**

### **Tax Rules**
- `GET /api/v1/compliance/tax/rules/` - List tax rules
- `POST /api/v1/compliance/tax/rules/` - Create tax rule
- `GET /api/v1/compliance/tax/rules/{id}/` - Get tax rule details
- `PUT /api/v1/compliance/tax/rules/{id}/` - Update tax rule
- `PATCH /api/v1/compliance/tax/rules/{id}/` - Partial update tax rule
- `DELETE /api/v1/compliance/tax/rules/{id}/` - Delete tax rule
- `POST /api/v1/compliance/tax/rules/{id}/calculate_tax/` - Calculate tax
- `GET /api/v1/compliance/tax/rules/active/` - Get active tax rules
- `POST /api/v1/compliance/tax/rules/bulk_create/` - Bulk create tax rules
- `GET /api/v1/compliance/tax/rules/by_country/` - Get rules by country
- `GET /api/v1/compliance/tax/rules/by_jurisdiction/` - Get rules by jurisdiction
- `GET /api/v1/compliance/tax/rules/current/` - Get current tax rules
- `GET /api/v1/compliance/tax/rules/statistics/` - Get tax rule statistics

### **Tax Categories**
- `GET /api/v1/compliance/tax/categories/` - List tax categories
- `POST /api/v1/compliance/tax/categories/` - Create tax category
- `GET /api/v1/compliance/tax/categories/{id}/` - Get category details
- `PUT /api/v1/compliance/tax/categories/{id}/` - Update category
- `PATCH /api/v1/compliance/tax/categories/{id}/` - Partial update category
- `DELETE /api/v1/compliance/tax/categories/{id}/` - Delete category
- `GET /api/v1/compliance/tax/categories/{id}/subcategories/` - Get subcategories
- `GET /api/v1/compliance/tax/categories/active/` - Get active categories
- `GET /api/v1/compliance/tax/categories/deductible/` - Get deductible categories
- `GET /api/v1/compliance/tax/categories/parents/` - Get parent categories
- `GET /api/v1/compliance/tax/categories/statistics/` - Get category statistics

### **Tax Filings**
- `GET /api/v1/compliance/tax/filings/` - List tax filings
- `POST /api/v1/compliance/tax/filings/` - Create tax filing
- `GET /api/v1/compliance/tax/filings/{id}/` - Get filing details
- `PUT /api/v1/compliance/tax/filings/{id}/` - Update filing
- `PATCH /api/v1/compliance/tax/filings/{id}/` - Partial update filing
- `DELETE /api/v1/compliance/tax/filings/{id}/` - Delete filing
- `POST /api/v1/compliance/tax/filings/{id}/review/` - Review filing
- `POST /api/v1/compliance/tax/filings/{id}/submit/` - Submit filing
- `GET /api/v1/compliance/tax/filings/approved/` - Get approved filings
- `POST /api/v1/compliance/tax/filings/bulk_create/` - Bulk create filings
- `GET /api/v1/compliance/tax/filings/due_soon/` - Get filings due soon
- `GET /api/v1/compliance/tax/filings/overdue/` - Get overdue filings
- `GET /api/v1/compliance/tax/filings/pending/` - Get pending filings
- `POST /api/v1/compliance/tax/filings/run_ai_classification/` - Run AI classification
- `GET /api/v1/compliance/tax/filings/statistics/` - Get filing statistics
- `GET /api/v1/compliance/tax/filings/submitted/` - Get submitted filings

---

## 🤖 **AI Advisory**

### **Advisory Insights**
- `GET /api/v1/advisory/insights/` - List advisory insights
- `POST /api/v1/advisory/insights/` - Create insight
- `GET /api/v1/advisory/insights/{id}/` - Get insight details
- `PUT /api/v1/advisory/insights/{id}/` - Update insight
- `PATCH /api/v1/advisory/insights/{id}/` - Partial update insight
- `DELETE /api/v1/advisory/insights/{id}/` - Delete insight
- `POST /api/v1/advisory/insights/{id}/review/` - Review insight
- `POST /api/v1/advisory/insights/bulk_create/` - Bulk create insights
- `GET /api/v1/advisory/insights/due_for_follow_up/` - Get insights due for follow-up
- `GET /api/v1/advisory/insights/expired/` - Get expired insights
- `POST /api/v1/advisory/insights/filter/` - Filter insights
- `GET /api/v1/advisory/insights/high_priority/` - Get high priority insights
- `GET /api/v1/advisory/insights/implemented/` - Get implemented insights
- `GET /api/v1/advisory/insights/pending/` - Get pending insights
- `GET /api/v1/advisory/insights/statistics/` - Get insight statistics

### **Advisory Reports**
- `GET /api/v1/advisory/reports/` - List advisory reports
- `POST /api/v1/advisory/reports/` - Create report
- `GET /api/v1/advisory/reports/{id}/` - Get report details
- `PUT /api/v1/advisory/reports/{id}/` - Update report
- `PATCH /api/v1/advisory/reports/{id}/` - Partial update report
- `DELETE /api/v1/advisory/reports/{id}/` - Delete report
- `POST /api/v1/advisory/reports/{id}/generate/` - Generate report
- `GET /api/v1/advisory/reports/{id}/insights/` - Get report insights
- `POST /api/v1/advisory/reports/{id}/publish/` - Publish report
- `GET /api/v1/advisory/reports/completed/` - Get completed reports
- `GET /api/v1/advisory/reports/published/` - Get published reports
- `GET /api/v1/advisory/reports/statistics/` - Get report statistics

### **Advisory Suggestions**
- `GET /api/v1/advisory/suggestions/` - List suggestions
- `POST /api/v1/advisory/suggestions/` - Create suggestion
- `GET /api/v1/advisory/suggestions/{id}/` - Get suggestion details
- `PUT /api/v1/advisory/suggestions/{id}/` - Update suggestion
- `PATCH /api/v1/advisory/suggestions/{id}/` - Partial update suggestion
- `DELETE /api/v1/advisory/suggestions/{id}/` - Delete suggestion
- `GET /api/v1/advisory/suggestions/categories/` - Get suggestion categories
- `GET /api/v1/advisory/suggestions/suggestions/` - Get AI suggestions
- `GET /api/v1/advisory/suggestions/task_status/` - Get task status

### **Advisory Templates**
- `GET /api/v1/advisory/templates/` - List templates
- `POST /api/v1/advisory/templates/` - Create template
- `GET /api/v1/advisory/templates/{id}/` - Get template details
- `PUT /api/v1/advisory/templates/{id}/` - Update template
- `PATCH /api/v1/advisory/templates/{id}/` - Partial update template
- `DELETE /api/v1/advisory/templates/{id}/` - Delete template
- `POST /api/v1/advisory/templates/{id}/use/` - Use template
- `GET /api/v1/advisory/templates/active/` - Get active templates
- `GET /api/v1/advisory/templates/statistics/` - Get template statistics

---

## 🔍 **Audit Trail**

### **Audit Logs**
- `GET /api/v1/audit-trail/logs/` - List audit logs
- `POST /api/v1/audit-trail/logs/` - Create audit log
- `GET /api/v1/audit-trail/logs/{id}/` - Get log details
- `PUT /api/v1/audit-trail/logs/{id}/` - Update log
- `PATCH /api/v1/audit-trail/logs/{id}/` - Partial update log
- `DELETE /api/v1/audit-trail/logs/{id}/` - Delete log
- `GET /api/v1/audit-trail/logs/by_action/` - Get logs by action
- `GET /api/v1/audit-trail/logs/by_user/` - Get logs by user
- `GET /api/v1/audit-trail/logs/export/` - Export audit logs
- `GET /api/v1/audit-trail/logs/summary/` - Get audit summary

---

## 🏥 **Core & System**

### **System Configuration**
- `GET /api/v1/core/configurations/` - List configurations
- `POST /api/v1/core/configurations/` - Create configuration
- `GET /api/v1/core/configurations/{id}/` - Get configuration details
- `PUT /api/v1/core/configurations/{id}/` - Update configuration
- `PATCH /api/v1/core/configurations/{id}/` - Partial update configuration
- `DELETE /api/v1/core/configurations/{id}/` - Delete configuration
- `POST /api/v1/core/configurations/{id}/toggle_active/` - Toggle active status
- `GET /api/v1/core/configurations/active/` - Get active configurations

### **Health Monitoring**
- `GET /api/v1/core/health/` - Basic health check
- `GET /api/v1/core/health/detailed/` - Detailed health check
- `GET /api/v1/core/health/metrics/` - System metrics
- `GET /api/v1/core/health/tenant/` - Tenant health check

### **AI Engine Integration**
- `POST /api/v1/core/ai/anomaly/` - Start anomaly detection
- `POST /api/v1/core/ai/classify/` - Start tax classification
- `POST /api/v1/core/ai/forecast/` - Start tax forecasting
- `GET /api/v1/core/ai/health/` - Check AI engine health
- `POST /api/v1/core/ai/reconcile/` - Start AI reconciliation
- `GET /api/v1/core/ai/tasks/{task_id}/` - Get task result
- `POST /api/v1/core/ai/tasks/{task_id}/cancel/` - Cancel task

---

## 📊 **Common Query Parameters**

Most list endpoints support these parameters:
- `?page=1` - Page number
- `?page_size=20` - Items per page
- `?search=term` - Search term
- `?ordering=field` - Order by field
- `?filter_field=value` - Filter by field

## 🔐 **Authentication Examples**

### **Login Request**
```bash
curl -X POST http://localhost:8000/api/v1/accounts/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'
```

### **Authenticated Request**
```bash
curl -H "Authorization: Bearer <access_token>" \
     -H "X-Tenant-ID: <tenant_id>" \
     http://localhost:8000/api/v1/accounts/users/me/
```

---

## 🚀 **Quick Start**

1. **Login** to get JWT tokens
2. **Set headers** for all requests:
   - `Authorization: Bearer <access_token>`
   - `X-Tenant-ID: <tenant_id>`
3. **Use endpoints** based on your needs
4. **Check Swagger UI** at `http://localhost:8000/api/docs/` for interactive testing

---

**Total Endpoints: 200+**  
**Categories: 6** (Authentication, Users, Reconciliation, Compliance, Advisory, Audit)  
**Status: ✅ All endpoints available and documented**
