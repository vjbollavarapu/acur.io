/**
 * Acurio User Journey Simulation Test
 * 
 * Simulates a complete user journey through the app:
 * 1. Login → Dashboard → Reconciliation → Compliance → Advisory → Credit Control
 * 2. Validates UI behavior, navigation, and API responses
 * 3. Checks for proper error handling and user feedback
 * 
 * Usage: Run this in browser console on http://localhost:3000
 */

class UserJourneyTest {
    constructor() {
        this.baseUrl = 'http://localhost:3000';
        this.apiUrl = 'http://localhost:8000/api/v1';
        this.testResults = [];
        this.authToken = null;
        this.tenantId = null;
        this.insightId = null;
        this.notificationCount = 0;
    }

    log(testName, success, message = '', data = null) {
        const status = success ? '✅' : '❌';
        console.log(`${status} ${testName}`);
        if (message) console.log(`   ${message}`);
        if (data) console.log(`   Data:`, data);
        
        this.testResults.push({
            test: testName,
            success,
            message,
            data,
            timestamp: new Date().toISOString()
        });
    }

    async sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    async makeRequest(url, options = {}) {
        try {
            const response = await fetch(url, {
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': this.authToken ? `Bearer ${this.authToken}` : '',
                    'X-Tenant-ID': this.tenantId || '',
                    ...options.headers
                },
                ...options
            });
            
            const data = await response.json().catch(() => null);
            return { response, data, success: response.ok };
        } catch (error) {
            return { response: null, data: null, success: false, error };
        }
    }

    async test1_Login() {
        console.log('\n1️⃣ Testing Login Flow...');
        
        // Navigate to login page
        window.location.href = `${this.baseUrl}/auth/login`;
        await this.sleep(2000);
        
        // Check if we're on login page
        const isLoginPage = window.location.pathname.includes('/auth/login');
        this.log('Navigate to Login', isLoginPage, `Current path: ${window.location.pathname}`);
        
        if (!isLoginPage) {
            return false;
        }

        // Fill login form
        const emailInput = document.querySelector('input[type="email"], input[name="email"]');
        const passwordInput = document.querySelector('input[type="password"], input[name="password"]');
        const submitButton = document.querySelector('button[type="submit"], button:contains("Login")');
        
        if (!emailInput || !passwordInput || !submitButton) {
            this.log('Login Form Elements', false, 'Could not find login form elements');
            return false;
        }

        // Use test credentials
        emailInput.value = 'admin@acurio.com';
        passwordInput.value = 'admin123';
        
        // Trigger input events
        emailInput.dispatchEvent(new Event('input', { bubbles: true }));
        passwordInput.dispatchEvent(new Event('input', { bubbles: true }));
        
        this.log('Login Form Filled', true, 'Email and password entered');
        
        // Submit form
        submitButton.click();
        await this.sleep(3000);
        
        // Check if redirected to dashboard
        const isDashboard = window.location.pathname.includes('/app/dashboard') || 
                           window.location.pathname.includes('/app/');
        
        this.log('Login Success', isDashboard, `Redirected to: ${window.location.pathname}`);
        
        if (isDashboard) {
            // Extract auth token from localStorage
            this.authToken = localStorage.getItem('authToken') || localStorage.getItem('token');
            this.tenantId = localStorage.getItem('tenantId') || localStorage.getItem('activeTenantId');
            
            this.log('Auth Token Retrieved', !!this.authToken, `Token: ${this.authToken ? 'Present' : 'Missing'}`);
            this.log('Tenant ID Retrieved', !!this.tenantId, `Tenant: ${this.tenantId || 'Missing'}`);
        }
        
        return isDashboard;
    }

    async test2_DashboardKPIs() {
        console.log('\n2️⃣ Testing Dashboard KPIs...');
        
        // Navigate to dashboard
        window.location.href = `${this.baseUrl}/app/dashboard`;
        await this.sleep(2000);
        
        const isDashboard = window.location.pathname.includes('/dashboard');
        this.log('Navigate to Dashboard', isDashboard, `Current path: ${window.location.pathname}`);
        
        if (!isDashboard) return false;
        
        // Check for KPI cards
        const kpiCards = document.querySelectorAll('[data-testid="kpi-card"], .kpi-card, .card');
        this.log('KPI Cards Found', kpiCards.length > 0, `Found ${kpiCards.length} cards`);
        
        // Check for specific KPI elements
        const matchRateCard = document.querySelector('[data-testid="match-rate-card"], .match-rate, *:contains("Match Rate")');
        const gstCard = document.querySelector('[data-testid="gst-card"], .gst-card, *:contains("GST")');
        const cashFlowCard = document.querySelector('[data-testid="cash-flow-card"], .cash-flow, *:contains("Cash Flow")');
        
        this.log('Match Rate Card', !!matchRateCard, 'Match rate KPI card present');
        this.log('GST Card', !!gstCard, 'GST KPI card present');
        this.log('Cash Flow Card', !!cashFlowCard, 'Cash flow KPI card present');
        
        // Check for loading states
        const loadingSpinners = document.querySelectorAll('.loading, .spinner, [data-testid="loading"]');
        this.log('No Loading States', loadingSpinners.length === 0, `Found ${loadingSpinners.length} loading indicators`);
        
        return true;
    }

    async test3_Reconciliation() {
        console.log('\n3️⃣ Testing Reconciliation Flow...');
        
        // Navigate to reconciliation
        window.location.href = `${this.baseUrl}/app/reconciliation`;
        await this.sleep(2000);
        
        const isReconciliation = window.location.pathname.includes('/reconciliation');
        this.log('Navigate to Reconciliation', isReconciliation, `Current path: ${window.location.pathname}`);
        
        if (!isReconciliation) return false;
        
        // Check for upload sections
        const uploadSections = document.querySelectorAll('[data-testid="upload-section"], .upload-section, .upload-panel');
        this.log('Upload Sections', uploadSections.length >= 3, `Found ${uploadSections.length} upload sections (expected 3)`);
        
        // Check for run reconciliation button
        const runButton = document.querySelector('[data-testid="run-reconciliation"], button:contains("Run Reconciliation"), button:contains("Reconcile")');
        this.log('Run Button Found', !!runButton, 'Run reconciliation button present');
        
        if (runButton) {
            // Click run reconciliation
            runButton.click();
            await this.sleep(3000);
            
            // Check for match rate card update
            const matchRateCard = document.querySelector('[data-testid="match-rate-card"], .match-rate, *:contains("Match Rate")');
            const matchRateValue = matchRateCard?.textContent?.match(/\d+%/) || [];
            
            this.log('Reconciliation Executed', matchRateValue.length > 0, `Match rate: ${matchRateValue[0] || 'Not found'}`);
        }
        
        return true;
    }

    async test4_Compliance() {
        console.log('\n4️⃣ Testing Compliance Flow...');
        
        // Navigate to compliance
        window.location.href = `${this.baseUrl}/app/compliance`;
        await this.sleep(2000);
        
        const isCompliance = window.location.pathname.includes('/compliance');
        this.log('Navigate to Compliance', isCompliance, `Current path: ${window.location.pathname}`);
        
        if (!isCompliance) return false;
        
        // Check for trial balance upload
        const tbUpload = document.querySelector('[data-testid="tb-upload"], .trial-balance-upload, input[type="file"]');
        this.log('Trial Balance Upload', !!tbUpload, 'Trial balance upload input present');
        
        // Check for run tax analysis button
        const taxAnalysisButton = document.querySelector('[data-testid="run-tax-analysis"], button:contains("Run Tax Analysis"), button:contains("Analyze")');
        this.log('Tax Analysis Button', !!taxAnalysisButton, 'Run tax analysis button present');
        
        if (taxAnalysisButton) {
            // Click run tax analysis
            taxAnalysisButton.click();
            await this.sleep(3000);
            
            // Check for GST card update
            const gstCard = document.querySelector('[data-testid="gst-card"], .gst-card, *:contains("GST")');
            const gstValue = gstCard?.textContent?.match(/\$[\d,]+/) || [];
            
            this.log('Tax Analysis Executed', gstValue.length > 0, `GST value: ${gstValue[0] || 'Not found'}`);
        }
        
        return true;
    }

    async test5_ComplianceForecast() {
        console.log('\n5️⃣ Testing Compliance Forecast...');
        
        // Navigate to forecast page
        window.location.href = `${this.baseUrl}/app/compliance/forecast`;
        await this.sleep(2000);
        
        const isForecast = window.location.pathname.includes('/forecast');
        this.log('Navigate to Forecast', isForecast, `Current path: ${window.location.pathname}`);
        
        if (!isForecast) return false;
        
        // Check for forecast chart
        const forecastChart = document.querySelector('[data-testid="forecast-chart"], .forecast-chart, .recharts-wrapper');
        this.log('Forecast Chart', !!forecastChart, 'Forecast chart component present');
        
        // Check for run forecast button
        const forecastButton = document.querySelector('[data-testid="run-forecast"], button:contains("Run Forecast"), button:contains("Generate")');
        this.log('Forecast Button', !!forecastButton, 'Run forecast button present');
        
        if (forecastButton) {
            // Click run forecast
            forecastButton.click();
            await this.sleep(3000);
            
            // Check for chart update
            const chartLines = document.querySelectorAll('.recharts-line, .line, path[stroke]');
            this.log('Chart Lines Updated', chartLines.length > 0, `Found ${chartLines.length} chart lines`);
        }
        
        return true;
    }

    async test6_Advisory() {
        console.log('\n6️⃣ Testing Advisory Insights...');
        
        // Navigate to advisory
        window.location.href = `${this.baseUrl}/app/advisory`;
        await this.sleep(2000);
        
        const isAdvisory = window.location.pathname.includes('/advisory');
        this.log('Navigate to Advisory', isAdvisory, `Current path: ${window.location.pathname}`);
        
        if (!isAdvisory) return false;
        
        // Check for refresh insights button
        const refreshButton = document.querySelector('[data-testid="refresh-insights"], button:contains("Refresh Insights"), button:contains("Refresh")');
        this.log('Refresh Button', !!refreshButton, 'Refresh insights button present');
        
        if (refreshButton) {
            // Click refresh insights
            refreshButton.click();
            await this.sleep(3000);
            
            // Check for insight cards
            const insightCards = document.querySelectorAll('[data-testid="insight-card"], .insight-card, .card');
            this.log('Insight Cards Populated', insightCards.length > 0, `Found ${insightCards.length} insight cards`);
            
            if (insightCards.length > 0) {
                // Store first insight ID for feedback test
                const firstCard = insightCards[0];
                this.insightId = firstCard.getAttribute('data-insight-id') || 
                               firstCard.querySelector('[data-testid="insight-id"]')?.textContent;
            }
        }
        
        return true;
    }

    async test7_Feedback() {
        console.log('\n7️⃣ Testing Feedback System...');
        
        if (!this.insightId) {
            this.log('Feedback Test', false, 'No insight ID available');
            return false;
        }
        
        // Find helpful button on first insight card
        const helpfulButton = document.querySelector('[data-testid="helpful-button"], button:contains("👍"), button:contains("Helpful")');
        this.log('Helpful Button', !!helpfulButton, 'Helpful button found');
        
        if (helpfulButton) {
            // Click helpful button
            helpfulButton.click();
            await this.sleep(2000);
            
            // Check for toast notification
            const toast = document.querySelector('.toast, .notification, [data-testid="toast"]');
            const toastText = toast?.textContent?.toLowerCase() || '';
            const feedbackSaved = toastText.includes('feedback') && toastText.includes('saved');
            
            this.log('Feedback Toast', feedbackSaved, `Toast: ${toast?.textContent || 'Not found'}`);
        }
        
        return true;
    }

    async test8_Notifications() {
        console.log('\n8️⃣ Testing Notification Bell...');
        
        // Find notification bell
        const notificationBell = document.querySelector('[data-testid="notification-bell"], .notification-bell, button:contains("🔔")');
        this.log('Notification Bell', !!notificationBell, 'Notification bell component found');
        
        if (notificationBell) {
            // Check initial badge count
            const badge = notificationBell.querySelector('.badge, .count, [data-testid="notification-count"]');
            const initialCount = badge ? parseInt(badge.textContent) || 0 : 0;
            this.notificationCount = initialCount;
            
            this.log('Initial Notification Count', true, `Count: ${initialCount}`);
            
            // Click notification bell
            notificationBell.click();
            await this.sleep(1000);
            
            // Check for notification list
            const notificationList = document.querySelector('[data-testid="notification-list"], .notification-list, .popover');
            this.log('Notification List', !!notificationList, 'Notification list opened');
            
            if (notificationList) {
                // Find first unread notification
                const unreadNotification = notificationList.querySelector('[data-testid="unread-notification"], .unread, .notification-item');
                
                if (unreadNotification) {
                    // Click to mark as read
                    unreadNotification.click();
                    await this.sleep(1000);
                    
                    // Check if badge count decreased
                    const newBadge = notificationBell.querySelector('.badge, .count, [data-testid="notification-count"]');
                    const newCount = newBadge ? parseInt(newBadge.textContent) || 0 : 0;
                    
                    this.log('Notification Marked Read', newCount < this.notificationCount, 
                           `Count: ${this.notificationCount} → ${newCount}`);
                }
            }
        }
        
        return true;
    }

    async test9_CreditControl() {
        console.log('\n9️⃣ Testing Credit Control...');
        
        // Navigate to credit control
        window.location.href = `${this.baseUrl}/app/creditcontrol`;
        await this.sleep(2000);
        
        const isCreditControl = window.location.pathname.includes('/creditcontrol');
        this.log('Navigate to Credit Control', isCreditControl, `Current path: ${window.location.pathname}`);
        
        if (!isCreditControl) return false;
        
        // Check for auto detect button
        const autoDetectButton = document.querySelector('[data-testid="auto-detect"], button:contains("Auto Detect"), button:contains("Detect Overdues")');
        this.log('Auto Detect Button', !!autoDetectButton, 'Auto detect overdues button found');
        
        if (autoDetectButton) {
            // Click auto detect
            autoDetectButton.click();
            await this.sleep(3000);
            
            // Check for table updates
            const overdueTable = document.querySelector('[data-testid="overdue-table"], .overdue-table, table');
            const tableRows = overdueTable ? overdueTable.querySelectorAll('tbody tr, .table-row') : [];
            
            this.log('Overdue Table Updated', tableRows.length > 0, `Found ${tableRows.length} overdue entries`);
        }
        
        return true;
    }

    async test10_DecisionHistory() {
        console.log('\n🔟 Testing Decision History...');
        
        // Look for decision history tab
        const decisionTab = document.querySelector('[data-testid="decision-tab"], .decision-tab, button:contains("Decision History")');
        this.log('Decision History Tab', !!decisionTab, 'Decision history tab found');
        
        if (decisionTab) {
            // Click decision history tab
            decisionTab.click();
            await this.sleep(1000);
            
            // Check for decision history table
            const decisionTable = document.querySelector('[data-testid="decision-table"], .decision-table, table');
            const decisionRows = decisionTable ? decisionTable.querySelectorAll('tbody tr, .table-row') : [];
            
            this.log('Decision History Table', decisionRows.length > 0, `Found ${decisionRows.length} decision entries`);
            
            // Check for recent actions
            const recentActions = Array.from(decisionRows).filter(row => {
                const text = row.textContent.toLowerCase();
                return text.includes('credit') || text.includes('reconciliation') || text.includes('advisory');
            });
            
            this.log('Recent Actions Logged', recentActions.length > 0, `Found ${recentActions.length} recent actions`);
        }
        
        return true;
    }

    async testUI_Consistency() {
        console.log('\n🎨 Testing UI Consistency...');
        
        // Check sidebar navigation
        const sidebar = document.querySelector('[data-testid="sidebar"], .sidebar, nav');
        this.log('Sidebar Present', !!sidebar, 'Sidebar navigation component found');
        
        // Check topbar elements
        const topbar = document.querySelector('[data-testid="topbar"], .topbar, header');
        const notificationBell = topbar?.querySelector('[data-testid="notification-bell"], .notification-bell');
        const profileMenu = topbar?.querySelector('[data-testid="profile-menu"], .profile-menu');
        const drawerToggle = topbar?.querySelector('[data-testid="drawer-toggle"], .drawer-toggle');
        
        this.log('Topbar Present', !!topbar, 'Topbar component found');
        this.log('Notification Bell in Topbar', !!notificationBell, 'Notification bell in topbar');
        this.log('Profile Menu in Topbar', !!profileMenu, 'Profile menu in topbar');
        this.log('Drawer Toggle in Topbar', !!drawerToggle, 'Drawer toggle in topbar');
        
        // Check for console errors
        const originalError = console.error;
        const errors = [];
        console.error = (...args) => {
            errors.push(args.join(' '));
            originalError.apply(console, args);
        };
        
        // Trigger some UI interactions to check for errors
        const buttons = document.querySelectorAll('button');
        buttons.forEach(btn => {
            if (btn.textContent.includes('Refresh') || btn.textContent.includes('Run')) {
                btn.click();
            }
        });
        
        await this.sleep(2000);
        
        // Restore console.error
        console.error = originalError;
        
        this.log('No Console Errors', errors.length === 0, `Found ${errors.length} console errors`);
        if (errors.length > 0) {
            console.log('Console errors:', errors);
        }
        
        return true;
    }

    async runCompleteJourney() {
        console.log('🚀 Starting Acurio User Journey Simulation');
        console.log('==========================================');
        
        const tests = [
            { name: 'Login Flow', fn: () => this.test1_Login() },
            { name: 'Dashboard KPIs', fn: () => this.test2_DashboardKPIs() },
            { name: 'Reconciliation', fn: () => this.test3_Reconciliation() },
            { name: 'Compliance', fn: () => this.test4_Compliance() },
            { name: 'Compliance Forecast', fn: () => this.test5_ComplianceForecast() },
            { name: 'Advisory Insights', fn: () => this.test6_Advisory() },
            { name: 'Feedback System', fn: () => this.test7_Feedback() },
            { name: 'Notifications', fn: () => this.test8_Notifications() },
            { name: 'Credit Control', fn: () => this.test9_CreditControl() },
            { name: 'Decision History', fn: () => this.test10_DecisionHistory() },
            { name: 'UI Consistency', fn: () => this.testUI_Consistency() }
        ];
        
        let passed = 0;
        let total = tests.length;
        
        for (const test of tests) {
            try {
                const result = await test.fn();
                if (result) passed++;
            } catch (error) {
                console.error(`❌ ${test.name} failed with error:`, error);
            }
        }
        
        // Summary
        console.log('\n==========================================');
        console.log('📊 User Journey Test Results:');
        console.log('==========================================');
        
        this.testResults.forEach(result => {
            const status = result.success ? '✅' : '❌';
            console.log(`${status} ${result.test}`);
            if (result.message) console.log(`   ${result.message}`);
        });
        
        console.log(`\nOverall: ${passed}/${total} tests passed`);
        
        if (passed === total) {
            console.log('🎉 Complete user journey simulation successful!');
        } else {
            console.log('💥 Some user journey tests failed!');
        }
        
        return { passed, total, results: this.testResults };
    }
}

// Auto-run if in browser
if (typeof window !== 'undefined') {
    console.log('🧪 Acurio User Journey Test loaded. Run: new UserJourneyTest().runCompleteJourney()');
    
    // Auto-run after 2 seconds if on localhost
    if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
        setTimeout(() => {
            console.log('🚀 Auto-starting user journey test...');
            new UserJourneyTest().runCompleteJourney();
        }, 2000);
    }
}

// Export for Node.js usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = UserJourneyTest;
}
