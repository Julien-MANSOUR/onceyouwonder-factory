#!/usr/bin/env bash
# Makes one finished video from a story file. Usage: ./make_video.sh path/to/story.json
# The result goes to out/<slug>/<slug>.mp4 with caption.txt next to it.
set -euo pipefail
STORY="$(realpath "$1")"; ROOT="$(cd "$(dirname "$0")" && pwd)"
SLUG="$(python3 -c "import json,re,sys;print(re.sub(r'[^a-z0-9]+','-',json.load(open(sys.argv[1])).get('slug','video').lower()).strip('-') or 'video')" "$STORY")"
MODELS="${MODELS:-$ROOT/models}"; mkdir -p "$MODELS"
K="$MODELS/kokoro"; A="$MODELS/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"
if [ ! -f "$K/kokoro-v1.0.onnx" ]; then mkdir -p "$K"
  curl -fsSL -o "$K/kokoro-v1.0.onnx" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
  curl -fsSL -o "$K/voices-v1.0.bin" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin; fi
if [ ! -f "$A/tokens.txt" ]; then
  curl -fsSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 | tar -xj -C "$MODELS"; fi
W="$ROOT/work/$SLUG"; rm -rf "$W"; mkdir -p "$W"; cp -r "$ROOT/engine/project" "$W/project"; cp -r "$ROOT/engine/src" "$W/src"
cd "$W"; mkdir -p audio out/stills out/seg out/dseg project/data
python3 "$ROOT/engine/build_script.py" "$STORY" src/script.json project/data/story.js
read -r SPEECH_END FILM_S < <(python3 "$ROOT/engine/measure.py" "$K/kokoro-v1.0.onnx" "$K/voices-v1.0.bin" src/script.json | tail -n 1)
echo "voice ends at $SPEECH_END s, film is $FILM_S s"
python3 src/narrate.py "$K/kokoro-v1.0.onnx" "$K/voices-v1.0.bin" "$A" src/script.json audio "$SPEECH_END" 1.03 "$FILM_S" | grep -a "^pass" || true
python3 -c "import json;t=json.load(open('audio/timing.json'));open('project/data/timing.js','w').write('window.TIMING='+json.dumps(t)+';')"
python3 src/stills.py project/index.html out/stills out/stills/sheet.jpg 0 0 "$FILM_S" 0.0 | tail -n 1
python3 src/sound.py audio/narration.wav out/stills/info.json audio film > out/sound.log
FRAMES=$(python3 -c "print(round($FILM_S*30))"); HALF=$(( (FRAMES + 1) / 2 ))
python3 src/render_seg.py project/index.html out/seg 0 2 "$HALF" > out/w0.log 2>&1 &
python3 src/render_seg.py project/index.html out/seg 1 2 "$HALF" > out/w1.log 2>&1
wait
tail -q -n 1 out/w0.log out/w1.log
: > out/dlist.txt
for f in out/seg/seg_*.mp4; do b=$(basename "$f")
  ffmpeg -v error -y -i "$f" -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -r 30 -video_track_timescale 30000 -an "out/dseg/$b"
  echo "file 'dseg/$b'" >> out/dlist.txt; done
ffmpeg -v error -y -f concat -safe 0 -i out/dlist.txt -c copy out/video.mp4
D="$ROOT/out/$SLUG"; mkdir -p "$D"; OUT="$D/$SLUG.mp4"
ffmpeg -v error -y -i out/video.mp4 -i audio/film_mix.wav -map 0:v -map 1:a -t "$(python3 -c "print($FILM_S-0.03)")" -c:v copy -c:a aac -b:a 256k -movflags +faststart "$OUT"
ffmpeg -v error -y -i "$OUT" -ac 1 -ar 16000 out/check.wav
python3 src/words_check.py out/check.wav src/script.json "$A" | tee "$D/words_check.txt"
ffmpeg -v error -y -i "$OUT" -vf "fps=1/4,scale=216:-2,tile=5x2" -frames:v 1 "$D/contact_sheet.jpg"
python3 - "$STORY" "$D" <<'PY'
import json, sys
s = json.load(open(sys.argv[1])); d = sys.argv[2]
tags = ' '.join(s.get('hashtags', []))
src = '\n'.join('- ' + x.get('title', '') + ' ' + x.get('url', '') for x in s.get('sources', []))
open(d + '/caption.txt', 'w').write(s.get('caption', '').strip() + '\n\n' + tags + '\n')
open(d + '/sources.txt', 'w').write(src + '\n')
json.dump(s, open(d + '/story.json', 'w'), indent=1, ensure_ascii=False)
PY
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
echo "DONE $OUT"
