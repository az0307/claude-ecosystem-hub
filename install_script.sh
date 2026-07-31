#!/bin/bash

# Install Script for ChatGPT Automation with n8n, Zapier, Activepieces (2025)
# Features: Progress tracker, fail recovery, dependency checks, logging, user prompts
# Requirements: Linux/macOS (use WSL for Windows), Docker, Node.js, npm
# Citations: n8n ‽web:37‽, Zapier CLI ‽web:49‽, Activepieces ‽web:46‽

# Initialize variables
LOG_FILE="./install.log"
mkdir -p logs
touch $LOG_FILE
PROGRESS=0
TOTAL_STEPS=8

# Progress tracker function
update_progress() {
  PROGRESS=$((PROGRESS + 100 / TOTAL_STEPS))
  # Ensure we reach 100% at the end
  if [ $PROGRESS -gt 100 ]; then
    PROGRESS=100
  fi
  echo -e "\033[1;32mProgress: $PROGRESS% - $1\033[0m" | tee -a $LOG_FILE
}

# Error handling function
handle_error() {
  echo -e "\033[1;31mError: $1\033[0m" | tee -a $LOG_FILE
  if [ $2 -lt 3 ]; then
    echo "Retrying ($2/3)..." | tee -a $LOG_FILE
    sleep 2
    return 1
  else
    echo "Failed after 3 retries. Check $LOG_FILE." | tee -a $LOG_FILE
    exit 1
  fi
}

# Dependency check function
check_dependencies() {
  echo "Checking dependencies..." | tee -a $LOG_FILE
  command -v docker >/dev/null 2>&1 || { handle_error "Docker not found. Install Docker first." 0; exit 1; }
  command -v node >/dev/null 2>&1 || { handle_error "Node.js not found. Install Node.js first." 0; exit 1; }
  command -v npm >/dev/null 2>&1 || { handle_error "npm not found. Install npm first." 0; exit 1; }
  update_progress "Dependencies checked (Docker, Node.js, npm)"
}

# User prompt for API keys and paths
prompt_user() {
  read -p "Enter OpenAI API Key for ChatGPT: " OPENAI_API_KEY
  read -p "Enter project directory (default: ./projects): " PROJECT_DIR
  PROJECT_DIR=${PROJECT_DIR:-./projects}
  mkdir -p "$PROJECT_DIR"
  echo "OPENAI_API_KEY=$OPENAI_API_KEY" > "$PROJECT_DIR/.env"
  echo "PROJECT_DIR=$PROJECT_DIR" >> "$PROJECT_DIR/.env"
  update_progress "User inputs collected"
}

# Install n8n
install_n8n() {
  for attempt in {1..3}; do
    echo "Installing n8n (Attempt $attempt)..." | tee -a $LOG_FILE
    # Remove existing container if it exists
    docker rm -f n8n 2>/dev/null || true
    docker pull n8nio/n8n && docker run -d -p 5678:5678 --name n8n n8nio/n8n && break || handle_error "n8n installation failed" $attempt
  done
  update_progress "n8n installed (http://localhost:5678)"
}

# Install n8n MCP nodes
install_n8n_mcp() {
  for attempt in {1..3}; do
    echo "Installing n8n MCP nodes (Attempt $attempt)..." | tee -a $LOG_FILE
    npm install -g @n8n/n8n-nodes-mcp && break || handle_error "n8n MCP nodes installation failed" $attempt
  done
  for node in server-chatgpt server-filesystem server-puppeteer server-stdio; do
    for attempt in {1..3}; do
      echo "Installing MCP $node (Attempt $attempt)..." | tee -a $LOG_FILE
      npm install -g @modelcontextprotocol/$node && break || handle_error "MCP $node installation failed" $attempt
    done
  done
  echo "Note: Test MCP nodes in non-production ‽web:37‽" | tee -a $LOG_FILE
  update_progress "n8n MCP nodes installed"
}

# Install Zapier CLI
install_zapier_cli() {
  for attempt in {1..3}; do
    echo "Installing Zapier CLI (Attempt $attempt)..." | tee -a $LOG_FILE
    npm install -g zapier-platform-cli && zapier login --token "$OPENAI_API_KEY" && break || handle_error "Zapier CLI installation failed (manual setup: zapier.com) ‽web:49‽" $attempt
  done
  update_progress "Zapier CLI installed"
}

# Install Activepieces
install_activepieces() {
  for attempt in {1..3}; do
    echo "Installing Activepieces (Attempt $attempt)..." | tee -a $LOG_FILE
    # Remove existing container if it exists
    docker rm -f activepieces 2>/dev/null || true
    docker pull activepieces/activepieces && docker run -d -p 3000:3000 --name activepieces activepieces/activepieces && break || handle_error "Activepieces installation failed ‽web:46‽" $attempt
  done
  update_progress "Activepieces installed (http://localhost:3000)"
}

# Setup instructions for other tools
setup_other_tools() {
  echo "Setup instructions for other tools:" | tee -a $LOG_FILE
  echo "- Make: Sign up at make.com; add OpenAI module ‽web:43‽" | tee -a $LOG_FILE
  echo "- Gumloop: Sign up at gumloop.com; connect ChatGPT (verify scalability) ‽web:45‽" | tee -a $LOG_FILE
  echo "- Power Automate: Access powerautomate.microsoft.com; add OpenAI connector ‽web:47‽" | tee -a $LOG_FILE
  update_progress "Other tool setup instructions provided"
}

# Generate agent.md
generate_agent_md() {
  cat << EOF > "$PROJECT_DIR/agent.md"
# ChatGPT Agent Configuration
## Hierarchy
- High-Level: Plan automation tasks (e.g., sync, scrape).
- Mid-Level: Coordinate n8n, Zapier, Activepieces execution.
- Low-Level: Execute specific actions (e.g., code review, post to Slack).
## Features
- Integration: n8n-nodes-mcp, Zapier CLI, Activepieces.
- Output: Save to /output/results.md.
- Security: Use OAuth; restrict Stdio to git, npm, python.
## Tasks
- Sync: "Send ChatGPT outputs to Google Sheets, Slack, Notion."
- Automate: "Run code reviews, web scraping, social posts."
EOF
  update_progress "agent.md generated in $PROJECT_DIR"
}

# Main execution
echo "Starting ChatGPT Automation Install Script (2025)..." | tee -a $LOG_FILE
check_dependencies
prompt_user
install_n8n
install_n8n_mcp
install_zapier_cli
install_activepieces
setup_other_tools
generate_agent_md

update_progress "Installation complete!"
echo -e "\033[1;32mInstallation complete! Check $LOG_FILE for details.\033[0m"
echo "Next steps:" | tee -a $LOG_FILE
echo "- Access n8n: http://localhost:5678" | tee -a $LOG_FILE
echo "- Access Activepieces: http://localhost:3000" | tee -a $LOG_FILE
echo "- Configure Zapier CLI: Run 'zapier init' for ChatGPT connector" | tee -a $LOG_FILE
echo "- Manual setup for Make, Gumloop, Power Automate (see $LOG_FILE)" | tee -a $LOG_FILE
echo "- Use WSL for Windows compatibility" | tee -a $LOG_FILE