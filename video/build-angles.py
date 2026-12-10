#!/usr/bin/env python3
"""Four virtual camera angles cut from the dips and pull-up clips (punch-ins, mirror, tilt)."""
import os, subprocess

SRC = "/root/.claude/uploads/dae306e7-8827-5cdc-9754-a4c9543cbc56/33b05cd6-copy_C9F37F56-50CB-4BD7-95FC-5DF425343B8B.mov"
OUT = "/home/user/Adilkhan-Arystan/video/brusya-turnik-angles.mp4"
DIPS = "/root/.claude/uploads/dae306e7-8827-5cdc-9754-a4c9543cbc56/0cfb8013-copy_1876583B-9AE8-49B7-8541-A077C64705C1.mov"
PREVIEW = "/home/user/Adilkhan-Arystan/video/turnik-4-angles-preview.jpg"
W = "/tmp/claude-0/s/193587854520/scratchpad/angles"
os.makedirs(W, exist_ok=True)
FPS = 30

COLOR = "eq=contrast=1.08:saturation=0.92:gamma=1.05,colorbalance=rs=0.02:bs=-0.02:rh=0.02:bh=-0.03"

# Angles: (zoom, fx, fy, mirror, tilt_deg); subject is left of centre (x≈0.27)
ANG = {
    "1-wide":   (1.00, 0.50, 0.50, False, 0),   # whole yard
    "2-medium": (1.50, 0.28, 0.45, False, 0),   # full body
    "3-close":  (2.10, 0.28, 0.31, False, 0),   # upper body at the bar
    "4-side":   (1.75, 0.28, 0.40, True,  5),   # mirrored + tilted, reads as another side
}

# Cuts: (start, angle, punch-in on the cut)
CUTS = [(0.0, "1-wide", False), (3.0, "2-medium", True), (6.0, "3-close", True),
        (8.5, "4-side", False), (11.0, "2-medium", True), (13.5, "3-close", False),
        (16.0, "1-wide", True), (18.5, "4-side", False), (21.0, "3-close", True),
        (23.5, "2-medium", False), (26.0, "1-wide", False), (27.3, "3-close-end", True)]
ANG["3-close-end"] = (1.85, 0.25, 0.40, False, 0)   # face as he walks up
ANG.update({   # dips clip: subject at x≈0.59
    "d1-wide":   (1.00, 0.50, 0.50, False, 0),
    "d2-medium": (1.40, 0.59, 0.48, False, 0),
    "d3-close":  (2.00, 0.59, 0.37, False, 0),
    "d4-side":   (1.70, 0.59, 0.52, True,  -5),
})
# Combined timeline: (src, src_start, duration, angle, punch)
SHOTS = [(DIPS, 15.0, 2.5, "d1-wide", False), (DIPS, 17.5, 2.5, "d2-medium", True),
         (DIPS, 20.0, 2.0, "d3-close", True), (DIPS, 22.0, 2.9, "d4-side", False)]
TURNIK_END = 29.5
for i, (st, name, punch) in enumerate(CUTS):
    nxt = CUTS[i + 1][0] if i + 1 < len(CUTS) else TURNIK_END
    SHOTS.append((SRC, st, nxt - st, name, punch))
DUR = sum(sh[2] for sh in SHOTS)

def chain(name, punch):
    z, fx, fy, mir, tilt = ANG[name]
    zs = f"({z}+{z*0.18:.3f}*exp(-t/0.15))" if punch else str(z)
    f = "hflip," if mir else ""
    fxx = 1 - fx if mir else fx
    r = f"rotate={tilt}*PI/180:c=black," if tilt else ""
    return (f"{f}scale=w='2*trunc(540*{zs})':h='2*trunc(960*{zs})':eval=frame:flags=bicubic,{r}"
            f"crop=1080:1920:x='max(0,min(iw-1080,{fxx}*iw-540))':y='max(0,min(ih-1920,{fy}*ih-960))',"
            f"setsar=1,{COLOR},noise=alls=4:allf=t,format=yuv420p")

def run(cmd):
    subprocess.run(cmd, check=True)

# preview: one frame per angle at 7.4 s
pv = []
for i, name in enumerate(["1-wide", "2-medium", "3-close", "4-side"]):
    p = f"{W}/pv{i}.png"
    run(["ffmpeg", "-v", "error", "-y", "-ss", "7.4", "-i", SRC, "-frames:v", "1", "-vf",
         chain(name, False) + f",scale=360:-1,drawtext=fontfile=/usr/share/fonts/opentype/inter/InterDisplay-Black.otf:"
         f"text='{i+1}':x=16:y=12:fontsize=48:fontcolor=0xFFD60A:borderw=3:bordercolor=black", p])
    pv.append(p)
run(["ffmpeg", "-v", "error", "-y"] + sum([["-i", p] for p in pv], []) +
    ["-filter_complex", "hstack=4", "-q:v", "2", PREVIEW])

# edit
files = []
t = 0.0
for i, (src, s0, d, name, punch) in enumerate(SHOTS):
    n = round((t + d) * FPS) - round(t * FPS); t += d
    fn = f"{W}/c{i:02d}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(s0), "-i", src, "-vf", f"fps={FPS}," + chain(name, punch),
         "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "15", "-preset", "fast", fn])
    files.append(fn)
open(f"{W}/clist.txt", "w").writelines(f"file '{p}'\n" for p in files)
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/clist.txt",
     "-vf", f"fade=t=in:st=0:d=0.4,fade=t=out:st={DUR-0.5}:d=0.5", "-an",
     "-c:v", "libx264", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M", "-preset", "medium",
     "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", str(DUR), OUT])
print("done", DUR)
