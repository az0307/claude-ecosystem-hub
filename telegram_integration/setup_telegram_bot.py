"""
Setup script for Telegram LLM Bot
Handles bot token configuration and installation
"""

import os
import json
import subprocess
import sys

def install_requirements():
    """Install required packages"""
    requirements = [
        "python-telegram-bot>=20.0",
        "aiohttp",
        "asyncio"
    ]
    
    print("📦 Installing Telegram bot requirements...")
    for req in requirements:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", req])
            print(f"✅ Installed {req}")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {req}: {e}")
            return False
    
    return True

def setup_bot_token():
    """Setup bot token configuration"""
    print("\n🤖 Telegram Bot Setup")
    print("To create a bot token:")
    print("1. Message @BotFather on Telegram")
    print("2. Send /newbot")
    print("3. Follow instructions to create your bot")
    print("4. Copy the bot token")
    
    bot_token = input("\n🔑 Enter your Telegram bot token: ").strip()
    
    if not bot_token:
        print("❌ No token provided")
        return False
    
    # Save to config file
    config = {
        "bot_token": bot_token,
        "authorized_users": [],
        "log_level": "INFO",
        "max_message_length": 4000
    }
    
    config_file = "telegram_bot_config.json"
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"✅ Bot token saved to {config_file}")
    
    # Also set environment variable
    os.environ["TELEGRAM_BOT_TOKEN"] = bot_token
    
    return True

def setup_authorized_users():
    """Setup authorized users"""
    print("\n👥 User Authorization Setup")
    print("You can add Telegram user IDs who are allowed to use the bot")
    print("Leave empty to allow all users")
    
    users_input = input("Enter user IDs (comma-separated, or press Enter for no restrictions): ").strip()
    
    authorized_users = []
    if users_input:
        try:
            authorized_users = [int(uid.strip()) for uid in users_input.split(',') if uid.strip()]
            print(f"✅ Authorized users: {authorized_users}")
        except ValueError:
            print("❌ Invalid user IDs. Using no restrictions.")
            authorized_users = []
    
    # Update config
    config_file = "telegram_bot_config.json"
    if os.path.exists(config_file):
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        config["authorized_users"] = authorized_users
        
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    return True

def create_startup_script():
    """Create startup script for the bot"""
    startup_script = """#!/usr/bin/env python3
\"\"\"
Telegram LLM Bot Startup Script
\"\"\"

import asyncio
import logging
from telegram_llm_bot import main

if __name__ == "__main__":
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO
    )
    
    print("🚀 Starting Telegram LLM Bot...")
    asyncio.run(main())
"""
    
    with open("start_telegram_bot.py", 'w') as f:
        f.write(startup_script)
    
    print("✅ Created startup script: start_telegram_bot.py")

def create_systemd_service():
    """Create systemd service file for Linux"""
    if os.name != 'posix':
        return
    
    service_content = f"""[Unit]
Description=Telegram LLM Bot
After=network.target

[Service]
Type=simple
User={os.getenv('USER', 'ubuntu')}
WorkingDirectory={os.getcwd()}
ExecStart={sys.executable} start_telegram_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
"""
    
    service_file = "telegram-llm-bot.service"
    with open(service_file, 'w') as f:
        f.write(service_content)
    
    print(f"✅ Created systemd service: {service_file}")
    print("To install:")
    print(f"sudo cp {service_file} /etc/systemd/system/")
    print("sudo systemctl enable telegram-llm-bot")
    print("sudo systemctl start telegram-llm-bot")

def main():
    """Main setup function"""
    print("🤖 Telegram LLM Bot Setup")
    print("=" * 40)
    
    # Install requirements
    if not install_requirements():
        print("❌ Failed to install requirements")
        return
    
    # Setup bot token
    if not setup_bot_token():
        print("❌ Bot token setup failed")
        return
    
    # Setup authorized users
    setup_authorized_users()
    
    # Create startup script
    create_startup_script()
    
    # Create systemd service (Linux only)
    create_systemd_service()
    
    print("\n🎉 Setup Complete!")
    print("\nNext steps:")
    print("1. Test the bot: python start_telegram_bot.py")
    print("2. Find your bot on Telegram and send /start")
    print("3. Use /help to see all available commands")
    print("\nBot Commands:")
    print("• /chat <prompt> - Send LLM requests")
    print("• /status - Check system status") 
    print("• /providers - View provider health")
    print("• /stats - Usage statistics")
    print("• /priority <1-10> - Set request priority")
    print("• Regular messages are treated as chat prompts")

if __name__ == "__main__":
    main()