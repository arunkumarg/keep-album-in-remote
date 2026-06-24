# Backup Drive Organizer

A smart organization tool for external backup drives, specifically designed to handle the chaos of iPhone and Android photo/video backups. Perfect for organizing those 2TB backup drives where you've been dumping files for years without proper structure.

## 🎯 The Problem This Solves

We've all been there - you have multiple 2TB external drives filled with:
- iPhone backups with random IMG_1234.jpg files
- Android photos with long timestamp names
- WhatsApp images and videos scattered everywhere
- Downloaded pictures mixed with camera captures
- Documents, music, and project files in a mess
- No clear organization by date or type

**This tool fixes that chaos** by intelligently organizing your backup drives with minimal effort.

## 🌟 Key Features

### 📸 Smart Media Detection
- **iPhone Camera Files**: Detects `IMG_*.jpg`, `MOV_*.mp4`, `PANO_*.jpg`, etc.
- **Android Camera Files**: Recognizes `IMG_20240101_*.jpg`, `VID_*.mp4`, `MVIMG_*.jpg`
- **Downloaded Files**: Identifies WhatsApp images, screenshots, saved pictures
- **Date Extraction**: Uses EXIF data when available, falls back to file dates

### 🗂️ Intelligent Organization
- Creates clean **Year/Month** folder structure (`2024/03-March/`)
- Separates **Camera Captures** from **Downloaded Files**
- Handles **Photos**, **Videos**, and **Documents** separately
- Automatic **duplicate detection** and handling

### 💾 External Drive Management
- **Auto-detection** of connected external drives
- **Read-only drive fixes** (automatically remounts NTFS/exFAT)
- **Progress tracking** for large operations (perfect for 2TB+ drives)
- **Space checking** before operations

### 🎨 Beautiful Interface
- **Colorful terminal UI** with progress bars
- **Real-time status** updates during operations
- **Clear error messages** and warnings
- **Emoji indicators** for better visual feedback

## 📦 Installation

### Quick Install
```bash
# Download and install
curl -O https://raw.githubusercontent.com/yourrepo/backup-drive-organizer/main/install.sh
chmod +x install.sh
./install.sh
```

### Manual Install
1. Download `backup-drive-organizer`
2. Make executable: `chmod +x backup-drive-organizer`
3. Move to PATH: `sudo mv backup-drive-organizer /usr/local/bin/`

## 🚀 Usage

Simply connect your external drive and run:
```bash
backup-drive-organizer
```

### Example Organization Structure

**Before** (chaotic backup drive):
```
/Volumes/MyBackup/
├── IMG_1234.jpg
├── WhatsApp Image 2024-01-15.jpg
├── VID_20240101_123456.mp4
├── random_downloaded_pic.jpg
├── Screenshot_2024.png
└── ... thousands more files
```

**After** (organized structure):
```
/Volumes/MyBackup/Organized/
├── Camera-Captures/
│   ├── Photos/
│   │   ├── 2024/01-January/IMG_1234.jpg
│   │   └── 2024/03-March/PANO_5678.jpg
│   └── Videos/
│       └── 2024/01-January/MOV_9012.mp4
├── Downloaded-Files/
│   ├── Photos/
│   │   ├── 2024/01-January/WhatsApp Image.jpg
│   │   └── 2024/02-February/Screenshot_2024.png
│   └── Videos/
│       └── 2024/01-January/downloaded_video.mp4
└── Documents/
    └── 2024/03-March/project_doc.pdf
```

## 🎯 Main Features Explained

### 1. 📸 Organize Media Files
The crown jewel feature - intelligently sorts your photos and videos:

**Smart Detection:**
- **iPhone Patterns**: `IMG_1234.*`, `MOV_5678.*`, `PANO_9012.*`
- **Android Patterns**: `IMG_20240101_123456.*`, `VID_*`, `MVIMG_*`
- **Downloaded Patterns**: `WhatsApp*`, `Screenshot_*`, random names

**Organization Logic:**
- Uses **EXIF date** from photos when available
- Falls back to **file modification date**
- Creates **Year/Month** folders with readable names
- Separates camera captures from downloads automatically

### 2. 📋 Copy Files Between Drives
Perfect for backup operations:
- Local ↔ External Drive transfers
- External Drive ↔ External Drive copying
- **Real-time progress bars** with speed/ETA
- **Space checking** before operations
- **Incremental copying** (only changed files)

### 3. 🗑️ Remove Duplicates
Free up precious space:
- **Size-based detection** for fast scanning
- **Safe deletion** with confirmation prompts
- **Progress tracking** for large operations
- **Detailed reporting** of space saved

### 4. ℹ️ System Information
Monitor your backup setup:
- **All connected drives** with space usage
- **External drive status** and health
- **Tool availability** (exiftool, rsync)
- **System specifications**

## 📱 Device Support

### iPhone Files Recognized
- **Photos**: `IMG_1234.jpg`, `HEIC` files, `Live Photos`
- **Videos**: `MOV_5678.mp4`, `Portrait videos`
- **Panoramas**: `PANO_9012.jpg`
- **Burst Photos**: `BURST_series`

### Android Files Recognized
- **Photos**: `IMG_20240101_123456.jpg`, `DCIM_*`
- **Videos**: `VID_20240101_123456.mp4`
- **Motion Photos**: `MVIMG_*`
- **Screenshots**: `Screenshot_*`, `Screenrecord_*`

### Downloaded/WhatsApp Files
- **WhatsApp**: `WhatsApp Image/Video *`
- **Status**: `status-*` files
- **Received**: `received_*` files
- **Random Downloads**: Detects non-camera patterns

## ⚙️ Requirements

### System Requirements
- **macOS 10.12+** (optimized for Apple Silicon and Intel Macs)
- **External drive** (USB, Thunderbolt, etc.)
- **Terminal access**

### Dependencies
**Required:**
- `rsync` (pre-installed on macOS)
- `find` (pre-installed on macOS)

**Optional but Recommended:**
- `exiftool` - For accurate photo date extraction
  ```bash
  brew install exiftool
  ```

## 🔧 Advanced Features

### External Drive Fixes
The tool automatically handles common external drive issues:
- **NTFS Read-only**: Auto-remounts as read-write
- **Permission Issues**: Uses sudo when needed
- **Mount Problems**: Detects and fixes mount issues

### Smart Date Detection
1. **EXIF DateTimeOriginal** (most accurate)
2. **File modification date** (fallback)
3. **Current date** (last resort)

### Duplicate Handling
- **Size-based pre-filtering** for performance
- **Filename variations** (`file.jpg`, `file_1.jpg`, etc.)
- **Safe deletion** with user confirmation
- **Detailed progress** for large scans

## 🛡️ Safety Features

### Data Protection
- **Copy operations** preserve originals
- **Multiple confirmations** for destructive operations
- **Progress tracking** shows real-time status
- **Error handling** continues operation when possible

### Drive Safety
- **Automatic backups** before major operations
- **Space verification** before copying
- **Read-only detection** and fixes
- **Mount status** monitoring

## 📊 Performance

### Optimized for Large Drives
- **Efficient file scanning** using native Unix tools
- **Batch operations** for better performance
- **Progress indicators** for operations taking >30 seconds
- **Memory efficient** for 2TB+ drives

### Tested With
- **2TB+ External HDDs** (USB 3.0/3.1)
- **4TB External SSDs** (Thunderbolt)
- **Multiple drive types**: NTFS, exFAT, HFS+, APFS
- **Mixed file collections**: 100K+ photos/videos

## 🤝 Contributing

Perfect for contributing if you:
- Have messy backup drives that need organization
- Work with iPhone/Android file management
- Understand macOS external drive challenges
- Want to improve backup workflows

### Development Setup
```bash
git clone https://github.com/yourrepo/backup-drive-organizer.git
cd backup-drive-organizer
chmod +x backup-drive-organizer
./backup-drive-organizer
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

## 🆘 Common Issues & Solutions

### "Read-only file system" Error
**Solution**: The tool automatically detects and fixes this by remounting the drive as read-write.

### Photos Not Organizing by Correct Date
**Solution**: Install `exiftool` for accurate EXIF date reading:
```bash
brew install exiftool
```

### External Drive Not Detected
**Solutions**:
1. Ensure drive is properly connected
2. Check if drive appears in Finder
3. Try reconnecting the drive
4. Check drive format (NTFS/exFAT/HFS+)

### Operation Too Slow
**Solutions**:
- Use USB 3.0+ connection for better speed
- Close other applications accessing the drive
- Consider organizing smaller sections at a time

## 📄 License

MIT License - Free for personal and commercial use. See [LICENSE](LICENSE) file for details.

## 🙏 Perfect For

- **Photography Enthusiasts** with years of unorganized photos
- **iPhone/Android Users** with messy backup drives
- **Content Creators** managing large media collections
- **Anyone** tired of chaotic external drive organization
- **Families** sharing backup drives across multiple devices

---

**Transform your chaotic backup drives into beautifully organized archives! 📸✨**

*Built specifically for the real-world problem of messy iPhone and Android backups on external drives.*
