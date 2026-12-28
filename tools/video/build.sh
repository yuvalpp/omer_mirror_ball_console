#!/usr/bin/env bash
# Rebuilds the presentation video from the STEP model. Needs Python, Node, Chrome and ffmpeg. About an hour on two cores.
set -e
cd "$(dirname "$0")"; mkdir -p out web
python3 export.py; python3 bake.py; python3 music.py
(cd web; npm install)
(cd web; exec python3 -m http.server 8123 --bind 127.0.0.1 >/dev/null 2>&1) & srv=$!; trap "kill $srv" EXIT; sleep 1
S="party1 lift explode spin lower cord brain party2"
(cd web; node shot.mjs film $S)
for k in $S; do echo "file 'out/$k.mp4'"; done > list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy out/silent.mp4
ffmpeg -y -loglevel error -i out/silent.mp4 -i music.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-16:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -movflags +faststart -shortest out/orbit-3.1-video.mp4
