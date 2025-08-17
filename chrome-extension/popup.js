// Claude Code Ecosystem Hub Chrome Extension - Popup Script
class EcosystemPopup {
    constructor() {
        this.apiBase = 'http://localhost:8010';
        this.isVoiceListening = false;
        this.currentCommand = '';
        this.statusData = {
            activeAgents: 12,
            tasksToday: 847,
            revenue: 12800,
            efficiency: 94.2
        };
        
        this.init();
    }

    init() {
        this.bindEvents();
        this.updateStatus();
        this.loadRecentActivity();
        this.setupVoiceRecognition();
        this.checkConnectionStatus();
        
        // Auto-refresh data every 30 seconds
        setInterval(() => {
            this.updateStatus();
            this.loadRecentActivity();
        }, 30000);
    }

    bindEvents() {
        // Quick action buttons
        document.querySelectorAll('.action-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const action = e.currentTarget.dataset.action;
                this.handleQuickAction(action);
            });
        });

        // Command input and execution
        const commandInput = document.getElementById('commandInput');
        const executeBtn = document.getElementById('executeBtn');
        const voiceBtn = document.getElementById('voiceBtn');

        commandInput.addEventListener('input', (e) => {
            this.handleCommandInput(e.target.value);
        });

        commandInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.executeCommand(e.target.value);
            }
        });

        executeBtn.addEventListener('click', () => {
            this.executeCommand(commandInput.value);
        });

        voiceBtn.addEventListener('click', () => {
            this.toggleVoiceRecognition();
        });

        // Suggestion items
        document.querySelectorAll('.suggestion-item').forEach(item => {
            item.addEventListener('click', (e) => {
                const command = e.currentTarget.dataset.command;
                commandInput.value = command;
                this.executeCommand(command);
            });
        });

        // Footer links
        document.getElementById('dashboardBtn').addEventListener('click', () => {
            this.openDashboard();
        });

        document.getElementById('docsBtn').addEventListener('click', () => {
            this.openDocumentation();
        });

        // Notification close
        const notificationClose = document.querySelector('.notification-close');
        if (notificationClose) {
            notificationClose.addEventListener('click', () => {
                this.hideNotification();
            });
        }

        // Status items click for details
        document.querySelectorAll('.status-item').forEach(item => {
            item.addEventListener('click', () => {
                this.showStatusDetails(item);
            });
        });
    }

    async checkConnectionStatus() {
        try {
            const response = await fetch(`${this.apiBase}/health`);
            const connected = response.ok;
            
            const statusIndicator = document.getElementById('statusIndicator');
            const statusDot = statusIndicator.querySelector('.status-dot');
            const statusText = statusIndicator.querySelector('.status-text');
            
            if (connected) {
                statusDot.className = 'status-dot connected';
                statusText.textContent = 'Connected';
            } else {
                statusDot.className = 'status-dot disconnected';
                statusText.textContent = 'Disconnected';
            }
        } catch (error) {
            console.error('Connection check failed:', error);
            const statusDot = document.querySelector('.status-dot');
            const statusText = document.querySelector('.status-text');
            statusDot.className = 'status-dot disconnected';
            statusText.textContent = 'Offline';
        }
    }

    handleQuickAction(action) {
        switch (action) {
            case 'deploy':
                this.quickDeploy();
                break;
            case 'agents':
                this.manageAgents();
                break;
            case 'analytics':
                this.showAnalytics();
                break;
            case 'settings':
                this.openSettings();
                break;
            default:
                this.showNotification(`Action: ${action}`, 'info');
        }
    }

    async quickDeploy() {
        this.showLoading('Initiating deployment...');
        
        try {
            // Simulate deployment API call
            await this.delay(2000);
            
            // Update UI
            this.addActivity('Deployment started', 'info', 'now');
            this.showNotification('Deployment initiated successfully!', 'success');
            
            // Open deployment page
            chrome.tabs.create({ url: `${this.apiBase}/deployment` });
        } catch (error) {
            this.showNotification('Deployment failed. Please try again.', 'error');
        } finally {
            this.hideLoading();
        }
    }

    async manageAgents() {
        try {
            chrome.tabs.create({ url: `${this.apiBase}/agents` });
            this.addActivity('Opened agent management', 'info', 'now');
        } catch (error) {
            this.showNotification('Failed to open agent management.', 'error');
        }
    }

    async showAnalytics() {
        try {
            chrome.tabs.create({ url: `${this.apiBase}/revenue` });
            this.addActivity('Opened analytics dashboard', 'info', 'now');
        } catch (error) {
            this.showNotification('Failed to open analytics.', 'error');
        }
    }

    openSettings() {
        chrome.runtime.openOptionsPage();
    }

    openDashboard() {
        chrome.tabs.create({ url: `${this.apiBase}/` });
    }

    openDocumentation() {
        chrome.tabs.create({ url: 'https://github.com/az0307/claude-ecosystem-hub' });
    }

    handleCommandInput(value) {
        this.currentCommand = value;
        
        // Show suggestions based on input
        if (value.length > 2) {
            this.showRelevantSuggestions(value);
        }
    }

    showRelevantSuggestions(input) {
        const suggestions = document.querySelectorAll('.suggestion-item');
        suggestions.forEach(item => {
            const command = item.dataset.command.toLowerCase();
            if (command.includes(input.toLowerCase())) {
                item.style.display = 'flex';
            } else {
                item.style.display = 'none';
            }
        });
    }

    async executeCommand(command) {
        if (!command.trim()) return;

        this.showLoading('Executing command...');
        
        try {
            // Parse and execute command
            const result = await this.processCommand(command);
            
            this.addActivity(`Executed: ${command}`, 'success', 'now');
            this.showNotification(result.message || 'Command executed successfully!', 'success');
            
            // Clear input
            document.getElementById('commandInput').value = '';
            
        } catch (error) {
            console.error('Command execution failed:', error);
            this.showNotification('Command execution failed. Please try again.', 'error');
        } finally {
            this.hideLoading();
        }
    }

    async processCommand(command) {
        // Simulate AI command processing
        await this.delay(1500);
        
        const lowerCommand = command.toLowerCase();
        
        if (lowerCommand.includes('deploy')) {
            return { message: 'Deployment initiated successfully!' };
        } else if (lowerCommand.includes('backup')) {
            return { message: 'Backup process started!' };
        } else if (lowerCommand.includes('report')) {
            return { message: 'Report generation in progress!' };
        } else if (lowerCommand.includes('campaign')) {
            return { message: 'Marketing campaign created!' };
        } else {
            return { message: `Processing: ${command}` };
        }
    }

    toggleVoiceRecognition() {
        const voiceBtn = document.getElementById('voiceBtn');
        
        if (!this.isVoiceListening) {
            this.startVoiceRecognition();
            voiceBtn.classList.add('listening');
            this.showNotification('Listening... Speak your command.', 'info');
        } else {
            this.stopVoiceRecognition();
            voiceBtn.classList.remove('listening');
        }
        
        this.isVoiceListening = !this.isVoiceListening;
    }

    setupVoiceRecognition() {
        if ('webkitSpeechRecognition' in window) {
            this.recognition = new webkitSpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = false;
            this.recognition.lang = 'en-US';

            this.recognition.onresult = (event) => {
                const command = event.results[0][0].transcript;
                document.getElementById('commandInput').value = command;
                this.executeCommand(command);
                this.stopVoiceRecognition();
            };

            this.recognition.onerror = (event) => {
                console.error('Speech recognition error:', event.error);
                this.showNotification('Voice recognition failed. Please try again.', 'error');
                this.stopVoiceRecognition();
            };

            this.recognition.onend = () => {
                this.stopVoiceRecognition();
            };
        }
    }

    startVoiceRecognition() {
        if (this.recognition) {
            this.recognition.start();
        }
    }

    stopVoiceRecognition() {
        if (this.recognition) {
            this.recognition.stop();
        }
        document.getElementById('voiceBtn').classList.remove('listening');
        this.isVoiceListening = false;
    }

    updateStatus() {
        // Simulate data updates with slight variations
        this.statusData.activeAgents += Math.floor(Math.random() * 3) - 1;
        this.statusData.tasksToday += Math.floor(Math.random() * 10);
        this.statusData.revenue += Math.floor(Math.random() * 100) - 50;
        this.statusData.efficiency += (Math.random() - 0.5) * 0.5;

        // Update UI
        document.getElementById('activeAgents').textContent = this.statusData.activeAgents;
        document.getElementById('tasksToday').textContent = this.statusData.tasksToday;
        document.getElementById('revenue').textContent = `$${(this.statusData.revenue / 1000).toFixed(1)}K`;
        document.getElementById('efficiency').textContent = `${this.statusData.efficiency.toFixed(1)}%`;
    }

    loadRecentActivity() {
        // This would typically fetch from API
        const activities = [
            { title: 'Marketing campaign created', type: 'success', time: '2 minutes ago' },
            { title: 'System deployment started', type: 'info', time: '5 minutes ago' },
            { title: 'Agent optimization needed', type: 'warning', time: '8 minutes ago' }
        ];

        const activityList = document.getElementById('activityList');
        activityList.innerHTML = activities.map(activity => `
            <div class="activity-item">
                <div class="activity-icon ${activity.type}">
                    <i class="icon-${this.getActivityIcon(activity.type)}"></i>
                </div>
                <div class="activity-content">
                    <div class="activity-title">${activity.title}</div>
                    <div class="activity-time">${activity.time}</div>
                </div>
            </div>
        `).join('');
    }

    addActivity(title, type, time) {
        const activityList = document.getElementById('activityList');
        const newActivity = document.createElement('div');
        newActivity.className = 'activity-item';
        newActivity.innerHTML = `
            <div class="activity-icon ${type}">
                <i class="icon-${this.getActivityIcon(type)}"></i>
            </div>
            <div class="activity-content">
                <div class="activity-title">${title}</div>
                <div class="activity-time">${time}</div>
            </div>
        `;
        
        activityList.insertBefore(newActivity, activityList.firstChild);
        
        // Remove oldest if more than 5 activities
        const activities = activityList.querySelectorAll('.activity-item');
        if (activities.length > 5) {
            activities[activities.length - 1].remove();
        }
    }

    getActivityIcon(type) {
        switch (type) {
            case 'success': return 'check';
            case 'info': return 'upload';
            case 'warning': return 'alert';
            case 'error': return 'alert';
            default: return 'check';
        }
    }

    showStatusDetails(statusItem) {
        const label = statusItem.querySelector('.status-label').textContent;
        const value = statusItem.querySelector('.status-value').textContent;
        
        this.showNotification(`${label}: ${value}`, 'info');
    }

    showLoading(text = 'Loading...') {
        const overlay = document.getElementById('loadingOverlay');
        const loadingText = overlay.querySelector('.loading-text');
        loadingText.textContent = text;
        overlay.style.display = 'flex';
    }

    hideLoading() {
        document.getElementById('loadingOverlay').style.display = 'none';
    }

    showNotification(message, type = 'info') {
        const notification = document.getElementById('notification');
        const icon = notification.querySelector('.notification-icon');
        const text = notification.querySelector('.notification-text');
        
        // Set icon based on type
        const icons = {
            success: '✅',
            error: '❌',
            warning: '⚠️',
            info: 'ℹ️'
        };
        
        icon.textContent = icons[type] || icons.info;
        text.textContent = message;
        notification.className = `notification ${type}`;
        notification.style.display = 'block';
        
        // Auto-hide after 4 seconds
        setTimeout(() => {
            this.hideNotification();
        }, 4000);
    }

    hideNotification() {
        document.getElementById('notification').style.display = 'none';
    }

    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// Initialize popup when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new EcosystemPopup();
});

// Handle keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Ctrl+Enter to execute command
    if (e.ctrlKey && e.key === 'Enter') {
        const commandInput = document.getElementById('commandInput');
        if (commandInput.value.trim()) {
            popup.executeCommand(commandInput.value);
        }
    }
    
    // Escape to clear input
    if (e.key === 'Escape') {
        document.getElementById('commandInput').value = '';
        popup.hideNotification();
    }
});

// Global reference for external access
let popup;