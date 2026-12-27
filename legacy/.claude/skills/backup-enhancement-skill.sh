#!/bin/bash

# ============================================================================
# Claude Skill: Backup Drive Organizer Enhancement Validator
# Ensures enhancement steps follow proper sequence and standards
# ============================================================================

SKILL_NAME="backup-validator"
SKILL_VERSION="1.0.0"
SCRIPT_PATH="backup-drive-organizer"
VALIDATOR_PATH=".claude/skills/backup-validator.py"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

print_header() {
    echo -e "${BLUE}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${CYAN}    Claude Skill: Backup Enhancement Validator v$SKILL_VERSION        ${BLUE}║${NC}"
    echo -e "${BLUE}╚══════════════════════════════════════════════════════════════╝${NC}"
    echo
}

show_usage() {
    echo -e "${CYAN}Usage:${NC}"
    echo "  $0 validate [script-path]     - Run comprehensive validation"
    echo "  $0 guide [step-name]          - Show enhancement guide"
    echo "  $0 check-sequence [step]      - Check specific step"
    echo "  $0 quick-fix                  - Apply quick fixes for common issues"
    echo
    echo -e "${CYAN}Examples:${NC}"
    echo "  $0 validate"
    echo "  $0 validate backup-drive-organizer"
    echo "  $0 guide menu-integration"
    echo "  $0 check-sequence syntax"
    echo "  $0 quick-fix"
}

validate_script() {
    local script_path="${1:-$SCRIPT_PATH}"

    print_header
    echo -e "${CYAN}🔍 Running comprehensive validation for: $script_path${NC}"
    echo

    if [[ -f "$VALIDATOR_PATH" ]]; then
        python3 "$VALIDATOR_PATH" "$script_path"
    else
        echo -e "${RED}❌ Validator script not found: $VALIDATOR_PATH${NC}"
        return 1
    fi
}

show_guide() {
    local step_name="${1:-all}"

    print_header
    echo -e "${CYAN}📖 Enhancement Sequence Guide${NC}"
    echo

    case "$step_name" in
        "menu-integration"|"menu")
            echo -e "${YELLOW}🔧 Menu Integration Sequence:${NC}"
            echo "1. Add emoji definition (if new)"
            echo "2. Update menu display text"
            echo "3. Update choice range (e.g., 1-6 → 1-7)"
            echo "4. Add case handler for new option"
            echo "5. Update invalid choice error message"
            echo
            echo -e "${CYAN}Code locations to check:${NC}"
            echo "- Emoji definitions: Around line 40-52"
            echo "- Menu display: show_main_menu() function"
            echo "- Case handlers: main() function case statement"
            ;;

        "function-development"|"function")
            echo -e "${YELLOW}🔧 Function Development Standards:${NC}"
            echo "1. Use print_section for headers"
            echo "2. Implement proper error handling (return 1)"
            echo "3. Add progress indicators"
            echo "4. Include user confirmations"
            echo "5. Validate paths and space"
            echo "6. Provide operation summaries"
            echo
            echo -e "${CYAN}Template structure:${NC}"
            echo "function_name() {"
            echo "    print_section \"\$EMOJI_NAME Description\""
            echo "    # Drive selection, validation, confirmation, execution, summary"
            echo "}"
            ;;

        "all"|*)
            echo -e "${YELLOW}📋 Complete Enhancement Sequence:${NC}"
            echo
            echo -e "${GREEN}1. Pre-Enhancement Validation${NC}"
            echo "   - Validate current syntax: bash -n script"
            echo "   - Create backup of current version"
            echo "   - Document current state"
            echo
            echo -e "${GREEN}2. Development Phase${NC}"
            echo "   - Add emoji definitions first"
            echo "   - Develop new function with standards"
            echo "   - Update menu integration"
            echo "   - Validate syntax after each change"
            echo
            echo -e "${GREEN}3. Testing & Documentation${NC}"
            echo "   - Test menu flow and function execution"
            echo "   - Update help documentation"
            echo "   - Run comprehensive validation"
            echo
            ;;
    esac
}

check_sequence_step() {
    local step="${1:-syntax}"

    print_header
    echo -e "${CYAN}🔍 Checking sequence step: $step${NC}"
    echo

    case "$step" in
        "syntax")
            echo -e "${YELLOW}Validating script syntax...${NC}"
            if bash -n "$SCRIPT_PATH" 2>/dev/null; then
                echo -e "${GREEN}✅ Script syntax is valid${NC}"
            else
                echo -e "${RED}❌ Script has syntax errors:${NC}"
                bash -n "$SCRIPT_PATH"
                return 1
            fi
            ;;

        "permissions")
            echo -e "${YELLOW}Checking execute permissions...${NC}"
            if [[ -x "$SCRIPT_PATH" ]]; then
                echo -e "${GREEN}✅ Script has execute permissions${NC}"
            else
                echo -e "${YELLOW}⚠️  Script lacks execute permissions${NC}"
                echo "Run: chmod +x $SCRIPT_PATH"
            fi
            ;;

        "menu")
            echo -e "${YELLOW}Checking menu consistency...${NC}"
            # Basic menu consistency check
            local menu_options=$(grep -c "echo -e.*WHITE.*NC.*GREEN" "$SCRIPT_PATH")
            local case_handlers=$(grep -A 20 "case \$choice in" "$SCRIPT_PATH" | grep -c ")")

            if [[ $menu_options -eq $((case_handlers - 1)) ]]; then  # -1 for the default case
                echo -e "${GREEN}✅ Menu options and case handlers appear consistent${NC}"
            else
                echo -e "${YELLOW}⚠️  Menu options ($menu_options) and case handlers ($case_handlers) may be inconsistent${NC}"
            fi
            ;;

        *)
            echo -e "${RED}❌ Unknown step: $step${NC}"
            echo "Available steps: syntax, permissions, menu"
            return 1
            ;;
    esac
}

apply_quick_fixes() {
    print_header
    echo -e "${CYAN}🔧 Applying quick fixes...${NC}"
    echo

    # Fix execute permissions
    if [[ ! -x "$SCRIPT_PATH" ]]; then
        echo -e "${YELLOW}Fixing execute permissions...${NC}"
        chmod +x "$SCRIPT_PATH"
        echo -e "${GREEN}✅ Execute permissions fixed${NC}"
    fi

    # Check for common issues and suggest fixes
    echo -e "${YELLOW}Checking for common issues...${NC}"

    # Check for undefined emojis
    local undefined_emojis=$(grep -o '\$EMOJI_[A-Z_]*' "$SCRIPT_PATH" | sort -u | while read emoji; do
        emoji_name=${emoji#$}
        if ! grep -q "^$emoji_name=" "$SCRIPT_PATH"; then
            echo "$emoji"
        fi
    done)

    if [[ -n "$undefined_emojis" ]]; then
        echo -e "${YELLOW}⚠️  Found undefined emojis:${NC}"
        echo "$undefined_emojis"
        echo "Consider defining these in the emoji section"
    else
        echo -e "${GREEN}✅ All emojis appear to be defined${NC}"
    fi

    echo
    echo -e "${CYAN}Quick fixes completed. Run 'validate' for comprehensive check.${NC}"
}

# Main command dispatcher
case "${1:-validate}" in
    "validate")
        validate_script "$2"
        ;;
    "guide")
        show_guide "$2"
        ;;
    "check-sequence")
        check_sequence_step "$2"
        ;;
    "quick-fix")
        apply_quick_fixes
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