#!/bin/bash

# Backup Drive Organizer Installation Script
# This script installs the Backup Drive Organizer utility

INSTALL_DIR="/usr/local/bin"
SCRIPT_NAME="backup-drive-organizer"
SOURCE_SCRIPT="backup-drive-organizer"

echo "🚀 Backup Drive Organizer Installation"
echo "====================================="
echo

# Check if running on macOS
if [[ "$(uname)" != "Darwin" ]]; then
    echo "❌ This utility is designed for macOS systems only."
    exit 1
fi

# Check if source script exists
if [[ ! -f "$SOURCE_SCRIPT" ]]; then
    echo "❌ Source script not found: $SOURCE_SCRIPT"
    echo "   Please run this installer from the directory containing the backup-drive-organizer script"
    exit 1
fi

# Check for sudo access
echo "🔐 This installation requires sudo access to install to $INSTALL_DIR"
echo -n "Continue? (y/N): "
read -r response
if [[ ! "$response" =~ ^[Yy]$ ]]; then
    echo "❌ Installation cancelled"
    exit 0
fi

# Create install directory if it doesn't exist
if [[ ! -d "$INSTALL_DIR" ]]; then
    echo "📁 Creating install directory..."
    sudo mkdir -p "$INSTALL_DIR"
fi

# Copy script to install location
echo "📋 Installing Backup Drive Organizer..."
sudo cp "$SOURCE_SCRIPT" "$INSTALL_DIR/$SCRIPT_NAME"
sudo chmod +x "$INSTALL_DIR/$SCRIPT_NAME"

# Check if install directory is in PATH
if [[ ":$PATH:" != *":$INSTALL_DIR:"* ]]; then
    echo "⚠️  $INSTALL_DIR is not in your PATH"
    echo "   Add this line to your ~/.zshrc or ~/.bash_profile:"
    echo "   export PATH=\"$INSTALL_DIR:\$PATH\""
    echo
fi

# Verify installation
if [[ -x "$INSTALL_DIR/$SCRIPT_NAME" ]]; then
    echo "✅ Installation completed successfully!"
    echo
    echo "🎉 You can now run the utility with:"
    echo "   $SCRIPT_NAME"
    echo
    echo "📖 Or with full path:"
    echo "   $INSTALL_DIR/$SCRIPT_NAME"
    echo
    echo "🛠️  For enhanced features, install optional tools:"
    echo "   brew install exiftool    # For accurate photo date extraction"
    echo
    echo "💡 Perfect for organizing iPhone/Android backups on external drives!"
    echo "   Connect your backup drive and run the tool to get started."
    echo
else
    echo "❌ Installation failed"
    exit 1
fi