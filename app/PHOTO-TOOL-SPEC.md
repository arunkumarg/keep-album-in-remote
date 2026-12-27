# KeepAlbumInRemote: rules, checks and lessons

**Keep your memories. Clean your album. Store it remotely.** Suggested repository name: `keep-album-in-remote`.

Written from a real clean-up on 2026-12-27: about 143,000 files (570 GB) from ten phones and cameras on one 2 TB
external drive, now down to about 91,000. Every rule below comes from a decision the owner made or a mistake that was caught.
No personal details are in this file. Keep it that way: the tool is meant to be public.

**Who it's for:** anyone with years of overlapping phone backups who is afraid of losing memories and finds them
impossible to manage. **Promise:** nothing is lost, nothing is decided for you, and you can always undo.

## 1. Principles

1. **Never delete. Move to a review folder** with a log that can undo it. Emptying it is a separate, explicit step.
2. **The person decides** on anything a computer can't be sure of (blur, memes, similar shots). Show pictures, not lists.
3. **Preview, approve, act, verify.** Show the full plan with counts before changing files, then check every file after.
4. **Keep the context.** Original album and backup folder names stay, so people still recognise their photos.
5. **Say what is uncertain.** Show where each date came from. Never present a guess as a fact.
6. **Private.** Everything runs on the user's computer. No uploads except to storage the user owns and chose.
7. **Plain words and a page to click,** not terminal options. Every list needs *tick all*, *untick all* and saved progress.

## 2. The steps, in order

| # | Step | Result |
|---|---|---|
| 1 | Copy the phone to the drive, folder by folder | Resumable copy |
| 2 | Verify the copy by content | Safe to continue |
| 3 | Scan: sizes, types, folders, dates | Summary, nothing changed |
| 4 | Exact duplicates and system junk | Moved to review |
| 5 | Dates, then person / year / album plan | Editable index |
| 6 | Move, then verify | Sorted library |
| 7 | Short clips, blurry, dark or blank, WhatsApp and memes, similar shots | Review pages |
| 8 | Final look at the structure and index | Corrections applied |
| 9 | Upload to the user's own storage, then verify | Second copy |
| 10 | Only now offer to clear the phone | Free space |

Clean before uploading: moving files afterwards means uploading and paying again. But warn that until step 9 is
done there may be only one copy, and offer to upload first and tidy later.

## 3. Rules

### Copying and verifying
- Check free space and the drive's format first. A copy that won't fit must never start.
- Names ending in a dot or space, or containing `: * ? " < > |`, break on Windows-format drives. Rename and say so.
- Copy one top-level folder at a time and record it when finished, so an interruption never restarts everything.
- Matching names and sizes is a quick check. **Before anything is deleted at the source, compare contents (SHA-256).**
- Files can carry system flags that an ordinary user can't copy. Copy dates only; don't fail the whole file.

### Duplicates
- Same size first (fast), then SHA-256. Never by name or size alone. Photos and videos only.
- Never treat edit files (`.aae`) as duplicates: different photos can have identical edit files. Hold back a duplicate
  that has its own edit file if the kept copy has none.
- Which copy to keep: the newest verified phone backup, a named event folder (the smaller, more specific one wins), a named album inside
  a backup, the right person's folder (use the camera model), then the oldest backup.
- Don't break up DVD folders.
- Record the kept copy for every duplicate, and re-check it exists before the duplicate is moved or removed.

### Junk
- System files, thumbnails and empty files can be moved without asking. Screenshots and WhatsApp can't: some are memories.
- Never call archives (`.zip`, `.rar`) junk. They may hold the only copy of an album.

### Dates
Use the first one that makes sense:
1. date taken, inside the photo or video
2. date in the file name (`IMG_20180614_…`, `IMG-20180614-WA0001`)
3. last modified
4. otherwise a *check date* folder; never guess

- **Never use "created":** it is the day the file was copied. It gave the right year for only 25% of videos, against 99% for last modified.
- Last modified was right for 96% of photos. "Last opened" is useless once any tool has read the files.
- Ignore impossible dates. Cameras with a dead battery say 2002 or 1980. Ignore dates in the future.

### Person, year, album
- Layout: `<person>/<year>/<original folder>/…`, plus a shared **Family** for weddings, trips, birthdays and relatives.
- Ask who used each phone. Then check it against the camera model and mention any mismatch once; the user's answer wins.
- **The closest folder name with a year wins.** `Childhood/Asha_2009/` belongs in 2009, whatever the rest of `Childhood` is.
  (First version put the whole parent album in its commonest year. The owner caught it.)
- The year in a *backup* folder's name (`phone2022Jul24Backup`) is the backup date, not the photo's.
- An album without a year: one year if at least 90% of it is from that year, otherwise split it by year, keeping its name in each.
- One-time events (a first birthday, a wedding) stay whole even when a few dates disagree.
- **Photos and videos live together.** Merge "Movies" into the same tree, into the folder holding most of that phone's photos that year.
- Live Photos, edit files and their photo always move together. A clip and a photo with the same name but different dates are not a pair.
- On a name clash keep both, and add a suffix.
- Personal papers mixed in with photos (payslips, IDs) go to Documents, not to the photo upload.
- Work material (meeting recordings, company files) should be pointed out, never uploaded silently.

### Short videos
- List videos under 5 seconds. Three kinds, treated differently: ordinary clips (offer to remove), Live Photo clips next to
  their photo (keep, don't list), Live Photo clips whose photo is elsewhere (list separately, unticked).
- Read the length of older formats too: `.avi` (header: time per frame x frames) and `.mts` (first and last time stamp). Four accidental clips of
  2 to 4 seconds were missed because only `.mov`, `.mp4` and `.3gp` were measured, and the owner found them by hand.
- Videos whose length still can't be read are kept **and listed**, so nobody assumes they were checked.

- **Short and weak videos:** for clips of 5 to 15 seconds, rate one frame near the start, middle and end. List the clip if the middle rating of the three is poor
  (below 0). One bad frame isn't enough, since cameras move. Fires, aquariums and night views can be listed wrongly, so the user decides. 1,192 clips took about 3 minutes.

### Blurry, dark and blank photos
- Score: shrink to 1024 px, grey, Laplacian variance in 6 x 6 areas, use the third-sharpest area so a soft background is fine.
- **Let the user choose the level** by showing their own photos at 40, 60, 80, 120, 200, 400 … up to the sharpest, with how many
  each level would list. 60 listed about 0.7% and suited this owner.
- The score is fooled by patterned clothes and night-time grain (bad photos score high) and by plain backgrounds, close-ups
  and old prints (good photos score low). Say so on the page. Nothing is ticked at the start.
- Add later: face quality, and a haze or glare check. One photo with a face lost in glare scored 115 because of a checked shirt.
- **Washed-out faces need their own check**, because sharpness can't see them. Find each person; if no face is visible and the head area has
  no dark tones and little contrast, list the photo. Expect false picks (clothes on a hanger, a face on a screen), so the user decides.
- Also list almost-black and almost-plain pictures.
- Damaged files that can't be opened are reported and left alone.

### Quality checker, version 2 (being tested)
**Goal: keep clean memories, not all memories.** One sharpness number isn't good enough to rely on.
- Combine: overall photo rating (on-device; also spots papers and screenshots), clarity of each face, washed-out faces, sharpness, darkness.
- Two passes. Small previews screen everything quickly; anything suspicious is checked again on the full-size original.
  In a 160-photo test the previews found every photo the originals rated clearly bad (below 0), but flagged 13 where the originals flagged 3.
- Give a **reason in plain words** for each photo ("face hidden by light", "everything is blurred"), never only a number.
- Two groups: *almost certainly bad* and *worth a look*.
- **Say when a better shot of the same moment exists.** Those are safe to drop. If a poor photo is the only one of that moment, say so.
- **Measure it.** The user marks a small mixed set keep or remove, without seeing the checker's opinion. Show how often it agreed, and
  never claim an accuracy that wasn't measured. Ask whether a
  bulk "tick all" was a real decision. If it was, those photos are good examples of what this person doesn't want; examples of
  what they *keep* are still needed, or the checker can't show how many good photos it would wrongly flag.

### Best of each moment
Learned from the owner's own choices: 16 of 17 photos they dropped had another shot within two minutes that they kept, and only 3 were poor by rating.
**People mostly tidy by keeping the best shot, not by deleting bad ones.** This matters more than blur.
- Neighbours: same folder, each within 60 seconds of the one before. Compare each with the next 8 using on-device image similarity (distance up to 0.55),
  and join a group only if it's like most of its latest members, so groups don't drift from one scene to the next.
- Best: number of faces in view, face clarity, facing the camera, size of the faces, overall rating, sharpness. In that spirit, not as a fixed truth.
- Small gap between the first two: say *close call*. First test: in 9 groups with the owner's marks, the suggestion was to keep one they had dropped in 3.
- **Neighbour duplicates** are the strict version (distance up to 0.30): nearly the same picture, so a wrong pick costs little. In a check of 56 groups by eye
  at 0.20 to 0.35, all were the same scene. Offer these first, many to a page, and the wider *best of each moment* (0.55) after.
- Record what was suggested and what was chosen, show the agreement rate, and use it to tune the weights.
- Rating on every thumbnail as **0.5 to 5 stars in half steps** (the owner found this easier than 0 to 100), by rank in this library:
  below 3% = 0.5, 8% = 1, 15% = 1.5, 25% = 2, 40% = 2.5, 60% = 3, 75% = 3.5, 88% = 4, 96% = 4.5, above that 5. It's a guide: rated from previews, and it can't see what a photo means to someone.
- Old copies often share one "modified" time. Similarity, not time, must decide in those folders.

### WhatsApp, web images and memes
- Recognise by name: `8-4-4-4-12` codes (iPhone), `IMG-YYYYMMDD-WA0001` (Android), "WhatsApp Image…", or a WhatsApp folder. Four capitals and four digits
  (`ABCD1234.JPG`) are *probably* saved from an app; don't state it as certain.
- Rename to `whatsapp_<best date>_<time>`, keep the old name in the log, and add a number on a clash. If the date is only
  "last modified", mark it as uncertain in the index.
- They are a mix of real memories and forwards. Use on-device text and face detection to *suggest* memes, greetings and web images
  for review. A photo of people holding something with writing on it is not a meme: weigh the amount of text, faces and scene together.

### Similar shots
- Group neighbours in one folder by a perceptual hash and mark the sharpest. Optional, never automatic: the sharpest may have closed eyes.

### Master index
- One row per file: path, person, year, album, type, size, created, modified, last opened, best date and where it came from, suggested place, reason.
- One row per album for corrections: *your person*, *your year* or `keep`, *notes*. People fix a few dozen albums, not 90,000 files.
- A search page over it, with filters, sorting, *show in Finder* and *only suggested changes*.
- Rebuild it after every change so it matches the drive.

### Next sync (only what's new)
- Keep a record of every phone file ever handled: path, size, modified time, when it was synced, kept or removed, and where it is now.
- Next time, compare the phone's list with that record. **Don't scan the cleaned library again.**
- **Files removed in a review count as handled**, so memes and blurry photos don't come back.
- Same name, size and time in another album means it was only moved. Same path with a new size or time means it was changed: treat it as new.
- Don't rely on "newer than the last sync" alone: photos received or restored later can carry old dates.
- Store the last sync time and newest file for each phone, so the page can say "up to date as of ...".
- New files go through the same steps, and only the new files.

### Cloud backup
- Upload only what the user approved. Show what, where, how much per year, one-time cost, time at their measured speed, and what's left out.
- Private bucket, public access blocked, versioning and encryption on, unfinished uploads cleaned up, no permanent keys, no permission to delete.
- Use archive storage for a safety copy: cheap to keep, slow and dearer to restore, minimum charge of 180 days. Explain that before starting.
- Verify the uploaded list and checksums before offering to remove anything anywhere.

### Clearing the phone
- Last step, asked again, by date range, only files whose contents match the verified backup. Mention that it skips the phone's bin and that cloud sync may delete them elsewhere too.

## 4. Safety checks for every change

- [ ] The source still has the size (and date) seen in the scan. The user may be moving files at the same time: this happened, 4,400 files.
- [ ] The target doesn't exist. Never overwrite.
- [ ] The log row is written before the move.
- [ ] Moves on one drive are renames. Between drives: copy, compare contents, then remove the original.
- [ ] Safe to run again after a crash. The computer did shut down in the middle of a delete.
- [ ] Afterwards: every file is accounted for, and the total is what it should be.
- [ ] Logs, scores and plans are kept in a permanent folder, never a temporary one. A restart wiped ours.
- [ ] After a crash, let the system's disk check finish before touching the drive.

## 5. Speed

- An external hard disk handles **one job at a time**. Two at once ran up to four times slower. Queue them, or pause one.
- One reader and several decoders. Renaming whole folders is far faster than file by file.
- Reading 60 to 130 MB/s and 20 to 60 photos a second is normal. Show progress and time left, from real speed.
- Keep the computer awake during long jobs, and say that the lid must stay open.

### Background jobs
- Every long step is a background job with a name, a plain description, progress (done / total), speed, time left and a stop button.
- Show them all on one **Activity** page: running, waiting (and for what), finished, failed. The owner had to ask for progress many times; the page should answer that.
- Mark clearly which jobs only read and which change files. Jobs that change files need approval first.
- One queue per external disk. Jobs that only use files on the computer can run beside it.
- Save results as they come, in a permanent folder, and continue after a stop. *Today only the blur review and the file moves do; the foggy
  face and quality checks start their step again, and must be fixed before release.*
- Say when a job finishes or fails, and never report "finished" without comparing the number done with the total.
- Keep the computer awake only while a job runs.

## 6. What the owner asked for along the way

1. Show live progress in its own window.
2. Copy the review folder to the computer for a faster look, then free the drive.
3. Clean before uploading: duplicates, junk, unclear pictures, very short videos.
4. Person / year / original folder. Photos and videos together.
5. Review pages with *select all*, larger previews, saved ticks and a clear count.
6. Choose the blur level from examples.
7. An index file to search and correct before anything is changed.
8. Rename WhatsApp files, and separate memes and web images for review.
9. No "check date" folder left behind in the final library.
10. Be able to stop, save and continue another day.

## 7. Existing scripts to build on

| Script | Does | Ready for others? |
|---|---|---|
| `blur_review.py` | Blur level from examples, review page | Yes |
| `library.py`, `library.html` | Photo library: timeline, albums, search, favourites, marks, activity | Yes, with its settings file changed; needs an index first |
| `install.sh`, `requirements.txt` | Lists what's needed, then installs after asking | Yes |
| `sync_check.py` | Lists what's new on an Android phone | Yes, once a first sync record exists |
| `view.py` | Search and correct the index | Nearly: the drive path and person names are fixed in the code |
| `index.py`, `finalmoves.py` | Dates, year rules, index, move list | No: this owner's folder names are in the code |
| `duplicates`, `sort`, `short videos`, `move to computer` | Steps 4, 6, 7 | No: rewrite from the rules above |

## 8. Suggested product

A **local app that opens a page in the browser**. A normal website can't safely read or reorganise a 2 TB drive, and people shouldn't upload
their family photos to a stranger's server. A public website can explain it, show a demo with made-up photos and offer the download.
First version: scan, duplicates, person / year plan, review pages, undo. Then cloud backup. Then phone copy and clearing.

**Settings to ask for, with defaults:** short video length (5 s), blur level (from examples), share of an album that decides its year (90%),
people and their phones, layout, review folder, storage class.

**Tests to have before release:** wrong camera clocks, albums across years, a year in a subfolder, same name with different contents, Live Photos and edits,
names that break on Windows drives, a crash mid-move, the drive unplugged, files changed during a run, a full disk. Use generated pictures only.

**Dependencies:** skip any that are outdated, incompatible or heavy. A video converter (imageio-ffmpeg) was tried and dropped: on Python 3.9 only an old
version installs, and it failed on some old `.avi` files. If it's needed later, require Python 3.10 or newer and make it optional.
