#!/usr/bin/env python3
"""
Claude Skill: Backup Drive Organizer Automator

Automatically updates documentation, creates installers, and manages versioning
for the backup drive organizer script.
"""

import os
import re
import sys
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

class BackupAutomator:
    def __init__(self, script_path: str = "backup-drive-organizer"):
        self.script_path = Path(script_path)
        self.project_root = Path(".")
        self.docs_dir = self.project_root / "docs"
        self.version_file = self.project_root / ".version"
        self.changelog_file = self.project_root / "CHANGELOG.md"

    def get_current_version(self) -> str:
        """Get current version from script or version file"""
        try:
            # Try to get version from script
            with open(self.script_path, 'r') as f:
                content = f.read()
                version_match = re.search(r'VERSION="([^"]+)"', content)
                if version_match:
                    return version_match.group(1)

            # Fallback to version file
            if self.version_file.exists():
                return self.version_file.read_text().strip()

            return "1.0.0"  # Default version

        except Exception:
            return "1.0.0"

    def increment_version(self, version_type: str = "patch") -> str:
        """Increment version number with alpha.x.y format until 1.0 release"""
        current = self.get_current_version()

        # Handle alpha.x.y format
        if current.startswith("alpha."):
            # Parse alpha.major.minor format
            parts = current.replace("alpha.", "").split(".")
            if len(parts) != 2:
                return "alpha.1.0"

            major, minor = map(int, parts)

            if version_type == "major":
                major += 1
                minor = 0
                new_version = f"alpha.{major}.{minor}"
            elif version_type == "minor" or version_type == "patch":
                minor += 1
                new_version = f"alpha.{major}.{minor}"
            elif version_type == "alpha":
                # Stay in alpha, increment minor
                minor += 1
                new_version = f"alpha.{major}.{minor}"
            elif version_type == "beta":
                # Promote to beta.x.y
                new_version = f"beta.{major}.{minor}"
            elif version_type == "rc":
                # Promote to rc.x.y
                new_version = f"rc.{major}.{minor}"
            elif version_type == "stable":
                # First stable release is always 1.0.0
                new_version = "1.0.0"
            else:
                # Default alpha increment
                minor += 1
                new_version = f"alpha.{major}.{minor}"

        elif current.startswith("beta."):
            # Parse beta.x.y format
            parts = current.replace("beta.", "").split(".")
            if len(parts) != 2:
                return "beta.1.0"

            major, minor = map(int, parts)

            if version_type == "major":
                major += 1
                minor = 0
                new_version = f"beta.{major}.{minor}"
            elif version_type == "minor" or version_type == "patch" or version_type == "beta":
                minor += 1
                new_version = f"beta.{major}.{minor}"
            elif version_type == "rc":
                new_version = f"rc.{major}.{minor}"
            elif version_type == "stable":
                new_version = "1.0.0"
            else:
                minor += 1
                new_version = f"beta.{major}.{minor}"

        elif current.startswith("rc."):
            # Parse rc.x.y format
            parts = current.replace("rc.", "").split(".")
            if len(parts) != 2:
                return "rc.1.0"

            major, minor = map(int, parts)

            if version_type == "major":
                major += 1
                minor = 0
                new_version = f"rc.{major}.{minor}"
            elif version_type == "minor" or version_type == "patch" or version_type == "rc":
                minor += 1
                new_version = f"rc.{major}.{minor}"
            elif version_type == "stable":
                new_version = "1.0.0"
            else:
                minor += 1
                new_version = f"rc.{major}.{minor}"

        else:
            # Handle stable versions (standard semantic versioning)
            parts = current.split(".")
            if len(parts) != 3:
                return "1.0.0"

            major, minor, patch = map(int, parts)

            if version_type == "major":
                major += 1
                minor = 0
                patch = 0
            elif version_type == "minor":
                minor += 1
                patch = 0
            else:  # patch or default
                patch += 1

            new_version = f"{major}.{minor}.{patch}"

        # Update version in script
        self._update_script_version(new_version)

        # Update version file
        self.version_file.write_text(new_version)

        return new_version

    def _update_script_version(self, new_version: str) -> None:
        """Update version in the script file"""
        with open(self.script_path, 'r') as f:
            content = f.read()

        # Replace version line
        content = re.sub(
            r'VERSION="[^"]*"',
            f'VERSION="{new_version}"',
            content
        )

        with open(self.script_path, 'w') as f:
            f.write(content)

    def extract_features(self) -> List[str]:
        """Extract features from the script"""
        try:
            with open(self.script_path, 'r') as f:
                content = f.read()

            features = []

            # Extract menu options as features
            menu_pattern = r'echo -e "\${WHITE}\d+\.\${NC} \$[A-Z_]+ \${GREEN}([^$]+)\${NC}'
            matches = re.findall(menu_pattern, content)
            for match in matches:
                if 'Exit' not in match:  # Skip exit option
                    features.append(match.strip())

            # Extract from comments
            feature_comments = re.findall(r'# Features?:\s*\n((?:# -[^\n]+\n?)+)', content)
            for comment_block in feature_comments:
                feature_lines = re.findall(r'# - (.+)', comment_block)
                features.extend(feature_lines)

            return list(set(features))  # Remove duplicates

        except Exception as e:
            return [f"Error extracting features: {str(e)}"]

    def extract_functions(self) -> List[Dict[str, str]]:
        """Extract function documentation from script"""
        try:
            with open(self.script_path, 'r') as f:
                content = f.read()

            functions = []

            # Find function definitions with comments
            function_pattern = r'# ([^\n]+)\n(\w+)\(\) \{'
            matches = re.findall(function_pattern, content)

            for comment, func_name in matches:
                functions.append({
                    'name': func_name,
                    'description': comment.strip()
                })

            # Also find functions without comments
            all_functions = re.findall(r'^(\w+)\(\) \{', content, re.MULTILINE)
            documented_functions = {f['name'] for f in functions}

            for func_name in all_functions:
                if func_name not in documented_functions and not func_name.startswith('_'):
                    functions.append({
                        'name': func_name,
                        'description': 'Function description not documented'
                    })

            return functions

        except Exception as e:
            return [{'name': 'error', 'description': f"Error extracting functions: {str(e)}"}]

    def update_readme(self) -> bool:
        """Update README.md with current features and usage"""
        try:
            readme_path = self.project_root / "README.md"
            # The front page now describes KeepAlbumInRemote, so never replace it
            if readme_path.exists() and not readme_path.read_text().startswith("# Backup Drive Organizer"):
                print("README.md is not the Backup Drive Organizer README, so it was left unchanged.")
                return False
            version = self.get_current_version()
            features = self.extract_features()

            # Add development status warning for pre-release versions
            status_warning = ""
            if version.startswith("alpha."):
                status_warning = """
> ⚠️ **ALPHA VERSION - UNDER ACTIVE DEVELOPMENT**
>
> This software is in alpha stage and under active development. Features may change,
> and bugs may exist. Use with caution on important data and always backup first.
>
> **The first stable release will be v1.0.0**
>
> **Not recommended for production use.**

"""
            elif version.startswith("beta."):
                status_warning = """
> ⚠️ **BETA VERSION - TESTING PHASE**
>
> This software is in beta testing. Most features are stable but some issues may remain.
> Please test thoroughly before using on important data.
>
> **The first stable release will be v1.0.0**

"""
            elif version.startswith("rc."):
                status_warning = """
> 📋 **RELEASE CANDIDATE**
>
> This is a release candidate version. Features are stable and ready for final testing.
> The next release will be v1.0.0 stable.

"""

            # Format version display properly
            version_display = f"v{version}" if not version.startswith(('alpha.', 'beta.', 'rc.')) else f"v {version}"

            readme_content = f"""# Backup Drive Organizer {version_display}

Smart organization tool for external backup drives, specifically designed for iPhone/Android backup management.

{status_warning}## Features

"""

            for feature in features:
                readme_content += f"- {feature}\n"

            readme_content += f"""
## Installation

```bash
# Download and make executable
curl -O https://raw.githubusercontent.com/username/backup-drive-organizer/main/backup-drive-organizer
chmod +x backup-drive-organizer

# Or use the installer
./install.sh
```

## Usage

```bash
./backup-drive-organizer
```

The tool provides an interactive menu with the following options:

"""

            # Add menu options
            for i, feature in enumerate(features, 1):
                readme_content += f"{i}. {feature}\n"

            readme_content += f"""
## Requirements

- macOS system
- rsync (usually pre-installed)
- exiftool (optional, for better date detection): `brew install exiftool`

## File Organization Patterns

### iPhone Camera Files
- IMG_1234.jpg, MOV_5678.mp4
- PANO_9012.jpg, BURST*.*
- Live*.*, Portrait*.*

### Android Camera Files
- IMG_20240101_123456.jpg
- VID_20240101_123456.mp4
- MVIMG_*.*, Screenshot_*.*

### Downloaded/WhatsApp Files
- WhatsApp Image/Video patterns
- Random filenames from downloads
- Files with irregular naming patterns

## Version History

See [CHANGELOG.md](CHANGELOG.md) for detailed version history.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes following the enhancement sequence guide
4. Run validation: `./.claude/skills/backup-enhancement-skill.sh validate`
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

---
*Generated automatically by backup-automator v{version} on {datetime.now().strftime("%Y-%m-%d")}*
"""

            readme_path.write_text(readme_content)
            return True

        except Exception as e:
            print(f"Error updating README: {str(e)}")
            return False

    def update_changelog(self, version: str, changes: List[str]) -> bool:
        """Update CHANGELOG.md with new version"""
        try:
            if not self.changelog_file.exists():
                self.changelog_file.write_text("# Changelog\n\n")

            current_content = self.changelog_file.read_text()

            new_entry = f"""## [{version}] - {datetime.now().strftime("%Y-%m-%d")}

### Added
"""
            for change in changes:
                new_entry += f"- {change}\n"

            new_entry += "\n"

            # Insert after the header
            lines = current_content.split('\n')
            if len(lines) > 1:
                lines.insert(2, new_entry)
            else:
                lines.append(new_entry)

            self.changelog_file.write_text('\n'.join(lines))
            return True

        except Exception as e:
            print(f"Error updating changelog: {str(e)}")
            return False

    def create_installer(self) -> bool:
        """Create an installer script"""
        try:
            version = self.get_current_version()
            installer_content = f'''#!/bin/bash

# Backup Drive Organizer Installer v{version}
# Installs the backup drive organizer tool

set -e

INSTALL_DIR="/usr/local/bin"
SCRIPT_NAME="backup-drive-organizer"
GITHUB_URL="https://raw.githubusercontent.com/username/backup-drive-organizer/main"

# Get the current version from the local script if available
LOCAL_VERSION="{version}"
if [[ -f "$SCRIPT_NAME" ]]; then
    LOCAL_VERSION=$(grep '^VERSION=' "$SCRIPT_NAME" | cut -d'"' -f2)
fi

echo "🚀 Installing Backup Drive Organizer v$LOCAL_VERSION"
echo

# Check if running on macOS
if [[ "$(uname)" != "Darwin" ]]; then
    echo "❌ This installer is for macOS only"
    exit 1
fi

# Detect if we're in the development directory
if [[ -f "./$SCRIPT_NAME" ]]; then
    echo "📍 Detected local development installation"
    LOCAL_INSTALL=true
    SOURCE_FILE="./$SCRIPT_NAME"

    if [[ "$LOCAL_VERSION" == alpha.* ]]; then
        echo "⚠️  Installing ALPHA VERSION - under active development"
        echo "   Features may change and bugs may exist"
        echo
        echo -n "Continue with alpha installation? (y/N): "
        read -r confirm
        if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
            echo "Installation cancelled"
            exit 0
        fi
    fi
else
    echo "🌐 Remote installation from GitHub"
    LOCAL_INSTALL=false
    SOURCE_FILE="/tmp/$SCRIPT_NAME"
fi

# Check for sudo access if installing to /usr/local/bin
if [[ "$INSTALL_DIR" == "/usr/local/bin" ]]; then
    echo "🔐 Administrator access required for system installation"
    sudo -v || {{
        echo "❌ Administrator access required"
        exit 1
    }}
fi

if [[ "$LOCAL_INSTALL" == "false" ]]; then
    # Download the script from GitHub
    echo "📥 Downloading backup-drive-organizer..."
    if command -v curl &> /dev/null; then
        curl -fsSL "$GITHUB_URL/$SCRIPT_NAME" -o "/tmp/$SCRIPT_NAME" || {{
            echo "❌ Failed to download script from GitHub"
            echo "💡 If you're in the development directory, the script should be local"
            echo "   Make sure backup-drive-organizer file exists in current directory"
            exit 1
        }}
    elif command -v wget &> /dev/null; then
        wget -q "$GITHUB_URL/$SCRIPT_NAME" -O "/tmp/$SCRIPT_NAME" || {{
            echo "❌ Failed to download script from GitHub"
            echo "💡 If you're in the development directory, the script should be local"
            echo "   Make sure backup-drive-organizer file exists in current directory"
            exit 1
        }}
    else
        echo "❌ Neither curl nor wget found. Please install one of them."
        exit 1
    fi
fi

# Verify source file exists
if [[ ! -f "$SOURCE_FILE" ]]; then
    echo "❌ Source file not found: $SOURCE_FILE"
    exit 1
fi

# Install the script
if [[ "$LOCAL_INSTALL" == "true" ]]; then
    echo "📦 Installing local development version to $INSTALL_DIR..."
else
    echo "📦 Installing downloaded version to $INSTALL_DIR..."
fi

if [[ "$INSTALL_DIR" == "/usr/local/bin" ]]; then
    sudo cp "$SOURCE_FILE" "$INSTALL_DIR/$SCRIPT_NAME"
    sudo chmod +x "$INSTALL_DIR/$SCRIPT_NAME"
else
    cp "$SOURCE_FILE" "$INSTALL_DIR/$SCRIPT_NAME"
    chmod +x "$INSTALL_DIR/$SCRIPT_NAME"
fi

# Clean up temporary file only if it was downloaded
if [[ "$LOCAL_INSTALL" == "false" && -f "/tmp/$SCRIPT_NAME" ]]; then
    rm "/tmp/$SCRIPT_NAME"
fi

# Check installation
if command -v backup-drive-organizer &> /dev/null; then
    echo "✅ Installation successful!"
    echo
    echo "🎯 Usage:"
    echo "   backup-drive-organizer"
    echo

    if [[ "$LOCAL_VERSION" == alpha.* ]]; then
        echo "⚠️  ALPHA VERSION INSTALLED"
        echo "   This is development software - use with caution"
        echo "   Always backup important data before using"
        echo
    fi

    echo "💡 Dependencies Setup:"

    # Check if Homebrew is installed
    if command -v brew &> /dev/null; then
        echo "   ✅ Homebrew detected"
        echo
        echo "📦 Would you like to install recommended dependencies?"
        echo "   • exiftool  - Better photo date detection"
        echo "   • awscli    - AWS S3 sync support"
        echo "   • s3cmd     - Alternative S3 tool"
        echo
        echo -n "Install dependencies with Homebrew? (y/N): "
        read -r install_deps

        if [[ "$install_deps" =~ ^[Yy]$ ]]; then
            echo
            echo "🍺 Installing dependencies with Homebrew..."

            # Install each dependency
            for dep in exiftool awscli s3cmd; do
                echo "Installing $dep..."
                if brew install "$dep" 2>/dev/null; then
                    echo "   ✅ $dep installed successfully"
                else
                    echo "   ⚠️  $dep installation failed or already installed"
                fi
            done

            echo
            echo "✅ Dependency installation completed!"
        else
            echo
            echo "⚪ Skipped dependency installation"
            echo "   You can install them later with:"
            echo "   brew install exiftool awscli s3cmd"
        fi
    else
        echo "   ⚠️  Homebrew not found"
        echo "   Install Homebrew first: /bin/bash -c \\"\\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\\""
        echo "   Then run: brew install exiftool awscli s3cmd"
    fi
else
    echo "⚠️  Installation completed but command not found in PATH"
    echo "   Try running: $INSTALL_DIR/$SCRIPT_NAME"
fi

echo
if [[ "$LOCAL_VERSION" == alpha.* ]]; then
    echo "🧪 Alpha version ready for testing!"
else
    echo "🎉 Ready to organize your backup drives!"
fi'''

            installer_path = self.project_root / "install.sh"
            installer_path.write_text(installer_content)
            installer_path.chmod(0o755)

            return True

        except Exception as e:
            print(f"Error creating installer: {str(e)}")
            return False

    def create_uninstaller(self) -> bool:
        """Create an uninstaller script"""
        try:
            uninstaller_content = f'''#!/bin/bash

# Backup Drive Organizer Uninstaller v{self.get_current_version()}

echo "🗑️  Uninstalling Backup Drive Organizer"

INSTALL_LOCATIONS=(
    "/usr/local/bin/backup-drive-organizer"
    "$HOME/bin/backup-drive-organizer"
    "./backup-drive-organizer"
)

for location in "${{INSTALL_LOCATIONS[@]}}"; do
    if [[ -f "$location" ]]; then
        echo "🔍 Found installation: $location"

        if [[ "$location" == "/usr/local/bin/backup-drive-organizer" ]]; then
            echo "🔐 Administrator access required"
            sudo rm "$location" && echo "✅ Removed $location"
        else
            rm "$location" && echo "✅ Removed $location"
        fi
    fi
done

echo "🎯 Uninstallation completed"
echo "💡 Manually remove any organized backup folders if desired"
'''

            uninstaller_path = self.project_root / "uninstall.sh"
            uninstaller_path.write_text(uninstaller_content)
            uninstaller_path.chmod(0o755)

            return True

        except Exception as e:
            print(f"Error creating uninstaller: {str(e)}")
            return False

    def create_function_docs(self) -> bool:
        """Create detailed function documentation"""
        try:
            self.docs_dir.mkdir(exist_ok=True)
            functions = self.extract_functions()

            docs_content = f"""# Function Documentation

*Auto-generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*

## Overview

This document provides detailed information about all functions in the Backup Drive Organizer script.

## Functions

"""

            for func in functions:
                docs_content += f"""### `{func['name']}()`

**Description:** {func['description']}

**Type:** {'Utility function' if func['name'].startswith('print_') or func['name'].startswith('check_') else 'Main function'}

---

"""

            docs_path = self.docs_dir / "FUNCTIONS.md"
            docs_path.write_text(docs_content)

            return True

        except Exception as e:
            print(f"Error creating function docs: {str(e)}")
            return False

    def create_release_package(self, version: str) -> bool:
        """Create a release package with all files"""
        try:
            release_dir = self.project_root / f"releases/v{version}"
            release_dir.mkdir(parents=True, exist_ok=True)

            # Copy main script
            shutil.copy2(self.script_path, release_dir / "backup-drive-organizer")

            # Copy documentation
            for doc_file in ["README.md", "CHANGELOG.md", "LICENSE"]:
                if (self.project_root / doc_file).exists():
                    shutil.copy2(self.project_root / doc_file, release_dir / doc_file)

            # Copy installers
            for script in ["install.sh", "uninstall.sh"]:
                if (self.project_root / script).exists():
                    shutil.copy2(self.project_root / script, release_dir / script)

            # Create release notes
            release_notes = f"""# Backup Drive Organizer v{version}

## Installation

```bash
# Make executable
chmod +x backup-drive-organizer

# Run the tool
./backup-drive-organizer
```

## Files Included

- `backup-drive-organizer` - Main script
- `install.sh` - System installer
- `uninstall.sh` - Uninstaller
- `README.md` - Documentation
- `CHANGELOG.md` - Version history

## Requirements

- macOS
- rsync (pre-installed)
- exiftool (optional): `brew install exiftool`

---
*Release created on {datetime.now().strftime("%Y-%m-%d")}*
"""

            (release_dir / "README.txt").write_text(release_notes)

            print(f"✅ Release package created: {release_dir}")
            return True

        except Exception as e:
            print(f"Error creating release package: {str(e)}")
            return False

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: backup-automator.py <command> [args]")
        print("Commands:")
        print("  update-docs              - Update all documentation")
        print("  create-installer         - Create install.sh")
        print("  increment-version [type] - Increment version (patch/minor/major)")
        print("  create-release          - Create full release package")
        print("  full-update [changes]   - Do everything for new release")
        return

    automator = BackupAutomator()
    command = sys.argv[1]

    if command == "update-docs":
        success = True
        success &= automator.update_readme()
        success &= automator.create_function_docs()
        print("✅ Documentation updated" if success else "❌ Documentation update failed")

    elif command == "create-installer":
        success = automator.create_installer() and automator.create_uninstaller()
        print("✅ Installers created" if success else "❌ Installer creation failed")

    elif command == "increment-version":
        version_type = sys.argv[2] if len(sys.argv) > 2 else "patch"
        new_version = automator.increment_version(version_type)
        print(f"✅ Version incremented to {new_version}")

    elif command == "create-release":
        version = automator.get_current_version()
        success = automator.create_release_package(version)
        print(f"✅ Release v{version} created" if success else "❌ Release creation failed")

    elif command == "full-update":
        changes = sys.argv[2:] if len(sys.argv) > 2 else ["General improvements"]

        # Increment version
        new_version = automator.increment_version("patch")
        print(f"📈 Version incremented to {new_version}")

        # Update changelog
        automator.update_changelog(new_version, changes)
        print("📝 Changelog updated")

        # Update documentation
        automator.update_readme()
        automator.create_function_docs()
        print("📚 Documentation updated")

        # Create installers
        automator.create_installer()
        automator.create_uninstaller()
        print("📦 Installers created")

        # Create release package
        automator.create_release_package(new_version)
        print(f"🎉 Full release v{new_version} ready!")

    else:
        print(f"❌ Unknown command: {command}")

if __name__ == "__main__":
    main()