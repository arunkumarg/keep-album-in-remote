#!/bin/bash
# KeepAlbumInRemote: upload Pictures to your own S3 bucket. Never deletes. Safe to stop and run again: finished files are skipped.
#   ./upload.sh --dryrun   list what would be uploaded
#   ./upload.sh            upload
# Set bucket, region and profile under "s3" in library.config.json. Keep "Block all public access" on for the bucket.
cd "$(dirname "$0")" || exit 1
get() { python3 -c 'import json,os,sys; c=json.load(open("library.config.json")); print(os.path.expanduser(c["root"]) if sys.argv[1]=="root" else c.get("s3",{}).get(sys.argv[1],sys.argv[2]))' "$1" "$2"; }
D="$(get root)/Pictures"; B="$(get bucket "")"; R="$(get region us-east-1)"; C="$(get storage_class DEEP_ARCHIVE)"; export AWS_PROFILE="$(get profile default)" AWS_PAGER=
[ -n "$B" ] || { echo "Set the bucket in library.config.json first."; exit 1; }
[ "$1" = "" ] || [ "$1" = --dryrun ] || { echo "Unknown option: $1"; exit 1; }
for i in $(seq 1 40); do
  [ -d "$D" ] || { echo "Stopped: $D isn't there. Is the drive connected?"; exit 3; }
  aws sts get-caller-identity --region "$R" >/dev/null || { echo "Stopped: sign in to AWS, then run this again."; exit 2; }
  aws s3 sync "$D" "s3://$B/Pictures" --region "$R" --storage-class "$C" --exclude '*._*' --exclude '*.DS_Store' --no-progress ${1:+"$1"} && { echo "Finished."; exit 0; }
  [ -n "$1" ] && exit 1; echo "Interrupted, trying again in 30 seconds."; sleep 30
done; exit 1
