# 🆘 Troubleshooting Guide

Common issues and solutions for the Backup Drive Organizer.

## 🔧 Common Issues

### "Read-only file system" Error

**Problem**: Cannot organize files due to read-only file system error.

**Solutions**:
1. **Automatic Fix** (Recommended): The tool automatically detects and fixes this by remounting the drive as read-write
2. **Manual Fix**:
   ```bash
   sudo mount -uw /Volumes/YourDrive
   ```
3. **NTFS Drives**: Install NTFS-3G or use the built-in auto-remount feature

**Prevention**: Use exFAT format for maximum compatibility between macOS and other systems.

---

### Photos Not Organizing by Correct Date

**Problem**: Photos are organized by file modification date instead of when they were actually taken.

**Solution**: Install `exiftool` for accurate EXIF date reading:
```bash
# Install via Homebrew (recommended)
brew install exiftool

# Or install Homebrew first if you don't have it
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install exiftool
```

**Verification**: Run `exiftool --version` to confirm installation.

---

### External Drive Not Detected

**Problem**: Tool doesn't see your external drive.

**Solutions**:
1. **Check Physical Connection**:
   - Ensure drive is properly connected
   - Try a different USB port
   - Check cable integrity

2. **Verify Drive Visibility**:
   - Check if drive appears in Finder
   - Look for drive in Disk Utility
   - Try ejecting and reconnecting

3. **Check Drive Format**:
   - **Supported**: NTFS, exFAT, HFS+, APFS
   - **Not Supported**: Linux-specific formats (ext4, btrfs)

4. **Permission Issues**:
   ```bash
   # Check drive permissions
   ls -la /Volumes/

   # Fix permissions if needed
   sudo chmod 755 /Volumes/YourDrive
   ```

---

### Operation Too Slow

**Problem**: File operations are taking too long.

**Solutions**:
1. **Use Faster Connection**:
   - USB 3.0+ instead of USB 2.0
   - Thunderbolt for maximum speed
   - Avoid USB hubs when possible

2. **System Optimization**:
   - Close other applications accessing the drive
   - Free up system RAM
   - Disable spotlight indexing on external drive:
     ```bash
     sudo mdutil -i off /Volumes/YourDrive
     ```

3. **Process Management**:
   - Organize smaller sections at a time
   - Use the incremental copy feature
   - Run during off-peak hours

---

### Files Not Being Detected as Camera Photos

**Problem**: Camera photos are being categorized as downloaded files.

**Diagnostics**:
1. **Check File Patterns**: Compare your filenames with [supported patterns](../FEATURES.md#device-support)
2. **EXIF Data**: Use `exiftool filename.jpg` to check if camera metadata exists
3. **File Dates**: Verify file creation/modification dates are reasonable

**Solutions**:
1. **Update Tool**: Ensure you're running the latest version
2. **Report New Patterns**: [Submit a device support request](https://github.com/yourrepo/backup-drive-organizer/issues/new?template=device_support.yml) with example filenames
3. **Manual Organization**: Use the copy feature to manually organize unrecognized files

---

### Duplicate Detection Issues

**Problem**: Duplicates not being found or wrong files being marked as duplicates.

**Solutions**:
1. **Size-based Filtering**: Ensure files are actually the same size
2. **Filename Variations**: Check for `IMG_1234.jpg`, `IMG_1234 (1).jpg`, `IMG_1234_copy.jpg` patterns
3. **Different Formats**: HEIC vs JPG versions of the same photo
4. **Manual Review**: Always review the duplicate list before deletion

---

### macOS Version Compatibility

**Problem**: Tool doesn't work on older macOS versions.

**Requirements**:
- **Minimum**: macOS 10.12 (Sierra)
- **Recommended**: macOS 12+ (Monterey or newer)

**Solutions for Older Systems**:
1. **Update macOS**: Recommended for security and compatibility
2. **Legacy Version**: Check releases for older macOS-compatible versions
3. **Alternative Tools**: Consider built-in macOS tools for basic organization

---

### Permission Denied Errors

**Problem**: Getting permission errors during file operations.

**Solutions**:
1. **Grant Full Disk Access**:
   - System Preferences → Security & Privacy → Privacy
   - Select "Full Disk Access" → Add Terminal or backup-drive-organizer

2. **Run with sudo** (if needed):
   ```bash
   sudo backup-drive-organizer
   ```

3. **Fix Ownership**:
   ```bash
   sudo chown -R $(whoami) /Volumes/YourDrive
   ```

---

### Large Collection Performance

**Problem**: Tool is slow with 100K+ files.

**Optimization Tips**:
1. **Increase Available RAM**: Close unnecessary applications
2. **Batch Processing**: Process drive in sections
3. **SSD Benefits**: External SSDs perform much better than HDDs
4. **Patience**: Large collections naturally take time

**Progress Monitoring**:
- Watch the progress bars for realistic time estimates
- Use Activity Monitor to check system resource usage
- Consider running overnight for very large collections

---

### Network Drive Issues

**Problem**: Issues with SMB/AFP mounted drives.

**Solutions**:
1. **Local Processing**: Copy files locally first, then organize
2. **Stable Connection**: Ensure reliable network connection
3. **Mount Options**: Try different mount options:
   ```bash
   sudo mount -t smbfs //server/share /Volumes/NetworkDrive
   ```

---

### HEIC File Support

**Problem**: iPhone HEIC files not being handled properly.

**Solutions**:
1. **macOS Native Support**: macOS 10.13+ has native HEIC support
2. **Conversion**: Consider converting HEIC to JPG if needed
3. **Preview Support**: Ensure Preview.app can open HEIC files

---

## 🔍 Getting Help

### Before Reporting Issues

1. **Update**: Ensure you're running the latest version
2. **Search**: Check existing GitHub issues
3. **Try Solutions**: Work through relevant troubleshooting steps above
4. **Gather Info**: Collect error messages, file examples, system info

### Reporting Issues

Use our [GitHub issue templates](https://github.com/yourrepo/backup-drive-organizer/issues/new/choose):

- **🐛 Bug Report**: For unexpected behavior or errors
- **💡 Feature Request**: For new features or improvements
- **📱 Device Support**: For new phone/camera pattern support

### Community Support

- **💬 Discussions**: [GitHub Discussions](https://github.com/yourrepo/backup-drive-organizer/discussions)
- **📖 Documentation**: [Complete Features Guide](../FEATURES.md)
- **🚀 Quick Start**: [Main README](../README.md)

---

## 📋 Diagnostic Commands

### System Information
```bash
# Check macOS version
sw_vers

# Check available drives
df -h

# Check tool installation
which backup-drive-organizer
backup-drive-organizer --version
```

### Drive Diagnostics
```bash
# Check drive mount status
mount | grep /Volumes

# Check drive permissions
ls -la /Volumes/

# Check drive file system
diskutil info /Volumes/YourDrive
```

### File Analysis
```bash
# Check file EXIF data
exiftool filename.jpg

# Check file creation date
stat filename.jpg

# Count files by pattern
find /Volumes/YourDrive -name "IMG_*.jpg" | wc -l
```