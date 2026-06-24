#!/bin/bash

# Backup Drive Organizer Installer v1.0.1
# Installs the backup drive organizer tool

set -e

INSTALL_DIR="/usr/local/bin"
SCRIPT_NAME="backup-drive-organizer"
GITHUB_URL="https://raw.githubusercontent.com/username/backup-drive-organizer/main"

echo "🚀 Installing Backup Drive Organizer v1.0.1"
echo

# Check if running on macOS
if [[ "$(uname)" != "Darwin" ]]; then
    echo "❌ This installer is for macOS only"
    exit 1
fi

# Check for sudo access if installing to /usr/local/bin
if [[ "$INSTALL_DIR" == "/usr/local/bin" ]]; then
    echo "🔐 Administrator access required for system installation"
    sudo -v || {
        echo "❌ Administrator access required"
        exit 1
    }
fi

# Download the script
echo "📥 Downloading backup-drive-organizer..."
if command -v curl &> /dev/null; then
    curl -fsSL "$GITHUB_URL/$SCRIPT_NAME" -o "/tmp/$SCRIPT_NAME" || {
        echo "❌ Failed to download script"
        exit 1
    }
elif command -v wget &> /dev/null; then
    wget -q "$GITHUB_URL/$SCRIPT_NAME" -O "/tmp/$SCRIPT_NAME" || {
        echo "❌ Failed to download script"
        exit 1
    }
else
    echo "❌ Neither curl nor wget found. Please install one of them."
    exit 1
fi

# Verify download
if [[ ! -f "/tmp/$SCRIPT_NAME" ]]; then
    echo "❌ Download failed"
    exit 1
fi

# Install the script
echo "📦 Installing to $INSTALL_DIR..."
if [[ "$INSTALL_DIR" == "/usr/local/bin" ]]; then
    sudo cp "/tmp/$SCRIPT_NAME" "$INSTALL_DIR/$SCRIPT_NAME"
    sudo chmod +x "$INSTALL_DIR/$SCRIPT_NAME"
else
    cp "/tmp/$SCRIPT_NAME" "$INSTALL_DIR/$SCRIPT_NAME"
    chmod +x "$INSTALL_DIR/$SCRIPT_NAME"
fi

# Clean up
rm "/tmp/$SCRIPT_NAME"

# Check installation
if command -v backup-drive-organizer &> /dev/null; then
    echo "✅ Installation successful!"
    echo
    echo "🎯 Usage:"
    echo "   backup-drive-organizer"
    echo
    echo "💡 Recommended: Install exiftool for better date detection"
    echo "   brew install exiftool"
else
    echo "⚠️  Installation completed but command not found in PATH"
    echo "   Try running: $INSTALL_DIR/$SCRIPT_NAME"
fi

echo
echo "🎉 Ready to organize your backup drives!"
