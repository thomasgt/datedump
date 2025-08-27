#!/bin/bash

# DateDump Installation Script
# This script installs datedump globally using uv

set -e

echo "📦 Installing DateDump..."

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed. Please install it first:"
    echo ""
    echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo ""
    echo "Or visit: https://github.com/astral-sh/uv"
    exit 1
fi

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Install using uv tool for global access
echo "🔧 Installing datedump globally with uv..."

# Install in editable mode if running from local directory
if [ -f "$SCRIPT_DIR/pyproject.toml" ]; then
    echo "Installing from local directory in editable mode..."
    uv tool install -e "$SCRIPT_DIR"
else
    echo "Installing from current directory..."
    uv tool install -e .
fi

echo ""
echo "✅ Installation complete!"
echo ""
echo "You can now use datedump from anywhere:"
echo "  datedump /source/path /destination/path"
echo ""
echo "To see all options:"
echo "  datedump --help"
echo ""
echo "To uninstall later:"
echo "  uv tool uninstall datedump"