#!/bin/bash
set -e
cd /home/claude/afl
rm -rf all && mkdir all
i=0
for d in "$@"; do for f in $(ls $d | sort); do ln -s ../$d/$f all/$(printf %05d $i).jpg; i=$((i+1)); done; done
ffmpeg -y -loglevel error -framerate 30 -i all/%05d.jpg -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart out.mp4
echo frames $i
