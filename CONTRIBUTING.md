# 🤝 Contributing to Backup Drive Organizer

Thank you for your interest in contributing to Backup Drive Organizer! This project is perfect for contributors who have messy backup drives and understand the pain of manual photo organization.

## 🎯 How You Can Help

### 🐛 Bug Reports & Testing
- Test with your own backup drives and report issues using our [bug report template](https://github.com/yourrepo/backup-drive-organizer/issues/new?template=bug_report.yml)
- Verify fixes work with different file patterns
- Test on different macOS versions and hardware

### 📱 Device Support
- Submit new phone/camera file patterns using our [device support template](https://github.com/yourrepo/backup-drive-organizer/issues/new?template=device_support.yml)
- Test pattern detection with your devices (iPhone, Samsung, OnePlus, Motorola, etc.)
- Help identify misclassified files

### 💡 Feature Contributions
- Use our [feature request template](https://github.com/yourrepo/backup-drive-organizer/issues/new?template=feature_request.yml)
- Improve organization algorithms
- Add new file type support
- Enhance user interface
- Performance optimizations

### Contributing Code

#### Development Setup
```bash
# Clone the repository
git clone https://github.com/yourusername/backup-drive-organizer.git
cd backup-drive-organizer

# Make the script executable
chmod +x backup-drive-organizer

# Test the script (use a small external drive first!)
./backup-drive-organizer --version
./backup-drive-organizer
```

#### Prerequisites
- **macOS 10.12+** for testing
- **External drive** with test files
- **Basic shell scripting** knowledge helpful
- **ExifTool** installed: `brew install exiftool`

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
- **Always test with real files** from your devices (iPhone, Android)
- **Start with small file sets** (< 100 files) before testing large collections
- Test with different drive types (HFS+, APFS, NTFS, exFAT)
- **Test device pattern detection**: iPhone 4 vs iPhone 8+ vs latest models
- **Test Android manufacturers**: Samsung Galaxy, OnePlus, Motorola, Google Pixel
- **Verify photo date organization**: EXIF dates vs file modification dates
- **Test edge cases**: files with spaces, special characters, very old/new files
- **Ensure safety**: original files never modified during organization
- Test error conditions: read-only drives, permission issues, full disks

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

## 📱 Device Support Contributions

### Adding New Device Patterns

**Research Phase:**
1. Collect 20+ sample filenames from the device
2. Note the camera app version and settings used
3. Identify special modes (night, portrait, panorama)
4. Check EXIF data patterns with `exiftool filename.jpg`
5. Test current tool behavior with these files

**Implementation Phase:**
1. Add patterns to device detection logic
2. Update FEATURES.md documentation
3. Add to README device support list
4. Test with real files from that device

**Example File Patterns to Look For:**
```bash
# iPhone patterns by generation
IMG_0001.jpg          # iPhone 4-5 era
IMG_1234.jpg          # iPhone 6-7 era
IMG_E1234.jpg         # iPhone 8+ era
IMG_1234_PORTRAIT.jpg # Portrait mode

# Android patterns by manufacturer
20240101_123456.jpg           # Samsung Galaxy
IMG_20240101_123456.jpg       # OnePlus
IMAG0001.jpg                  # Motorola
PXL_20240101_123456789.jpg    # Google Pixel
```

## 🎯 Priority Areas for Contribution

### High Priority
- [ ] New device pattern support (latest phones)
- [ ] Performance optimizations for 2TB+ drives
- [ ] Better duplicate detection algorithms
- [ ] Enhanced error handling and recovery

### Medium Priority
- [ ] Additional file format support (RAW, newer video formats)
- [ ] Configuration file support
- [ ] Progress reporting improvements
- [ ] Cross-platform compatibility planning

### Low Priority
- [ ] GUI version consideration
- [ ] Cloud storage integration
- [ ] Automated testing framework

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

- **bug**: Something isn't working correctly
- **enhancement**: New feature or improvement request
- **device-support**: New device file patterns needed
- **documentation**: Documentation improvements
- **performance**: Speed/efficiency improvements
- **good-first-issue**: Great for new contributors
- **help-wanted**: Community help needed
- **needs-testing**: Requires testing with real files

## 🙏 Recognition

Contributors will be:
- Listed in the README
- Mentioned in release notes
- Given credit in commit messages

## 📞 Getting Help

- **GitHub Issues**: For bugs and feature requests
- **Discussions**: For questions and general discussion
- **Email**: For sensitive issues

**Thank you for helping make backup drive organization easier for everyone! 🙏**

*Every contribution, from bug reports to new device support, helps build a tool that saves time and reduces frustration for users dealing with chaotic backup drives.*