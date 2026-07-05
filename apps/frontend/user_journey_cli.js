#!/usr/bin/env node

/**
 * Acurio User Journey CLI Test Runner
 * 
 * Command-line interface for running user journey tests
 * 
 * Usage:
 *   node user_journey_cli.js
 *   node user_journey_cli.js --headless
 *   node user_journey_cli.js --verbose
 */

const puppeteer = require('puppeteer');
const path = require('path');

class UserJourneyCLI {
    constructor(options = {}) {
        this.options = {
            headless: options.headless !== false,
            verbose: options.verbose || false,
            baseUrl: options.baseUrl || 'http://localhost:3000',
            apiUrl: options.apiUrl || 'http://localhost:8000/api/v1',
            timeout: options.timeout || 30000
        };
        this.browser = null;
        this.page = null;
        this.results = [];
    }

    log(message, type = 'info') {
        const timestamp = new Date().toLocaleTimeString();
        const prefix = type === 'error' ? '❌' : type === 'success' ? '✅' : type === 'warn' ? '⚠️' : 'ℹ️';
        console.log(`[${timestamp}] ${prefix} ${message}`);
    }

    async setup() {
        this.log('Setting up browser...');
        
        this.browser = await puppeteer.launch({
            headless: this.options.headless,
            args: ['--no-sandbox', '--disable-setuid-sandbox']
        });
        
        this.page = await this.browser.newPage();
        
        // Set viewport
        await this.page.setViewport({ width: 1280, height: 720 });
        
        // Enable console logging
        if (this.options.verbose) {
            this.page.on('console', msg => {
                const type = msg.type();
                const text = msg.text();
                if (type === 'error') {
                    this.log(`Console Error: ${text}`, 'error');
                } else if (type === 'warn') {
                    this.log(`Console Warning: ${text}`, 'warn');
                } else if (this.options.verbose) {
                    this.log(`Console ${type}: ${text}`);
                }
            });
        }
        
        // Handle page errors
        this.page.on('pageerror', error => {
            this.log(`Page Error: ${error.message}`, 'error');
        });
        
        this.log('Browser setup complete');
    }

    async teardown() {
        if (this.browser) {
            await this.browser.close();
            this.log('Browser closed');
        }
    }

    async checkServers() {
        this.log('Checking server connectivity...');
        
        try {
            // Check backend
            const backendResponse = await this.page.goto(`${this.options.apiUrl.replace('/api/v1', '')}/api/health/`, { 
                waitUntil: 'networkidle0',
                timeout: 5000 
            });
            const backendOk = backendResponse && backendResponse.ok();
            
            // Check AI Engine
            const aiEngineResponse = await this.page.goto('http://localhost:8001/health', { 
                waitUntil: 'networkidle0',
                timeout: 5000 
            });
            const aiEngineOk = aiEngineResponse && aiEngineResponse.ok();
            
            // Check frontend
            const frontendResponse = await this.page.goto(this.options.baseUrl, { 
                waitUntil: 'networkidle0',
                timeout: 5000 
            });
            const frontendOk = frontendResponse && frontendResponse.ok();
            
            this.log(`Backend: ${backendOk ? '✅' : '❌'}`);
            this.log(`AI Engine: ${aiEngineOk ? '✅' : '❌'}`);
            this.log(`Frontend: ${frontendOk ? '✅' : '❌'}`);
            
            return backendOk && aiEngineOk && frontendOk;
            
        } catch (error) {
            this.log(`Server check failed: ${error.message}`, 'error');
            return false;
        }
    }

    async testLogin() {
        this.log('Testing login flow...');
        
        try {
            // Navigate to login page
            await this.page.goto(`${this.options.baseUrl}/auth/login`, { 
                waitUntil: 'networkidle0' 
            });
            
            // Wait for login form
            await this.page.waitForSelector('input[type="email"], input[name="email"]', { timeout: 10000 });
            
            // Fill login form
            await this.page.type('input[type="email"], input[name="email"]', 'admin@acurio.com');
            await this.page.type('input[type="password"], input[name="password"]', 'admin123');
            
            // Submit form
            await this.page.click('button[type="submit"], button:contains("Login")');
            
            // Wait for redirect
            await this.page.waitForNavigation({ waitUntil: 'networkidle0', timeout: 10000 });
            
            const currentUrl = this.page.url();
            const loginSuccess = currentUrl.includes('/app/') || currentUrl.includes('/dashboard');
            
            this.log(`Login ${loginSuccess ? 'successful' : 'failed'}: ${currentUrl}`);
            return loginSuccess;
            
        } catch (error) {
            this.log(`Login test failed: ${error.message}`, 'error');
            return false;
        }
    }

    async testDashboard() {
        this.log('Testing dashboard...');
        
        try {
            await this.page.goto(`${this.options.baseUrl}/app/dashboard`, { 
                waitUntil: 'networkidle0' 
            });
            
            // Check for KPI cards
            const kpiCards = await this.page.$$('.card, [data-testid="kpi-card"]');
            this.log(`Found ${kpiCards.length} KPI cards`);
            
            // Check for specific elements
            const matchRateCard = await this.page.$('*:contains("Match Rate"), [data-testid="match-rate-card"]');
            const gstCard = await this.page.$('*:contains("GST"), [data-testid="gst-card"]');
            
            this.log(`Match Rate Card: ${matchRateCard ? '✅' : '❌'}`);
            this.log(`GST Card: ${gstCard ? '✅' : '❌'}`);
            
            return kpiCards.length > 0;
            
        } catch (error) {
            this.log(`Dashboard test failed: ${error.message}`, 'error');
            return false;
        }
    }

    async testReconciliation() {
        this.log('Testing reconciliation...');
        
        try {
            await this.page.goto(`${this.options.baseUrl}/app/reconciliation`, { 
                waitUntil: 'networkidle0' 
            });
            
            // Check for upload sections
            const uploadSections = await this.page.$$('.upload-section, [data-testid="upload-section"]');
            this.log(`Found ${uploadSections.length} upload sections`);
            
            // Look for run reconciliation button
            const runButton = await this.page.$('button:contains("Run Reconciliation"), [data-testid="run-reconciliation"]');
            
            if (runButton) {
                this.log('Clicking run reconciliation button...');
                await runButton.click();
                await this.page.waitForTimeout(3000);
                
                // Check for match rate update
                const matchRateElement = await this.page.$('*:contains("Match Rate"), [data-testid="match-rate-card"]');
                const matchRateText = matchRateElement ? await matchRateElement.textContent() : '';
                const hasMatchRate = matchRateText.includes('%');
                
                this.log(`Match rate updated: ${hasMatchRate ? '✅' : '❌'}`);
                return hasMatchRate;
            }
            
            return false;
            
        } catch (error) {
            this.log(`Reconciliation test failed: ${error.message}`, 'error');
            return false;
        }
    }

    async testCompliance() {
        this.log('Testing compliance...');
        
        try {
            await this.page.goto(`${this.options.baseUrl}/app/compliance`, { 
                waitUntil: 'networkidle0' 
            });
            
            // Look for run tax analysis button
            const taxButton = await this.page.$('button:contains("Run Tax Analysis"), [data-testid="run-tax-analysis"]');
            
            if (taxButton) {
                this.log('Clicking run tax analysis button...');
                await taxButton.click();
                await this.page.waitForTimeout(3000);
                
                // Check for GST card update
                const gstElement = await this.page.$('*:contains("GST"), [data-testid="gst-card"]');
                const gstText = gstElement ? await gstElement.textContent() : '';
                const hasGstValue = gstText.includes('$') || gstText.includes('GST');
                
                this.log(`GST analysis completed: ${hasGstValue ? '✅' : '❌'}`);
                return hasGstValue;
            }
            
            return false;
            
        } catch (error) {
            this.log(`Compliance test failed: ${error.message}`, 'error');
            return false;
        }
    }

    async testAdvisory() {
        this.log('Testing advisory insights...');
        
        try {
            await this.page.goto(`${this.options.baseUrl}/app/advisory`, { 
                waitUntil: 'networkidle0' 
            });
            
            // Look for refresh insights button
            const refreshButton = await this.page.$('button:contains("Refresh Insights"), [data-testid="refresh-insights"]');
            
            if (refreshButton) {
                this.log('Clicking refresh insights button...');
                await refreshButton.click();
                await this.page.waitForTimeout(3000);
                
                // Check for insight cards
                const insightCards = await this.page.$$('.insight-card, [data-testid="insight-card"], .card');
                this.log(`Found ${insightCards.length} insight cards`);
                
                // Look for helpful button
                const helpfulButton = await this.page.$('button:contains("👍"), [data-testid="helpful-button"]');
                
                if (helpfulButton) {
                    this.log('Clicking helpful button...');
                    await helpfulButton.click();
                    await this.page.waitForTimeout(2000);
                    
                    // Check for toast notification
                    const toast = await this.page.$('.toast, .notification, [data-testid="toast"]');
                    const toastText = toast ? await toast.textContent() : '';
                    const hasFeedbackToast = toastText.toLowerCase().includes('feedback');
                    
                    this.log(`Feedback toast: ${hasFeedbackToast ? '✅' : '❌'}`);
                }
                
                return insightCards.length > 0;
            }
            
            return false;
            
        } catch (error) {
            this.log(`Advisory test failed: ${error.message}`, 'error');
            return false;
        }
    }

    async testNotifications() {
        this.log('Testing notifications...');
        
        try {
            // Look for notification bell
            const notificationBell = await this.page.$('.notification-bell, [data-testid="notification-bell"]');
            
            if (notificationBell) {
                this.log('Clicking notification bell...');
                await notificationBell.click();
                await this.page.waitForTimeout(1000);
                
                // Check for notification list
                const notificationList = await this.page.$('.notification-list, [data-testid="notification-list"]');
                this.log(`Notification list opened: ${notificationList ? '✅' : '❌'}`);
                
                return !!notificationList;
            }
            
            return false;
            
        } catch (error) {
            this.log(`Notifications test failed: ${error.message}`, 'error');
            return false;
        }
    }

    async runAllTests() {
        this.log('🚀 Starting Acurio User Journey CLI Test');
        this.log('==========================================');
        
        try {
            await this.setup();
            
            // Check servers
            const serversOk = await this.checkServers();
            if (!serversOk) {
                this.log('Server check failed. Please ensure all services are running.', 'error');
                return false;
            }
            
            // Run tests
            const tests = [
                { name: 'Login', fn: () => this.testLogin() },
                { name: 'Dashboard', fn: () => this.testDashboard() },
                { name: 'Reconciliation', fn: () => this.testReconciliation() },
                { name: 'Compliance', fn: () => this.testCompliance() },
                { name: 'Advisory', fn: () => this.testAdvisory() },
                { name: 'Notifications', fn: () => this.testNotifications() }
            ];
            
            let passed = 0;
            for (const test of tests) {
                try {
                    const result = await test.fn();
                    this.results.push({ name: test.name, passed: result });
                    if (result) passed++;
                } catch (error) {
                    this.log(`Test ${test.name} failed with error: ${error.message}`, 'error');
                    this.results.push({ name: test.name, passed: false, error: error.message });
                }
            }
            
            // Summary
            this.log('\n==========================================');
            this.log('📊 Test Results:');
            this.log('==========================================');
            
            this.results.forEach(result => {
                const status = result.passed ? '✅' : '❌';
                this.log(`${status} ${result.name}`);
                if (result.error) {
                    this.log(`   Error: ${result.error}`, 'error');
                }
            });
            
            this.log(`\nOverall: ${passed}/${tests.length} tests passed`);
            
            if (passed === tests.length) {
                this.log('🎉 All user journey tests passed!', 'success');
                return true;
            } else {
                this.log('💥 Some user journey tests failed!', 'error');
                return false;
            }
            
        } finally {
            await this.teardown();
        }
    }
}

// CLI interface
async function main() {
    const args = process.argv.slice(2);
    const options = {
        headless: !args.includes('--no-headless'),
        verbose: args.includes('--verbose'),
        timeout: 30000
    };
    
    const runner = new UserJourneyCLI(options);
    const success = await runner.runAllTests();
    process.exit(success ? 0 : 1);
}

// Run if called directly
if (require.main === module) {
    main().catch(error => {
        console.error('❌ Test runner failed:', error);
        process.exit(1);
    });
}

module.exports = UserJourneyCLI;
