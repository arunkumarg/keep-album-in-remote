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
| **You pay** | Amazon's price, straight to Amazon | The author's prices, for what you store, upload and download |
| **Next step** | [Follow the guide](docs/USER-GUIDE.md#set-up-your-own-aws-account) | [Read the details and prices](docs/HOSTING.md) |

**Questions or help:** [arun.swer@gmail.com](mailto:arun.swer@gmail.com)

## What's in this repo

| Folder | What it is |
|---|---|
| [`app/`](app) | The tool: a private photo library that runs on your Mac and opens in Chrome |
| [`docs/`](docs) | The user guide, hosting prices and screenshots |
| [`legacy/`](legacy) | The original script, Backup Drive Organizer. It's no longer updated |

**Version:** 0.1.0, an early version. See [what changed](CHANGELOG.md).

**License:** [MIT](LICENSE). You can use, change and share this tool for free, as long as you keep the copyright notice. It comes without any warranty, so keep a second copy of your photos.
