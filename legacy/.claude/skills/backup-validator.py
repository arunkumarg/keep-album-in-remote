#!/usr/bin/env python3
"""
Claude Skill: Backup Drive Organizer Enhancement Validator

This skill ensures that backup drive organizer enhancements follow the correct
sequence and standards, especially when there are changes in executor or script.
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional

class BackupEnhancementValidator:
    def __init__(self, script_path: str = "backup-drive-organizer"):
        self.script_path = Path(script_path)
        self.validation_results = {}

    def validate_syntax(self) -> Tuple[bool, str]:
        """Validate bash script syntax"""
        try:
            result = subprocess.run(
                ["bash", "-n", str(self.script_path)],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                return True, "✅ Script syntax is valid"
            else:
                return False, f"❌ Syntax error: {result.stderr}"
        except Exception as e:
            return False, f"❌ Failed to validate syntax: {str(e)}"

    def check_permissions(self) -> Tuple[bool, str]:
        """Check if script has execute permissions"""
        if self.script_path.exists():
            is_executable = os.access(self.script_path, os.X_OK)
            if is_executable:
                return True, "✅ Script has execute permissions"
            else:
                return False, "⚠️  Script lacks execute permissions (run: chmod +x backup-drive-organizer)"
        else:
            return False, f"❌ Script not found: {self.script_path}"

    def validate_menu_structure(self) -> Tuple[bool, str]:
        """Validate menu structure consistency"""
        try:
            with open(self.script_path, 'r') as f:
                content = f.read()

            issues = []

            # Check for menu options consistency
            menu_options = []
            choice_handlers = []

            # Extract menu display options
            lines = content.split('\n')
            in_menu = False
            for line in lines:
                if 'What would you like to do' in line:
                    in_menu = True
                    continue
                if in_menu and line.strip().startswith('echo -e "${WHITE}'):
                    # Extract option number
                    if '.${NC}' in line:
                        option_num = line.split('.${NC}')[0].split('${WHITE}')[-1]
                        menu_options.append(option_num)
                elif 'Enter your choice' in line:
                    in_menu = False

            # Extract case handlers
            in_case = False
            for line in lines:
                if 'case $choice in' in line:
                    in_case = True
                    continue
                if in_case and line.strip() and ')' in line and not line.strip().startswith('*'):
                    option = line.strip().split(')')[0]
                    if option.isdigit():
                        choice_handlers.append(option)
                elif in_case and 'esac' in line:
                    break

            # Validate consistency
            if set(menu_options) != set(choice_handlers):
                issues.append(f"Menu options {menu_options} don't match case handlers {choice_handlers}")

            # Check for proper choice range in prompts
            max_option = max([int(x) for x in menu_options] + [0])
            if f"1-{max_option}" not in content:
                issues.append(f"Choice range prompt should be '1-{max_option}'")

            if issues:
                return False, "❌ Menu structure issues: " + "; ".join(issues)
            else:
                return True, "✅ Menu structure is consistent"

        except Exception as e:
            return False, f"❌ Failed to validate menu structure: {str(e)}"

    def validate_emoji_definitions(self) -> Tuple[bool, str]:
        """Check if all used emojis are defined"""
        try:
            with open(self.script_path, 'r') as f:
                content = f.read()

            # Find all emoji variable usages
            import re
            emoji_usages = re.findall(r'\$EMOJI_\w+', content)
            emoji_usages = list(set(emoji_usages))  # Remove duplicates

            # Find all emoji definitions
            emoji_definitions = re.findall(r'EMOJI_\w+="[^"]*"', content)
            defined_emojis = [f"${emoji.split('=')[0]}" for emoji in emoji_definitions]

            undefined_emojis = [emoji for emoji in emoji_usages if emoji not in defined_emojis]

            if undefined_emojis:
                return False, f"❌ Undefined emojis: {', '.join(undefined_emojis)}"
            else:
                return True, f"✅ All {len(emoji_usages)} emojis are properly defined"

        except Exception as e:
            return False, f"❌ Failed to validate emojis: {str(e)}"

    def validate_function_patterns(self) -> Tuple[bool, str]:
        """Validate that functions follow standard patterns"""
        try:
            with open(self.script_path, 'r') as f:
                content = f.read()

            # Find all function definitions
            import re
            functions = re.findall(r'(\w+)\(\)\s*{', content)

            issues = []
            required_patterns = {
                'print_section': 'Should have section headers',
                'error_handling': 'Should have return 1 on errors',
                'user_confirmation': 'Should ask for user confirmation on destructive operations'
            }

            # Check specific functions for patterns
            sync_functions = [f for f in functions if 'sync' in f.lower() or 'copy' in f.lower()]

            for func in sync_functions:
                func_content = self._extract_function_content(content, func)
                if func_content:
                    if 'print_section' not in func_content:
                        issues.append(f"Function {func} missing section header")
                    if 'return 1' not in func_content:
                        issues.append(f"Function {func} may lack proper error handling")

            if issues:
                return False, "❌ Function pattern issues: " + "; ".join(issues)
            else:
                return True, f"✅ Function patterns validated for {len(functions)} functions"

        except Exception as e:
            return False, f"❌ Failed to validate function patterns: {str(e)}"

    def _extract_function_content(self, content: str, func_name: str) -> str:
        """Extract content of a specific function"""
        lines = content.split('\n')
        in_function = False
        brace_count = 0
        function_lines = []

        for line in lines:
            if f"{func_name}()" in line:
                in_function = True
                continue

            if in_function:
                function_lines.append(line)
                brace_count += line.count('{') - line.count('}')
                if brace_count < 0:  # Function ended
                    break

        return '\n'.join(function_lines)

    def validate_rsync_standards(self) -> Tuple[bool, str]:
        """Validate rsync usage follows standards"""
        try:
            with open(self.script_path, 'r') as f:
                content = f.read()

            issues = []

            # Check for actual rsync command executions (not comments or assignments)
            import re
            # Look for rsync as a command (not in comments, variables, or strings)
            rsync_calls = re.findall(r'^\s*rsync\s+[^#\n]*', content, re.MULTILINE)

            for call in rsync_calls:
                # Skip if it's a comment or assignment
                if '#' in call.split('rsync')[0] or '=' in call.split('rsync')[0]:
                    continue

                if '--progress' not in call and '$rsync_options' not in call:
                    issues.append(f"rsync call missing --progress: {call.strip()[:50]}...")
                if '--exclude' not in call and 'exclude_options' not in call and '$rsync_options' not in call:
                    issues.append(f"rsync call should exclude system files: {call.strip()[:50]}...")

            if issues:
                return False, "❌ rsync standard issues: " + "; ".join(issues)
            elif rsync_calls:
                return True, f"✅ rsync standards validated for {len(rsync_calls)} actual calls"
            else:
                return True, "✅ No direct rsync calls to validate (using variables is good practice)"

        except Exception as e:
            return False, f"❌ Failed to validate rsync standards: {str(e)}"

    def run_comprehensive_validation(self) -> Dict[str, Tuple[bool, str]]:
        """Run all validation checks"""
        validations = {
            "syntax": self.validate_syntax(),
            "permissions": self.check_permissions(),
            "menu_structure": self.validate_menu_structure(),
            "emoji_definitions": self.validate_emoji_definitions(),
            "function_patterns": self.validate_function_patterns(),
            "rsync_standards": self.validate_rsync_standards()
        }

        self.validation_results = validations
        return validations

    def generate_report(self) -> str:
        """Generate a comprehensive validation report"""
        if not self.validation_results:
            self.run_comprehensive_validation()

        report = ["=" * 80]
        report.append("🔍 BACKUP DRIVE ORGANIZER ENHANCEMENT VALIDATION REPORT")
        report.append("=" * 80)
        report.append("")

        passed = 0
        total = len(self.validation_results)

        for check_name, (success, message) in self.validation_results.items():
            report.append(f"📋 {check_name.replace('_', ' ').title()}:")
            report.append(f"   {message}")
            report.append("")
            if success:
                passed += 1

        report.append("=" * 80)
        report.append(f"📊 SUMMARY: {passed}/{total} checks passed")

        if passed == total:
            report.append("🎉 All validations passed! Enhancement follows proper standards.")
        else:
            report.append("⚠️  Some issues found. Please address them before proceeding.")

        report.append("=" * 80)

        return "\n".join(report)

def main():
    """Main entry point for the skill"""
    if len(sys.argv) > 1:
        script_path = sys.argv[1]
    else:
        script_path = "backup-drive-organizer"

    validator = BackupEnhancementValidator(script_path)

    if len(sys.argv) > 2 and sys.argv[2] == "--json":
        # JSON output for programmatic use
        results = validator.run_comprehensive_validation()
        json_results = {
            check: {"passed": success, "message": message}
            for check, (success, message) in results.items()
        }
        print(json.dumps(json_results, indent=2))
    else:
        # Human-readable report
        report = validator.generate_report()
        print(report)

if __name__ == "__main__":
    main()