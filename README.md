# Backup Drive Organizer

A smart organization tool for external backup drives, specifically designed to handle the chaos of iPhone and Android photo/video backups. Perfect for organizing those 2TB backup drives where you've been dumping files for years without proper structure.

## 🎯 Quick Overview

Transform your chaotic backup drives filled with:
- iPhone photos from different models (iPhone 4 → iPhone 15+) with varying naming patterns
- Android photos from Samsung, OnePlus, Motorola, Google Pixel devices
- WhatsApp images and videos scattered everywhere
- Downloaded pictures mixed with genuine camera captures

Into beautifully organized **Year/Month** folders with genuine camera captures separated from downloads.

## 📦 Quick Install & Run

```bash
# Download and install
curl -O https://raw.githubusercontent.com/yourrepo/backup-drive-organizer/main/install.sh
chmod +x install.sh && ./install.sh

# Connect your external drive and run
backup-drive-organizer
```

## ✨ What It Does

- **🔍 Smart Detection**: Identifies genuine camera photos vs downloads across iPhone generations and Android manufacturers
- **📅 Monthly Organization**: Uses EXIF data to organize by actual capture date (not filename patterns)
- **📱 Multi-Device Support**: iPhone 4 through latest, Samsung Galaxy, OnePlus, Motorola, Google Pixel
- **🛡️ Safe Operations**: Copy-based with progress tracking and duplicate detection
- **💾 External Drive Optimized**: Auto-fixes read-only drives, handles 2TB+ collections

## 📂 Before → After

**Before**: Chaotic mix of files from different devices
```
/Volumes/MyBackup/
├── IMG_0001.jpg              # iPhone 4 photo
├── IMG_E1234.jpg             # iPhone 8+ photo
├── 20240101_123456.jpg       # Samsung Galaxy
├── PXL_20240101_123456789.jpg # Google Pixel
├── WhatsApp Image.jpg        # Downloaded
├── Screenshot_2024.png       # Not camera
└── ... thousands more files
```

**After**: Organized by actual capture date
```
/Volumes/MyBackup/Organized/
├── Camera-Captures/
│   ├── Photos/2024/01-January/
│   │   ├── IMG_0001.jpg       # iPhone 4 (by EXIF date)
│   │   ├── IMG_E1234.jpg      # iPhone 8+ (by EXIF date)
│   │   ├── 20240101_123456.jpg # Samsung (by EXIF date)
│   │   └── PXL_*.jpg          # Pixel (by EXIF date)
│   └── Videos/2024/01-January/...
├── Downloaded-Files/
│   └── Photos/2024/01-January/
│       ├── WhatsApp Image.jpg
│       └── Screenshot_2024.png
└── Documents/...
```

## 🚀 Core Features

1. **📸 Organize Media Files** - The main feature: intelligent photo/video organization
2. **📋 Copy Files Between Drives** - Backup operations with progress tracking
3. **🗑️ Remove Duplicates** - Free up space safely
4. **ℹ️ System Information** - Monitor drives and tool availability

## 📖 Documentation

- **[📋 Detailed Features](FEATURES.md)** - Complete feature documentation
- **[🔧 Installation Guide](docs/INSTALLATION.md)** - Platform-specific setup instructions
- **[🆘 Troubleshooting](docs/TROUBLESHOOTING.md)** - Common issues and solutions
- **[🤝 Contributing](CONTRIBUTING.md)** - Development setup and guidelines

## 📱 Device Support

### iPhone (by Generation)
- **iPhone 4/4S**: `IMG_0001.jpg`, `MOV_0001.mp4`
- **iPhone 6/7**: `IMG_1234.jpg`, `PANO_5678.jpg`, Portrait Mode
- **iPhone 8+**: `IMG_E1234.jpg`, HEIC, Live Photos

### Android (by Manufacturer)
- **Samsung**: `20240101_123456.jpg`, Pro Mode photos
- **OnePlus**: `IMG_20240101_123456.jpg`, Motion Photos
- **Motorola**: `IMAG0001.jpg` (sequential)
- **Google Pixel**: `PXL_20240101_123456789.jpg`, Night Sight

## 💻 Requirements

- **macOS 10.12+** (Apple Silicon & Intel supported)
- **External drive** (USB, Thunderbolt)
- **Optional**: `exiftool` for accurate date extraction (`brew install exiftool`)

## 🆘 Need Help?

- **🐛 Found a bug?** → [Report an Issue](https://github.com/yourrepo/backup-drive-organizer/issues/new/choose)
- **💡 Feature request?** → [Suggest a Feature](https://github.com/yourrepo/backup-drive-organizer/issues/new/choose)
- **❓ Questions?** → [Discussions](https://github.com/yourrepo/backup-drive-organizer/discussions)

## 📄 License

MIT License - Free for personal and commercial use.

---

**Perfect for**: Photography enthusiasts • iPhone/Android users • Content creators • Families with shared backup drives

**⚡ Transform your chaotic backup drives into beautifully organized archives in minutes!**