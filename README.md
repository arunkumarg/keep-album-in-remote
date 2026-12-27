# KeepAlbumInRemote

**Keep your memories. Clean your album. Store it remotely.**

1. **Clean:** find duplicates, blurry shots and junk.
2. **Keep:** choose the best memories, sorted by person and year.
3. **Remote:** store a private copy in your own AWS account, or have the author host it.

![The photo library: a menu on the left, photos by month, stars and Don't want buttons](docs/screenshots/library.jpg)

## See it

| | |
|---|---|
| **Albums** by person and year<br>![Albums page with cover photos](docs/screenshots/albums.jpg) | **Neighbour duplicates**: near-identical shots, best one suggested<br>![Groups of similar photos marked Keep or Drop](docs/screenshots/duplicates.jpg) |
| **Compare** side by side before you choose<br>![A sharp photo beside a blurred copy](docs/screenshots/compare.jpg) | **Full-screen view** with stars, Favourite and Don't want<br>![One photo open full screen](docs/screenshots/photo.jpg) |
| **Summary** of what was cleaned out<br>![Table of removed files by reason](docs/screenshots/summary.jpg) | **Activity**: progress of background jobs<br>![Progress bars for the S3 backup and photo checks](docs/screenshots/activity.jpg) |

Shown with a [demo library](docs/screenshots/README.md). The stars and duplicate groups are real results; the cleaned-out and backup numbers are made up. [Try it yourself on sample pictures](app/README.md#try-it-on-sample-pictures).

## Get started

**[Read the user guide](docs/USER-GUIDE.md)** for step-by-step setup. You need a Mac and a drive or folder with your photos.

### Choose a remote location

The tool is free. Keeping a remote copy is optional, and you choose where:

| | Your own AWS account | Hosted by the author |
|---|---|---|
| **Set up by** | You | The author |
| **You pay** | Amazon's price, straight to Amazon | 3 times Amazon's price, for what you store, upload and download |
| **Next step** | [Follow the guide](docs/USER-GUIDE.md#set-up-your-own-aws-account) | [Read the details and prices](docs/HOSTING.md) |

**Questions or help:** [arun.swer@gmail.com](mailto:arun.swer@gmail.com)

The new app is in [`app/`](app): a private photo library that runs on your Mac and opens in Chrome. Start with its [README](app/README.md).

The original shell script, Backup Drive Organizer, is still here and described below.

---

# Backup Drive Organizer v1.0.1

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

## Installation

```bash
# Download and make executable
curl -O https://raw.githubusercontent.com/username/backup-drive-organizer/main/backup-drive-organizer
chmod +x backup-drive-organizer

# Or use the installer
./install.sh
```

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

See [CHANGELOG.md](CHANGELOG.md) for detailed version history.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes following the enhancement sequence guide
4. Run validation: `./.claude/skills/backup-enhancement-skill.sh validate`
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

---
*Generated automatically by backup-automator v1.0.1 on 2026-06-24*
