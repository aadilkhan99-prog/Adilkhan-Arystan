#!/usr/bin/env python3
"""Clean up the voice from the uploaded clip and cut the dips + pull-up angles to it."""
import os, subprocess

U = "/root/.claude/uploads/dae306e7-8827-5cdc-9754-a4c9543cbc56"
VOICE_SRC = f"{U}/41ddabe5-copy_FE64AAAF-FD6E-4342-98E2-3A6391CFF61E.mov"
TURNIK = f"{U}/33b05cd6-copy_C9F37F56-50CB-4BD7-95FC-5DF425343B8B.mov"
DIPS = f"{U}/0cfb8013-copy_1876583B-9AE8-49B7-8541-A077C64705C1.mov"
OUT = "/home/user/Adilkhan-Arystan/video/dauys-montage-reels.mp4"
VOICE_OUT = "/home/user/Adilkhan-Arystan/video/dauys-clean.m4a"
W = "/tmp/claude-0/s/193587854520/scratchpad/vmont"
os.makedirs(W, exist_ok=True)
FPS = 30

def run(cmd):
    subprocess.run(cmd, check=True)

# 1) Voice: the recording is boomy (heavy <300 Hz) and dull (weak >3 kHz).
VOICE_FX = ",".join([
    "pan=mono|c0=0.5*c0+0.5*c1",
    "highpass=f=95:poles=2", "highpass=f=95:poles=2",          # rumble / wind
    "afftdn=nr=14:nf=-42:tn=1",                                 # broadband noise
    "equalizer=f=180:t=q:w=1.0:g=-4",                           # boom
    "equalizer=f=320:t=q:w=1.2:g=-3",                           # mud
    "equalizer=f=3000:t=q:w=1.0:g=4",                           # clarity
    "equalizer=f=5000:t=q:w=1.2:g=2",                           # presence
    "highshelf=f=8500:g=5",                                     # air / brightness
    "deesser=i=0.4",
    "acompressor=threshold=-24dB:ratio=3.5:attack=6:release=110:makeup=3",
    "loudnorm=I=-14:TP=-1.5:LRA=7",
    "alimiter=limit=0.89:level=disabled",
    "aformat=sample_rates=48000:channel_layouts=stereo",
])
run(["ffmpeg", "-v", "error", "-y", "-i", VOICE_SRC, "-vn", "-af", VOICE_FX, "-c:a", "pcm_s16le", f"{W}/voice.wav"])

COLOR = "eq=contrast=1.08:saturation=0.92:gamma=1.05,colorbalance=rs=0.02:bs=-0.02:rh=0.02:bh=-0.03"
BW = "hue=s=0,curves=all='0/0.02 0.25/0.31 0.6/0.68 1/1',eq=contrast=1.15"

# angle: (zoom, fx, fy, mirror, tilt)
ANG = {
    "t-wide": (1.00, 0.50, 0.50, False, 0), "t-medium": (1.50, 0.28, 0.45, False, 0),
    "t-close": (2.10, 0.28, 0.31, False, 0), "t-side": (1.75, 0.28, 0.40, True, 5),
    "t-face": (1.85, 0.25, 0.40, False, 0),
    "d-wide": (1.00, 0.50, 0.50, False, 0), "d-medium": (1.40, 0.59, 0.48, False, 0),
    "d-close": (2.00, 0.59, 0.37, False, 0), "d-side": (1.70, 0.59, 0.52, True, -5),
}

# (src, src_start, out_duration, angle, speed, punch, look) — pull-ups first, then dips;
# cuts land on the voice pauses (11.2, 18.8, 23.75, 24.9, 28.4)
SHOTS = [
    (TURNIK, 0.0, 2.6, "t-wide", 1.0, False, "color"),
    (TURNIK, 3.0, 2.5, "t-medium", 1.0, True, "color"),
    (TURNIK, 6.0, 2.5, "t-close", 1.0, True, "color"),
    (TURNIK, 8.5, 2.5, "t-side", 1.0, False, "color"),
    (TURNIK, 11.0, 1.1, "t-medium", 1.0, True, "color"),
    (TURNIK, 13.5, 2.5, "t-close", 1.0, True, "color"),
    (TURNIK, 16.0, 2.5, "t-wide", 1.0, False, "color"),
    (TURNIK, 18.5, 2.6, "t-side", 1.0, False, "color"),
    (DIPS, 15.0, 2.5, "d-wide", 1.0, True, "color"),
    (DIPS, 17.5, 2.45, "d-medium", 1.0, True, "color"),
    (DIPS, 20.0, 1.15, "d-close", 1.0, True, "color"),
    (DIPS, 21.2, 3.5, "d-side", 1.0, False, "color"),
    (DIPS, 19.0, 1.9, "d-medium", 0.5, True, "bw"),        # slow-mo finish
]
DUR = round(sum(s[2] for s in SHOTS), 3)

def chain(name, punch, look):
    z, fx, fy, mir, tilt = ANG[name]
    zs = f"({z}+{z*0.18:.3f}*exp(-t/0.15))" if punch else str(z)
    fxx = 1 - fx if mir else fx
    return ((f"hflip," if mir else "") +
            f"scale=w='2*trunc(540*{zs})':h='2*trunc(960*{zs})':eval=frame:flags=bicubic," +
            (f"rotate={tilt}*PI/180:c=black," if tilt else "") +
            f"crop=1080:1920:x='max(0,min(iw-1080,{fxx}*iw-540))':y='max(0,min(ih-1920,{fy}*ih-960))',"
            f"setsar=1,{BW if look == 'bw' else COLOR},noise=alls=4:allf=t,format=yuv420p")

files, t = [], 0.0
for i, (src, s0, d, name, sp, punch, look) in enumerate(SHOTS):
    n = round((t + d) * FPS) - round(t * FPS); t += d
    fn = f"{W}/s{i:02d}.mp4"
    speed = f"setpts=(PTS-STARTPTS)/{sp},framerate=fps={FPS}," if sp != 1.0 else ""
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(s0), "-i", src, "-vf",
         f"fps={FPS},{speed}" + chain(name, punch, look),
         "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "15", "-preset", "fast", fn])
    files.append(fn)
open(f"{W}/list.txt", "w").writelines(f"file '{p}'\n" for p in files)

run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/list.txt", "-i", f"{W}/voice.wav",
     "-filter_complex", f"[0:v]fade=t=in:st=0:d=0.4,fade=t=out:st={DUR-0.5}:d=0.5[v];"
                        f"[1:a]atrim=0:{DUR},afade=t=out:st={DUR-0.4}:d=0.4[a]",
     "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M",
     "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
     "-movflags", "+faststart", "-t", str(DUR), OUT])
run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/voice.wav", "-c:a", "aac", "-b:a", "192k", VOICE_OUT])
print("done", DUR)
