"""
Telegram Bot Integration for Free LLM Fallback System
Complete control interface for managing LLM providers and requests via Telegram
"""

import asyncio
import logging
import json
import os
from typing import Dict, Any, Optional
from datetime import datetime
import sqlite3

# Telegram imports
try:
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False
    logging.warning("python-telegram-bot not available. Install with: pip install python-telegram-bot")

# Import our LLM system
import sys
sys.path.append('..')
from llm_fallback.free_llm_system import EcosystemLLMManager, LLMRequest, LLMProvider

logger = logging.getLogger(__name__)

class TelegramLLMBot:
    """Telegram bot for controlling the Free LLM Fallback System"""
    
    def __init__(self, bot_token: str, authorized_users: list = None):
        self.bot_token = bot_token
        self.authorized_users = authorized_users or []
        self.llm_manager = EcosystemLLMManager()
        self.application = None
        self.user_sessions = {}  # Track user conversation states
        
    def is_authorized(self, user_id: int) -> bool:
        """Check if user is authorized to use the bot"""
        if not self.authorized_users:
            return True  # No restrictions if no users specified
        return user_id in self.authorized_users
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user_id = update.effective_user.id
        
        if not self.is_authorized(user_id):
            await update.message.reply_text("❌ Unauthorized access. Contact admin for access.")
            return
        
        welcome_text = """
🤖 **Claude Code LLM Manager Bot**

Welcome to your AI LLM control center! Here's what you can do:

**🔄 LLM Operations:**
/chat - Send prompt to LLM system
/status - Check system status
/providers - View all providers
/health - Run health check
/stats - Get usage statistics

**⚙️ Management:**
/priority [1-10] - Set request priority
/max_tokens [number] - Set max tokens
/temperature [0-2] - Set temperature
/provider [name] - Force specific provider

**📊 Analytics:**
/costs - View cost analysis
/savings - Calculate cost savings
/history - Recent requests history

**🛠️ Admin:**
/restart - Restart LLM system
/config - Show configuration
/logs - View recent logs

Type /help for detailed command info.
        """
        
        keyboard = [
            [InlineKeyboardButton("📊 System Status", callback_data="status")],
            [InlineKeyboardButton("🔄 Provider Health", callback_data="health")],
            [InlineKeyboardButton("💰 Cost Analysis", callback_data="costs")],
            [InlineKeyboardButton("⚙️ Settings", callback_data="settings")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = """
📚 **Detailed Command Reference**

**LLM Chat Commands:**
`/chat <prompt>` - Send prompt to LLM system
`/quick <prompt>` - Quick chat with high priority
`/deep <prompt>` - Deep analysis with max tokens

**System Status:**
`/status` - Overall system health
`/providers` - List all LLM providers
`/health` - Run comprehensive health check
`/stats [hours]` - Usage stats (default: 24h)

**Request Configuration:**
`/priority <1-10>` - Set request priority (1=highest)
`/max_tokens <number>` - Set max response tokens
`/temperature <0-2>` - Set creativity level
`/provider <name>` - Force specific provider

**Analytics & Monitoring:**
`/costs [hours]` - Cost breakdown analysis
`/savings` - Calculate cost savings vs Claude
`/history [count]` - Show recent requests
`/performance` - Provider performance metrics

**Provider Management:**
`/enable <provider>` - Enable specific provider
`/disable <provider>` - Disable specific provider
`/reset <provider>` - Reset provider errors

**Advanced:**
`/config` - Show current configuration
`/export` - Export usage data
`/logs [lines]` - View system logs
`/restart` - Restart LLM system

**Available Providers:**
• `ollama` - Local Llama (free)
• `huggingface` - HF Inference (free)
• `groq` - Ultra-fast inference
• `together` - Together AI
• `cohere` - Cohere API
• `openai` - OpenAI GPT
• `perplexity` - Perplexity AI
• `claude` - Anthropic Claude
        """
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def chat_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /chat command"""
        user_id = update.effective_user.id
        
        if not self.is_authorized(user_id):
            await update.message.reply_text("❌ Unauthorized access.")
            return
        
        if not context.args:
            await update.message.reply_text("❌ Please provide a prompt: `/chat your question here`", parse_mode='Markdown')
            return
        
        prompt = ' '.join(context.args)
        
        # Get user session settings
        session = self.user_sessions.get(user_id, {})
        priority = session.get('priority', 5)
        max_tokens = session.get('max_tokens', 1000)
        temperature = session.get('temperature', 0.7)
        
        await update.message.reply_text(f"🤔 Processing your request with priority {priority}...")
        
        try:
            response = await self.llm_manager.generate_response(
                prompt=prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                user_id=str(user_id),
                priority=priority
            )
            
            if response.success:
                result_text = f"""
✅ **Response from {response.provider.value}**

{response.content}

📊 **Metrics:**
• Model: {response.model}
• Tokens: {response.tokens_used}
• Cost: ${response.cost:.6f}
• Time: {response.response_time:.2f}s
                """
                
                # Split long messages
                if len(result_text) > 4000:
                    await update.message.reply_text(f"✅ **Response from {response.provider.value}**\n\n{response.content}", parse_mode='Markdown')
                    await update.message.reply_text(f"📊 **Metrics:** Model: {response.model} | Tokens: {response.tokens_used} | Cost: ${response.cost:.6f} | Time: {response.response_time:.2f}s")
                else:
                    await update.message.reply_text(result_text, parse_mode='Markdown')
            else:
                await update.message.reply_text(f"❌ **Request Failed**\n\nError: {response.error}")
                
        except Exception as e:
            await update.message.reply_text(f"❌ **System Error**\n\n{str(e)}")
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command"""
        try:
            status = await self.llm_manager.get_system_status()
            
            status_text = f"""
📊 **LLM System Status**

🟢 Claude Available: {status['claude_available']}
🔄 Fallback Enabled: {status['fallback_enabled']}

**Usage Stats (24h):**
• Total Requests: {status['usage_stats']['overall']['total_requests']}
• Total Tokens: {status['usage_stats']['overall']['total_tokens']:,}
• Total Cost: ${status['usage_stats']['overall']['total_cost']:.4f}
• Avg Response: {status['usage_stats']['overall']['avg_response_time']:.2f}s

**Cost Optimization:**
• Savings: ${status['cost_optimization']['total_savings_usd']:.4f}
• Percentage: {status['cost_optimization']['savings_percentage']:.1f}%

**Top Providers:**
            """
            
            # Add provider breakdown
            for provider, stats in list(status['usage_stats']['by_provider'].items())[:3]:
                status_text += f"• {provider}: {stats['requests']} requests (${stats['total_cost']:.4f})\n"
            
            keyboard = [
                [InlineKeyboardButton("🔄 Refresh", callback_data="status")],
                [InlineKeyboardButton("🏥 Health Check", callback_data="health")],
                [InlineKeyboardButton("📈 Full Stats", callback_data="full_stats")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(status_text, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            await update.message.reply_text(f"❌ Error getting status: {str(e)}")
    
    async def providers_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /providers command"""
        try:
            health_status = await self.llm_manager.fallback_system.health_check()
            
            providers_text = "🔧 **LLM Providers Status**\n\n"
            
            for provider, health in health_status.items():
                status_emoji = "🟢" if health['status'] == 'healthy' else "🔴" if health['status'] == 'unhealthy' else "🟡"
                providers_text += f"{status_emoji} **{provider.upper()}**\n"
                providers_text += f"   Status: {health['status']}\n"
                if 'response_time' in health:
                    providers_text += f"   Response: {health['response_time']:.2f}s\n"
                if health.get('error'):
                    providers_text += f"   Error: {health['error'][:50]}...\n"
                providers_text += "\n"
            
            keyboard = [
                [InlineKeyboardButton("🔄 Refresh", callback_data="providers")],
                [InlineKeyboardButton("🏥 Health Check", callback_data="health")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(providers_text, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            await update.message.reply_text(f"❌ Error getting providers: {str(e)}")
    
    async def health_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /health command"""
        await update.message.reply_text("🏥 Running comprehensive health check...")
        
        try:
            health_status = await self.llm_manager.fallback_system.health_check()
            
            healthy_count = sum(1 for h in health_status.values() if h['status'] == 'healthy')
            total_count = len(health_status)
            
            health_text = f"""
🏥 **Health Check Results**

Overall: {healthy_count}/{total_count} providers healthy

**Detailed Results:**
            """
            
            for provider, health in health_status.items():
                status_emoji = "✅" if health['status'] == 'healthy' else "❌"
                health_text += f"{status_emoji} {provider}: {health['status']}\n"
                if 'response_time' in health:
                    health_text += f"   └ Response: {health['response_time']:.2f}s\n"
            
            await update.message.reply_text(health_text, parse_mode='Markdown')
            
        except Exception as e:
            await update.message.reply_text(f"❌ Health check failed: {str(e)}")
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /stats command"""
        hours = 24
        if context.args and context.args[0].isdigit():
            hours = int(context.args[0])
        
        try:
            stats = await self.llm_manager.fallback_system.get_usage_stats(hours)
            
            stats_text = f"""
📈 **Usage Statistics ({hours}h)**

**Overall:**
• Requests: {stats['overall']['total_requests']}
• Tokens: {stats['overall']['total_tokens']:,}
• Cost: ${stats['overall']['total_cost']:.6f}
• Avg Response: {stats['overall']['avg_response_time']:.2f}s

**Cost Savings:**
• Saved: ${stats['cost_savings']['total_savings_usd']:.4f}
• Percentage: {stats['cost_savings']['savings_percentage']:.1f}%
• Baseline Cost: ${stats['cost_savings']['baseline_cost']:.4f}

**By Provider:**
            """
            
            for provider, data in stats['by_provider'].items():
                stats_text += f"""
**{provider.upper()}:**
• Requests: {data['requests']} ({data['success_rate']:.1f}% success)
• Cost: ${data['total_cost']:.6f}
• Avg Time: {data['avg_response_time']:.2f}s
                """
            
            await update.message.reply_text(stats_text, parse_mode='Markdown')
            
        except Exception as e:
            await update.message.reply_text(f"❌ Error getting stats: {str(e)}")
    
    async def priority_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /priority command"""
        user_id = update.effective_user.id
        
        if not context.args or not context.args[0].isdigit():
            current_priority = self.user_sessions.get(user_id, {}).get('priority', 5)
            await update.message.reply_text(f"Current priority: {current_priority}\nUsage: `/priority <1-10>` (1=highest)", parse_mode='Markdown')
            return
        
        priority = int(context.args[0])
        if not 1 <= priority <= 10:
            await update.message.reply_text("❌ Priority must be between 1-10")
            return
        
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {}
        
        self.user_sessions[user_id]['priority'] = priority
        await update.message.reply_text(f"✅ Priority set to {priority}")
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle inline button callbacks"""
        query = update.callback_query
        await query.answer()
        
        if query.data == "status":
            await self.status_command(update, context)
        elif query.data == "health":
            await self.health_command(update, context)
        elif query.data == "providers":
            await self.providers_command(update, context)
        elif query.data == "costs":
            await self.stats_command(update, context)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle regular text messages as chat prompts"""
        user_id = update.effective_user.id
        
        if not self.is_authorized(user_id):
            return
        
        # Treat regular messages as chat requests
        context.args = update.message.text.split()
        await self.chat_command(update, context)
    
    def setup_handlers(self):
        """Setup all command and message handlers"""
        if not TELEGRAM_AVAILABLE:
            logger.error("Telegram bot not available")
            return
        
        self.application = Application.builder().token(self.bot_token).build()
        
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("chat", self.chat_command))
        self.application.add_handler(CommandHandler("status", self.status_command))
        self.application.add_handler(CommandHandler("providers", self.providers_command))
        self.application.add_handler(CommandHandler("health", self.health_command))
        self.application.add_handler(CommandHandler("stats", self.stats_command))
        self.application.add_handler(CommandHandler("priority", self.priority_command))
        
        # Callback query handler
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
        
        # Message handler for regular text (treat as chat)
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    async def start_bot(self):
        """Start the Telegram bot"""
        if not TELEGRAM_AVAILABLE:
            logger.error("Cannot start bot: python-telegram-bot not installed")
            return
        
        self.setup_handlers()
        
        logger.info("Starting Telegram LLM Bot...")
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()
        
        logger.info("Telegram LLM Bot is running!")
        
        # Keep running
        await asyncio.Future()  # Run forever
    
    async def stop_bot(self):
        """Stop the Telegram bot"""
        if self.application:
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()

# Configuration and startup
class TelegramBotConfig:
    """Configuration manager for Telegram bot"""
    
    def __init__(self):
        self.config_file = "telegram_bot_config.json"
        self.load_config()
    
    def load_config(self):
        """Load configuration from file"""
        default_config = {
            "bot_token": "",
            "authorized_users": [],
            "log_level": "INFO",
            "max_message_length": 4000
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.config = {**default_config, **config}
            except Exception as e:
                logger.error(f"Error loading config: {e}")
                self.config = default_config
        else:
            self.config = default_config
            self.save_config()
    
    def save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def get_bot_token(self) -> str:
        """Get bot token from config or environment"""
        return self.config.get("bot_token") or os.getenv("TELEGRAM_BOT_TOKEN", "")
    
    def get_authorized_users(self) -> list:
        """Get authorized user IDs"""
        return self.config.get("authorized_users", [])

# Main execution
async def main():
    """Main function to start the Telegram bot"""
    config_manager = TelegramBotConfig()
    
    bot_token = config_manager.get_bot_token()
    if not bot_token:
        print("❌ No Telegram bot token found!")
        print("Please set TELEGRAM_BOT_TOKEN environment variable or update telegram_bot_config.json")
        return
    
    authorized_users = config_manager.get_authorized_users()
    
    bot = TelegramLLMBot(bot_token, authorized_users)
    
    try:
        await bot.start_bot()
    except KeyboardInterrupt:
        logger.info("Stopping bot...")
        await bot.stop_bot()

if __name__ == "__main__":
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO
    )
    
    if not TELEGRAM_AVAILABLE:
        print("❌ Telegram bot dependencies not installed!")
        print("Install with: pip install python-telegram-bot")
        exit(1)
    
    asyncio.run(main())