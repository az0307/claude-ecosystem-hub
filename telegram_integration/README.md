# 🤖 Telegram LLM Bot Integration

Complete Telegram bot interface for controlling the Free LLM Fallback System. Chat with AI, monitor providers, and manage your LLM infrastructure directly from Telegram.

## ✨ Features

### 🔄 **LLM Operations**
- `/chat <prompt>` - Send prompts to the LLM system
- `/quick <prompt>` - High-priority quick responses
- `/deep <prompt>` - Deep analysis with max tokens
- **Regular messages** automatically treated as chat prompts

### 📊 **System Monitoring**
- `/status` - Real-time system health and usage stats
- `/providers` - View all LLM provider status
- `/health` - Comprehensive health check
- `/stats [hours]` - Detailed usage analytics

### ⚙️ **Request Configuration**
- `/priority <1-10>` - Set request priority (1=highest)
- `/max_tokens <number>` - Configure response length
- `/temperature <0-2>` - Adjust creativity level
- `/provider <name>` - Force specific provider

### 💰 **Cost Analytics**
- `/costs [hours]` - Cost breakdown analysis
- `/savings` - Calculate savings vs Claude baseline
- `/performance` - Provider performance metrics
- Real-time cost tracking per request

### 🛠️ **Management**
- User authorization system
- Session-based settings
- Provider health monitoring
- Usage history tracking

## 🚀 Quick Start

### 1. Setup Bot
```bash
cd telegram_integration
python setup_telegram_bot.py
```

### 2. Create Telegram Bot
1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Send `/newbot`
3. Follow instructions to create your bot
4. Copy the bot token when prompted

### 3. Start Bot
```bash
python start_telegram_bot.py
```

### 4. Use Bot
1. Find your bot on Telegram
2. Send `/start` to begin
3. Use `/help` for command reference

## 🔧 Configuration

### Bot Token
Set your bot token in one of these ways:
- Environment variable: `TELEGRAM_BOT_TOKEN`
- Config file: `telegram_bot_config.json`

### Authorized Users
Add Telegram user IDs to restrict access:
```json
{
  "bot_token": "your_token_here",
  "authorized_users": [123456789, 987654321],
  "log_level": "INFO"
}
```

## 📱 Bot Commands Reference

### **Core Commands**
| Command | Description | Example |
|---------|-------------|---------|
| `/start` | Welcome message and main menu | `/start` |
| `/help` | Detailed command reference | `/help` |
| `/chat` | Send prompt to LLM system | `/chat explain quantum computing` |

### **Monitoring Commands**
| Command | Description | Example |
|---------|-------------|---------|
| `/status` | System overview | `/status` |
| `/providers` | Provider health status | `/providers` |
| `/health` | Run health check | `/health` |
| `/stats` | Usage statistics | `/stats 24` |

### **Configuration Commands**
| Command | Description | Example |
|---------|-------------|---------|
| `/priority` | Set request priority | `/priority 3` |
| `/max_tokens` | Set max response tokens | `/max_tokens 1500` |
| `/temperature` | Set creativity level | `/temperature 0.8` |
| `/provider` | Force specific provider | `/provider ollama` |

### **Analytics Commands**
| Command | Description | Example |
|---------|-------------|---------|
| `/costs` | Cost breakdown | `/costs 48` |
| `/savings` | Cost savings analysis | `/savings` |
| `/history` | Recent requests | `/history 10` |
| `/performance` | Provider metrics | `/performance` |

## 🔐 Security Features

### User Authorization
- Whitelist specific Telegram user IDs
- Block unauthorized access attempts
- Session management per user

### Request Validation
- Input sanitization
- Rate limiting
- Error handling

### Privacy Protection
- No persistent chat storage
- Secure token management
- Audit logging

## 💡 Usage Examples

### Basic Chat
```
You: Hello, how are you?
Bot: ✅ Response from ollama
Hello! I'm doing well, thank you for asking...
📊 Metrics: Model: llama3.1:8b | Tokens: 25 | Cost: $0.000000 | Time: 1.2s
```

### Priority Request
```
You: /priority 1
Bot: ✅ Priority set to 1

You: /chat urgent analysis needed
Bot: 🤔 Processing your request with priority 1...
```

### System Status
```
You: /status
Bot: 📊 LLM System Status
🟢 Claude Available: true
🔄 Fallback Enabled: true
Usage Stats (24h):
• Total Requests: 47
• Total Cost: $0.0123
• Savings: 92.3%
```

### Provider Health
```
You: /providers
Bot: 🔧 LLM Providers Status
🟢 OLLAMA - healthy (0.8s response)
🟢 GROQ - healthy (0.3s response)
🔴 HUGGINGFACE - unhealthy (rate limited)
```

## 🔄 Integration with LLM System

The bot seamlessly integrates with the Free LLM Fallback System:

- **Intelligent Routing**: Automatically selects best provider
- **Cost Optimization**: Prefers free/local providers
- **Error Handling**: Graceful fallback on provider failures
- **Real-time Stats**: Live usage and cost tracking
- **Health Monitoring**: Continuous provider health checks

## 📊 Monitoring & Analytics

### Real-time Metrics
- Request success rates
- Response times per provider
- Cost breakdown by provider
- Token usage statistics

### Cost Optimization
- Automatic savings calculation
- Provider cost comparison
- Usage trend analysis
- Budget alerts (configurable)

## 🐳 Deployment Options

### Local Development
```bash
python start_telegram_bot.py
```

### Docker Deployment
```bash
docker build -t telegram-llm-bot .
docker run -d --name llm-bot telegram-llm-bot
```

### Systemd Service (Linux)
```bash
sudo cp telegram-llm-bot.service /etc/systemd/system/
sudo systemctl enable telegram-llm-bot
sudo systemctl start telegram-llm-bot
```

## 🛠️ Advanced Configuration

### Environment Variables
```bash
export TELEGRAM_BOT_TOKEN="your_bot_token"
export LLM_LOG_LEVEL="INFO"
export MAX_MESSAGE_LENGTH="4000"
```

### Custom Provider Settings
Modify provider configurations via bot commands:
```
/enable ollama
/disable huggingface
/reset groq
```

## 📋 Requirements

- Python 3.8+
- `python-telegram-bot>=20.0`
- `aiohttp`
- Free LLM Fallback System (included)

## 🔗 Integration Points

- **Web Dashboard**: View bot usage in web interface
- **MCP Servers**: Access via Telegram commands  
- **CrewAI Agents**: Trigger agent workflows
- **System Monitoring**: Real-time alerts and status

## 🎯 Use Cases

### **Development Teams**
- Quick AI assistance during coding
- Code review and optimization
- Architecture discussions

### **Content Creators**
- Brainstorming and ideation
- Content optimization
- Research assistance

### **Business Users**
- Market analysis
- Strategy planning
- Decision support

### **System Administrators**
- LLM infrastructure monitoring
- Cost optimization tracking
- Performance analysis

The Telegram bot provides a mobile-first interface for your entire AI infrastructure, making it easy to access powerful LLM capabilities from anywhere!