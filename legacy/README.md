# Backup Drive Organizer (retired)

**This script is no longer updated.** Use [KeepAlbumInRemote](../README.md) instead. It was never formally released, so ignore its version numbers. The installer's download address doesn't work; run the script directly.

Smart organization tool for external backup drives, specifically designed for iPhone/Android backup management.

## Features

- Organize iPhone/Android photos and videos by date
- Sync S3 to local
- Progress tracking for large file operations
- Sync external to local
- Smart file type detection and categorization
- Organize media files
- Duplicate detection and handling
- Copy files between drives
- Separate camera captures from downloaded/WhatsApp files
- System information
- Handle 2TB+ external drives efficiently
- Remove duplicate files

## Usage

```bash
./backup-drive-organizer
```

The tool provides an interactive menu with the following options:

1. Organize iPhone/Android photos and videos by date
2. Sync S3 to local
3. Progress tracking for large file operations
4. Sync external to local
5. Smart file type detection and categorization
6. Organize media files
7. Duplicate detection and handling
8. Copy files between drives
9. Separate camera captures from downloaded/WhatsApp files
10. System information
11. Handle 2TB+ external drives efficiently
12. Remove duplicate files

## Requirements

- macOS system
- rsync (usually pre-installed)
- exiftool (optional, for better date detection): `brew install exiftool`

## File Organization Patterns

### iPhone Camera Files
- IMG_1234.jpg, MOV_5678.mp4
- PANO_9012.jpg, BURST*.*
- Live*.*, Portrait*.*

### Android Camera Files
- IMG_20240101_123456.jpg
- VID_20240101_123456.mp4
- MVIMG_*.*, Screenshot_*.*

### Downloaded/WhatsApp Files
- WhatsApp Image/Video patterns
- Random filenames from downloads
- Files with irregular naming patterns

## Version History

None was kept. The script's last number was 1.0.1.

## License

MIT License - see [LICENSE](../LICENSE).
