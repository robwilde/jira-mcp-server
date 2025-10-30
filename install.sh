#!/bin/bash
# Jira MCP Server Installation Script

set -e

echo "==================================="
echo "Jira MCP Server Installation"
echo "==================================="
echo

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

if ! python3 -c 'import sys; exit(0 if sys.version_info >= (3, 10) else 1)'; then
    echo "Error: Python 3.10 or higher is required"
    exit 1
fi
echo "✓ Python version OK"
echo

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo

# Activate venv
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✓ pip upgraded"
echo

# Install dependencies
echo "Installing dependencies..."
pip install -e . > /dev/null 2>&1
echo "✓ Dependencies installed"
echo

# Verify installation
echo "Verifying installation..."
if python -c "import jira_mcp" 2>/dev/null; then
    echo "✓ jira_mcp module imported successfully"
else
    echo "✗ Failed to import jira_mcp module"
    exit 1
fi
echo

# Check for .env file
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: No .env file found"
    echo "   Please create .env with your Jira credentials:"
    echo "   - JIRA_HOST"
    echo "   - JIRA_EMAIL"
    echo "   - JIRA_API_TOKEN"
    echo
else
    echo "✓ .env file found"
    echo

    # Run connection test if .env exists
    echo "Running connection test..."
    if python tests/test_connection.py 2>&1 | grep -q "All tests passed"; then
        echo "✓ Connection test passed"
    else
        echo "⚠️  Connection test failed"
        echo "   Please check your .env credentials"
    fi
fi

echo
echo "==================================="
echo "Installation Complete!"
echo "==================================="
echo
echo "Next steps:"
echo "1. Configure MCP in your project (.claude/mcp_config.json)"
echo "2. See INSTALLATION.md for detailed setup instructions"
echo "3. See README.md for usage examples"
echo
echo "Quick test:"
echo "  source venv/bin/activate"
echo "  python tests/test_connection.py"
echo
