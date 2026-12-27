# 🌟 Complete Feature Documentation

Detailed documentation of all features in the Backup Drive Organizer.

## 📸 Smart Media Detection & Organization

The core feature that intelligently sorts your photos and videos across different device generations.

### iPhone Pattern Recognition (by Generation)

#### iPhone 4/4S Era (2010-2012)
- **Photos**: `IMG_0001.jpg` to `IMG_9999.jpg` (sequential numbering, JPEG only)
- **Videos**: `MOV_0001.mp4`, `MOV_0002.mp4` (720p support)
- **Characteristics**: Simple sequential naming, no advanced features

#### iPhone 5/5S/5C Era (2012-2014)
- **Photos**: `IMG_0001.jpg` (improved camera quality, same naming convention)
- **Videos**: `MOV_0001.mp4` (1080p support introduced)
- **Characteristics**: Better image quality, maintained sequential naming

#### iPhone 6/6+/7/7+ Era (2014-2017)
- **Photos**: `IMG_1234.jpg` (higher number ranges)
- **Panoramas**: `PANO_5678.jpg` (panorama mode introduced)
- **Videos**: `MOV_1234.mp4` (improved stabilization)
- **Portrait Mode**: `IMG_1234_PORTRAIT.jpg` (iPhone 7+ exclusive)
- **Characteristics**: Enhanced camera features, dual camera on Plus models

#### iPhone 8/8+/X and Newer (2017+)
- **Photos**: `IMG_E1234.jpg` (enhanced processing indicator)
- **HEIC Format**: High Efficiency Image Container support
- **Live Photos**: Paired photo/video files
- **Videos**: `MOV_1234.mp4` (4K support, improved codecs)
- **Special Modes**: `BURST_series`, Slo-Mo: `SLO_MO_*`
- **Characteristics**: Advanced computational photography

### Android Pattern Recognition (by Manufacturer)

#### Samsung Galaxy Series
- **Standard Photos**: `20240101_123456.jpg` (timestamp-based naming)
- **Burst Photos**: `20240101_123456_001.jpg`, `20240101_123456_002.jpg`
- **Videos**: `VID_20240101_123456.mp4`
- **Slow Motion**: `SVID_*` files
- **Pro Mode**: `PRO_20240101_123456.jpg`
- **Screenshots**: `Screenshot_20240101_123456.jpg`
- **Characteristics**: Timestamp precision, extensive Pro mode features

#### OnePlus Series
- **Photos**: `IMG_20240101_123456.jpg`
- **Panoramas**: `PANO_20240101_123456.jpg`
- **Videos**: `VID_20240101_123456.mp4`
- **Motion Photos**: `MVIMG_20240101_123456.jpg` (similar to Live Photos)
- **Screenshots**: `Screenshot_20240101_123456.png`
- **Characteristics**: Clean interface, motion photo support

#### Motorola Series
- **Photos**: `IMAG0001.jpg`, `IMAG0002.jpg` (sequential numbering)
- **Videos**: `VIDEO0001.mp4`, `VID_20240101_123456.mp4` (mixed naming)
- **Screenshots**: `Screenshot_20240101-123456.png` (hyphen separator)
- **Characteristics**: Simple sequential system with some timestamp variants

#### Google Pixel Series
- **Photos**: `PXL_20240101_123456789.jpg` (nanosecond precision timestamps)
- **Videos**: `PXL_20240101_123456789.mp4`
- **Motion Photos**: `PXL_*_MOTION.jpg`
- **Night Sight**: `PXL_*_NIGHT.jpg`
- **Portrait**: `PXL_*_PORTRAIT.jpg`
- **Characteristics**: Highest timestamp precision, advanced AI features

### Smart Detection Logic

#### Genuine Camera File Identification
1. **Pattern Matching**: Recognizes manufacturer-specific naming conventions
2. **EXIF Analysis**: Validates camera metadata presence
3. **File Structure**: Checks for camera-specific file attributes
4. **Context Clues**: Considers file creation patterns and timestamps

#### Downloaded/Non-Camera File Detection
- **WhatsApp Media**: `WhatsApp Image/Video *`, `status-*` files
- **Screenshots**: `Screenshot_*`, `Screen_*`, `Screenrecord_*`
- **Social Media**: Random filenames without camera patterns
- **Browser Downloads**: Files with download-specific naming
- **Received Files**: `received_*`, `shared_*` patterns

### Date Extraction Hierarchy
1. **EXIF DateTimeOriginal** (most accurate - when photo was actually taken)
2. **EXIF DateTime** (secondary - when file was processed)
3. **File Modification Date** (fallback)
4. **File Creation Date** (last resort)
5. **Current Date** (absolute fallback if all else fails)

### Organization Structure
```
/Volumes/Drive/Organized/
├── Camera-Captures/           # Only genuine camera files
│   ├── Photos/
│   │   ├── 2024/
│   │   │   ├── 01-January/
│   │   │   ├── 02-February/
│   │   │   └── ...
│   │   └── 2023/...
│   └── Videos/
│       └── 2024/01-January/...
├── Downloaded-Files/          # Screenshots, WhatsApp, etc.
│   ├── Photos/
│   │   └── 2024/01-January/...
│   └── Videos/
│       └── 2024/01-January/...
└── Documents/                 # Non-media files
    └── 2024/01-January/...
```

## 📋 File Copy Operations

### Copy Between Drives
- **Local to External**: Backup from Mac to external drive
- **External to External**: Transfer between backup drives
- **External to Local**: Restore from backup drive

### Copy Features
- **Real-time Progress**: Speed, ETA, files processed
- **Incremental Copying**: Only copies changed/new files
- **Space Verification**: Checks available space before starting
- **Resume Support**: Can resume interrupted operations
- **Batch Processing**: Handles large file collections efficiently

### Copy Safety
- **Verification**: Compares file sizes and checksums
- **Error Handling**: Continues on individual file errors
- **Logging**: Detailed logs of all operations
- **Rollback**: Can undo operations if needed

## 🗑️ Duplicate Removal

### Detection Methods
1. **Size-based Pre-filtering**: Quick elimination of different-sized files
2. **Filename Similarity**: Detects `file.jpg`, `file_1.jpg`, `file (1).jpg` variations
3. **Content Hashing**: MD5/SHA verification for identical content
4. **EXIF Comparison**: Matches photos taken at exact same time

### Duplicate Categories
- **Exact Duplicates**: Identical file content
- **Filename Variations**: Same content, different names
- **Burst Photo Duplicates**: Multiple shots from burst mode
- **Format Duplicates**: Same image in different formats (JPG/HEIC)

### Safe Deletion Process
1. **Analysis Phase**: Scans and identifies duplicates
2. **Preview Phase**: Shows what will be deleted
3. **User Confirmation**: Multiple confirmation prompts
4. **Deletion Phase**: Removes files with progress tracking
5. **Report Phase**: Summary of space saved

## ℹ️ System Information

### Drive Information
- **All Connected Drives**: Internal and external
- **Space Usage**: Used, available, total capacity
- **Drive Health**: SMART status where available
- **Mount Status**: Read-only, read-write, unmounted
- **File System**: NTFS, exFAT, HFS+, APFS

### Tool Availability
- **Required Tools**: rsync, find (pre-installed on macOS)
- **Optional Tools**: exiftool status and installation guide
- **System Dependencies**: macOS version compatibility
- **Performance Tools**: Available optimization utilities

### System Specifications
- **macOS Version**: Compatibility information
- **Hardware**: Apple Silicon vs Intel Mac detection
- **Memory**: Available RAM for large operations
- **CPU**: Core count for parallel processing

## 💾 External Drive Management

### Auto-Detection
- **USB Drives**: USB 2.0, 3.0, 3.1, USB-C
- **Thunderbolt**: All Thunderbolt generations
- **Network Drives**: SMB, AFP mounted drives
- **Virtual Drives**: Disk images, encrypted volumes

### Read-Only Drive Fixes
- **NTFS Auto-Remount**: Automatically remounts NTFS as read-write
- **Permission Fixes**: Repairs common permission issues
- **Ownership Correction**: Fixes ownership problems
- **Mount Options**: Optimizes mount parameters

### Drive Optimization
- **Cache Settings**: Optimizes caching for large transfers
- **Buffer Sizes**: Adjusts buffer sizes for performance
- **Parallel Operations**: Multi-threaded file operations
- **Progress Tracking**: Real-time operation monitoring

## 🎨 User Interface Features

### Terminal UI
- **Colorful Output**: Color-coded status messages
- **Progress Bars**: Real-time progress visualization
- **Emoji Indicators**: Visual feedback for different operations
- **Clear Messaging**: Understandable error messages and warnings

### Progress Tracking
- **File Count Progress**: Files processed vs total
- **Size Progress**: Bytes transferred vs total
- **Speed Metrics**: Current transfer speed
- **Time Estimates**: ETA for completion

### Status Updates
- **Real-time Updates**: Live status during operations
- **Error Reporting**: Clear error descriptions
- **Success Confirmation**: Operation completion confirmation
- **Summary Reports**: Detailed operation summaries

## 🛡️ Safety & Recovery Features

### Data Protection
- **Copy-Only Operations**: Never modifies original files during organization
- **Verification**: Confirms successful operations
- **Backup Creation**: Optional backups before major changes
- **Rollback Support**: Can undo organization operations

### Error Handling
- **Graceful Degradation**: Continues operation when possible
- **Error Logging**: Detailed error logs for troubleshooting
- **Recovery Options**: Suggests solutions for common problems
- **Safe Mode**: Conservative operation mode for sensitive data

### Performance Optimization
- **Memory Management**: Efficient handling of large file collections
- **Batch Processing**: Optimized for 2TB+ drives
- **Parallel Processing**: Multi-core utilization
- **Cache Optimization**: Smart caching for repeated operations

## 📊 Performance Specifications

### Tested Configurations
- **Drive Sizes**: Successfully tested with 2TB-8TB drives
- **File Counts**: Handles 100K+ files efficiently
- **File Types**: Supports all common media formats
- **Mixed Collections**: Photos, videos, documents together

### Performance Metrics
- **Large Drives**: Optimized for 2TB+ external drives
- **Transfer Speeds**: Maximizes USB 3.0/Thunderbolt bandwidth
- **Memory Usage**: Memory-efficient for large collections
- **CPU Usage**: Balanced CPU utilization

### Compatibility
- **macOS Versions**: 10.12 (Sierra) through latest
- **Hardware**: Apple Silicon and Intel Mac support
- **File Systems**: NTFS, exFAT, HFS+, APFS
- **Drive Types**: HDD, SSD, hybrid drives