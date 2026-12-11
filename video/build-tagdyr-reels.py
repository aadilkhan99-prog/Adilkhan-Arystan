#!/usr/bin/env python3
"""B&W Reels: jump-rope + gym pull-up clips cut to the 'Tagdyr' voiceover, with captions."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

U = "/root/.claude/uploads/dae306e7-8827-5cdc-9754-a4c9543cbc56"
J = f"{U}/98ac7036-copy_8C25DE94-AAB9-4863-80A2-90373FE44534.mov"   # jump rope
P = f"{U}/e4c556eb-copy_6AED40B1-5E4C-466C-A337-24255B505602.mov"   # gym pull-ups (white object at bottom >0.9)
AUDIO = "/home/user/Adilkhan-Arystan/video/tagdyr-audio.m4a"
OUT = "/home/user/Adilkhan-Arystan/video/tagdyr-reels.mp4"
W = "/tmp/claude-0/s/193587854520/scratchpad/tagdyr"
os.makedirs(f"{W}/seg", exist_ok=True); os.makedirs(f"{W}/cap", exist_ok=True)
FPS, DUR = 30, 37.7

def run(cmd):
    subprocess.run(cmd, check=True)

# ---------- captions: (start, end, text) from the reference subtitles ----------
# Words: *word = yellow, !word = red, plain = white
CAPS = [
    (0.5, 1.95, "*АҚЫЛДЫМЕН СӨЙЛЕССЕҢ"), (2.0, 3.45, "*АСЫЛ СӨЗДІҢ ҚАЙМАҒЫН"), (3.5, 4.4, "АЙТАДЫ"),
    (4.5, 5.95, "!АҚЫМАҚПЕН СӨЙЛЕССЕҢ"), (6.0, 7.45, "МИҒА ҚОНБАЙТЫН *ҚАЙДАҒЫНЫ"), (7.5, 8.9, "АЙТАДЫ, ДЕЙДІ"),
    (9.0, 10.95, "!ЕСЕК ОЛ *БӘЙГЕГЕ"), (11.0, 11.95, "!ҚАТЫСПАЙДЫ"), (12.0, 13.95, "БІРАҚ ЖАРЫСТА *ЖЕҢІЛГЕН"),
    (14.0, 15.45, "*ТҰЛПАРҒА !КҮЛЕДІ ЕКЕН"), (15.5, 16.2, "ДА"), (16.5, 17.45, "ДӘЛ СОЛ СЕКІЛДІ"),
    (17.5, 18.9, "*БӘРІМІЗ ӨМІРДЕ"), (19.0, 21.4, "*ТАҒДЫР ДЕГЕН БӘЙГЕДЕМІЗ"), (22.0, 23.45, "АЛДЫМЫЗДА НЕ !КЕДЕРГІ"),
    (23.5, 24.45, "БАР ЕКЕНІН *ЕШКІМ"), (24.5, 25.4, "!БІЛМЕЙДІ"), (25.5, 26.45, "АЙТАДЫ ҒОЙ, *ЖІГІТ"),
    (26.5, 27.95, "!7 !РЕТ ҚҰЛАР"), (28.0, 29.95, "*8 *РЕТ ТҰРАР"), (30.0, 31.45, "ӘР ҚҰЛАУЫ *САБАҚ"),
    (31.5, 32.95, "ӘР ТҮРІ ӨШЕНІС"), (33.0, 33.9, "ДЕЙДІ"), (34.0, 34.95, "СОЛ ҮШІН БІРЕУДІҢ"),
    (35.0, 37.2, "*ТАҒДЫРЫНА !КҮЛМЕ, БАУЫРЫМ"),
]
FONT = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", 74)
CAP_Y = 1230                          # above the Reels UI zone
COLORS = {"*": (255, 214, 10, 255), "!": (255, 45, 45, 255), "": (255, 255, 255, 255)}

def caption_png(i, text):
    words = [(w[0], w[1:]) if w[0] in "*!" else ("", w) for w in text.split()]
    space = FONT.getlength(" ")
    tw = int(sum(FONT.getlength(t) for _, t in words) + space * (len(words) - 1)) + 40
    H = 120
    img = Image.new("RGBA", (tw, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ds, d = ImageDraw.Draw(sh), ImageDraw.Draw(img)
    x = 20
    for c, t in words:
        ds.text((x, 18), t, font=FONT, fill=(0, 0, 0, 230))
        d.text((x, 12), t, font=FONT, fill=COLORS[c], stroke_width=3, stroke_fill=(0, 0, 0, 200))
        x += FONT.getlength(t) + space
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    sh.alpha_composite(img); img = sh
    if img.width > 1020:                                    # keep inside the frame
        img = img.resize((1020, int(H * 1020 / img.width)), Image.LANCZOS)
    p = f"{W}/cap/{i:02d}.png"; img.save(p); return p

# ---------- shots: (cut_time, src, src_start, speed, z0, z1, fx, fy, flags) ----------
# src None = black frame. flags: i = punch-in on the cut, f = mirror.
# P keeps fy <= 0.9 - 0.5/z so the white object at the bottom stays out of frame.
SHOTS = [
    (0.00, J, 2.0, 0.5, 2.10, 1.85, 0.53, 0.42, "i"),    # hook: face, slow
    (2.00, P, 2.0, 1.0, 1.40, 1.45, 0.35, 0.48, ""),
    (3.50, J, 4.0, 1.5, 1.15, 1.15, 0.50, 0.50, "i"),
    (4.50, P, 5.0, 1.0, 1.90, 1.90, 0.35, 0.36, "f"),
    (6.00, J, 6.0, 2.0, 1.40, 1.40, 0.50, 0.55, ""),     # fast
    (7.50, P, 9.0, 1.0, 1.20, 1.25, 0.40, 0.45, "i"),
    (9.00, J, 9.0, 0.6, 2.00, 2.10, 0.50, 0.66, ""),     # rope + feet, slow
    (11.00, None),                                       # ҚАТЫСПАЙДЫ on black
    (12.00, P, 11.0, 1.0, 1.30, 1.60, 0.35, 0.48, ""),   # push-in
    (14.00, J, 13.0, 1.5, 1.80, 1.80, 0.52, 0.42, "f"),
    (15.50, P, 14.0, 0.5, 2.00, 2.05, 0.35, 0.37, "i"),  # slow
    (16.50, J, 16.0, 2.0, 1.05, 1.05, 0.50, 0.50, ""),   # fast
    (17.50, P, 16.0, 1.0, 1.50, 1.50, 0.35, 0.50, "i"),
    (19.00, J, 18.0, 0.6, 1.20, 1.70, 0.50, 0.48, ""),   # slow push-in
    (22.00, P, 6.5, 1.0, 1.90, 1.90, 0.35, 0.36, "f"),
    (23.50, J, 20.0, 1.5, 1.50, 1.50, 0.50, 0.50, "i"),
    (24.50, None),                                       # БІЛМЕЙДІ on black
    (25.50, P, 18.0, 1.0, 1.20, 1.20, 0.40, 0.45, ""),
    (26.50, P, 19.2, 0.6, 1.75, 1.65, 0.35, 0.45, "i"),  # 7 рет құлар: the drop, slow
    (28.00, J, 10.0, 1.0, 1.40, 1.70, 0.50, 0.48, ""),   # 8 рет тұрар
    (30.00, P, 12.0, 1.5, 1.50, 1.50, 0.35, 0.50, "i"),
    (31.50, J, 21.0, 1.0, 1.90, 1.90, 0.52, 0.42, ""),
    (33.00, P, 3.5, 1.5, 1.20, 1.20, 0.40, 0.45, "i"),
    (34.00, P, 21.0, 0.973, 1.30, 1.75, 0.32, 0.45, ""), # walks to camera, push-in to face
]

BW = ("hue=s=0,curves=all='0/0 0.18/0.12 0.5/0.52 0.82/0.9 1/1',"
      "eq=contrast=1.12:gamma=1.06,vignette=PI/4.6,noise=alls=9:allf=t")

cuts = [round(s[0] * FPS) for s in SHOTS] + [round(DUR * FPS)]
files = []
for i, sh in enumerate(SHOTS):
    n = cuts[i + 1] - cuts[i]; D = n / FPS
    fn = f"{W}/seg/{i:02d}.mp4"
    if os.path.exists(fn) and os.environ.get("REUSE_SEGMENTS"):   # captions-only rebuild
        files.append(fn); continue
    if sh[1] is None:
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s=1080x1920:r={FPS}",
             "-frames:v", str(n), "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", fn])
        files.append(fn); continue
    _, src, s0, sp, z0, z1, fx, fy, fl = sh
    zs = (f"({z1}+({z0}-{z1})*exp(-t/0.15))" if "i" in fl else f"({z0}+({z1}-{z0})*t/{D})")
    fxx = 1 - fx if "f" in fl else fx
    speed = f"setpts=(PTS-STARTPTS)/{sp},framerate=fps={FPS}," if sp < 1 else \
            (f"setpts=(PTS-STARTPTS)/{sp},fps={FPS}," if sp > 1 else "")
    vf = (f"fps={FPS},{speed}" + ("hflip," if "f" in fl else "") +
          f"scale=w='2*trunc(540*{zs})':h='2*trunc(960*{zs})':eval=frame:flags=bicubic,"
          f"crop=1080:1920:x='max(0,min(iw-1080,{fxx}*iw-540))':y='max(0,min(ih-1920,{fy}*ih-960))',"
          f"setsar=1,{BW},format=yuv420p")
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(s0), "-i", src, "-vf", vf, "-frames:v", str(n),
         "-an", "-c:v", "libx264", "-crf", "15", "-preset", "fast", fn])
    files.append(fn)
open(f"{W}/list.txt", "w").writelines(f"file '{p}'\n" for p in files)

# ---------- final: captions over the cut, voiceover audio ----------
inputs, fc, last = ["-f", "concat", "-safe", "0", "-i", f"{W}/list.txt", "-i", AUDIO], [], "[0:v]"
for k, (a, b, text) in enumerate(CAPS):
    p = caption_png(k, text)
    inputs += ["-loop", "1", "-t", str(DUR), "-i", p]
    idx = k + 2
    fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={a}:d=0.15:alpha=1,fade=t=out:st={b-0.15}:d=0.15:alpha=1[c{k}]")
    fc.append(f"{last}[c{k}]overlay=x=(W-w)/2:y={CAP_Y}:enable='between(t,{a},{b})'[v{k}]")
    last = f"[v{k}]"
fc.append(f"{last}fade=t=in:st=0:d=0.25,fade=t=out:st={DUR-0.8}:d=0.8,format=yuv420p[vout]")
fc.append(f"[1:a]atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=out:st={DUR-0.8}:d=0.8[aout]")
run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
     "-c:v", "libx264", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M", "-preset", "slow", "-profile:v", "high",
     "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), OUT])
print("done", OUT)
