#!/bin/bash
# KeepAlbumInRemote: lists what the tool needs, shows what's missing, and installs only the Python libraries, after asking.
#   ./install.sh           check, then ask before installing
#   ./install.sh --check   only check
cd "$(dirname "$0")" || exit 1
miss=0; row() { printf '  %-9s %-22s %s\n' "$1" "$2" "$3"; }
need() { if eval "$3" >/dev/null 2>&1; then row "OK" "$1" "$2"; else row "MISSING" "$1" "$2"; [ "$4" = opt ] || miss=1; [ -n "$5" ] && echo "            Get it: $5"; fi; }
echo "Needed"
need "macOS 15 or later" "photo quality rating" '[ "$(sw_vers -productVersion | cut -d. -f1)" -ge 15 ]'
need "Python 3.9 or later" "runs the tool" 'python3 -c "import sys; assert sys.version_info >= (3, 9)"' "" "xcode-select --install"
need "Google Chrome" "shows the pages" 'open -Ra "Google Chrome"' "" "https://www.google.com/chrome"
echo "Python libraries (kept in the venv folder here, removed by deleting it)"
for p in "Pillow:PIL:opens photos, makes previews" "pillow-heif:pillow_heif:iPhone .heic photos" "numpy:numpy:sharpness score"; do
  IFS=: read -r n m w <<< "$p"; need "$n" "$w" "venv/bin/python -c 'import $m'" opt; done
echo "Optional"
need "adb" "copy from an Android phone" 'command -v adb' opt "brew install android-platform-tools"
need "aws" "back up to your own S3" 'command -v aws' opt "brew install awscli"
need "Swift tools" "foggy face and quality checks" 'xcrun -f swiftc' opt "xcode-select --install"
need "NTFS driver" "write to Windows-format drives" 'ls /Library/Filesystems | grep -iE "ufsd|ntfs|tuxera"' opt "Paragon or Tuxera; not needed for Mac-format drives"
[ "$1" = --check ] && exit $miss
[ $miss = 1 ] && { echo; echo "Install the items marked MISSING under Needed, then run this again."; exit 1; }
venv/bin/python -c 'import PIL, pillow_heif, numpy' 2>/dev/null && { echo; echo "Everything needed is installed. Open Photo Library.command."; exit 0; }
echo; read -r -p "Download the Python libraries from pypi.org (about 50 MB)? [y/N] " a; [[ $a == [yY]* ]] || { echo "Nothing was installed."; exit 0; }
[ -x venv/bin/python ] || python3 -m venv venv || exit 1
venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt && echo "Done. Open Photo Library.command."
