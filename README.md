# KeepAlbumInRemote

**Keep your memories. Clean your album. Store it remotely.**

1. **Clean:** find duplicates, blurry shots and junk.
2. **Keep:** choose the best memories, sorted by person and year.
3. **Remote:** store a private copy in your own AWS account, or have the author host it.
4. **Organize:** automatically sort phone-backup folders into albums with fitting names. You see the plan first and can change any name.

![The photo library: a menu on the left, photos by month, stars and Don't want buttons](docs/screenshots/library.jpg)

## Why I built this

I had one hard drive with about **600 GB of photos and videos, going back to 2005**. They were mine, my partner's and our family's, copied from every phone and camera we'd owned.

Luckily, the backups were in folders with useful names:

```
Sam2008iphonebackup/
2008AlexBirthday/
Alex2009s23backup/
```

Inside them, it was a mess, and cleaning it up by hand was a nightmare:

- **Duplicates:** the same photos in backup after backup
- **WhatsApp downloads:** memes, greetings and web images mixed in with real memories
- **Poor photos:** blurred, dark or accidental shots
- **Tiny videos:** clips under 5 seconds
- **One drive:** if it failed, 20 years of memories would be gone

So I worked out a way to **group everything by person, year and album**, keeping the original album names, then **list what needs cleaning up** so I could decide before anything was removed. Only the clean version is stored, on a local drive or somewhere remote.

On my own drive, this cleaned out **15,765 photos and videos (42 GB)**, about 15% of the collection. The other 88,000 went from phone-backup folders into **965 albums**, all in person, year and album folders.

### What it does for you today

| Problem | Today |
|---|---|
| Finding photos across years and people | **Ready:** browse by person, year and album |
| Nearly identical shots | **Ready:** listed side by side, with the best one suggested |
| Blurred, dark and weak photos | **Ready:** star ratings and review lists |
| Papers, screens and receipts | **Ready:** listed for review |
| Storing the clean copy | **Ready:** upload to your own Amazon S3, then check that every file arrived |
| Taking photos out of phone-backup folders and into albums | **Ready:** suggests albums and names, shows them with pictures so you can rename or combine them, and can be undone |
| Putting old backups into person and year folders | **By hand for now** |
| Exact duplicates, WhatsApp images and videos under 5 seconds | **Coming next,** for the same reason |

The tool never deletes your photos. It marks the ones you choose, and moves files into albums only when you ask it to.

### Why Amazon S3, not iCloud?

Cost. For a 600 GB collection, in US prices from December 2026:

| | A year |
|---|---|
| iCloud+ (needs the 2 TB plan) | About $120 |
| Amazon S3 Deep Archive, in your own account | **About $7**, plus a few dollars once to upload |

They aren't the same thing. iCloud keeps photos on all your devices, ready to open. Deep Archive is a **safety copy**: getting photos back takes 12 to 48 hours, and downloading all 600 GB would cost about $50. I browse from my own drive and keep S3 in case it fails.

## See it

| | |
|---|---|
| **Organize** phone backups into albums: check the names, or combine a few<br>![Planned albums as small cards, with two selected to combine](docs/screenshots/organize.jpg) | **Breadcrumb**: always see where you are, and go back a step<br>![An album page showing Albums, Family, 2025, Greek islands](docs/screenshots/album.jpg) |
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

**Version:** 0.1.0, an early version. See [what changed](CHANGELOG.md).

**License:** [MIT](LICENSE). You can use, change and share this tool for free, as long as you keep the copyright notice. The slideshow songs are by Kevin MacLeod, under [their own license](app/music-small/CREDITS.md). It comes without any warranty, so keep a second copy of your photos.
