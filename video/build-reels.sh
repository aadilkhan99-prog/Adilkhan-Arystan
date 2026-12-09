#!/bin/bash
# Build the Reels edit: speed ramps, punch-in/zoom framing, B&W sections, natural grade.
set -e
cd /tmp/claude-0/s/193587854520/scratchpad
mkdir -p seg
U=/root/.claude/uploads/dae306e7-8827-5cdc-9754-a4c9543cbc56
A="$U/16a1e652-copy_2D2B08FC-C733-4C5A-ACD7-D0B50570AF1B.mov"
B="$U/0cfb8013-copy_1876583B-9AE8-49B7-8541-A077C64705C1.mov"
C="$U/6ed81c56-copy_F5CB1737-660A-4489-AB1E-AE8E01637891.mov"

COLOR="eq=contrast=1.06:saturation=0.88:gamma=1.06,colorbalance=rs=0.02:bs=-0.02:rh=0.02:bh=-0.03"
BW="hue=s=0,curves=all='0/0.02 0.25/0.33 0.6/0.68 1/1',eq=contrast=1.12"

# seg idx src start end speed z0 z1 fx fy look
seg() {
  local i=$1 src=$2 s=$3 e=$4 sp=$5 z0=$6 z1=$7 fx=$8 fy=$9 look=${10}
  local D; D=$(python3 -c "print(round(($e-$s)/$sp,4))")
  local slow=""
  if python3 -c "import sys; sys.exit(0 if $sp<1 else 1)"; then slow="framerate=fps=30,"; fi
  local g=$COLOR; [ "$look" = bw ] && g=$BW
  ffmpeg -v error -y -i "$src" -filter_complex "
  [0:v]trim=$s:$e,setpts=(PTS-STARTPTS)/$sp,${slow}fps=30,
  scale=w='2*trunc(540*($z0+($z1-$z0)*t/$D))':h='2*trunc(960*($z0+($z1-$z0)*t/$D))':eval=frame:flags=bicubic,
  crop=1080:1920:x='max(0,min(iw-1080,$fx*iw-540))':y='max(0,min(ih-1920,$fy*ih-960))',
  setsar=1,$g,noise=alls=5:allf=t,format=yuv420p,trim=0:$D[v]" \
  -map "[v]" -an -c:v libx264 -crf 15 -preset fast -r 30 seg/$i.mp4
  echo "seg $i: $(ffprobe -v error -show_entries format=duration -of csv=p=0 seg/$i.mp4)s (target $D)"
}

#   i  src start end   speed z0   z1   fx   fy   look
seg 01 "$A" 0     1.32  0.6  1.0  1.08 0.42 0.50 bw   &   # wide, slow, calm open
seg 02 "$A" 1.32  4.97  1.0  1.45 1.55 0.42 0.42 bw   &   # punch-in on face
seg 03 "$B" 0.5   4.05  1.0  1.05 1.12 0.47 0.45 color &  # talking, medium
seg 04 "$B" 4.05  8.65  1.0  1.55 1.55 0.47 0.40 color    # close-up
wait
seg 05 "$B" 12.5  16.5  2.0  1.0  1.0  0.5  0.5  color &  # fast walk to bars
seg 06 "$B" 16.5  21.7  1.0  1.0  1.25 0.5  0.55 color &  # dips, slow push-in
seg 07 "$C" 0     6.6   1.5  1.0  1.1  0.40 0.40 color &  # pull-ups fast
seg 08 "$C" 6.6   10.0  1.0  1.5  1.5  0.38 0.33 color    # pull-ups tight
wait
seg 09 "$B" 21.7  24.9  0.6  1.3  1.4  0.5  0.55 bw   &   # dips slow-mo B&W
seg 10 "$C" 10.0  13.4  0.5  1.0  1.3  0.40 0.42 color &  # last rep slow-mo, push-in
seg 11 "$C" 13.4  15.37 0.64 1.15 1.35 0.30 0.50 bw       # walk-off B&W
wait

ls seg/*.mp4 | sort | sed "s/^/file '/;s/$/'/" > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i voice.wav -filter_complex "
[0:v]trim=0:44.27,setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.5,fade=t=out:st=43.4:d=0.87[v];
[1:a]afade=t=out:st=43.6:d=0.67[a]" -map "[v]" -map "[a]" \
  -c:v libx264 -crf 20 -maxrate 8M -bufsize 16M -preset slow -profile:v high -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t 44.27 \
  /home/user/Adilkhan-Arystan/video/dostyk-5-reels.mp4
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height -of compact /home/user/Adilkhan-Arystan/video/dostyk-5-reels.mp4
