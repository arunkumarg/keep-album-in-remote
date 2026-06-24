# Backup Drive Organizer

A smart organization tool for external backup drives, specifically designed to handle the chaos of iPhone and Android photo/video backups. Perfect for organizing those 2TB backup drives where you've been dumping files for years without proper structure.

## 🎯 The Problem This Solves

We've all been there - you have multiple 2TB external drives filled with:
- iPhone photos from different models (iPhone 4, iPhone 8, iPhone 8+, etc.) with varying naming patterns
- Android photos with long timestamp names
- WhatsApp images and videos scattered everywhere
- Downloaded pictures mixed with genuine camera captures
- Documents, music, and project files in a mess
- No clear organization by date or iPhone model generation

**This tool fixes that chaos** by intelligently organizing your backup drives with minimal effort.

## 🌟 Key Features

### 📸 Smart Media Detection
- **iPhone Camera Files**: Intelligently detects patterns across iPhone generations:
  - iPhone 4/4S/5/5S: `IMG_0001.jpg`, `IMG_0002.jpg` (sequential numbering)
  - iPhone 6/6+/7/7+: `IMG_1234.jpg`, `MOV_5678.mp4` (higher number ranges)
  - iPhone 8/8+/X and newer: `IMG_E1234.jpg`, `PANO_5678.jpg`, Live Photos
  - Portrait Mode: `IMG_1234_PORTRAIT.jpg` (iPhone 7+ and newer)
- **Android Camera Files**: Intelligently detects patterns across Android manufacturers:
  - Samsung Galaxy: `20240101_123456.jpg`, `VID_20240101_123456.mp4`
  - OnePlus: `IMG_20240101_123456.jpg`, `VID_20240101_123456.mp4`
  - Motorola: `IMAG0001.jpg`, `VID_20240101_123456.mp4`
  - Google Pixel: `PXL_20240101_123456789.jpg`, Motion Photos
- **Downloaded Files**: Identifies WhatsApp images, screenshots, saved pictures vs genuine camera captures
- **Date Extraction**: Uses EXIF data for accurate monthly organization, falls back to file dates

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

**Before** (chaotic backup drive with mixed device generations):
```
/Volumes/MyBackup/
├── IMG_0001.jpg              # iPhone 4 era photo
├── IMG_E1234.jpg             # iPhone 8+ photo
├── IMG_5678_PORTRAIT.jpg     # iPhone 7+ portrait
├── PANO_9012.jpg             # iPhone 6+ panorama
├── 20240101_123456.jpg       # Samsung Galaxy photo
├── IMG_20240101_123456.jpg   # OnePlus photo
├── IMAG0001.jpg              # Motorola photo
├── PXL_20240101_123456789.jpg # Google Pixel photo
├── WhatsApp Image 2024-01-15.jpg
├── Screenshot_2024.png       # Downloaded, not camera
├── random_pic.jpg            # Downloaded, not camera
└── ... thousands more files from different devices
```

**After** (organized by actual capture date, not filename pattern):
```
/Volumes/MyBackup/Organized/
├── Camera-Captures/        # Only genuine camera files (iPhone & Android)
│   ├── Photos/
│   │   ├── 2024/01-January/
│   │   │   ├── IMG_0001.jpg              # iPhone 4 photo (by EXIF date)
│   │   │   ├── IMG_E1234.jpg             # iPhone 8+ photo (by EXIF date)
│   │   │   ├── 20240101_123456.jpg       # Samsung Galaxy (by EXIF date)
│   │   │   ├── IMG_20240101_123456.jpg   # OnePlus (by EXIF date)
│   │   │   ├── IMAG0001.jpg              # Motorola (by EXIF date)
│   │   │   └── PXL_20240101_123456789.jpg # Pixel (by EXIF date)
│   │   ├── 2024/02-February/
│   │   │   ├── PANO_9012.jpg             # iPhone 6+ panorama
│   │   │   └── PANO_20240201_123456.jpg  # OnePlus panorama
│   │   └── 2024/03-March/
│   │       ├── IMG_5678_PORTRAIT.jpg     # iPhone 7+ portrait
│   │       └── PRO_20240301_123456.jpg   # Samsung Pro mode
│   └── Videos/
│       └── 2024/01-January/
│           ├── MOV_0001.mp4              # iPhone 4 video
│           ├── MOV_1234.mp4              # iPhone 8+ video
│           ├── VID_20240101_123456.mp4   # Samsung/OnePlus video
│           ├── VIDEO0001.mp4             # Motorola video
│           └── PXL_20240101_123456789.mp4 # Pixel video
├── Downloaded-Files/       # Non-camera files (screenshots, WhatsApp, etc.)
│   ├── Photos/
│   │   ├── 2024/01-January/WhatsApp Image.jpg
│   │   ├── 2024/02-February/Screenshot_2024.png  # Could be from any device
│   │   └── 2024/03-March/random_pic.jpg
│   └── Videos/
│       └── 2024/01-January/downloaded_video.mp4
└── Documents/
    └── 2024/03-March/project_doc.pdf
```

## 🎯 Main Features Explained

### 1. 📸 Organize Media Files
The crown jewel feature - intelligently sorts your photos and videos:

**Smart Detection by iPhone Generation:**
- **iPhone 4/4S Era (2010-2012)**: `IMG_0001.jpg` to `IMG_9999.jpg`, `MOV_0001.mp4`
- **iPhone 5/5S Era (2012-2014)**: `IMG_0001.jpg` with higher sequential ranges
- **iPhone 6/6+ Era (2014-2016)**: `IMG_1234.jpg`, `MOV_5678.mp4`, `PANO_9012.jpg`
- **iPhone 7/7+ Era (2016-2017)**: Added Portrait Mode `IMG_1234_PORTRAIT.jpg`
- **iPhone 8/8+/X+ Era (2017+)**: `IMG_E1234.jpg`, HEIC format, Live Photos pairs
- **Android Patterns by Manufacturer**:
  - **Samsung Galaxy**: `20240101_123456.jpg`, `VID_20240101_123456.mp4`, `SVID_*`
  - **OnePlus**: `IMG_20240101_123456.jpg`, `VID_20240101_123456.mp4`, `MVIMG_*` (Motion)
  - **Motorola**: `IMAG0001.jpg`, `VIDEO0001.mp4`, timestamp-based variants
  - **Google Pixel**: `PXL_20240101_123456789.jpg`, Motion Photos, Night Sight
- **Downloaded/Non-Camera**: `WhatsApp*`, `Screenshot_*`, random filenames without camera patterns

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

### iPhone Files Recognized (by Generation)
- **iPhone 4/4S (2010-2012)**:
  - Photos: `IMG_0001.jpg` to `IMG_9999.jpg` (JPEG only)
  - Videos: `MOV_0001.mp4`, `MOV_0002.mp4`
- **iPhone 5/5S/5C (2012-2014)**:
  - Photos: `IMG_0001.jpg` (improved camera, same naming)
  - Videos: `MOV_0001.mp4` (1080p support)
- **iPhone 6/6+/7/7+ (2014-2017)**:
  - Photos: `IMG_1234.jpg`, `PANO_5678.jpg` (panorama support)
  - Videos: `MOV_1234.mp4`, Portrait videos on 7+
  - Portrait Mode: `IMG_1234_PORTRAIT.jpg` (iPhone 7+ only)
- **iPhone 8/8+/X and newer (2017+)**:
  - Photos: `IMG_E1234.jpg`, `HEIC` files, Live Photos pairs
  - Videos: `MOV_1234.mp4`, 4K support
  - Burst Photos: `BURST_series`, Slo-Mo: `SLO_MO_*`

### Android Files Recognized (by Manufacturer)
- **Samsung Galaxy Series**:
  - Photos: `20240101_123456.jpg`, `20240101_123456_001.jpg` (burst)
  - Videos: `VID_20240101_123456.mp4`, `SVID_*` (slow motion)
  - Screenshots: `Screenshot_20240101_123456.jpg`
  - Pro Mode: `PRO_20240101_123456.jpg`
- **OnePlus Series**:
  - Photos: `IMG_20240101_123456.jpg`, `PANO_20240101_123456.jpg`
  - Videos: `VID_20240101_123456.mp4`
  - Motion Photos: `MVIMG_20240101_123456.jpg`
  - Screenshots: `Screenshot_20240101_123456.png`
- **Motorola Series**:
  - Photos: `IMAG0001.jpg`, `IMAG0002.jpg` (sequential)
  - Videos: `VIDEO0001.mp4`, `VID_20240101_123456.mp4`
  - Screenshots: `Screenshot_20240101-123456.png`
- **Google Pixel Series**:
  - Photos: `PXL_20240101_123456789.jpg` (nanosecond precision)
  - Videos: `PXL_20240101_123456789.mp4`
  - Motion Photos: `PXL_*_MOTION.jpg`
  - Night Sight: `PXL_*_NIGHT.jpg`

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
