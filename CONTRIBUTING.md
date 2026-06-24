# Contributing to Mac File Manager

Thank you for your interest in contributing to Mac File Manager! This document provides guidelines for contributing to the project.

## 🤝 How to Contribute

### Reporting Issues
1. **Search existing issues** first to avoid duplicates
2. **Use the issue templates** when available
3. **Provide detailed information**:
   - macOS version
   - Terminal/shell being used
   - Steps to reproduce
   - Expected vs actual behavior
   - Error messages (if any)

### Suggesting Features
1. **Open a feature request** issue
2. **Describe the use case** and problem it solves
3. **Provide examples** of how it would work
4. **Consider backward compatibility**

### Contributing Code

#### Development Setup
```bash
# Clone the repository
git clone https://github.com/yourusername/mac-file-manager.git
cd mac-file-manager

# Make the script executable
chmod +x mac-file-manager

# Test the script
./mac-file-manager
```

#### Making Changes
1. **Fork the repository**
2. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
4. **Test thoroughly** on different macOS versions if possible
5. **Follow the coding style**:
   - Use 4 spaces for indentation
   - Add comments for complex logic
   - Use meaningful variable names
   - Include error handling

#### Testing Guidelines
- Test on multiple macOS versions when possible
- Test with different drive types (HFS+, APFS, NTFS, exFAT)
- Test edge cases (empty directories, special characters, etc.)
- Verify progress bars work correctly
- Test error conditions and recovery

#### Pull Request Process
1. **Update documentation** if needed
2. **Add tests** for new functionality
3. **Update CHANGELOG.md** with your changes
4. **Submit pull request** with:
   - Clear description of changes
   - Screenshots/demos if UI changes
   - Link to related issues

## 📝 Coding Standards

### Shell Script Best Practices
- Use `#!/bin/bash` shebang
- Quote variables to prevent word splitting
- Use `[[ ]]` instead of `[ ]` for conditions
- Handle errors gracefully with appropriate exit codes
- Use `local` for function variables

### Function Guidelines
```bash
# Good function example
process_files() {
    local source_dir="$1"
    local dest_dir="$2"

    # Validate input
    if [[ ! -d "$source_dir" ]]; then
        echo "Error: Source directory does not exist"
        return 1
    fi

    # Process files...
}
```

### Error Handling
```bash
# Always check command results
if ! cp "$source" "$dest"; then
    echo "Error: Failed to copy file"
    return 1
fi

# Use appropriate exit codes
exit 0  # Success
exit 1  # General error
exit 2  # Misuse of shell builtin
```

## 🎯 Areas for Contribution

### High Priority
- [ ] Add unit tests
- [ ] Support for more file types in photo organization
- [ ] Cloud storage integration
- [ ] Performance optimizations for large directories

### Medium Priority
- [ ] Configuration file support
- [ ] Scheduled operations
- [ ] File tagging system
- [ ] Advanced file search

### Low Priority
- [ ] GUI version
- [ ] Plugin system
- [ ] Integration with other tools

## 🔍 Code Review Process

### What We Look For
- **Functionality**: Does it work as intended?
- **Safety**: Are destructive operations properly protected?
- **Performance**: Is it efficient for large file operations?
- **Usability**: Is the interface intuitive?
- **Compatibility**: Works across macOS versions?

### Review Timeline
- Initial response: 1-3 days
- Full review: 5-10 days for complex changes
- Simple fixes: Usually merged within 24-48 hours

## 🏷️ Issue Labels

- `bug`: Something isn't working
- `enhancement`: New feature or request
- `good first issue`: Good for newcomers
- `help wanted`: Extra attention is needed
- `question`: Further information is requested
- `wontfix`: This will not be worked on

## 🙏 Recognition

Contributors will be:
- Listed in the README
- Mentioned in release notes
- Given credit in commit messages

## 📞 Getting Help

- **GitHub Issues**: For bugs and feature requests
- **Discussions**: For questions and general discussion
- **Email**: For sensitive issues

Thank you for helping make Mac File Manager better! 🚀