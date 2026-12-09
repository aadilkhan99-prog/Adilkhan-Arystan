#!/bin/bash
# Assemble the Reels edit (segments from build-reels.sh) with Kazakh on-screen text.
set -e
S=/tmp/claude-0/s/193587854520/scratchpad
OUT=/home/user/Adilkhan-Arystan/video/dostyk-5-post-4x5.mp4
FONT=/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf
T=$S/txt; mkdir -p $T
printf 'ҚЫС.'             > $T/1.txt
printf 'ТҮН.'             > $T/2.txt
printf 'АУЛА.'            > $T/3.txt
printf 'СЫЛТАУ ЖОҚ'       > $T/4.txt
printf 'ТОҚТАМА'          > $T/5.txt

# fade in 0.35s at $1, fade out 0.4s ending at $2
A() { echo "alpha='if(lt(t,$1),0,if(lt(t,$1+0.35),(t-$1)/0.35,if(lt(t,$2-0.4),1,if(lt(t,$2),($2-t)/0.4,0))))'"; }
# white text, soft shadow, centered
D() { echo "drawtext=fontfile=$FONT:textfile=$T/$1.txt:fontsize=$2:fontcolor=white:shadowcolor=black@0.55:shadowx=0:shadowy=3:x=(w-text_w)/2:y=$3:$(A $4 $5)"; }

TXT="$(D 1 84 1180 0.7 5.6),$(D 2 84 1285 1.8 5.6),$(D 3 84 1390 2.9 5.6),$(D 4 88 1300 16.4 21.0),$(D 5 104 1290 35.2 40.9)"

ffmpeg -v error -y -f concat -safe 0 -i $S/list.txt -i $S/voice.wav -filter_complex "
[0:v]trim=0:44.27,setpts=PTS-STARTPTS,$TXT,fade=t=in:st=0:d=0.5,fade=t=out:st=43.4:d=0.87,crop=1080:1350:0:270[v];
[1:a]afade=t=out:st=43.6:d=0.67[a]" -map "[v]" -map "[a]" \
  -c:v libx264 -crf 20 -maxrate 8M -bufsize 16M -preset slow -profile:v high -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t 44.27 "$OUT"
ls -la "$OUT"
