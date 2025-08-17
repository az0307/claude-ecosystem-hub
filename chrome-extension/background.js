// Claude Code Ecosystem Hub - Background Service Worker
class EcosystemBackground {
    constructor() {
        this.apiBase = 'http://localhost:8010';
        this.isConnected = false;
        this.notificationQueue = [];
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupContextMenus();
        this.startHealthCheck();
        this.setupKeyboardShortcuts();
        console.log('Claude Code Ecosystem Hub background service initialized');
    }

    setupEventListeners() {
        // Extension installation
        chrome.runtime.onInstalled.addListener((details) => {
            if (details.reason === 'install') {
                this.onFirstInstall();
            } else if (details.reason === 'update') {
                this.onUpdate(details.previousVersion);
            }
        });

        // Extension startup
        chrome.runtime.onStartup.addListener(() => {
            this.onStartup();
        });

        // Message handling from popup and content scripts
        chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
            this.handleMessage(message, sender, sendResponse);
            return true; // Keep message channel open for async response
        });

        // Tab updates to inject content scripts
        chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
            if (changeInfo.status === 'complete' && tab.url) {
                this.onTabComplete(tabId, tab);
            }
        });

        // Window focus changes
        chrome.windows.onFocusChanged.addListener((windowId) => {
            if (windowId !== chrome.windows.WINDOW_ID_NONE) {
                this.onWindowFocus(windowId);
            }
        });
    }

    setupContextMenus() {
        chrome.contextMenus.removeAll(() => {
            // Main context menu
            chrome.contextMenus.create({
                id: 'claude-ecosystem-main',
                title: 'Claude Code Ecosystem',
                contexts: ['all']
            });

            // Sub-menus
            chrome.contextMenus.create({
                id: 'quick-deploy',
                parentId: 'claude-ecosystem-main',
                title: 'Quick Deploy',
                contexts: ['all']
            });

            chrome.contextMenus.create({
                id: 'analyze-page',
                parentId: 'claude-ecosystem-main',
                title: 'Analyze This Page',
                contexts: ['page']
            });

            chrome.contextMenus.create({
                id: 'extract-data',
                parentId: 'claude-ecosystem-main',
                title: 'Extract Data',
                contexts: ['selection']
            });

            chrome.contextMenus.create({
                id: 'open-dashboard',
                parentId: 'claude-ecosystem-main',
                title: 'Open Dashboard',
                contexts: ['all']
            });

            chrome.contextMenus.create({
                id: 'voice-command',
                parentId: 'claude-ecosystem-main',
                title: 'Voice Command',
                contexts: ['all']
            });
        });

        // Context menu click handler
        chrome.contextMenus.onClicked.addListener((info, tab) => {
            this.handleContextMenuClick(info, tab);
        });
    }

    setupKeyboardShortcuts() {
        chrome.commands.onCommand.addListener((command) => {
            this.handleKeyboardShortcut(command);
        });
    }

    async handleKeyboardShortcut(command) {
        switch (command) {
            case 'open-command-palette':
                await this.openCommandPalette();
                break;
            case 'quick-deploy':
                await this.triggerQuickDeploy();
                break;
            case 'voice-command':
                await this.activateVoiceCommand();
                break;
        }
    }

    async openCommandPalette() {
        try {
            const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
            await chrome.scripting.executeScript({
                target: { tabId: tab.id },
                function: () => {
                    // Inject command palette overlay
                    if (!document.getElementById('claude-command-palette')) {
                        const palette = document.createElement('div');
                        palette.id = 'claude-command-palette';
                        palette.innerHTML = `
                            <div style="position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%);
                                       width: 500px; background: white; border-radius: 10px; 
                                       box-shadow: 0 10px 40px rgba(0,0,0,0.2); z-index: 999999; padding: 20px;">
                                <input type="text" placeholder="Type a command..." 
                                       style="width: 100%; padding: 15px; border: 1px solid #ccc; 
                                              border-radius: 5px; font-size: 16px;" 
                                       id="claude-command-input" autofocus>
                                <div style="margin-top: 10px; max-height: 300px; overflow-y: auto;" id="claude-suggestions">
                                    <div style="padding: 10px; cursor: pointer; border-radius: 5px;" 
                                         onmouseover="this.style.background='#f0f0f0'" 
                                         onmouseout="this.style.background='white'"
                                         onclick="chrome.runtime.sendMessage({action: 'execute-command', command: 'quick-deploy'})">
                                        🚀 Quick Deploy
                                    </div>
                                    <div style="padding: 10px; cursor: pointer; border-radius: 5px;" 
                                         onmouseover="this.style.background='#f0f0f0'" 
                                         onmouseout="this.style.background='white'"
                                         onclick="chrome.runtime.sendMessage({action: 'execute-command', command: 'analyze-page'})">
                                        📊 Analyze Page
                                    </div>
                                    <div style="padding: 10px; cursor: pointer; border-radius: 5px;" 
                                         onmouseover="this.style.background='#f0f0f0'" 
                                         onmouseout="this.style.background='white'"
                                         onclick="chrome.runtime.sendMessage({action: 'execute-command', command: 'open-dashboard'})">
                                        🎛️ Open Dashboard
                                    </div>
                                </div>
                                <div style="margin-top: 15px; text-align: right;">
                                    <button onclick="document.getElementById('claude-command-palette').remove()" 
                                            style="padding: 8px 15px; background: #667eea; color: white; 
                                                   border: none; border-radius: 5px; cursor: pointer;">Close</button>
                                </div>
                            </div>
                        `;
                        document.body.appendChild(palette);
                        
                        // Handle escape key
                        document.addEventListener('keydown', function(e) {
                            if (e.key === 'Escape') {
                                const palette = document.getElementById('claude-command-palette');
                                if (palette) palette.remove();
                            }
                        });
                    }
                }
            });
        } catch (error) {
            console.error('Failed to open command palette:', error);
        }
    }

    async triggerQuickDeploy() {
        try {
            await this.executeApiCall('/api/deploy', 'POST');
            this.showNotification('Quick Deploy', 'Deployment initiated successfully!', 'success');
        } catch (error) {
            this.showNotification('Quick Deploy', 'Deployment failed. Please try again.', 'error');
        }
    }

    async activateVoiceCommand() {
        try {
            const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
            await chrome.scripting.executeScript({
                target: { tabId: tab.id },
                function: () => {
                    // Inject voice command interface
                    if ('webkitSpeechRecognition' in window) {
                        const recognition = new webkitSpeechRecognition();
                        recognition.continuous = false;
                        recognition.interimResults = false;
                        recognition.lang = 'en-US';

                        recognition.onresult = (event) => {
                            const command = event.results[0][0].transcript;
                            chrome.runtime.sendMessage({
                                action: 'voice-command',
                                command: command
                            });
                        };

                        recognition.start();
                        
                        // Show visual feedback
                        const indicator = document.createElement('div');
                        indicator.style.cssText = `
                            position: fixed; top: 20px; right: 20px; 
                            background: #ff4444; color: white; padding: 10px 20px;
                            border-radius: 25px; z-index: 999999; font-family: Arial;
                            animation: pulse 1s infinite;
                        `;
                        indicator.textContent = '🎤 Listening...';
                        document.body.appendChild(indicator);
                        
                        setTimeout(() => {
                            indicator.remove();
                        }, 5000);
                    }
                }
            });
        } catch (error) {
            console.error('Voice command activation failed:', error);
        }
    }

    async handleContextMenuClick(info, tab) {
        switch (info.menuItemId) {
            case 'quick-deploy':
                await this.triggerQuickDeploy();
                break;
            case 'analyze-page':
                await this.analyzePage(tab);
                break;
            case 'extract-data':
                await this.extractData(info.selectionText, tab);
                break;
            case 'open-dashboard':
                await this.openDashboard();
                break;
            case 'voice-command':
                await this.activateVoiceCommand();
                break;
        }
    }

    async analyzePage(tab) {
        try {
            const analysis = await this.executeApiCall('/api/analyze-page', 'POST', {
                url: tab.url,
                title: tab.title
            });
            
            this.showNotification('Page Analysis', 'Analysis complete! Check dashboard for results.', 'success');
            
            // Store analysis results
            await chrome.storage.local.set({
                [`analysis_${tab.id}`]: {
                    ...analysis,
                    timestamp: Date.now()
                }
            });
        } catch (error) {
            this.showNotification('Page Analysis', 'Analysis failed. Please try again.', 'error');
        }
    }

    async extractData(selectedText, tab) {
        try {
            const extraction = await this.executeApiCall('/api/extract-data', 'POST', {
                text: selectedText,
                url: tab.url,
                context: tab.title
            });
            
            this.showNotification('Data Extraction', 'Data extracted successfully!', 'success');
            
            // Copy to clipboard if possible
            try {
                await navigator.clipboard.writeText(JSON.stringify(extraction, null, 2));
                this.showNotification('Clipboard', 'Extracted data copied to clipboard!', 'info');
            } catch (clipboardError) {
                console.log('Clipboard access not available');
            }
        } catch (error) {
            this.showNotification('Data Extraction', 'Extraction failed. Please try again.', 'error');
        }
    }

    async openDashboard() {
        try {
            await chrome.tabs.create({ url: this.apiBase });
        } catch (error) {
            this.showNotification('Dashboard', 'Failed to open dashboard.', 'error');
        }
    }

    async handleMessage(message, sender, sendResponse) {
        try {
            switch (message.action) {
                case 'execute-command':
                    await this.executeCommand(message.command);
                    sendResponse({ success: true });
                    break;
                case 'voice-command':
                    await this.processVoiceCommand(message.command);
                    sendResponse({ success: true });
                    break;
                case 'get-status':
                    const status = await this.getSystemStatus();
                    sendResponse({ success: true, data: status });
                    break;
                case 'notification':
                    this.showNotification(message.title, message.message, message.type);
                    sendResponse({ success: true });
                    break;
                default:
                    sendResponse({ success: false, error: 'Unknown action' });
            }
        } catch (error) {
            console.error('Message handling error:', error);
            sendResponse({ success: false, error: error.message });
        }
    }

    async executeCommand(command) {
        switch (command) {
            case 'quick-deploy':
                await this.triggerQuickDeploy();
                break;
            case 'analyze-page':
                const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
                await this.analyzePage(tab);
                break;
            case 'open-dashboard':
                await this.openDashboard();
                break;
        }
    }

    async processVoiceCommand(command) {
        const lowerCommand = command.toLowerCase();
        
        if (lowerCommand.includes('deploy')) {
            await this.triggerQuickDeploy();
        } else if (lowerCommand.includes('dashboard') || lowerCommand.includes('open')) {
            await this.openDashboard();
        } else if (lowerCommand.includes('analyze')) {
            const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
            await this.analyzePage(tab);
        } else {
            this.showNotification('Voice Command', `Processing: "${command}"`, 'info');
            
            // Send to API for processing
            try {
                await this.executeApiCall('/api/voice-command', 'POST', { command });
            } catch (error) {
                console.error('Voice command processing failed:', error);
            }
        }
    }

    async executeApiCall(endpoint, method = 'GET', data = null) {
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json',
                'X-Extension-Version': chrome.runtime.getManifest().version
            }
        };
        
        if (data) {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(`${this.apiBase}${endpoint}`, options);
        
        if (!response.ok) {
            throw new Error(`API call failed: ${response.statusText}`);
        }
        
        return await response.json();
    }

    async getSystemStatus() {
        try {
            return await this.executeApiCall('/api/status');
        } catch (error) {
            return { connected: false, error: error.message };
        }
    }

    showNotification(title, message, type = 'info') {
        const iconUrl = type === 'success' ? 'icons/icon48.png' :
                       type === 'error' ? 'icons/icon48.png' :
                       'icons/icon48.png';
        
        chrome.notifications.create({
            type: 'basic',
            iconUrl: iconUrl,
            title: title,
            message: message,
            priority: type === 'error' ? 2 : 1
        });
    }

    startHealthCheck() {
        this.checkHealth();
        setInterval(() => {
            this.checkHealth();
        }, 60000); // Check every minute
    }

    async checkHealth() {
        try {
            const response = await fetch(`${this.apiBase}/health`);
            const wasConnected = this.isConnected;
            this.isConnected = response.ok;
            
            if (!wasConnected && this.isConnected) {
                this.showNotification('Connection', 'Connected to Claude Code Ecosystem!', 'success');
            } else if (wasConnected && !this.isConnected) {
                this.showNotification('Connection', 'Lost connection to ecosystem.', 'error');
            }
        } catch (error) {
            const wasConnected = this.isConnected;
            this.isConnected = false;
            
            if (wasConnected) {
                this.showNotification('Connection', 'Ecosystem unavailable.', 'error');
            }
        }
    }

    onFirstInstall() {
        this.showNotification(
            'Welcome to Claude Code Ecosystem Hub!',
            'Extension installed successfully. Click the icon to get started.',
            'success'
        );
        
        // Open options page
        chrome.runtime.openOptionsPage();
    }

    onUpdate(previousVersion) {
        this.showNotification(
            'Extension Updated',
            `Updated to version ${chrome.runtime.getManifest().version}`,
            'info'
        );
    }

    onStartup() {
        console.log('Claude Code Ecosystem Hub extension started');
        this.checkHealth();
    }

    onTabComplete(tabId, tab) {
        // Inject content script into suitable pages
        if (tab.url && (tab.url.startsWith('http://') || tab.url.startsWith('https://'))) {
            chrome.scripting.executeScript({
                target: { tabId: tabId },
                files: ['content.js']
            }).catch(() => {
                // Content script injection failed - page might not allow it
            });
        }
    }

    onWindowFocus(windowId) {
        // Update badge when window gains focus
        this.updateBadge();
    }

    updateBadge() {
        if (this.isConnected) {
            chrome.action.setBadgeBackgroundColor({ color: '#10b981' });
            chrome.action.setBadgeText({ text: '●' });
        } else {
            chrome.action.setBadgeBackgroundColor({ color: '#ef4444' });
            chrome.action.setBadgeText({ text: '●' });
        }
    }
}

// Initialize background service
const ecosystemBackground = new EcosystemBackground();