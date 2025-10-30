#!/bin/bash
# Quick setup script for adding Jira MCP to a new project

set -e

PROJECT_DIR="${1:-.}"

echo "===================================="
echo "Jira MCP Server - Project Setup"
echo "===================================="
echo

# Check if in a project directory
if [ ! -d "$PROJECT_DIR" ]; then
    echo "Error: Directory $PROJECT_DIR does not exist"
    exit 1
fi

cd "$PROJECT_DIR"
echo "Setting up Jira MCP in: $(pwd)"
echo

# Check if .mcp.json already exists
if [ -f ".mcp.json" ]; then
    echo "⚠️  .mcp.json already exists!"
    read -p "Do you want to overwrite it? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Aborted."
        exit 1
    fi
fi

# Collect configuration
echo "Please enter your Jira configuration:"
echo

read -p "Jira Host (e.g., https://company.atlassian.net): " JIRA_HOST
read -p "Jira Email: " JIRA_EMAIL
read -sp "Jira API Token: " JIRA_API_TOKEN
echo
read -p "Default Project Key (optional, e.g., LXP): " JIRA_PROJECT

# Create .mcp.json
echo
echo "Creating .mcp.json..."

cat > .mcp.json <<EOF
{
  "mcpServers": {
    "jira": {
      "command": "python",
      "args": ["-m", "jira_mcp.server"],
      "env": {
        "JIRA_HOST": "$JIRA_HOST",
        "JIRA_EMAIL": "$JIRA_EMAIL",
        "JIRA_API_TOKEN": "$JIRA_API_TOKEN"$([ -n "$JIRA_PROJECT" ] && echo ",
        \"JIRA_DEFAULT_PROJECT\": \"$JIRA_PROJECT\"" || echo "")
      }
    }
  }
}
EOF

echo "✓ .mcp.json created"
echo

# Add to .gitignore
if [ -f ".gitignore" ]; then
    if grep -q "^\.mcp\.json$" .gitignore; then
        echo "✓ .mcp.json already in .gitignore"
    else
        echo ".mcp.json" >> .gitignore
        echo "✓ Added .mcp.json to .gitignore"
    fi
else
    echo ".mcp.json" > .gitignore
    echo "✓ Created .gitignore with .mcp.json"
fi
echo

# Create template file
echo "Creating .mcp.json.example for team..."

cat > .mcp.json.example <<EOF
{
  "mcpServers": {
    "jira": {
      "command": "python",
      "args": ["-m", "jira_mcp.server"],
      "env": {
        "JIRA_HOST": "$JIRA_HOST",
        "JIRA_EMAIL": "YOUR_EMAIL_HERE",
        "JIRA_API_TOKEN": "YOUR_TOKEN_HERE"$([ -n "$JIRA_PROJECT" ] && echo ",
        \"JIRA_DEFAULT_PROJECT\": \"$JIRA_PROJECT\"" || echo "")
      }
    }
  }
}
EOF

echo "✓ .mcp.json.example created (safe to commit)"
echo

# Verify with claude mcp list
echo "Verifying MCP configuration..."
if command -v claude &> /dev/null; then
    if claude mcp list 2>&1 | grep -q "jira"; then
        echo "✓ Jira MCP server configured!"
    else
        echo "⚠️  Jira MCP server not detected in 'claude mcp list'"
        echo "   You may need to restart Claude Code or check the configuration"
    fi
else
    echo "⚠️  Claude Code CLI not found in PATH"
    echo "   Please verify manually with: claude mcp list"
fi

echo
echo "===================================="
echo "Setup Complete!"
echo "===================================="
echo
echo "Files created:"
echo "  ✓ .mcp.json (your credentials - NOT committed)"
echo "  ✓ .mcp.json.example (template for team - safe to commit)"
echo "  ✓ .gitignore updated"
echo
echo "Next steps:"
echo "  1. Test: claude mcp list"
echo "  2. Use in Claude Code: 'Get details for issue $JIRA_PROJECT-1'"
echo "  3. Commit .mcp.json.example for your team"
echo
echo "For more info: https://github.com/yourusername/jira-mcp-server"
echo
