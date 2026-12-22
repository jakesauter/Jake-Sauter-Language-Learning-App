#!/bin/bash
# Bring the Reels page up to date after new reel topics: download, transcribe, translate, build, link videos.
#   cd source && reels/update_reels.sh BUILT_HTML OUT_FOLDER     (OUT_FOLDER = the built site's reels/ folder)
# Videos stay on the home computer (/mnt/storage/polylang-reels/raw); only data.json + index.html go in the repo.
set -e
built=$1; out=$2
store=/mnt/storage/polylang-reels
repo=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$store/raw" "$store/words" /mnt/storage/polylang-site/reels/media
# 1. download any reel in TOPIC_VIDEO that isn't here yet
python3 - "$built" <<'PY' | while read -r id url; do
import re, sys
h = open(sys.argv[1], encoding="utf-8").read()
i = h.index("TOPIC_VIDEO = {")
for t, u in re.findall(r'"([^"]+)":\s*"([^"]+)"', h[i:h.index("}", i)]):
    print(u.rstrip("/").split("/")[-1], u)
PY
  [ -s "$store/raw/$id.mp4" ] || grep -qx "$id" "$store/no-video.txt" 2>/dev/null && continue
  ~/bin/yt-dlp -q -f "b[ext=mp4]/b" -o "$store/raw/$id.mp4" "$url" 2>/dev/null \
    || ~/bin/yt-dlp -q --cookies-from-browser firefox -f "b[ext=mp4]/b" -o "$store/raw/$id.mp4" "$url" 2>/dev/null \
    || echo "$id" >> "$store/no-video.txt"
done
# 2. word-timed transcripts for new videos (faster-whisper in the server's container)
apptainer exec --nv --env HF_HOME=/hf --env HF_HUB_OFFLINE=1 --bind /mnt/storage/hf-cache:/hf:ro \
  --bind "$store/raw":/raw:ro --bind "$store/words":/out --bind "$repo/source/reels":/code:ro \
  "$repo/server/container/polylang.sif" python3 /code/transcribe_reels.py /raw /out \
  || apptainer exec --env REELS_DEVICE=cpu --env REELS_COMPUTE=int8 --env HF_HOME=/hf --env HF_HUB_OFFLINE=1 \
       --bind /mnt/storage/hf-cache:/hf:ro --bind "$store/raw":/raw:ro --bind "$store/words":/out \
       --bind "$repo/source/reels":/code:ro "$repo/server/container/polylang.sif" python3 /code/transcribe_reels.py /raw /out
cp "$store"/words/*.json "$repo/source/reels/words/"
# 3. English for new heard lines, then the page data
python3 "$repo/source/reels/translate_lines.py" "$built"
python3 "$repo/source/reels/build_reels.py" "$built" "$out"
# 4. the home copy plays the videos: hard links (same disk) so the container can see them
for f in "$store"/raw/*.mp4; do
  [ -e "/mnt/storage/polylang-site/reels/media/$(basename "$f")" ] || ln "$f" /mnt/storage/polylang-site/reels/media/
done
# 5. a still frame per reel for the swipe feed
mkdir -p "$store/posters"
for f in "$store"/raw/*.mp4; do
  id=$(basename "$f" .mp4); jpg="$store/posters/$id.jpg"
  [ -s "$jpg" ] || ffmpeg -nostdin -loglevel error -ss 1 -i "$f" -frames:v 1 -vf scale=480:-2 -q:v 6 "$jpg" \
    || ffmpeg -nostdin -loglevel error -i "$f" -frames:v 1 -vf scale=480:-2 -q:v 6 "$jpg"
  [ -e "/mnt/storage/polylang-site/reels/media/$id.jpg" ] || ln "$jpg" /mnt/storage/polylang-site/reels/media/
done
cp "$out/index.html" "$out/data.json" /mnt/storage/polylang-site/reels/
