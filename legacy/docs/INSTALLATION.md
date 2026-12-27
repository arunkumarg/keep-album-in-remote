# 🔧 Installation Guide

Complete installation instructions for backup-drive-organizer on macOS.

## 📦 Quick Installation (Recommended)

### One-Line Install
```bash
curl -O https://raw.githubusercontent.com/yourrepo/backup-drive-organizer/main/install.sh && chmod +x install.sh && ./install.sh
```

### Step-by-Step Quick Install
```bash
# Download installer
curl -O https://raw.githubusercontent.com/yourrepo/backup-drive-organizer/main/install.sh

# Make executable
chmod +x install.sh

# Run installer
./install.sh
```

The installer will:
- Download the latest version
- Install to `/usr/local/bin/`
- Set up proper permissions
- Install optional dependencies
- Verify installation

---

## 🛠️ Manual Installation

### Download Binary
```bash
# Download latest release
curl -L -O https://github.com/yourrepo/backup-drive-organizer/releases/latest/download/backup-drive-organizer

# Make executable
chmod +x backup-drive-organizer

# Move to system PATH
sudo mv backup-drive-organizer /usr/local/bin/
```

### Verify Installation
```bash
# Check if installed correctly
backup-drive-organizer --version

# Check location
which backup-drive-organizer
```

---

## 🧰 Dependencies

### Required Dependencies (Pre-installed on macOS)
- **rsync**: File synchronization (pre-installed)
- **find**: File searching (pre-installed)
- **bash**: Shell environment (pre-installed)

### Optional Dependencies (Recommended)

#### ExifTool (Highly Recommended)
For accurate photo date extraction:

```bash
# Install via Homebrew (recommended)
brew install exiftool

# Verify installation
exiftool --version
```

**Without Homebrew**:
```bash
# Install Homebrew first
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Then install exiftool
brew install exiftool
```

**Why ExifTool?**
- Provides accurate photo capture dates
- Essential for proper chronological organization
- Without it, tool uses file modification dates (less accurate)

---

## 🖥️ System Requirements

### Supported macOS Versions
- **macOS 15 Sequoia** ✅ Fully Supported
- **macOS 14 Sonoma** ✅ Fully Supported
- **macOS 13 Ventura** ✅ Fully Supported
- **macOS 12 Monterey** ✅ Fully Supported
- **macOS 11 Big Sur** ✅ Supported
- **macOS 10.15 Catalina** ✅ Supported
- **macOS 10.14 Mojave** ⚠️ Limited Support
- **macOS 10.13 High Sierra** ⚠️ Limited Support
- **macOS 10.12 Sierra** ⚠️ Minimum Version

### Hardware Compatibility
- **Apple Silicon Macs (M1/M2/M3/M4)** ✅ Fully Optimized
- **Intel Macs** ✅ Fully Supported
- **RAM**: 4GB minimum, 8GB+ recommended for large drives
- **Storage**: 1GB free space for tool operation

### External Drive Requirements
- **Connection**: USB 2.0+ (USB 3.0+ recommended for speed)
- **Formats**: NTFS, exFAT, HFS+, APFS
- **Size**: Any size (optimized for 2TB+ drives)

---

## 🚀 Post-Installation Setup

### First Run
```bash
# Run the tool
backup-drive-organizer

# Follow the interactive setup
```

### Permissions Setup

#### Grant Full Disk Access (macOS Catalina+)
1. Open **System Preferences** → **Security & Privacy**
2. Click **Privacy** tab
3. Select **Full Disk Access** from the list
4. Click the **🔒** lock to make changes
5. Click **+** and add **Terminal** (or backup-drive-organizer if running directly)
6. **Restart Terminal**

#### Alternative: Command Line Permissions
```bash
# If you encounter permission issues
sudo backup-drive-organizer
```

### External Drive Setup

#### Auto-Mount Configuration
```bash
# Check current auto-mount settings
sudo diskutil list

# Configure auto-mount for specific drive (optional)
sudo diskutil enableOwnership /dev/diskX
```

#### NTFS Drive Support
For full NTFS read-write support:
```bash
# Option 1: Use built-in auto-remount (recommended)
# Tool automatically handles this

# Option 2: Install NTFS-3G (advanced users)
brew install --cask osxfuse
brew install ntfs-3g
```

---

## 🔧 Configuration

### Tool Configuration
The tool uses intelligent defaults, but you can customize:

```bash
# View current settings
backup-drive-organizer --config

# Reset to defaults
backup-drive-organizer --reset-config
```

### Environment Variables (Optional)
```bash
# Set custom temporary directory
export BACKUP_ORGANIZER_TMPDIR=/path/to/tmp

# Enable debug mode
export BACKUP_ORGANIZER_DEBUG=1

# Custom exiftool path
export EXIFTOOL_PATH=/opt/homebrew/bin/exiftool
```

Add to your `.zshrc` or `.bash_profile` to persist:
```bash
echo 'export BACKUP_ORGANIZER_DEBUG=1' >> ~/.zshrc
```

---

## 🧪 Development Installation

### From Source
```bash
# Clone repository
git clone https://github.com/yourrepo/backup-drive-organizer.git
cd backup-drive-organizer

# Make executable
chmod +x backup-drive-organizer

# Test locally
./backup-drive-organizer --version

# Install system-wide (optional)
sudo cp backup-drive-organizer /usr/local/bin/
```

### Development Dependencies
```bash
# Install development tools
brew install shellcheck shfmt

# Run tests
./run-tests.sh

# Format code
shfmt -w backup-drive-organizer
```

---

## 🔄 Updates

### Automatic Updates (Recommended)
```bash
# Check for updates
backup-drive-organizer --update

# Or re-run installer
curl -O https://raw.githubusercontent.com/yourrepo/backup-drive-organizer/main/install.sh && ./install.sh
```

### Manual Updates
```bash
# Download latest version
curl -L -O https://github.com/yourrepo/backup-drive-organizer/releases/latest/download/backup-drive-organizer

# Replace existing installation
sudo mv backup-drive-organizer /usr/local/bin/

# Verify update
backup-drive-organizer --version
```

---

## 🗑️ Uninstallation

### Complete Removal
```bash
# Remove main binary
sudo rm -f /usr/local/bin/backup-drive-organizer

# Remove configuration (optional)
rm -rf ~/.backup-drive-organizer

# Remove logs (optional)
rm -rf ~/Library/Logs/backup-drive-organizer
```

### Keep Configuration
```bash
# Remove only the binary
sudo rm -f /usr/local/bin/backup-drive-organizer

# Configuration and logs remain for future installation
```

---

## 🆘 Installation Troubleshooting

### "Command not found" Error
```bash
# Check if installed correctly
ls -la /usr/local/bin/backup-drive-organizer

# Check PATH
echo $PATH

# Add to PATH if needed
echo 'export PATH="/usr/local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

### "Permission denied" Error
```bash
# Fix permissions
sudo chmod +x /usr/local/bin/backup-drive-organizer

# Or reinstall with correct permissions
sudo chown root:wheel /usr/local/bin/backup-drive-organizer
sudo chmod 755 /usr/local/bin/backup-drive-organizer
```

### "curl: command not found"
```bash
# Install Xcode command line tools
xcode-select --install
```

### Homebrew Issues
```bash
# Install Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Fix Homebrew permissions (Apple Silicon)
sudo chown -R $(whoami) /opt/homebrew/*

# Fix Homebrew permissions (Intel)
sudo chown -R $(whoami) /usr/local/*
```

---

## 📞 Installation Support

If you encounter issues during installation:

1. **Check System Requirements**: Verify macOS version compatibility
2. **Review Error Messages**: Note specific error messages
3. **Try Manual Installation**: Use manual method if automatic fails
4. **Check Permissions**: Ensure proper file and directory permissions
5. **Report Issues**: [Create an installation issue](https://github.com/yourrepo/backup-drive-organizer/issues/new?template=bug_report.yml) with details

### Diagnostic Information for Support
```bash
# Gather system information
sw_vers
uname -a
echo $PATH
ls -la /usr/local/bin/backup-drive-organizer
which exiftool
```