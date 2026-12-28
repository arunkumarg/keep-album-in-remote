# KeepAlbumInRemote

**Keep your memories. Clean your album. Store it remotely.**

1. **Clean:** remove duplicates, blurry shots and junk.
2. **Keep:** choose the best memories, sorted by person and year.
3. **Remote:** store a private copy in your own AWS account, or have the author host it.

This page explains every rule with an example.

Turns years of overlapping phone backups into one clean library, then backs it up.
**It never deletes, never overwrites, and always asks first.**

All names here (Asha, Ravi, Meera) and files are made up. The full rules are in [PHOTO-TOOL-SPEC.md](PHOTO-TOOL-SPEC.md).

## Install

macOS 15 or later. The installer lists everything first, shows what's missing, and asks before downloading.

```bash
./install.sh --check    # only look
./install.sh            # install the Python libraries, after asking
```

| Needs | Used for | Required? | Get it |
|---|---|---|---|
| Python 3.9+ | Runs the tool | Yes | `xcode-select --install` |
| Google Chrome | Shows the pages | Yes | google.com/chrome |
| **Pillow** | Opens photos, makes previews | Yes | installer |
| **pillow-heif** | iPhone `.heic` photos | Yes | installer |
| **NumPy** | Sharpness score | For the blur review | installer |
| Swift tools | Foggy face and quality checks | Optional | `xcode-select --install` |
| adb | Copying from an Android phone | Optional | `brew install android-platform-tools` |
| aws | Backup to your own S3 | Optional | `brew install awscli` |
| NTFS driver | Writing to Windows-format drives | Optional | Paragon or Tuxera |

The libraries go into a `venv` folder here. Delete that folder to remove them. Built into macOS: Vision (faces, text, quality) and Quick Look (video previews).

**New here? Follow the [user guide](../docs/USER-GUIDE.md).**

## Try it on sample pictures

```bash
./install.sh
venv/bin/python demo.py
```

This downloads about 80 free photos, adds near-identical copies, and opens a demo library with stars and duplicate groups.
The jobs in Activity and the totals in Summary are samples: nothing is uploaded.
It never touches your own photos. Delete `~/KeepAlbumDemo` to remove it.

## Quick start

1. Put your photos in `Pictures/<person>/<year>/<album>/` on your drive.
2. Copy `library.config.sample.json` to `library.config.json`, and set `root` to that drive.
3. Run:

```bash
./install.sh
venv/bin/python make_index.py
venv/bin/python rate.py
venv/bin/python library.py
```

`rate.py` adds the stars, neighbour duplicates and review lists. It needs macOS 15 and the Swift tools (`xcode-select --install`).
Run it again after adding photos: only new and changed ones are checked.

Your settings, index and marks stay on your computer. The `.gitignore` here keeps them out of Git.

## Browse your library

Double-click **Photo Library.command**, or run `venv/bin/python library.py`. Settings are in `library.config.json`.

| You can | How |
|---|---|
| Scroll all photos and videos by month | **Photos** |
| See albums with covers | **Albums** |
| Filter | People, years, videos, or search `beach 2021` |
| Look back | **On this day** |
| See each photo's rating | A row of stars on the thumbnail, with half stars, like a movie: ★★★☆☆. 3 is your typical photo, 5 is among the best 4%, 0.5 among the weakest 3%. They always sit beside **Don't want**. Videos are rated too, from three moments in each, compared with your other videos |
| Find weak photos quickly | Choose **Lowest rated first** |
| Keep the best of similar shots | **Best of each moment** |
| Drop near-identical shots | **Check these → Neighbour duplicates**: almost the same photo taken within a minute, side by side, best one kept |
| Compare side by side | Click **Compare** on any group. Click a photo to zoom all of them to the same spot. `1` to `9` switch keep or drop, `Enter` confirms and opens the next group, `A` keeps all, arrows move between groups |
| See if jobs are running | The light beside **Activity**: blinking green is running, amber stopped early, grey is idle |
| See the results | **Summary**: what you have, what was removed and why, and what's left to review. `python3 summary.py` recounts the review folder. Totals stay on record after you empty it |
| Tidy quickly | **Check these**: weakest photos, worth a look, papers and objects. Use **Select**, then **Select all**, and untick what you want to keep |
| Open a photo | Click it. Arrow keys move, `F` favourite, `D` don't want, `I` info, `Esc` close |
| Mark without opening | Click **Don't want** on the thumbnail, or point at it and press `D`. Do it again to undo. `F` marks a favourite |
| Choose many | **Select**, click, Shift-click for a range |
| Review videos fast | Point at a video to play it without sound. Click it to open it with sound. GIFs move the same way. Old `.avi`, `.mts` and DVD files don't play in Chrome; use **Show in Finder** |
| Watch background jobs | **Activity** |

*Don't want* only marks a photo, in `marks.json`. Nothing is moved or deleted.

### Slideshow

Open a person, year, album, search or list, then press **Slideshow**. It plays only what is open and always leaves out anything marked "Don't want" (unless that is what you opened). You can limit it by star rating or to this week in past years, and leave out papers, screenshots and WhatsApp. Videos play with sound and move on after 60 seconds.

**Music:** choose one album or all of them, shuffled. It works straight away and without internet, because small copies of 16 songs come with the tool, in `music-small` (54 MB). For full quality, run `python3 get_music.py` once (about 130 MB). It saves them in `assets/music`, and if a download fails, the small copy is used. To add your own, make a folder for each album in `assets/music`. Every song is brought to the same loudness. The music fades out for a video and comes back after it, or you can keep it on and play videos silently.

Keys: Space pauses, arrows go back and forward, up and down change the music volume, M sound, N next song, C caption, F full screen, Esc closes. It never changes your marks.

## Before and after

```
BEFORE                                   AFTER
Drive/                                   Drive/Pictures/
├── Pictures/                            ├── Ravi/
│   ├── Ravi-Iphone/                     │   ├── 2018/Ravi-Iphone/       photos and videos
│   ├── MeeraPhone2021Mar03Backup/       │   └── 2026/S23/Goa trip/
│   └── Childhood/Asha_2009/             ├── Meera/
├── Movies/iphone-videos/                │   └── 2021/MeeraPhone2021Mar03Backup/
└── Phone-Backup/Goa trip/               └── Family/
                                             └── 2009/Childhood/Asha_2009/
```

## 1. Copying from the phone

| Rule | Example |
|---|---|
| Check space first | Photos: 132 GB. Free: 113 GB. → **Don't start; suggest another drive** |
| Fix names that break on Windows drives | `Toronto to Home .` → `Toronto to Home` |
| Resume by folder | Stopped at folder 29 of 271 → **starts again at 29** |
| Compare contents before trusting a copy | Same name, same size, one damaged byte → **not verified** |

## 2. Duplicates

| Rule | Example |
|---|---|
| Same contents = duplicate, whatever the name | `cleanup/3225bfe0.mp4` = `Asha/BUZF6160.mp4` → **duplicate** |
| Same name isn't enough | `IMG_0001.JPG` from two phones, different pictures → **keep both** |
| Keep the copy in a named album | `All-Backups/IMG_6448.JPG` and `BeachTrip2021/IMG_6448.JPG` → **keep `BeachTrip2021`** |
| The more specific event wins | `Tokyo trip/` (1,400 files) and `Dinner with Sam/` (13 files) → **keep `Dinner with Sam`** |
| Otherwise use the camera | In both backups, taken on an iPhone 8 Plus (Ravi's) → **keep in Ravi's** |
| Keep photo edits | The spare has an edit file, `IMG_10.AAE`, and the kept copy doesn't → **don't move it** |

## 3. Junk

| File | What happens |
|---|---|
| `.thumbnails/1000019832.jpg`, `Thumbs.db`, a 0-byte photo | Moved to review |
| `Screenshot_20170623.png` | **Ask.** It may matter |
| `Holiday-pics.zip` | **Keep.** It may be the only copy of an album |

## 4. Which date is right?

Order: inside the photo → file name → last modified → ask.

| File | Inside | Name | Modified | Created | Year used |
|---|---|---|---|---|---|
| `IMG_9457.JPG` | 2014-08-15 | – | 2014 | 2020 | **2014**, inside the photo |
| `IMG-20131221-WA0006.jpg` | – | 2013-12-21 | 2015 | 2020 | **2013**, file name |
| `asha (24).jpg` | – | – | 2009 | 2020 | **2009**, last modified |
| `DSC0042.JPG` | **2002** (camera clock wrong) | – | 2015 | 2020 | **2015**, 2002 ignored |
| `KBRT0049.jpeg` | – | – | 1980 | 2020 | **Ask the user** |

"Created" is the day a file was copied, so it's never used.

## 5. Which year folder?

| Rule | Example |
|---|---|
| The closest folder name with a year wins | `Childhood/Asha_2009/asha (24).jpg` → `Family/`**`2009`**`/Childhood/Asha_2009/`, even if most of `Childhood` is from 2010 |
| A backup's year doesn't count | `MeeraPhone2021Mar03Backup/`, photo taken in 2021 → **2021** |
| An album over several years is split and keeps its name | `Asha/` with 234 photos from 2024 and 166 from 2026 → `2024/S23/Asha/` and `2026/S23/Asha/` |
| 90% from one year: keep it together | `Lake weekend/`, 97 of 100 from 2026 → **all in 2026** |
| One event is never split | `First birthday/`, 9 of its photos dated a year early → **all together** |

### From backup folders to albums

`organize.py` applies these rules. See the [user guide](../docs/USER-GUIDE.md#turn-backup-folders-into-albums) for the steps.

| Rule | Example |
|---|---|
| Exactly three levels: person, year, album | `2015/OldPhone backup/UK/Oxford` → `2015/2015-07 UK - Oxford` |
| Keep the owner's words, and move only the date to the front | `S23/2025 March Goa` → `2025-03 Goa` |
| Add a month only if 70% of the photos are from it | `Canada`, spread over six months → `Canada` |
| Busy days in a row are one event | 72 photos on 10 and 11 August → one album |
| Use the date inside each photo, not the file's date | 1,900 photos copied on 18 December really came from a trip in September and other days |
| 60 files saved in one minute means they were copied, so that date isn't used | 65 clips with the same copy time → `Undated/` |
| Name an event after its place only when it's away from home | Home is where the quiet days of that month were taken |
| WhatsApp pictures in a named album stay there | `Party/IMG-20210506-WA0002.jpg` → `2021-05 Party/` |
| Running it again changes nothing | `2021-07 Beach day` is left alone |

## 6. Whose is it?

| Rule | Example |
|---|---|
| Ask who used each phone | "Oneplus3 is Ravi's" → `Ravi/2016/Oneplus3/` |
| Mention a mismatch once | You said Meera's, but the photos come from Ravi's phone model → **ask, then follow the answer** |
| Shared events go to Family | Weddings, trips, birthdays, relatives |
| Papers aren't photos | `Office backup/PaySlips/` → `Documents/PaySlips/`, not uploaded with the photos |
| Work files are pointed out | `Sprint review-Meeting Recording.mp4` → **left alone, not uploaded** |

## 7. Photos and videos together

| Before | After |
|---|---|
| `Pictures/Our-Wedding/` and `Movies/Our Wedding/` | `Family/2016/Our-Wedding/` with `Videos/` inside |
| `Movies/iphone-8Plus/IMG_4289.MOV` | `Ravi/2022/Ravi-Iphone/IMG_4289.MOV`, next to that year's photos |
| Clash: `IMG_1234.MOV` and an unrelated `IMG_1234.HEIC` | The video becomes `IMG_1234_video.MOV` |

## 8. Short videos (under 5 seconds)

| Video | What happens |
|---|---|
| `VID_2015.mp4`, 2.1 s, no matching photo | Listed for removal |
| `IMG_50.MOV`, 2.8 s, next to `IMG_50.HEIC` | **Kept.** It's the moving part of a Live Photo |
| `IMG_77.MOV`, 2.6 s, Live Photo, photo not beside it | Listed separately, not ticked |
| 10 s, black or smeared from start to end | Listed under **Short, weak videos** |
| 10 s, one shaky second, the rest clear | **Kept** |
| `old-tape.avi`, length unknown | **Kept**, and listed as not checked |

## 9. Blurry photos

You choose the level from your own photos. Example from a library of 85,370:

| Level | Photos listed | Typically |
|---|---|---|
| 40 | 0 (already reviewed) | Smears, black frames |
| **60** | **576** | Smears mixed with soft but good photos |
| 80 | 1,372 | Mostly usable |
| 120 | 3,283 | Mostly good |
| 200 and up | 7,944+ | Good |

**Where the score is wrong, and why you decide:**

| Photo | Score | Really |
|---|---|---|
| Night photo, one face lost in glare, checked shirt | 115 (looks sharp) | **Bad.** The shirt's pattern fooled it |
| Someone standing under a bright light, face lost in the haze | Any | Found by a separate check: a person, but no visible face |
| A child's smiling close-up | 7 (looks blurry) | **Keep** |
| Scan of an old family print | 24 (looks blurry) | **Keep** |

```bash
python3 -m venv venv && venv/bin/pip install pillow pillow-heif numpy
venv/bin/python blur_review.py /path/to/photos              # choose the level from examples
venv/bin/python blur_review.py /path/to/photos --score 60   # skip the examples
```

## 10. WhatsApp, web images and memes

| Name | From | New name |
|---|---|---|
| `5f56a1c8-f07f-45e4-9899-c1afb561237b.jpg` | WhatsApp on iPhone | `whatsapp_2018-06-14_153022.jpg` |
| `IMG-20131221-WA0006.jpg` | WhatsApp on Android | `whatsapp_2013-12-21_WA0006.jpg` |
| `KHBS4884.jpeg` | Probably saved from an app | Ask first |
| Two files with the same second | – | `…_153022.jpg` and `…_153022_2.jpg` |

| Picture | Suggestion |
|---|---|
| "Good morning" card, no people | Review: greeting |
| A joke with a lot of writing | Review: meme |
| Screenshot of a web page | Review: web image |
| Four colleagues holding a box with a brand name on it | **Keep.** A little text, clear faces |

## 11. Best of each moment

Photos taken within a minute of each other that look alike are shown together, best first. The others are set to **Drop**; click one to switch it.

| Moment | Suggested best | Why |
|---|---|---|
| Two girls on a pavement, 3 shots in 3 seconds | The third | Clearest faces |
| Child at a gate, one shot from behind | The one facing the camera | A visible face beats a sharper back |
| Group photo, one with a face cut off | The one showing everyone | More faces in view |
| Two almost equal shots | Either, shown as *close call* | You choose |

It never drops a whole moment by itself. The page shows how often you agreed with it.

**Time it adds:** nothing on the external drive, because it uses the small previews. 84,000 photos: rating about 7 minutes, comparing neighbours 5 to 15 minutes.

### Similar shots, older check

`IMG_1603.JPG` and `IMG_1604.JPG`, same group photo a second apart → shown side by side, sharpest marked, **nothing ticked**.

## 12. The index

| person | year | album | photo_years | suggested_year | your_year |
|---|---|---|---|---|---|
| Ravi | 2025 | S23/Asha | 2024:234 2025:180 2026:166 | 2024 + 2025 + 2026 | *(empty = accept)* |
| Family | 2016 | Mixed | 2015:27 2016:240 | 2015 + 2016 | `keep` |
| Family | 2010 | Old prints | 2010:85 | same | `1998` |

Search `beach 2021`, filter by person or year, or show only suggested changes.

## 12b. The next sync

| On the phone | In the record? | What happens |
|---|---|---|
| `DCIM/Camera/20261226_144107.mp4` | Yes, kept | Skipped |
| A meme you removed last time | Yes, removed | **Skipped. It doesn't come back** |
| `DCIM/Camera/20261228_101500.jpg` | No | **New** |
| Same photo, moved into the album `Goa trip` | Same name, size and time | Reported as moved, not copied again |
| A photo you edited on the phone | Same path, new size | **Changed**, treated as new |
| An old photo a friend sends today, dated 2015 | No | **New**, although its date is older than the last sync |

```bash
python3 sync_check.py      # reads the phone only; the cleaned library isn't scanned
```

## 13. Undo

Every move is logged before it happens:

```
time,original,moved_to,reason
2026-12-27 10:48:02,Pictures/Ravi-Iphone/IMG_6448.JPG,_Review/Duplicates/Ravi-Iphone/IMG_6448.JPG,same as BeachTrip2021/IMG_6448.JPG
```

## 13b. Background jobs

Long steps run in the background so you can keep using the computer. `work/` is the folder that holds logs and scores.

| Job | What it does | Reads | Changes photos? | Typical time (85,000 photos) | If it stops |
|---|---|---|---|---|---|
| **Index viewer** `view.py` | Search page at `http://127.0.0.1:8765` | Index files | No. Saves your corrections to `albums.csv` | Until you close it | Run it again |
| **Blur review** `blur_review.py` | Scores sharpness, then shows the review page | Photos on the drive | No. Saves your ticks | 1 to 1.5 hours the first time, then about a minute | Carries on where it stopped |
| **Foggy face check** `hz` | Finds faces lost in light | Small previews on the computer | No | About 12 minutes | Starts that step again |
| **Quality check** `run.sh` | Waits for the foggy check, rates every photo, then rechecks suspicious ones at full size | Previews, then the drive | No | Estimated 40 to 65 minutes | Starts again from its first step |
| **Moving files** | Sorting, renaming, moving to review | The drive | **Yes**, only after you approve | 3 to 15 minutes | Nothing is lost. Run it again to finish |
| **Photo library** `library.py` | The gallery at `http://127.0.0.1:8766` | Index, previews, and a photo when you open it | No. Saves your marks | Until you close it | Open it again |
| **Keep awake** `caffeinate` | Stops the Mac sleeping during a job | – | No | Ends with its job | – |

**Order matters:** only one job at a time should read the external drive. The quality check waits its turn by itself:

```
foggy face check  ──►  quality rating  ──►  second look at originals  ──►  review page
(previews)             (previews)           (external drive)              (you decide)
```

**See what's running**
```bash
ps -axo pid,etime,command | grep -E 'view.py|blur_review.py|run.sh|hz all' | grep -v grep
```

**See how far it is**
```bash
cat work/quality/run.log                              # steps finished so far
wc -l work/haze/all.jsonl work/haze/all.txt           # done, and total
wc -l work/quality/pass1.jsonl work/quality/pass1.txt
```

**Example**
```
hz        running 7 min   49,442 of 86,260 (57%)   about 5 min left
run.sh    waiting for hz
view.py   ready at http://127.0.0.1:8765
```

**Stop one:** press `Ctrl+C` in its window, or `kill <pid>` with the number from the list above. Don't unplug the drive while files are being moved.
**While jobs run:** stay on power, keep the lid open and the drive connected. A restart stops every job, but logs, scores and ticks are kept.

## 14. Things that went wrong, and the rule each one gave us

| What happened | Rule |
|---|---|
| The computer shut down in the middle of a delete | Every step can be run again safely |
| The restart wiped the temporary folder | Keep logs and scores in a permanent folder |
| The owner moved 4,400 files during a check | Re-check each file just before moving it |
| 5,000 of one person's photos were about to be filed under the other | Use the camera model, and show the plan first |
| A 2009 album ended up under 2010 | The closest folder name with a year wins |
| 39 copies failed because of a hidden system marker | Copy contents and dates only |
| Two jobs at once made the drive up to four times slower | One job at a time on a hard disk |
| The first review page had no "select all" | Every list has one |
| Renaming a file on a Windows-format drive failed, and the file vanished | Give a file its new name first, and drop the old name only after that worked |
| The move stopped halfway | Compare every file with the index before carrying on |
| 860 albums in one long list were hard to check | Small cards, years on the left, and everyday folders hidden until you ask |
| Albums were organized after uploading, so S3 had the old folder names | Organize first, then upload. S3 can't rename |
| One trip was split over several folders, one for each photographer | Suggest combining albums whose names start the same way |

## 15. Backup and clearing the phone

| Rule | Example |
|---|---|
| Show the cost and time before uploading | 497 GB: about $6 a year plus $5 once, about 7 hours at 182 Mbps |
| Verify before clearing the phone | Phone and backup match by content → **ask** → clear photos up to a chosen date |

## Credits and methods

No single app or project was copied. The rules came from a real clean-up of about 100,000 files: a person reviewed the results, and each miss became a rule.

### Methods

| Job | Method |
|---|---|
| Exact duplicates | SHA-256 of the whole file |
| Blur | Variance of the Laplacian, measured in 36 areas of the photo; the third sharpest counts |
| Star ratings | Apple Vision's image aesthetics score, ranked within your own library. 3 stars is typical |
| Faces, text, papers and objects | Apple Vision, on your Mac |
| Neighbour duplicates, best of each moment | Apple Vision feature prints, compared between photos taken close together |
| Video ratings | The same score, taken from three moments in each video |

Nothing is sent to an online service. The Vision steps need macOS.

### Software

| Library | Used for | Licence |
|---|---|---|
| [Python](https://www.python.org) | Runs the tool | PSF |
| [Pillow](https://python-pillow.org) | Opens photos, makes previews | MIT-CMU |
| [pillow-heif](https://github.com/bigcat88/pillow_heif) | Opens iPhone `.heic` photos | BSD-3-Clause; **the ready-built downloads are GPLv2**, because of the libraries inside them |
| [NumPy](https://numpy.org) | Blur calculation | BSD |

These are installed by `install.sh`, not included here. Check the pillow-heif terms before shipping them inside a packaged app.

The optional city list used by `organize.py` comes from [GeoNames](https://www.geonames.org) (CC BY 4.0). You download it yourself.

### Design

The month timeline and "On this day" follow familiar photo apps such as Apple Photos and Google Photos. Side-by-side compare with linked zoom
is common in photographers' tools such as Lightroom. This tool isn't connected with or endorsed by any of them.

### Limits

The cut-offs were tuned on one family's library, so check a sample of your own before relying on them. Stars judge how a photo looks, not what it means to you.

## Status

Early version, tested on one large library and a small made-up one. Keep a second copy of your photos before you use it.

| Ready to use | Still to build |
|---|---|
| Browse, search, rate-sort, compare and mark photos (`library.py`) | Moving marked photos to the review folder for you |
| Build the index (`make_index.py`), follow your own moves (`follow_moves.py`), turn backup folders into albums (`organize.py`, `review_albums.py`), check the S3 copy (`s3_check.py`) | Removing exact duplicates and putting backups into person and year folders |
| Stars, neighbour duplicates and review lists (`rate.py`), and a sample library (`demo.py`) | Adding the foggy face, WhatsApp and video checks in `vision/` to `rate.py` |
| Review blurry photos (`blur_review.py`) | A second look at weak photos, and web playback for old videos |
| Upload to your own S3 bucket (`upload.sh`) | Checking the upload file by file |

`sync_check.py` needs a record of earlier phone copies (`synced-files.csv`), and `view.py` needs `albums.csv`; nothing creates these two yet.
Suggested picks are only a starting point: on 31 made-up groups, `rate.py` found all of them and put the sharpest copy first in 28.
