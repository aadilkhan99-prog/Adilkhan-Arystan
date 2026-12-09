#!/usr/bin/env python3
"""Dynamic edit of the gym clips (speed ramps, punch-ins, flips, tilts, black frames) cut to the voiceover from the reference video,
with word-by-word Kazakh captions (heavy font, yellow / red)."""
import os, subprocess
from PIL import ImageFont

U = "/root/.claude/uploads/dae306e7-8827-5cdc-9754-a4c9543cbc56"
A = f"{U}/16a1e652-copy_2D2B08FC-C733-4C5A-ACD7-D0B50570AF1B.mov"   # standing
B = f"{U}/0cfb8013-copy_1876583B-9AE8-49B7-8541-A077C64705C1.mov"   # dips
C = f"{U}/6ed81c56-copy_F5CB1737-660A-4489-AB1E-AE8E01637891.mov"   # pull-ups
REF = f"{U}/6dae2a88-copy_AE92732D-085E-4BD4-A2C5-E8DB830515F5.mov" # voiceover source
OUT = "/home/user/Adilkhan-Arystan/video/ojyn-sozine-gym-edit.mp4"
W_DIR = "/tmp/claude-0/s/193587854520/scratchpad/vogym2"
os.makedirs(f"{W_DIR}/seg", exist_ok=True); os.makedirs(f"{W_DIR}/txt", exist_ok=True)
DUR = 25.0

FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
YELLOW, RED, WHITE = "0xFFD60A", "0xFF2D2D", "0xFFFFFF"
BIG, SMALL, LINE2 = 104, 46, 84
TOP = 520                     # caption block top (inside Reels safe area)

# Phrases: (end_time, [(text, appear_time, role)])
#  B = big yellow word on line 1, s = small white word on line 1,
#  H = word on a red box on line 2, W = big white word on line 2
PHRASES = [
    (0.95, [("БІЗДЕ", 0.0, "B"), ("не", 0.30, "s"), ("ДЕП", 0.33, "H")]),
    (2.25, [("СОВПАДЕНИЕ", 1.0, "B")]),
    (4.40, [("ОДАН", 3.0, "B"), ("кейін", 3.33, "s"), ("СЛУЧАЙНОСТЬ", 3.67, "H")]),
    (6.25, [("МЫНАУ", 5.0, "B"), ("дүниеде", 5.33, "s"), ("ШЕ", 6.0, "W")]),
    (8.30, [("КЕЗДЕЙСОҚТЫҚ", 6.33, "B"), ("БОЛМАЙДЫ", 7.67, "W")]),
    (10.62, [("КІМ", 9.33, "B"), ("неге", 9.67, "s"), ("НИЕТТЕНЕДІ", 10.0, "W")]),
    (11.97, [("ҚҰДАЙ", 10.67, "B"), ("оны", 11.0, "s"), ("АЛДЫНАН", 11.33, "H"), ("БЕРЕДІ", 11.67, "W")]),
    (12.62, [("ТҮСІНДІҢІЗ", 12.0, "B")]),
    (13.97, [("БҰРЫН", 12.67, "B"), ("ойлайтын", 13.0, "s"), ("ҒОЙ", 13.67, "H")]),
    (14.64, [("ҚАЗАҚ", 14.0, "B"), ("айтатын", 14.33, "s")]),
    (15.95, [("ЖАҚСЫ", 14.67, "B"), ("ойла", 15.0, "s"), ("ДЕЙДІ", 15.33, "H")]),
    (18.28, [("СЕНІҢ", 16.0, "B"), ("ойың", 16.33, "s"), ("СӨЗІҢЕ", 17.0, "H"), ("АЙНАЛАДЫ", 17.33, "W")]),
    (19.62, [("СӨЗІҢ", 18.33, "B"), ("ісіңе", 18.67, "s"), ("АЙНАЛАДЫ", 19.33, "W")]),
    (21.62, [("ІСІҢ", 19.67, "B"), ("сенің", 20.0, "s"), ("ӘДЕТІҢЕ", 20.33, "H"), ("АЙНАЛАДЫ", 21.0, "W")]),
    (23.28, [("ӘДЕТ", 21.67, "B"), ("не", 22.2, "s"), ("СЕНІҢ", 22.33, "H"), ("СОРЫҢ", 22.67, "W")]),
    (24.90, [("НЕ", 23.33, "B"), ("БАҒЫҢ", 23.67, "W")]),
]

SIZE = {"B": BIG, "s": SMALL, "H": LINE2, "W": LINE2}
fonts = {k: ImageFont.truetype(FONT, v) for k, v in SIZE.items()}
GAP, BOX = 18, 10

def width(t, r):
    return fonts[r].getlength(t) + (2 * BOX if r == "H" else 0)

def drawtexts():
    out, n = [], 0
    for end, words in PHRASES:
        l1 = [w for w in words if w[2] in "Bs"]
        l2 = [w for w in words if w[2] in "HW"]
        for line, y_base in ((l1, TOP), (l2, TOP + BIG + 26)):
            if not line:
                continue
            total = sum(width(t, r) for t, _, r in line) + GAP * (len(line) - 1)
            x = (1080 - total) / 2
            for t, a, r in line:
                n += 1
                fn = f"{W_DIR}/txt/{n}.txt"
                open(fn, "w").write(t)
                y = y_base + (BIG - SIZE[r] - 10 if r == "s" else 0)
                color = {"B": YELLOW, "s": WHITE, "H": WHITE, "W": WHITE}[r]
                bx = BOX if r == "H" else 0
                # quick fade + 18px slide-up on appear, hard cut at phrase end
                alpha = f"if(lt(t,{a}),0,if(lt(t,{a}+0.1),(t-{a})/0.1,1))"
                yexp = f"{y + bx}+18*max(0,1-(t-{a})/0.12)"
                box = f":box=1:boxcolor={RED}:boxborderw={BOX}" if r == "H" else ""
                border = "" if r == "H" else ":borderw=3:bordercolor=black@0.5"
                out.append(
                    f"drawtext=fontfile={FONT}:textfile={fn}:fontsize={SIZE[r]}:fontcolor={color}"
                    f"{box}{border}:shadowcolor=black@0.55:shadowx=0:shadowy=4"
                    f":x={x + bx:.1f}:y='{yexp}':alpha='{alpha}':enable='between(t,{a},{end})'")
                x += width(t, r) + GAP
    return ",".join(out)

COLOR = "eq=contrast=1.08:saturation=0.92:gamma=1.04,colorbalance=rs=0.02:bs=-0.02:rh=0.02:bh=-0.03"
BW = "hue=s=0,curves=all='0/0.02 0.25/0.31 0.6/0.68 1/1',eq=contrast=1.15"

G1 = f"{U}/c6e1ea15-copy_88B75CA6-1246-4096-AF5F-BDAC10B76256.mov"  # leg extension
G2 = f"{U}/73141248-copy_6BCCE282-3174-4B5F-95AC-EED92D0ECECE.mov"  # shoulder press (blob at bottom: fy 0.43 keeps crop above it)
G3 = f"{U}/6af48c54-copy_CC5BB272-0C74-44B2-8326-B01C6E20BE0D.mov"  # gym pull-ups

# Shots: (cut_time, src, src_start, speed, z0, z1, fx, fy, look, flags)
#  src None = black frame; flags: i = impact zoom-in on cut, f = mirror, r+/r- = tilt
SHOTS = [
    (0.00, None),                                                        # БІЗДЕ не ДЕП on black
    (0.95, G1, 5.0,   0.6, 1.30, 1.05, 0.60, 0.60, "bw",    "i"),        # СОВПАДЕНИЕ, slow
    (2.95, G1, 7.0,   1.0, 1.60, 1.65, 0.62, 0.68, "color", ""),         # ОДАН кейін СЛУЧАЙНОСТЬ
    (4.40, G1, 12.0,  3.0, 1.35, 1.15, 0.60, 0.65, "color", "i"),        # fast
    (5.00, G1, 15.0,  2.0, 1.25, 1.25, 0.60, 0.65, "color", "r+"),       # МЫНАУ дүниеде ШЕ, fast
    (6.33, G2, 4.0,   1.0, 1.75, 1.50, 0.50, 0.43, "color", "i"),        # КЕЗДЕЙСОҚТЫҚ
    (7.67, G2, 5.34,  1.0, 1.95, 1.95, 0.50, 0.43, "color", ""),         # БОЛМАЙДЫ, tight
    (8.30, G2, 6.0,   0.5, 1.50, 1.60, 0.50, 0.43, "bw",    ""),         # slow-mo
    (9.33, G2, 8.0,   1.5, 1.50, 1.50, 0.50, 0.43, "color", "f"),        # КІМ неге НИЕТТЕНЕДІ, fast
    (10.67, G2, 10.05, 1.0, 1.70, 1.90, 0.50, 0.43, "color", ""),        # ҚҰДАЙ оны АЛДЫНАН БЕРЕДІ
    (12.00, None),                                                       # ТҮСІНДІҢІЗ on black
    (12.67, G2, 12.0, 0.6, 1.55, 1.60, 0.50, 0.43, "bw",    "i"),        # БҰРЫН ойлайтын ҒОЙ, slow
    (14.00, G3, 1.0,  2.0, 1.05, 1.05, 0.40, 0.45, "color", ""),         # ҚАЗАҚ айтатын, fast
    (14.67, G3, 3.0,  1.5, 1.25, 1.10, 0.40, 0.45, "color", "i"),        # ЖАҚСЫ ойла ДЕЙДІ
    (16.00, G3, 6.0,  1.0, 1.45, 1.45, 0.40, 0.35, "color", ""),         # СЕНІҢ ойың
    (17.00, G3, 7.0,  1.0, 1.25, 1.30, 0.42, 0.40, "color", "f r-"),     # СӨЗІҢЕ АЙНАЛАДЫ
    (18.33, G1, 25.0, 1.5, 1.60, 1.60, 0.62, 0.68, "color", ""),         # СӨЗІҢ ісіңе АЙНАЛАДЫ, fast
    (19.67, G3, 9.0,  1.0, 1.20, 1.45, 0.40, 0.40, "color", ""),         # ІСІҢ сенің ӘДЕТІҢЕ АЙНАЛАДЫ, push-in
    (21.67, G3, 12.0, 0.5, 1.40, 1.30, 0.40, 0.40, "bw",    "i"),        # ӘДЕТ не СЕНІҢ СОРЫҢ, slow-mo
    (23.33, None),                                                       # НЕ on black
    (23.67, G3, 23.9, 1.0, 1.20, 1.35, 0.45, 0.45, "bw",    ""),         # БАҒЫҢ, walks to camera
]

def run(cmd):
    subprocess.run(cmd, check=True)

FPS = 30
files = []
cuts = [round(sh[0] * FPS) for sh in SHOTS] + [round(DUR * FPS)]
for i, sh in enumerate(SHOTS):
    nfr = cuts[i + 1] - cuts[i]
    D = nfr / FPS
    fn = f"{W_DIR}/seg/{i:02d}.mp4"
    if sh[1] is None:
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s=1080x1920:r={FPS}:d={D}",
             "-frames:v", str(nfr), "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", fn])
        files.append(fn); continue
    _, src, s, sp, z0, z1, fx, fy, look, flags = sh
    e = s + D * sp + 0.2
    slow = "framerate=fps=30," if sp < 1 else ""
    g = BW if look == "bw" else COLOR
    if "i" in flags:   # fast ease-out from z0 to z1: punch on the cut
        zs = f"({z1}+({z0}-{z1})*exp(-t/0.15))"
    else:
        zs = f"({z0}+({z1}-{z0})*t/{D})"
    flip = "hflip," if "f" in flags.split() or flags == "f" else ""
    rot = ""
    if "r+" in flags: rot = "rotate=4*PI/180:c=black,"
    if "r-" in flags: rot = "rotate=-4*PI/180:c=black,"
    f = (f"[0:v]trim={s}:{e},setpts=(PTS-STARTPTS)/{sp},{slow}fps={FPS},{flip}"
         f"scale=w='2*trunc(540*{zs})':h='2*trunc(960*{zs})':eval=frame:flags=bicubic,{rot}"
         f"crop=1080:1920:x='max(0,min(iw-1080,{fx}*iw-540))':y='max(0,min(ih-1920,{fy}*ih-960))',"
         f"setsar=1,{g},noise=alls=5:allf=t,format=yuv420p[v]")
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", f, "-map", "[v]",
         "-frames:v", str(nfr), "-an", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-r", str(FPS), fn])
    files.append(fn)

with open(f"{W_DIR}/list.txt", "w") as fh:
    fh.writelines(f"file '{p}'\n" for p in files)

vf = (f"[0:v]trim=0:{DUR},setpts=PTS-STARTPTS,{drawtexts()},"
      f"fade=t=out:st={DUR-0.5}:d=0.5[v];"
      f"[1:a]atrim=0:{DUR},asetpts=PTS-STARTPTS,afade=t=out:st={DUR-0.6}:d=0.6[a]")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W_DIR}/list.txt",
     "-i", REF, "-filter_complex", vf, "-map", "[v]", "-map", "[a]",
     "-c:v", "libx264", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M", "-preset", "slow",
     "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(FPS),
     "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), OUT])
print("done", OUT)
