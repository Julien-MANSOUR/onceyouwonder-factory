#!/usr/bin/env bash
# Makes one finished video from an episode folder. Usage: ./make_video.sh episodes/portal 35.2 37
# Arguments: episode folder, second at which the voice must end, film length in seconds.
set -euo pipefail
EP="$1"; SPEECH_END="$2"; FILM_S="$3"
MODELS="${MODELS:-$PWD/models}"
mkdir -p "$MODELS"
K="$MODELS/kokoro"; A="$MODELS/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"
if [ ! -f "$K/kokoro-v1.0.onnx" ]; then mkdir -p "$K"
  curl -fsSL -o "$K/kokoro-v1.0.onnx" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
  curl -fsSL -o "$K/voices-v1.0.bin" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin; fi
if [ ! -f "$A/tokens.txt" ]; then
  curl -fsSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 | tar -xj -C "$MODELS"; fi
cd "$EP"; NAME="$(basename "$EP")"
mkdir -p audio out/stills out/seg out/dseg out/deliver project/data
python3 src/make_script.py
python3 src/narrate.py "$K/kokoro-v1.0.onnx" "$K/voices-v1.0.bin" "$A" src/script.json audio "$SPEECH_END" 1.03 "$FILM_S"
python3 -c "import json;t=json.load(open('audio/timing.json'));open('project/data/timing.js','w').write('window.TIMING='+json.dumps(t)+';')"
python3 src/stills.py project/index.html out/stills out/stills/sheet.jpg 0 0 "$FILM_S" 0.0
python3 src/sound.py audio/narration.wav out/stills/info.json audio film
FRAMES=$(python3 -c "print(round($FILM_S*30))"); HALF=$(( (FRAMES + 1) / 2 ))
rm -f out/seg/*
python3 src/render_seg.py project/index.html out/seg 0 2 "$HALF" > out/w0.log 2>&1 &
python3 src/render_seg.py project/index.html out/seg 1 2 "$HALF" > out/w1.log 2>&1
wait
tail -n 1 out/w0.log out/w1.log
: > out/dlist.txt
for f in out/seg/seg_*.mp4; do b=$(basename "$f")
  ffmpeg -v error -y -i "$f" -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -r 30 -video_track_timescale 30000 -an "out/dseg/$b"
  echo "file 'dseg/$b'" >> out/dlist.txt; done
ffmpeg -v error -y -f concat -safe 0 -i out/dlist.txt -c copy out/video.mp4
OUT="out/deliver/$NAME.mp4"
ffmpeg -v error -y -i out/video.mp4 -i audio/film_mix.wav -map 0:v -map 1:a -t "$(python3 -c "print($FILM_S-0.03)")" -c:v copy -c:a aac -b:a 256k -movflags +faststart "$OUT"
ffmpeg -v error -y -i "$OUT" -ac 1 -ar 16000 out/check.wav
python3 src/words_check.py out/check.wav src/script.json "$A" | tee out/words_check.txt
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
echo "DONE $OUT"
