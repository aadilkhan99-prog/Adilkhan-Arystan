#!/usr/bin/env python3
"""'Күнделікті қадам' Reels: purple-gym pull-ups + jump rope cut to the voiceover.
Style: 'training log' HUD — monospace typewriter captions with a lime accent, step counter and
progress line, split-screen comparisons, a 1.01^365 card, and a colour drain during the
'comparison' section that snaps back on 'тұр да'."""
import os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

U = "/root/.claude/uploads/dae306e7-8827-5cdc-9754-a4c9543cbc56"
G = f"{U}/d381b2a7-copy_0BACA233-8B9C-4D35-9E81-5A5E916100F1.mov"  # purple gym pull-ups; walks to camera 22-25.5
J = f"{U}/98ac7036-copy_8C25DE94-AAB9-4863-80A2-90373FE44534.mov"  # jump rope
AUDIO = "/home/user/Adilkhan-Arystan/video/kundelikti-audio.m4a"
OUT = "/home/user/Adilkhan-Arystan/video/kundelikti-reels.mp4"
W = "/tmp/claude-0/s/193587854520/scratchpad/kundelikti"
for d in ("seg", "cap", "card"):
    os.makedirs(f"{W}/{d}", exist_ok=True)
FPS, DUR = 30, 45.6
REUSE = bool(os.environ.get("REUSE_SEGMENTS"))
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"
if not os.path.exists(MONO):
    MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"
LIME, WHITE = (198, 255, 61, 255), (255, 255, 255, 255)

def run(cmd):
    subprocess.run(cmd, check=True)

COLOR = "eq=contrast=1.1:saturation=1.15:gamma=1.02,colorbalance=rs=-0.02:bs=0.03:gh=0.02"
GREY = "eq=saturation=0.12:contrast=0.9:brightness=-0.06:gamma=0.95"

def view(src, s0, sp, z0, z1, fx, fy, fl, look, D, w=1080, h=1920):
    """Filter chain producing one w x h view of src (speed, zoom, look)."""
    zs = f"({z1}+({z0}-{z1})*exp(-t/0.15))" if "i" in fl else f"({z0}+({z1}-{z0})*t/{D})"
    flash = ",eq=brightness='0.2*exp(-t/0.1)':eval=frame" if "i" in fl else ""
    speed = (f"setpts=(PTS-STARTPTS)/{sp},framerate=fps={FPS}," if sp < 1 else
             f"setpts=(PTS-STARTPTS)/{sp},fps={FPS}," if sp > 1 else "")
    # scale so the source covers w x h at zoom 1
    base = max(w / 720, h / 1280)
    return (f"fps={FPS},{speed}scale=w='2*trunc(360*{base}*{zs})':h='2*trunc(640*{base}*{zs})':eval=frame:flags=bicubic,"
            f"crop={w}:{h}:x='max(0,min(iw-{w},{fx}*iw-{w/2}))':y='max(0,min(ih-{h},{fy}*ih-{h/2}))',"
            f"setsar=1,{GREY if look == 'grey' else COLOR}{flash}")

# (cut, kind, ...)   kind 'v': (src, s0, speed, z0, z1, fx, fy, flags, look)
#                    kind 's': split screen ((left view), (right view), left label, right label)
SHOTS = [
    (0.0,  "v", J, 0.5,  1.0, 1.30, 1.20, 0.52, 0.45, "", "color"),
    (1.0,  "v", G, 3.0,  1.0, 1.25, 1.25, 0.45, 0.40, "i", "color"),
    (2.5,  "v", J, 3.0,  0.5, 1.60, 1.60, 0.52, 0.62, "", "color"),       # rope + feet, slow
    (4.5,  "v", G, 5.0,  1.5, 1.15, 1.15, 0.45, 0.45, "", "color"),
    (6.5,  "s", (J, 6.0, 2.0, 1.25, 1.25, 0.52, 0.52), (G, 8.0, 0.6, 1.25, 1.25, 0.45, 0.42), "ОЛ", "СЕН"),
    (9.0,  "v", J, 9.0,  1.0, 1.40, 1.40, 0.52, 0.50, "i", "color"),
    (10.5, "v", G, 10.0, 1.0, 1.50, 1.50, 0.45, 0.30, "", "color"),
    (12.5, "v", J, 12.0, 2.0, 1.15, 1.15, 0.52, 0.55, "", "color"),       # fast
    (13.5, "v", G, 12.0, 0.6, 1.30, 1.50, 0.45, 0.35, "", "color"),       # slow push-in
    (15.0, "v", J, 14.0, 1.0, 1.80, 1.80, 0.52, 0.42, "i", "color"),
    (16.0, "v", G, 14.0, 1.5, 1.20, 1.20, 0.45, 0.42, "", "color"),
    (17.5, "v", J, 15.0, 1.0, 1.30, 1.30, 0.50, 0.55, "", "color"),
    (18.5, "v", G, 16.5, 0.5, 1.50, 1.50, 0.45, 0.30, "", "color"),       # slow: тоқтап
    (20.0, "v", J, 16.5, 2.0, 1.10, 1.10, 0.50, 0.55, "i", "color"),      # жүре бер, fast
    (21.5, "v", G, 18.0, 1.5, 1.30, 1.30, 0.45, 0.40, "", "color"),
    (23.0, "v", J, 19.0, 1.0, 1.60, 1.60, 0.52, 0.45, "i", "color"),
    (24.5, "v", G, 0.5,  1.0, 1.20, 1.20, 0.45, 0.45, "", "color"),
    (25.5, "v", J, 20.0, 0.5, 1.30, 1.30, 0.50, 0.50, "", "color"),       # under the 1.01 card
    (28.5, "v", G, 19.5, 1.0, 1.20, 1.45, 0.45, 0.35, "i", "color"),      # жеңіске жеттің
    (30.5, "v", J, 21.5, 1.0, 1.40, 1.40, 0.52, 0.50, "", "color"),
    (31.5, "s", (G, 6.0, 1.0, 1.25, 1.25, 0.45, 0.42), (J, 1.5, 1.0, 1.25, 1.25, 0.52, 0.52), "ОЛ", "СЕН"),
    (34.5, "v", G, 13.0, 0.5, 1.50, 1.55, 0.45, 0.35, "", "grey"),        # colour drains
    (37.5, "v", J, 7.0,  0.5, 1.60, 1.10, 0.52, 0.50, "", "grey"),        # pull back: артқа батып
    (40.5, "v", G, 20.0, 1.5, 1.25, 1.25, 0.45, 0.42, "i", "color"),      # тұр да! colour back
    (42.0, "v", J, 9.5,  2.0, 1.30, 1.30, 0.52, 0.55, "i", "color"),
    (43.0, "v", G, 22.0, 1.0, 1.10, 1.40, 0.45, 0.35, "", "color"),       # walks to camera
]

cuts = [round(s[0] * FPS) for s in SHOTS] + [round(DUR * FPS)]
files = []
for i, sh in enumerate(SHOTS):
    n = cuts[i + 1] - cuts[i]; D = n / FPS
    fn = f"{W}/seg/{i:02d}.mp4"; files.append(fn)
    if REUSE and os.path.exists(fn):
        continue
    if sh[1] == "v":
        _, _, src, s0, sp, z0, z1, fx, fy, fl, look = sh
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(s0), "-i", src,
             "-vf", view(src, s0, sp, z0, z1, fx, fy, fl, look, D) + ",format=yuv420p",
             "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "15", "-preset", "fast", fn])
    else:
        _, _, L, R, ll, rl = sh
        lab = lambda txt: (f"drawtext=fontfile={MONO}:text='{txt}':fontsize=54:fontcolor=0xC6FF3D:"
                           f"x=(w-text_w)/2:y=1180:box=1:boxcolor=black@0.55:boxborderw=14")
        fc = (f"[0:v]{view(L[0], L[1], L[2], L[3], L[4], L[5], L[6], '', 'color', D, 536, 1920)},{lab(ll)}[l];"
              f"[1:v]{view(R[0], R[1], R[2], R[3], R[4], R[5], R[6], '', 'color', D, 536, 1920)},{lab(rl)}[r];"
              f"[l]pad=544:1920:0:0:color=0xC6FF3D[lp];[lp][r]hstack,"
              f"drawtext=fontfile={MONO}:text='≠':fontsize=170:fontcolor=white:borderw=6:bordercolor=black@0.6:"
              f"x=(w-text_w)/2:y=1000:enable='gte(t,{D*0.45:.2f})',format=yuv420p[v]")
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(L[1]), "-i", L[0], "-ss", str(R[1]), "-i", R[0],
             "-filter_complex", fc, "-map", "[v]", "-frames:v", str(n), "-an",
             "-c:v", "libx264", "-crf", "15", "-preset", "fast", fn])
open(f"{W}/list.txt", "w").writelines(f"file '{p}'\n" for p in files)

# ---------------- typewriter captions -> one image stream
CAPS = [
    (0.0, "бүгіннен бастап өзіңді"), (1.0, "барлығымен *салыстыра беруді…"),
    (2.5, "барлық нәрсе өзінің *уақытында."), (4.5, "ең бастысы — *күнделікті *қадамыңды…"),
    (6.5, "басқа біреудің скоростимен"), (8.0, "өзіңнің скоростиңды *салыстырма."),
    (9.0, "сен *асықпа, сен *баяулама —"), (10.5, "сен *өз *темпіңде."),
    (12.5, "*күнделікті *қадамдарыңды…"), (13.5, "саған берілген…"),
    (15.0, "саған берілген *нығметке"), (16.0, "сен міндетті түрде…"),
    (17.5, "сенің маңызды,"), (18.5, "ең басты мақсатың — *тоқтап"),
    (20.0, "*қалмасаң болды."), (20.5, "*жүре *бер, әрекетіңді,"),
    (21.5, "күнделікті қадамыңды *жасай *бер."), (23.0, "қандай *скорость маңызды?"),
    (24.5, "ешкіммен *жарыспай-ақ,"), (28.5, "онда сен *жеңіске *жеттің."),
    (30.5, "*күнделікті жақсарып отыру."), (31.5, "бірақ басқа біреумен"),
    (32.5, "өзіңді *салыстырма."), (33.5, "сол салыстырудан…"), (34.5, "*тоқтап,"),
    (35.0, "сол салыстырудан…"), (36.0, "*шаршап,"), (36.5, "сол салыстырудан сен"),
    (38.0, "…қарай кетіп қалыватсың,"), (39.0, "*артқа қарай батып кетіватсың."),
    (40.5, "сондықтан *тұр да, өзіңнің"), (42.0, "*темпіңді тауып ал."),
    (43.0, "ешкіммен өзіңді салыстырмай,"), (44.0, None),
]
CF = ImageFont.truetype(MONO, 54)
CX, CY, LINE, MAXC = 70, 330, 74, 26
STEP = 0.028                                   # seconds per typed character

def layout(text):
    words = [(LIME if w.startswith("*") else WHITE, w.lstrip("*")) for w in text.split()]
    lines, cur, ln = [], [], 2                 # '> ' prompt takes 2 columns
    for c, w in words:
        if cur and ln + 1 + len(w) > MAXC:
            lines.append(cur); cur, ln = [], 2
        cur.append((c, w)); ln += len(w) + 1
    return lines + [cur]

def render(path, lines, nchars, cursor):
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); d, ds = ImageDraw.Draw(img), ImageDraw.Draw(sh)
    cw = CF.getlength("M"); left = nchars; y = CY; x = CX
    for li, line in enumerate(lines):
        x = CX
        if li == 0:
            ds.text((x, y + 3), ">", font=CF, fill=(0, 0, 0, 230)); d.text((x, y), ">", font=CF, fill=LIME)
        x += 2 * cw
        for c, w in line:
            part = w[:max(0, left)]; left -= len(w) + 1
            if part:
                ds.text((x, y + 3), part, font=CF, fill=(0, 0, 0, 230)); d.text((x, y), part, font=CF, fill=c)
            x += (len(w) + 1) * cw
            if left < 0:
                break
        if left < 0:
            x -= (len(w) + 1) * cw - len(part) * cw
            break
        y += LINE
    if cursor:
        d.rectangle((x, y + 8, x + cw * 0.6, y + 62), fill=LIME)
    sh = sh.filter(ImageFilter.GaussianBlur(6)); sh.alpha_composite(img)
    panel = Image.new("RGBA", img.size, (0, 0, 0, 0))            # terminal-style backing panel
    ImageDraw.Draw(panel).rounded_rectangle((CX - 26, CY - 18, 1080 - CX + 26, CY + LINE * len(lines) + 10),
                                            radius=18, fill=(8, 10, 14, 150))
    panel.alpha_composite(sh); panel.save(path)

entries = []
blank = f"{W}/cap/blank.png"; Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)).save(blank)
for k, (a, text) in enumerate(CAPS[:-1]):
    b = CAPS[k + 1][0]
    if text is None:
        entries.append((blank, b - a)); continue
    lines = layout(text); total = sum(len(w) + 1 for l in lines for _, w in l)
    t = 0.0
    for nch in range(1, total + 1):
        if t + STEP > (b - a) - 0.05:
            break
        p = f"{W}/cap/{k:02d}_{nch:03d}.png"; render(p, lines, nch, True)
        entries.append((p, STEP)); t += STEP
    p = f"{W}/cap/{k:02d}_end.png"; render(p, lines, total, False)
    entries.append((p, (b - a) - t))
if CAPS[-1][0] < DUR:
    entries.append((blank, DUR - CAPS[-1][0]))
with open(f"{W}/caps.txt", "w") as fh:
    fh.write("ffconcat version 1.0\n")
    for p, d in entries:
        fh.write(f"file '{p}'\nduration {d:.4f}\n")
    fh.write(f"file '{blank}'\n")

# ---------------- cards
def card_101(path):
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 150)); d = ImageDraw.Draw(img)
    big, mid = ImageFont.truetype(MONO, 250), ImageFont.truetype(MONO, 64)
    def ctext(y, t, f, c):
        d.text(((1080 - f.getlength(t)) / 2, y), t, font=f, fill=c)
    ctext(560, "1.01", big, LIME)
    ctext(860, "× 365 КҮН", mid, WHITE)
    ctext(950, "= 37.8", ImageFont.truetype(MONO, 120), LIME)
    xs = np.linspace(0, 365, 200); ys = 1.01 ** xs
    pts = [(140 + x / 365 * 800, 1500 - (y - 1) / 36.8 * 330) for x, y in zip(xs, ys)]
    d.line([(140, 1500), (940, 1500)], fill=(255, 255, 255, 120), width=3)
    d.line(pts, fill=LIME, width=8)
    d.text((140, 1520), "КҮН 1", font=ImageFont.truetype(MONO, 34), fill=WHITE)
    t = "КҮН 365"; f = ImageFont.truetype(MONO, 34); d.text((940 - f.getlength(t), 1520), t, font=f, fill=WHITE)
    img.save(path)

def card_end(path):
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 140)); d = ImageDraw.Draw(img)
    f1, f2 = ImageFont.truetype(MONO, 104), ImageFont.truetype(MONO, 150)
    for y, t, f, c in ((740, "КҮНДЕЛІКТІ", f1, WHITE), (880, "ҚАДАМ.", f2, LIME)):
        d.text(((1080 - f.getlength(t)) / 2, y), t, font=f, fill=c)
    img.save(path)

card_101(f"{W}/card/101.png"); card_end(f"{W}/card/end.png")
CARDS = [(25.5, 28.45, f"{W}/card/101.png"), (44.0, DUR, f"{W}/card/end.png")]

# ---------------- final composite
hud = (f"drawtext=fontfile={MONO}:text='КҮНДЕЛІКТІ ҚАДАМ':fontsize=34:fontcolor=white@0.9:shadowcolor=black@0.7:shadowx=2:shadowy=2:x=70:y=232,"
       f"drawtext=fontfile={MONO}:text='ҚАДАМ %{{eif\\:1+floor(t*1.6)\\:d\\:4}}':fontsize=34:"
       f"fontcolor=0xC6FF3D:shadowcolor=black@0.7:shadowx=2:shadowy=2:x=w-text_w-70:y=232")
fc = [f"[0:v]{hud}[h]",
      "color=c=0xC6FF3D:s=1080x6:r=30[bar]",
      f"[h][bar]overlay=x='-1080+1080*t/{DUR}':y=286:shortest=1[hb]",
      "[1:v]fps=30,format=rgba[cap]",
      "[hb][cap]overlay=0:0:format=auto[c0]"]
inputs = ["-f", "concat", "-safe", "0", "-i", f"{W}/list.txt",
          "-f", "concat", "-safe", "0", "-i", f"{W}/caps.txt", "-i", AUDIO]
last = "[c0]"
for k, (a, b, p) in enumerate(CARDS):
    inputs += ["-loop", "1", "-t", str(DUR), "-i", p]
    fc.append(f"[{3+k}:v]format=rgba,fade=t=in:st={a}:d=0.2:alpha=1[k{k}]")
    fc.append(f"{last}[k{k}]overlay=0:0:enable='between(t,{a},{b})'[o{k}]"); last = f"[o{k}]"
fc.append(f"{last}fade=t=in:st=0:d=0.2,fade=t=out:st={DUR-0.5}:d=0.5,format=yuv420p[vout]")
fc.append(f"[2:a]atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=out:st={DUR-0.6}:d=0.6[aout]")
run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc),
     "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M",
     "-preset", "slow", "-profile:v", "high", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
     "-movflags", "+faststart", "-t", str(DUR), OUT])
print("done", OUT)
