# Jira MCP Server Installation & Configuration Guide

**For Claude Code CLI**

This guide explains how to install the Jira MCP Server system-wide and configure it per-project for different Jira environments using Claude Code CLI.

## Table of Contents
- [System-Wide Installation](#system-wide-installation)
- [Configuration Methods](#configuration-methods)
- [Per-Project Configuration](#per-project-configuration)
- [Global User Configuration](#global-user-configuration)
- [Multiple Jira Environments](#multiple-jira-environments)
- [Usage](#usage)

---

## System-Wide Installation

### Install the Package

```bash
# Navigate to the repository
cd /var/home/mrwilde/mcp/jira-mcp-server

# Option 1: Use the install script
./install.sh

# Option 2: Manual installation
python -m venv venv
source venv/bin/activate  # On Linux/macOS
# or: venv\Scripts\activate  # On Windows
pip install -e .
```

### Verify Installation

```bash
# Test that the module can be imported
python -c "import jira_mcp; print('Jira MCP Server installed successfully')"

# Run connection test (requires .env file)
source venv/bin/activate
python tests/test_connection.py
```

---

## Configuration Methods

Claude Code CLI supports three configuration scopes:

| Scope | Location | Use Case |
|-------|----------|----------|
| **project** | `.mcp.json` in project root | Project-specific Jira instance |
| **local** | Machine-specific config | Personal overrides |
| **user** | `~/.config/claude-code/` | Global default for all projects |

---

## Per-Project Configuration (Recommended)

### Method 1: Using `.mcp.json` File

Create `.mcp.json` in your project root:

```bash
cd /path/to/your/project

# Create .mcp.json
cat > .mcp.json <<'EOF'
{
  "mcpServers": {
    "jira": {
      "command": "python",
      "args": ["-m", "jira_mcp.server"],
      "env": {
        "JIRA_HOST": "https://your-company.atlassian.net",
        "JIRA_EMAIL": "your-email@company.com",
        "JIRA_API_TOKEN": "your-api-token",
        "JIRA_DEFAULT_PROJECT": "PROJ"
      }
    }
  }
}
EOF

# Secure it - DON'T commit tokens to git!
echo ".mcp.json" >> .gitignore
```

### Method 2: Using `claude mcp add` Command

```bash
cd /path/to/your/project

# Add Jira MCP server to this project
claude mcp add \
  --scope project \
  --transport stdio \
  jira \
  --env JIRA_HOST=https://your-company.atlassian.net \
  --env JIRA_EMAIL=your-email@company.com \
  --env JIRA_API_TOKEN=your-api-token \
  --env JIRA_DEFAULT_PROJECT=PROJ \
  -- python -m jira_mcp.server
```

### Create Template for Team

Create `.mcp.json.example` (safe to commit):

```json
{
  "mcpServers": {
    "jira": {
      "command": "python",
      "args": ["-m", "jira_mcp.server"],
      "env": {
        "JIRA_HOST": "https://your-company.atlassian.net",
        "JIRA_EMAIL": "YOUR_EMAIL_HERE",
        "JIRA_API_TOKEN": "YOUR_TOKEN_HERE",
        "JIRA_DEFAULT_PROJECT": "PROJ"
      }
    }
  }
}
```

Team members copy and customize:
```bash
cp .mcp.json.example .mcp.json
# Edit with your credentials
```

---

## Global User Configuration

Install Jira MCP for all your projects:

```bash
# Add globally (user scope)
claude mcp add \
  --scope user \
  --transport stdio \
  jira \
  --env JIRA_HOST=https://your-default-jira.atlassian.net \
  --env JIRA_EMAIL=your-email@company.com \
  --env JIRA_API_TOKEN=your-global-token \
  -- python -m jira_mcp.server
```

**Note:** Project-specific `.mcp.json` files will override global settings.

---

## Multiple Jira Environments

### Option 1: Multiple Servers in One Project

Create `.mcp.json`:

```json
{
  "mcpServers": {
    "jira-prod": {
      "command": "python",
      "args": ["-m", "jira_mcp.server"],
      "env": {
        "JIRA_HOST": "https://your-company.atlassian.net",
        "JIRA_EMAIL": "your-email@company.com",
        "JIRA_API_TOKEN": "prod-token",
        "JIRA_DEFAULT_PROJECT": "LXP"
      }
    },
    "jira-staging": {
      "command": "python",
      "args": ["-m", "jira_mcp.server"],
      "env": {
        "JIRA_HOST": "https://staging.atlassian.net",
        "JIRA_EMAIL": "your-email@company.com",
        "JIRA_API_TOKEN": "staging-token",
        "JIRA_DEFAULT_PROJECT": "LXL"
      }
    },
    "jira-client": {
      "command": "python",
      "args": ["-m", "jira_mcp.server"],
      "env": {
        "JIRA_HOST": "https://client.atlassian.net",
        "JIRA_EMAIL": "contractor@client.com",
        "JIRA_API_TOKEN": "client-token",
        "JIRA_DEFAULT_PROJECT": "CLIENT"
      }
    }
  }
}
```

### Option 2: Add Multiple Servers via CLI

```bash
# Production Jira
claude mcp add --scope project jira-prod \
  --env JIRA_HOST=https://prod.atlassian.net \
  --env JIRA_EMAIL=you@company.com \
  --env JIRA_API_TOKEN=prod-token \
  -- python -m jira_mcp.server

# Staging Jira
claude mcp add --scope project jira-staging \
  --env JIRA_HOST=https://staging.atlassian.net \
  --env JIRA_EMAIL=you@company.com \
  --env JIRA_API_TOKEN=staging-token \
  -- python -m jira_mcp.server
```

---

## Usage

### List Configured MCP Servers

```bash
# List all MCP servers
claude mcp list

# Get details about specific server
claude mcp get jira
```

### Remove MCP Server

```bash
# Remove from project
claude mcp remove --scope project jira

# Remove from user config
claude mcp remove --scope user jira
```

### In Claude Code

Once configured, you can use natural language to interact with Jira:

**Examples:**
```
"Get details for issue LXP-449"
"Search for all open tasks assigned to me in LXP project"
"Show comments on LXL-123"
"Search for: project = LXP AND status = 'To Do'"
```

### Available MCP Tools

1. **get_issue** - Fetch detailed issue information
   ```
   Input: issue_key (e.g., "LXP-449")
   ```

2. **search_issues** - Search using JQL
   ```
   Input: jql (e.g., "project = LXP AND status = 'To Do'")
          max_results (optional, default: 50)
   ```

3. **get_issue_comments** - Get all comments
   ```
   Input: issue_key (e.g., "LXP-449")
   ```

4. **get_current_user** - Get authenticated user info
   ```
   Input: (none)
   ```

### Command Line Testing

Test your configuration:

```bash
# Activate venv
source /var/home/mrwilde/mcp/jira-mcp-server/venv/bin/activate

# Test with default issue
python /var/home/mrwilde/mcp/jira-mcp-server/tests/test_connection.py

# Test specific issue
python /var/home/mrwilde/mcp/jira-mcp-server/tests/test_connection.py LXP-449
```

---

## Getting Your Jira API Token

1. Go to: https://id.atlassian.com/manage-profile/security/api-tokens
2. Click "Create API token"
3. Give it a name (e.g., "MCP Server - Project X")
4. Copy the token immediately (you won't see it again)
5. Use it in your MCP configuration

---

## Troubleshooting

### Python Module Not Found

If you get `ModuleNotFoundError: No module named 'jira_mcp'`:

```bash
# Ensure Python can find the module
source /var/home/mrwilde/mcp/jira-mcp-server/venv/bin/activate
python -c "import jira_mcp"

# If that works, use full path in .mcp.json:
{
  "mcpServers": {
    "jira": {
      "command": "/var/home/mrwilde/mcp/jira-mcp-server/venv/bin/python",
      "args": ["-m", "jira_mcp.server"],
      ...
    }
  }
}
```

### MCP Server Not Connecting

```bash
# Check MCP server health
claude mcp list

# Test the command manually
python -m jira_mcp.server

# Check environment variables are set
env | grep JIRA
```

### Authentication Errors

If you get 401 errors:
1. Verify your JIRA_HOST is correct (include `https://`)
2. Check your JIRA_EMAIL matches your Atlassian account
3. Regenerate your API token
4. Ensure no extra spaces in credentials

### View MCP Server Output

Claude Code CLI shows MCP server errors when they fail. Use `--mcp-debug` for more details:

```bash
claude --mcp-debug
```

---

## Configuration Examples

All configuration examples are available in the `config-examples/` directory:

- `project-mcp.json` - Single project `.mcp.json` template
- `multi-environment-mcp.json` - Multiple Jira instances example
- `project-env-example` - Environment variable template

---

## Security Best Practices

1. **Never commit API tokens** to version control
2. **Add `.mcp.json` to .gitignore** in every project
3. **Use project-specific tokens** with minimal permissions
4. **Rotate tokens regularly** (every 90 days)
5. **Use different tokens** for different projects/environments
6. **Revoke tokens** when no longer needed
7. **Create template files** (`.mcp.json.example`) for team onboarding

---

## Quick Setup for New Project

```bash
# 1. Navigate to project
cd /path/to/your/project

# 2. Copy template
cp /var/home/mrwilde/mcp/jira-mcp-server/config-examples/project-mcp.json .mcp.json

# 3. Edit with your credentials
nano .mcp.json

# 4. Secure it
echo ".mcp.json" >> .gitignore

# 5. Test
claude mcp list
```

---

## Next Steps

- [ ] Install the MCP server (run `./install.sh`)
- [ ] Get your Jira API token
- [ ] Create `.mcp.json` in your project
- [ ] Add to `.gitignore`
- [ ] Test with `claude mcp list`
- [ ] Start using in Claude Code!

For more information, see `README.md` and `CLAUDE.md`.
