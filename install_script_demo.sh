#!/bin/bash

# Demo version of ChatGPT Automation Install Script (2025)
# This version runs without Docker for demonstration purposes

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

# Dependency check function (modified for demo)
check_dependencies() {
  echo "Checking dependencies..." | tee -a $LOG_FILE
  command -v node >/dev/null 2>&1 || { handle_error "Node.js not found. Install Node.js first." 0; exit 1; }
  command -v npm >/dev/null 2>&1 || { handle_error "npm not found. Install npm first." 0; exit 1; }
  echo "Note: Docker not available - skipping Docker-based services for demo" | tee -a $LOG_FILE
  update_progress "Dependencies checked (Node.js, npm - Docker skipped for demo)"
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

# Install n8n (demo version - just show what would happen)
install_n8n() {
  echo "DEMO: Would install n8n with Docker..." | tee -a $LOG_FILE
  echo "Command: docker pull n8nio/n8n && docker run -d -p 5678:5678 --name n8n n8nio/n8n" | tee -a $LOG_FILE
  update_progress "n8n installation simulated (http://localhost:5678)"
}

# Install n8n MCP nodes (demo version)
install_n8n_mcp() {
  echo "DEMO: Would install n8n MCP nodes..." | tee -a $LOG_FILE
  echo "Command: npm install -g @n8n/n8n-nodes-mcp" | tee -a $LOG_FILE
  for node in server-chatgpt server-filesystem server-puppeteer server-stdio; do
    echo "Command: npm install -g @modelcontextprotocol/$node" | tee -a $LOG_FILE
  done
  echo "Note: Test MCP nodes in non-production ‽web:37‽" | tee -a $LOG_FILE
  update_progress "n8n MCP nodes installation simulated"
}

# Install Zapier CLI (demo version)
install_zapier_cli() {
  echo "DEMO: Would install Zapier CLI..." | tee -a $LOG_FILE
  echo "Command: npm install -g zapier-platform-cli && zapier login --token \"$OPENAI_API_KEY\"" | tee -a $LOG_FILE
  update_progress "Zapier CLI installation simulated"
}

# Install Activepieces (demo version)
install_activepieces() {
  echo "DEMO: Would install Activepieces with Docker..." | tee -a $LOG_FILE
  echo "Command: docker pull activepieces/activepieces && docker run -d -p 3000:3000 --name activepieces activepieces/activepieces" | tee -a $LOG_FILE
  update_progress "Activepieces installation simulated (http://localhost:3000)"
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
echo "Starting ChatGPT Automation Install Script DEMO (2025)..." | tee -a $LOG_FILE
check_dependencies
prompt_user
install_n8n
install_n8n_mcp
install_zapier_cli
install_activepieces
setup_other_tools
generate_agent_md

update_progress "Installation complete!"
echo -e "\033[1;32mDemo installation complete! Check $LOG_FILE for details.\033[0m"
echo "Next steps:" | tee -a $LOG_FILE
echo "- Access n8n: http://localhost:5678 (after Docker installation)" | tee -a $LOG_FILE
echo "- Access Activepieces: http://localhost:3000 (after Docker installation)" | tee -a $LOG_FILE
echo "- Configure Zapier CLI: Run 'zapier init' for ChatGPT connector" | tee -a $LOG_FILE
echo "- Manual setup for Make, Gumloop, Power Automate (see $LOG_FILE)" | tee -a $LOG_FILE
echo "- Use WSL for Windows compatibility" | tee -a $LOG_FILE