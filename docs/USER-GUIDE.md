# User guide

KeepAlbumInRemote helps you clean up years of photos, keep the best, and store a copy safely. It runs on your Mac and opens in Chrome.

**In short:** put your photos on a drive or in a folder, run four commands, and review them in your browser. A remote location is optional.

- [What you need](#what-you-need)
- [1. Install](#1-install)
- [2. Try it on sample pictures](#2-try-it-on-sample-pictures)
- [3. Choose where your photos live](#3-choose-where-your-photos-live)
- [4. Tell the tool where to look](#4-tell-the-tool-where-to-look)
- [5. Build your library](#5-build-your-library)
- [6. Review and clean up](#6-review-and-clean-up)
- [7. Remote location (your own AWS account or hosted by the author)](#7-remote-location-your-own-aws-account-or-hosted-by-the-author)
- [When you add or move photos](#when-you-add-or-move-photos)
- [If something goes wrong](#if-something-goes-wrong)
- [Get help](#get-help)

## What you need

| | |
|---|---|
| **A Mac** | macOS 15 or later. The photo checks use Apple's built-in Vision |
| **Google Chrome** | Shows your library |
| **A place with your photos** | An external drive, or a folder on your Mac |
| **A second copy of your photos** | Make one before you start. This is an early version |
| **An AWS account** | Only if you choose your own AWS account as the remote location, which is optional |

## 1. Install

Open **Terminal** and run:

```bash
xcode-select --install      # skip if you already have it
git clone https://github.com/arunkumarg/keep-album-in-remote.git
cd keep-album-in-remote/app
./install.sh
```

The installer lists what you have and what's missing, and asks before it downloads anything. `adb`, `aws` and the NTFS driver are optional.

Run all the commands below from this `app` folder.

## 2. Try it on sample pictures

```bash
venv/bin/python demo.py
```

This builds a small library from free pictures and opens it. Your own photos aren't touched. Press **Ctrl+C** in Terminal to stop it, and delete the `KeepAlbumDemo` folder in your home folder when you're done.

## 3. Choose where your photos live

Use an **external drive** or a **folder on your Mac**. Inside it, make a folder called `Pictures`, arranged by person, year and album:

```
MyDrive/
└── Pictures/
    ├── Asha/
    │   └── 2024/
    │       ├── Goa trip/
    │       └── iPhone backup/
    ├── Ravi/
    │   └── 2023/
    └── Family/
        └── 2022/
            └── Wedding/
```

- The person and year folders are needed. Files outside them are skipped and counted.
- Use any names you like for people. `Family` works well for shared events.
- **Put each backup in a person and year folder yourself, in Finder.** After that, the tool can [turn the backup into albums](#turn-backup-folders-into-albums).

**Getting photos off your phone**

| From | How |
|---|---|
| iPhone | Connect it and use **Image Capture** on the Mac |
| Apple Photos app | Select the photos, then **File → Export → Export Unmodified Originals** |
| Android | Connect it by USB, then copy the `DCIM` folder with a file transfer app or `adb pull /sdcard/DCIM` |

**Windows drives (NTFS):** a Mac can read them, but needs extra software to write to them. Reading is enough to browse, rate and upload, but not to organize albums.

## 4. Tell the tool where to look

```bash
cp library.config.sample.json library.config.json
open -e library.config.json
```

Change `root` to the folder that **contains** `Pictures`, not `Pictures` itself:

| Your photos are in | Set `root` to |
|---|---|
| An external drive called MyDrive | `/Volumes/MyDrive` |
| A folder called PhotoLibrary in your home folder | `~/PhotoLibrary` |

You can change `title` too. Leave the rest as it is.

## 5. Build your library

```bash
venv/bin/python make_index.py     # lists your photos
venv/bin/python rate.py           # adds stars, similar photos and review lists
venv/bin/python library.py        # opens your library in Chrome
```

`rate.py` can take hours on a large library or a slow drive. If you stop it, run it again and it carries on. You can open the library without it, but there won't be any stars or suggestions.

Leave the Terminal window open while you use the library. Next time, just double-click **Photo Library.command**.

### Turn backup folders into albums

Folders such as `iPhone backup` or `DCIM/Camera` say nothing about what's inside. `organize.py` moves everything into `Pictures/person/year/album`, one level deep:

| Before | After |
|---|---|
| `Asha/2025/S23/2025 March Goa` | `Asha/2025/2025-03 Goa` |
| `Ravi/2015/OldPhone backup/UK/Oxford` | `Ravi/2015/2015-07 UK - Oxford` |
| `Asha/2021/iPhone backup/Camera` | A new album for each trip it finds, and `2021-08 Everyday` for the rest |
| WhatsApp pictures and screenshots in a backup | `2021/WhatsApp` and `2021/Screenshots`. Those already in a named album stay there |

```bash
venv/bin/python organize.py            # makes organize-plan.csv. Moves nothing
venv/bin/python review_albums.py       # opens the plan in Chrome, with pictures
venv/bin/python review_albums.py --apply   # uses the names you saved there
venv/bin/python organize.py --check    # shows what would move
venv/bin/python organize.py --go       # moves the files, checks them and updates your library
venv/bin/python organize.py --undo     # puts the last move back
```

1. **Check the names in Chrome** with `review_albums.py`. You can:
   - type over a name to change it
   - go through **Names to check** first: these are busy days that may be an event
   - use **Suggested to combine**, or click the pictures of several albums and then **Combine**
   - jump to a year on the left, or search

   Your changes are kept if you close the page. When you're done, click **Save my changes**, then run `review_albums.py --apply`. If you prefer a spreadsheet, edit the `album` column in `organize-plan.csv` instead. Clear a name there to leave that folder alone.
2. **Check whose phone each backup is** before you move anything. It's easy to mix them up.
3. **Run it with `--go`.** Nothing is deleted or overwritten. Live Photos and edits stay with their photo, and a photo whose name is already taken gets `_2`.

Settings you can add to `library.config.json`:

| Setting | What it does |
|---|---|
| `"backup_folders": ["Old laptop"]` | More folders to treat as backups. Common phone names are known already |
| `"long_albums": ["Asha", "Food"]` | Albums that run for years, so they don't get a month in front |
| `"busy_day": 30` | How many photos in a day make it look like an event |
| `"cities": "cities15000.txt"` | Names trips after places. Download `cities15000.zip` from [GeoNames](https://download.geonames.org/export/dump/) (free, CC BY 4.0) and unzip it into `app`. Your photos' locations never leave your Mac |

**Already uploaded to S3?** Organize first, then upload, if you can. S3 can't rename files, so new album names mean uploading everything again. As a rough guide, for 88,000 files (490 GB) in Deep Archive that's about $4.40 in upload fees, plus about $2.90 because Amazon charges at least 180 days for the old copies.

## 6. Review and clean up

| To | Do this |
|---|---|
| Browse | **Photos**, **Albums**, or a person or year in the left menu |
| Mark a photo to remove | Click **Don't want**, or point at it and press **D** |
| Mark a favourite | Point at it and press **F** |
| Mark many | Click **Select**, then the photos, then **Don't want** |
| Choose between similar shots | **Neighbour duplicates**, then **Compare** |
| Start with the worst | **Weakest photos**, or sort by **Lowest rated first** |

**Marking never moves or deletes a file.** To remove the photos you marked, open **Don't want**, open a photo, click **Show in Finder**, and move it yourself. Moving them all for you is planned.

**Stars only judge how a photo looks.** An old or blurry photo may still matter to you, so look before you remove anything.

## 7. Remote location (your own AWS account or hosted by the author)

A remote location keeps a copy of your clean album away from your Mac and drive. **It's optional:** everything above works without it. If you skip it, keep a second copy on another drive, because drives fail.

**Choose one:**

1. **Your own AWS account:** you set it up and pay Amazon directly.
2. **Hosted by the author:** your photos are stored for you, and you pay the author for what you use. For more details, [read about hosting and prices](https://github.com/arunkumarg/keep-album-in-remote/blob/main/docs/HOSTING.md).

| | Your own AWS account | Hosted by the author |
|---|---|---|
| **Where photos are kept** | Amazon S3, in your account | Amazon S3, in the author's account |
| **Who sets it up** | You, with the steps below | The author |
| **What you pay** | Amazon's price, straight to Amazon | [The author's prices](HOSTING.md), for what you store, upload and download |
| **Start here** | [Set up your own AWS account](#set-up-your-own-aws-account) | [Ask the author to host](#ask-the-author-to-host) |

Both use S3 Deep Archive, which is cheap to keep but slow to get back.

### Ask the author to host

See the [prices](HOSTING.md), then [get in touch](#get-help). You'll get an estimate, and nothing is uploaded or charged until you've agreed to it.

### Set up your own AWS account

This uploads `Pictures` to a private bucket in your own AWS account.

| | Rough cost, paid to Amazon, US East, before tax |
|---|---|
| Keeping 500 GB | About $6 a year |
| Uploading | About $0.05 per 1,000 files, a little more for large videos |
| Getting files back | Takes 12 to 48 hours, and costs extra to download, often around $0.09 per GB |
| Deleting early | Each file is charged for at least 180 days |

Prices change, so check [Amazon's S3 prices](https://aws.amazon.com/s3/pricing/) first.

**Set it up once**

1. Create an [AWS account](https://aws.amazon.com/), and turn on two-step sign-in (MFA).
2. In the S3 console, create a bucket. **Keep "Block all public access" on**, and turn on versioning.
3. Install the AWS tool: `brew install awscli` (needs [Homebrew](https://brew.sh)).
4. Sign in with a user that can list and add files in that bucket. Avoid the root user: `aws login --profile photos`
5. In `library.config.json`, fill in the `s3` part:

```json
"s3": {"bucket": "your-bucket-name", "region": "us-east-1", "profile": "photos", "storage_class": "DEEP_ARCHIVE"}
```

**Upload**

```bash
./upload.sh --dryrun     # lists what would be uploaded
./upload.sh              # uploads
```

Keep the Mac awake, plugged in and connected to the drive. If it stops, sign in again if asked and run it again: finished files are skipped. It never deletes anything from your drive or from S3.

**Check that everything arrived**

```bash
python3 s3_check.py
```

It compares every file on your drive with S3 by name and size, and changes nothing. It also lists files that are only in S3 in `s3-old-copies.txt`, such as copies from before you organized your albums.

**Before you delete photos anywhere else,** wait until it says every file is there. Look through `s3-old-copies.txt` before deleting any of those, because S3 may have the only copy. If versioning is on, deleted files are still stored, and charged for, until you delete their old versions too.

## When you add or move photos

| You | Run |
|---|---|
| Added photos | `venv/bin/python make_index.py --force`, then `venv/bin/python rate.py` |
| Moved, renamed or deleted some in Finder | `python3 follow_moves.py` to see the changes, then `python3 follow_moves.py --go` to save them |

If you did both, run `follow_moves.py --go` first, so moved photos keep their marks.

## If something goes wrong

| You see | Try |
|---|---|
| `No Pictures folder in …` | Check `root`. It should be the folder that contains `Pictures` |
| `… skipped because they aren't in a person/year folder` | Move those files into `Pictures/<person>/<year>/<album>` |
| An error about `library.config.json` | Do step 4 first |
| `The Swift tools are missing` | Run `xcode-select --install` |
| "The library isn't running" in Chrome | Double-click **Photo Library.command** again |
| The upload asks you to sign in | `aws login --profile photos`, then run `./upload.sh` again |
| Old `.avi` or `.mts` videos don't play | Chrome can't play them. Use **Show in Finder** |

## Get help

**Would you like help managing or storing your photos?** You don't have to set up S3 yourself: the author can host your photos ([prices](HOSTING.md)). Email [arun.swer@gmail.com](mailto:arun.swer@gmail.com), or [open a storage help request](https://github.com/arunkumarg/keep-album-in-remote/issues/new?template=storage_help.yml), and say roughly how many photos you have and how many GB.

**Found a problem?** [Report it](https://github.com/arunkumarg/keep-album-in-remote/issues/new/choose).

Issues are public, so use email for anything private. Never send passwords or AWS keys.
