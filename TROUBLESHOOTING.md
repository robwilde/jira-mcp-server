# Jira MCP Server - Troubleshooting Guide

## Issue: `.mcp.json` Not Working with Claude Code CLI

### What We've Discovered

1. **`claude mcp list` doesn't show project-level servers** - It only shows user-level and global servers by default
2. **Project-level servers may require approval** - First time you use a project's `.mcp.json`, Claude Code may need to approve it
3. **The server itself works fine** - Manual testing confirms the Python MCP server starts correctly

### Current Status

**Working:**
- ✅ MCP server package installed
- ✅ Server starts and connects to Jira
- ✅ Connection test passes (`python tests/test_connection.py`)
- ✅ Module is importable

**Not Working:**
- ❌ `.mcp.json` in `/var/home/mrwilde/Projects/NationalDigital/Luxico/pms-framework` not being picked up
- ❌ `claude mcp list` doesn't show the jira server
- ❌ Claude doesn't use Jira MCP tools when asked

### Recommended Solutions

#### Option 1: Use User-Level Config (Recommended for Testing)

Instead of project-level, add globally for your user:

```bash
claude mcp remove --scope project jira  # Remove project version
claude mcp add --scope user jira \
  --env JIRA_HOST=https://your-company.atlassian.net \
  --env JIRA_EMAIL=your-email@company.com \
  --env JIRA_API_TOKEN=your-token \
  --env JIRA_DEFAULT_PROJECT=LXP \
  -- /var/home/mrwilde/mcp/jira-mcp-server/venv/bin/python -m jira_mcp.server
```

Then test:
```bash
claude mcp list  # Should show jira server
claude mcp get jira  # Should show details
```

#### Option 2: Interactive Approval (If Project-Level is Required)

The `.mcp.json` file might need **interactive approval** the first time:

1. Open a **fresh terminal** (not through Claude Code)
2. Navigate to your project:
   ```bash
   cd /var/home/mrwilde/Projects/NationalDigital/Luxico/pms-framework
   ```
3. Start Claude Code **interactively** (not piped):
   ```bash
   claude
   ```
4. Type: "List all MCP tools available"
5. **Watch for approval prompt** - You may need to approve the jira MCP server
6. After approval, test: "Get details for issue LXP-449"

#### Option 3: Use Explicit MCP Config Flag

Force Claude to use your `.mcp.json`:

```bash
cd /var/home/mrwilde/Projects/NationalDigital/Luxico/pms-framework
claude --strict-mcp-config
```

Then test the Jira tools.

### Debug Commands

```bash
# 1. Verify .mcp.json exists
ls -la .mcp.json

# 2. Validate JSON syntax
python -m json.tool .mcp.json

# 3. Test server manually
/var/home/mrwilde/mcp/jira-mcp-server/venv/bin/python -m jira_mcp.server
# (Should show: INFO:jira-mcp-server:Connected to Jira)

# 4. Check Claude MCP config
claude mcp list
claude mcp get jira

# 5. Reset project approvals
claude mcp reset-project-choices
```

### Working `.mcp.json` Format

Your current file should look like this:

```json
{
  "mcpServers": {
    "jira": {
      "type": "stdio",
      "command": "/var/home/mrwilde/mcp/jira-mcp-server/venv/bin/python",
      "args": ["-m", "jira_mcp.server"],
      "env": {
        "JIRA_HOST": "https://your-company.atlassian.net",
        "JIRA_EMAIL": "your-email@company.com",
        "JIRA_API_TOKEN": "your-token-here",
        "JIRA_DEFAULT_PROJECT": "LXP"
      }
    }
  }
}
```

**Note:** The `"type": "stdio"` field is added by `claude mcp add` and appears to be valid.

### Next Steps to Try

1. **Try user-level install** first to verify everything works
2. **Test in interactive mode** to catch any approval prompts
3. **Check for updates** to Claude Code CLI: `claude update`
4. **Report issue** if still not working - this might be a Claude Code CLI bug

### Known Working Examples

Other projects with working `.mcp.json`:
- `/var/home/mrwilde/Projects/MrWilde/Apps/CanEye-Project/can-eye-budget/.mcp.json`
- `/var/home/mrwilde/Projects/MrWilde/Jobs/FoundU/laravel-prep/.mcp.json`

These DO show up in `claude mcp list` when you're in those directories.

### Contact

If you continue having issues, consider:
1. Checking Claude Code CLI GitHub issues
2. Asking in Anthropic Discord/Community
3. Trying with a minimal test project

---

**Last Updated:** 2025-10-28
**Status:** Under Investigation
