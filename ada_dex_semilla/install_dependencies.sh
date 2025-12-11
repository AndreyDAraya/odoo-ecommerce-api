#!/bin/bash

# ADA DEX Semilla - Web3 Connector
# Installation Script for Python Dependencies

echo "=================================="
echo "ADA DEX Semilla - Web3 Connector"
echo "Installing Python Dependencies"
echo "=================================="
echo ""

# Check if running in virtual environment
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  Warning: Not running in a virtual environment"
    echo "It's recommended to use a virtual environment"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Uninstall conflicting versions first
echo "🧹 Cleaning up old versions..."
pip uninstall -y web3 eth-account eth-utils eth-rlp hexbytes 2>/dev/null

# Install setuptools first (required for pkg_resources)
echo "📦 Installing setuptools..."
pip install setuptools

# Install compatible versions
echo "📦 Installing web3 with compatible dependencies..."
pip install web3==6.11.0

echo ""
echo "✅ All dependencies installed successfully!"
echo ""
echo "Next steps:"
echo "1. Restart your Odoo server"
echo "2. Update the apps list in Odoo"
echo "3. Install the 'ADA DEX Semilla' module"
echo "4. Install MetaMask browser extension if not already installed"
echo ""
echo "For more information, see README.md"
echo ""
