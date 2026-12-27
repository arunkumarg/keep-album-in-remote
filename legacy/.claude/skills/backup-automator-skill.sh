#!/bin/bash

# ============================================================================
# Claude Skill: Backup Drive Organizer Complete Automator
# Handles documentation updates, installer creation, and versioning
# ============================================================================

SKILL_NAME="backup-automator"
SKILL_VERSION="1.0.0"
AUTOMATOR_PATH=".claude/skills/backup-automator.py"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

print_header() {
    echo -e "${BLUE}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${CYAN}      Claude Skill: Backup Automator v$SKILL_VERSION               ${BLUE}║${NC}"
    echo -e "${BLUE}╚══════════════════════════════════════════════════════════════╝${NC}"
    echo
}

show_usage() {
    echo -e "${CYAN}Usage:${NC}"
    echo "  $0 update-docs                    - Update README and function docs"
    echo "  $0 create-installers              - Create install.sh and uninstall.sh"
    echo "  $0 increment-version [type]       - Increment version"
    echo "  $0 create-release                 - Create release package"
    echo "  $0 full-release [changes...]      - Complete release cycle"
    echo "  $0 status                         - Show current project status"
    echo
    echo -e "${CYAN}Version Types (alpha.x.y until stable 1.0.0):${NC}"
    echo "  patch/minor/major - Increment alpha version (alpha.x.y)"
    echo "  alpha             - Stay in alpha development"
    echo "  beta              - Promote to beta (beta.x.y)"
    echo "  rc                - Promote to release candidate (rc.x.y)"
    echo "  stable            - Release as v1.0.0 stable"
    echo
    echo -e "${CYAN}Examples:${NC}"
    echo "  $0 update-docs"
    echo "  $0 increment-version alpha    # alpha.1.1 → alpha.1.2"
    echo "  $0 increment-version major    # alpha.1.2 → alpha.2.0"
    echo "  $0 increment-version beta     # alpha.1.2 → beta.1.2"
    echo "  $0 increment-version stable   # alpha.1.2 → 1.0.0"
    echo "  $0 full-release \"Added S3 sync support\""
    echo "  $0 status"
}

check_dependencies() {
    if [[ ! -f "$AUTOMATOR_PATH" ]]; then
        echo -e "${RED}❌ Automator script not found: $AUTOMATOR_PATH${NC}"
        return 1
    fi

    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}❌ Python 3 is required${NC}"
        return 1
    fi

    return 0
}

show_status() {
    print_header
    echo -e "${CYAN}📊 Project Status${NC}"
    echo

    # Current version
    local current_version=""
    if [[ -f "backup-drive-organizer" ]]; then
        current_version=$(grep 'VERSION=' backup-drive-organizer | head -1 | sed 's/VERSION="\([^"]*\)".*/\1/')
    fi
    echo -e "${YELLOW}Current Version:${NC} ${current_version:-'Unknown'}"

    # File status
    echo -e "${YELLOW}Core Files:${NC}"
    [[ -f "backup-drive-organizer" ]] && echo -e "  ✅ Main script" || echo -e "  ❌ Main script"
    [[ -f "README.md" ]] && echo -e "  ✅ README.md" || echo -e "  ❌ README.md"
    [[ -f "CHANGELOG.md" ]] && echo -e "  ✅ CHANGELOG.md" || echo -e "  ❌ CHANGELOG.md"
    [[ -f "install.sh" ]] && echo -e "  ✅ install.sh" || echo -e "  ❌ install.sh"

    # Docs directory
    echo -e "${YELLOW}Documentation:${NC}"
    if [[ -d "docs" ]]; then
        local doc_count=$(find docs -name "*.md" | wc -l)
        echo -e "  ✅ docs/ directory ($doc_count files)"
    else
        echo -e "  ❌ docs/ directory"
    fi

    # Releases
    echo -e "${YELLOW}Releases:${NC}"
    if [[ -d "releases" ]]; then
        local release_count=$(find releases -maxdepth 1 -type d -name "v*" | wc -l)
        echo -e "  ✅ releases/ directory ($release_count versions)"
        if [[ $release_count -gt 0 ]]; then
            echo -e "  ${BLUE}Latest releases:${NC}"
            find releases -maxdepth 1 -type d -name "v*" | sort -V | tail -3 | while read dir; do
                echo -e "    - $(basename "$dir")"
            done
        fi
    else
        echo -e "  ❌ releases/ directory"
    fi

    # Skills status
    echo -e "${YELLOW}Automation Skills:${NC}"
    [[ -f ".claude/skills/backup-validator.py" ]] && echo -e "  ✅ Validator skill" || echo -e "  ❌ Validator skill"
    [[ -f ".claude/skills/backup-automator.py" ]] && echo -e "  ✅ Automator skill" || echo -e "  ❌ Automator skill"
    [[ -f ".claude/skills/backup-enhancement-skill.sh" ]] && echo -e "  ✅ Enhancement skill" || echo -e "  ❌ Enhancement skill"
}

update_docs() {
    print_header
    echo -e "${CYAN}📚 Updating Documentation${NC}"
    echo

    if ! check_dependencies; then
        return 1
    fi

    echo -e "${YELLOW}Running documentation update...${NC}"
    if python3 "$AUTOMATOR_PATH" update-docs; then
        echo -e "${GREEN}✅ Documentation updated successfully${NC}"
        return 0
    else
        echo -e "${RED}❌ Documentation update failed${NC}"
        return 1
    fi
}

create_installers() {
    print_header
    echo -e "${CYAN}📦 Creating Installers${NC}"
    echo

    if ! check_dependencies; then
        return 1
    fi

    echo -e "${YELLOW}Creating install.sh and uninstall.sh...${NC}"
    if python3 "$AUTOMATOR_PATH" create-installer; then
        echo -e "${GREEN}✅ Installers created successfully${NC}"
        echo -e "${BLUE}Files created:${NC}"
        [[ -f "install.sh" ]] && echo -e "  - install.sh"
        [[ -f "uninstall.sh" ]] && echo -e "  - uninstall.sh"
        return 0
    else
        echo -e "${RED}❌ Installer creation failed${NC}"
        return 1
    fi
}

increment_version() {
    local version_type="${1:-patch}"

    print_header
    echo -e "${CYAN}📈 Incrementing Version${NC}"
    echo

    if ! check_dependencies; then
        return 1
    fi

    if [[ ! "$version_type" =~ ^(patch|minor|major|alpha|beta|rc|stable)$ ]]; then
        echo -e "${RED}❌ Invalid version type. Use: patch, minor, major, alpha, beta, rc, or stable${NC}"
        return 1
    fi

    echo -e "${YELLOW}Incrementing $version_type version...${NC}"
    if python3 "$AUTOMATOR_PATH" increment-version "$version_type"; then
        local new_version=$(python3 -c "
from pathlib import Path
import re
try:
    with open('backup-drive-organizer', 'r') as f:
        content = f.read()
        version_match = re.search(r'VERSION=\"([^\"]+)\"', content)
        if version_match:
            print(version_match.group(1))
        else:
            print('unknown')
except:
    print('unknown')
")
        echo -e "${GREEN}✅ Version incremented to: $new_version${NC}"
        return 0
    else
        echo -e "${RED}❌ Version increment failed${NC}"
        return 1
    fi
}

create_release() {
    print_header
    echo -e "${CYAN}🎁 Creating Release Package${NC}"
    echo

    if ! check_dependencies; then
        return 1
    fi

    echo -e "${YELLOW}Creating release package...${NC}"
    if python3 "$AUTOMATOR_PATH" create-release; then
        echo -e "${GREEN}✅ Release package created${NC}"
        return 0
    else
        echo -e "${RED}❌ Release creation failed${NC}"
        return 1
    fi
}

full_release() {
    local changes=("$@")

    print_header
    echo -e "${CYAN}🚀 Full Release Cycle${NC}"
    echo

    if ! check_dependencies; then
        return 1
    fi

    if [[ ${#changes[@]} -eq 0 ]]; then
        changes=("General improvements and bug fixes")
    fi

    echo -e "${YELLOW}Changes for this release:${NC}"
    for change in "${changes[@]}"; do
        echo -e "  - $change"
    done
    echo

    echo -n "Proceed with full release? (y/N): "
    read -r confirm
    if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
        echo -e "${YELLOW}Release cancelled${NC}"
        return 0
    fi

    echo -e "${YELLOW}Running full release cycle...${NC}"
    if python3 "$AUTOMATOR_PATH" full-update "${changes[@]}"; then
        echo
        echo -e "${GREEN}🎉 Full release completed successfully!${NC}"
        echo -e "${BLUE}Next steps:${NC}"
        echo -e "  1. Review generated files"
        echo -e "  2. Commit changes to git"
        echo -e "  3. Push to repository"
        echo -e "  4. Create GitHub release"
        return 0
    else
        echo -e "${RED}❌ Full release failed${NC}"
        return 1
    fi
}

# Main command dispatcher
case "${1:-help}" in
    "update-docs")
        update_docs
        ;;
    "create-installers")
        create_installers
        ;;
    "increment-version")
        increment_version "$2"
        ;;
    "create-release")
        create_release
        ;;
    "full-release")
        shift  # Remove first argument
        full_release "$@"
        ;;
    "status")
        show_status
        ;;
    "help"|"-h"|"--help")
        show_usage
        ;;
    *)
        echo -e "${RED}❌ Unknown command: $1${NC}"
        echo
        show_usage
        exit 1
        ;;
esac