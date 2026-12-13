#!/usr/bin/env python3
"""'25 жас' Reels: two night pull-up clips cut to the voiceover.
Style: dark cold night grade, glowing lights, falling snow, speed ramps, virtual angles,
amber accent captions and big motivational title cards."""
import os, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

U = "/root/.claude/uploads/dae306e7-8827-5cdc-9754-a4c9543cbc56"
V1 = f"{U}/bf496be8-copy_F291D8F5-7C3A-4B26-A907-67F3B5F6A806.mov"  # standing 0-17, walk 17-20, pull-ups 20-33.8
V2 = f"{U}/0944a86f-copy_F6A76920-31B0-4604-88B3-056A18E998E6.mov"  # pull-ups; walks to camera 6.9-8.7; avoid 19-20.5
AUDIO = "/home/user/Adilkhan-Arystan/video/zhas25-audio.m4a"
OUT = "/home/user/Adilkhan-Arystan/video/zhas25-reels.mp4"
W = "/tmp/claude-0/s/193587854520/scratchpad/zhas25"
for d in ("seg", "cap", "card"):
    os.makedirs(f"{W}/{d}", exist_ok=True)
FPS, DUR = 30, 59.4
REUSE = bool(os.environ.get("REUSE_SEGMENTS"))

def run(cmd):
    subprocess.run(cmd, check=True)

# ------------------------------------------------------------------ shots
# (cut_time, src, src_start, speed, z0, z1, fx, fy, flags)   flags: i = punch-in + light flash
SHOTS = [
    (0.0,  V2, 0.5,  0.5, 1.60, 1.35, 0.38, 0.45, ""),    # title card, slow pull-back
    (3.0,  V1, 2.0,  1.0, 1.20, 1.25, 0.30, 0.50, "i"),
    (5.0,  V2, 21.0, 2.0, 1.10, 1.10, 0.42, 0.50, ""),    # fast
    (6.5,  V1, 6.0,  1.0, 1.70, 1.70, 0.28, 0.45, "i"),   # face
    (8.5,  V1, 21.0, 1.5, 1.20, 1.20, 0.40, 0.50, ""),
    (11.0, V2, 7.2,  1.0, 1.50, 1.50, 0.35, 0.50, "i"),
    (12.0, V2, 9.0,  2.0, 1.15, 1.15, 0.45, 0.50, ""),    # fast
    (14.5, V1, 25.0, 0.6, 1.60, 1.65, 0.40, 0.45, ""),    # slow
    (17.0, V2, 12.0, 1.0, 1.80, 1.80, 0.45, 0.40, "i"),
    (19.0, V1, 9.0,  1.0, 1.40, 1.40, 0.28, 0.50, ""),
    (21.0, V2, 23.0, 0.6, 1.20, 1.50, 0.45, 0.50, ""),    # slow push-in
    (24.0, V1, 30.0, 1.0, 1.80, 1.80, 0.40, 0.40, "i"),
    (25.0, V2, 25.0, 2.0, 1.10, 1.10, 0.45, 0.50, ""),    # fast
    (27.5, V1, 13.0, 1.0, 1.30, 1.50, 0.30, 0.50, ""),
    (30.5, V2, 30.5, 1.0, 1.80, 1.80, 0.45, 0.42, "i"),
    (31.5, V1, 17.0, 1.0, 1.20, 1.20, 0.40, 0.50, ""),    # walks to the bar
    (34.5, V2, 14.0, 1.5, 1.30, 1.30, 0.45, 0.50, ""),
    (37.0, V1, 27.0, 0.5, 1.50, 1.70, 0.40, 0.45, "i"),   # ЕС ЖИЯТЫН ЖАС
    (40.0, V2, 32.0, 1.0, 1.20, 1.20, 0.45, 0.50, ""),
    (41.5, V1, 3.0,  0.7, 1.10, 1.50, 0.30, 0.50, ""),    # 30 / 35, slow push-in
    (46.0, V2, 1.0,  2.0, 1.15, 1.15, 0.38, 0.50, "i"),   # fast
    (49.0, V1, 22.0, 1.5, 1.40, 1.40, 0.40, 0.50, ""),
    (52.0, V2, 34.0, 0.5, 1.70, 1.70, 0.45, 0.45, "i"),   # slow
    (53.5, V2, 26.0, 1.5, 1.20, 1.20, 0.45, 0.50, ""),
    (57.0, V2, 6.9,  0.75, 1.30, 1.70, 0.35, 0.48, "i"),  # walks to camera: ЕСІҢДІ ЖИ
]

GRADE = ("curves=all='0/0 0.3/0.17 0.6/0.47 1/0.96',eq=saturation=0.8:gamma=0.97,"
         "colorbalance=rs=-0.04:gs=0.01:bs=0.08:rh=0.06:bh=-0.05")

cuts = [round(s[0] * FPS) for s in SHOTS] + [round(DUR * FPS)]
files = []
for i, (t0, src, s0, sp, z0, z1, fx, fy, fl) in enumerate(SHOTS):
    n = cuts[i + 1] - cuts[i]; D = n / FPS
    fn = f"{W}/seg/{i:02d}.mp4"; files.append(fn)
    if REUSE and os.path.exists(fn):
        continue
    zs = f"({z1}+({z0}-{z1})*exp(-t/0.15))" if "i" in fl else f"({z0}+({z1}-{z0})*t/{D})"
    flash = ",eq=brightness='0.22*exp(-t/0.1)':eval=frame" if "i" in fl else ""
    speed = (f"setpts=(PTS-STARTPTS)/{sp},framerate=fps={FPS}," if sp < 1 else
             f"setpts=(PTS-STARTPTS)/{sp},fps={FPS}," if sp > 1 else "")
    vf = (f"fps={FPS},{speed}scale=w='2*trunc(540*{zs})':h='2*trunc(960*{zs})':eval=frame:flags=bicubic,"
          f"crop=1080:1920:x='max(0,min(iw-1080,{fx}*iw-540))':y='max(0,min(ih-1920,{fy}*ih-960))',"
          f"setsar=1,{GRADE}{flash},format=yuv420p")
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(s0), "-i", src, "-vf", vf, "-frames:v", str(n),
         "-an", "-c:v", "libx264", "-crf", "15", "-preset", "fast", fn])
open(f"{W}/list.txt", "w").writelines(f"file '{p}'\n" for p in files)

# ------------------------------------------------------------------ falling snow (3 depth layers)
SNOW = f"{W}/snow.mp4"
if not (REUSE and os.path.exists(SNOW)):
    rng = np.random.default_rng(25)
    SW, SH = 540, 960
    layers = []   # (count, radius, speed px/frame, blur, brightness)
    for cnt, r, v, b, a in ((260, 0.8, 1.2, 0, 150), (110, 1.6, 2.4, 0.6, 200), (22, 3.6, 4.6, 1.6, 230)):
        layers.append(dict(x=rng.uniform(0, SW, cnt), y=rng.uniform(0, SH, cnt),
                           ph=rng.uniform(0, 6.28, cnt), r=r, v=v * rng.uniform(0.8, 1.2, cnt), b=b, a=a))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray",
                          "-s", f"{SW}x{SH}", "-r", str(FPS), "-i", "-", "-vf", "scale=1080:1920",
                          "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", SNOW], stdin=subprocess.PIPE)
    for f in range(round(DUR * FPS)):
        frame = Image.new("L", (SW, SH), 0)
        for L in layers:
            L["y"] = (L["y"] + L["v"]) % SH
            xs = (L["x"] + 6 * np.sin(L["ph"] + f * 0.03) + f * 0.25) % SW
            img = Image.new("L", (SW, SH), 0); d = ImageDraw.Draw(img)
            for x, y in zip(xs, L["y"]):
                d.ellipse((x - L["r"], y - L["r"], x + L["r"], y + L["r"]), fill=L["a"])
            if L["b"]:
                img = img.filter(ImageFilter.GaussianBlur(L["b"]))
            frame = Image.fromarray(np.maximum(np.asarray(frame), np.asarray(img)))
        p.stdin.write(frame.tobytes())
    p.stdin.close(); p.wait()

# ------------------------------------------------------------------ captions (single image stream)
BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
AMBER, WHITE = (255, 181, 74, 255), (255, 255, 255, 255)
# *word = amber accent; captions are skipped where a title card is on screen
CAPS = [
    (6.5, 8.5, "*25 ДЕЙДІ ҒОЙ"), (8.5, 10.0, "НЕГІЗІ ЖАС ЕМЕС"), (10.0, 11.0, "*25 ЖАС ДЕГЕН"),
    (11.0, 12.0, "КӨП АНА ҚАЗІР"), (12.0, 14.5, "«ОЙБАЙ, ОЙНА ДА КҮЛ…»"),
    (14.5, 17.0, "БҰЛАҢ-СҰЛАҢ ЕТЕТІН *ЖАС *ЕМЕС"), (17.0, 19.0, "*25 ДЕГЕН БЫЛАЙША ДЕГЕН СӨЗ ҒОЙ"),
    (19.0, 21.0, "МЕН *25-ТЕН ӨТІП КЕТКЕН АДАМ ОТЫРМЫН"), (21.0, 24.0, "*БАЗАР *ЖЫРАУДЫҢ…"),
    (24.0, 25.0, "«…ҚАЛҒАН *25» ДЕП АЯҚТАЙДЫ"), (25.0, 27.5, "СЫЛҚЫЛДАТҚАН, БЫЛҚЫЛДАТҚАН…"),
    (27.5, 29.0, "ТҮСІН АҚСИТЫП, АРУДЫ ҚҰШҚАН"), (29.0, 30.5, "*25 ДЕГЕН ЖАҒЫН ҒАНА АЙТАМЫЗ"),
    (30.5, 31.5, "КӨБІНЕСЕ *ӨКІНІШ ЖАҒЫН…"), (31.5, 34.5, "*25 — ТАҢДАП ЖҮРЕТІН ЖАС ЕМЕС"),
    (34.5, 37.0, "«МЫНАНЫ ІСТЕЙІН БЕ, АНАНЫ ІСТЕЙІН БЕ»"), (37.0, 37.5, "БҰЛ — КӘДІМГІ"),
    (39.8, 41.5, "МЕГ ДЖЕЙ — «*МАҢЫЗДЫ *ЖЫЛДАР»"), (41.5, 42.0, "«ОТЫЗДАН КЕЙІН…»"),
    (46.0, 49.0, "ӨЙТКЕНІ *20–25 ЖАСЫН СЫЛҚЫЛДАТЫП ӨТКІЗІП АЛҒАН"),
    (49.0, 52.0, "ШЕГІРТКЕ ЫТҚЫП ЖҮРІП ӘН САЛҒАН"), (52.0, 53.5, "НЕГІЗІ — *ӨКІНІШ *ӨЛЕҢ"),
    (53.5, 57.0, "«АЙҚАЙЛА, ӘН АЙТ, БИЛЕ» ЕМЕС"),
]
CF = ImageFont.truetype(BOLD, 62)
CAP_Y, MAXW = 1300, 900

def wrap(words):
    lines, cur = [], []
    for w in words:
        test = cur + [w]
        if cur and CF.getlength(" ".join(t for _, t in test)) > MAXW:
            lines.append(cur); cur = [w]
        else:
            cur = test
    return lines + [cur]

def caption_frame(path, text):
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    if text:
        words = [(AMBER if w.startswith("*") else WHITE, w.lstrip("*")) for w in text.split()]
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ds, d = ImageDraw.Draw(sh), ImageDraw.Draw(img)
        y = CAP_Y
        for line in wrap(words):
            lw = CF.getlength(" ".join(t for _, t in line)); x = (1080 - lw) / 2
            for c, t in line:
                ds.text((x, y + 4), t, font=CF, fill=(0, 0, 0, 235))
                d.text((x, y), t, font=CF, fill=c)
                x += CF.getlength(t + " ")
            y += 78
        sh = sh.filter(ImageFilter.GaussianBlur(9)); sh.alpha_composite(img); img = sh
    img.save(path)

entries, t = [], 0.0
blank = f"{W}/cap/blank.png"; caption_frame(blank, "")
for k, (a, b, text) in enumerate(CAPS):
    if a > t:
        entries.append((blank, a - t))
    p = f"{W}/cap/{k:02d}.png"; caption_frame(p, text); entries.append((p, b - a)); t = b
entries.append((blank, DUR - t))
with open(f"{W}/caps.txt", "w") as fh:
    fh.write("ffconcat version 1.0\n")
    for p, d in entries:
        fh.write(f"file '{p}'\nduration {d:.3f}\n")
    fh.write(f"file '{blank}'\n")

# ------------------------------------------------------------------ title cards
def card(path, lines):
    """lines: (text, font, size, color); stacked and centred over a dim veil."""
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 120))
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); dg, d = ImageDraw.Draw(glow), ImageDraw.Draw(img)
    fonts = [ImageFont.truetype(f, s) for _, f, s, _ in lines]
    hs = [f.getbbox(t)[3] - f.getbbox(t)[1] for (t, *_), f in zip(lines, fonts)]
    y = 900 - (sum(hs) + 40 * (len(lines) - 1)) / 2
    for (t, _, _, col), f, h in zip(lines, fonts, hs):
        x = (1080 - f.getlength(t)) / 2; top = y - f.getbbox(t)[1]
        dg.text((x, top), t, font=f, fill=col[:3] + (200,))
        d.text((x, top), t, font=f, fill=col)
        y += h + 40
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    out = Image.alpha_composite(img, glow); out.alpha_composite(Image.fromarray(np.asarray(img)))
    out.save(path)

CARDS = [
    (0.15, 3.0, [("25", BLACK, 560, AMBER), ("ОЙНАЙТЫН ЖАС ЕМЕС", BLACK, 70, WHITE)]),
    (37.5, 39.8, [("ЕС ЖИЯТЫН", BLACK, 120, WHITE), ("ЖАС", BLACK, 300, AMBER)]),
    (42.0, 44.5, [("30", BLACK, 560, WHITE), ("ТҰҢҒИЫҚҚА БАТЫП…", BLACK, 64, WHITE)]),
    (44.5, 46.0, [("35", BLACK, 560, AMBER), ("ТҮНЕРІП…", BLACK, 64, WHITE)]),
    (57.1, 59.4, [("ЕСІҢДІ", BLACK, 190, WHITE), ("ЖИ.", BLACK, 300, AMBER)]),
]
card_inputs, card_fc = [], []
for k, (a, b, lines) in enumerate(CARDS):
    p = f"{W}/card/{k}.png"; card(p, lines)
    card_inputs += ["-loop", "1", "-t", str(DUR), "-i", p]

# ------------------------------------------------------------------ final composite
fc = [
    # glow: blurred highlights screened back over the picture (bright lamps / windows bloom)
    "[0:v]split[base][hl]",
    "[hl]curves=all='0/0 0.62/0 1/1',gblur=sigma=26[bloom]",
    "[base][bloom]blend=c0_mode=screen:c0_opacity=0.85:c1_mode=normal:c1_opacity=1:c2_mode=normal:c2_opacity=1[g]",
    "[1:v]format=yuv420p[snow]",
    "[g][snow]blend=c0_mode=screen:c1_mode=normal:c1_opacity=1:c2_mode=normal:c2_opacity=1,vignette=PI/4.4[s]",
    "[2:v]fps=30,format=rgba[cap]",
    "[s][cap]overlay=0:0:format=auto[c0]",
]
last = "[c0]"
for k, (a, b, _) in enumerate(CARDS):
    idx = 4 + k
    fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={a}:d=0.2:alpha=1,fade=t=out:st={b-0.25}:d=0.25:alpha=1[k{k}]")
    fc.append(f"{last}[k{k}]overlay=0:0:enable='between(t,{a},{b})'[o{k}]")
    last = f"[o{k}]"
fc.append(f"{last}fade=t=in:st=0:d=0.3,fade=t=out:st={DUR-0.6}:d=0.6,format=yuv420p[vout]")
fc.append(f"[3:a]atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=out:st={DUR-0.7}:d=0.7[aout]")

run(["ffmpeg", "-v", "error", "-y",
     "-f", "concat", "-safe", "0", "-i", f"{W}/list.txt",
     "-i", SNOW,
     "-f", "concat", "-safe", "0", "-i", f"{W}/caps.txt",
     "-i", AUDIO] + card_inputs +
    ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
     "-c:v", "libx264", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M", "-preset", "slow",
     "-profile:v", "high", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
     "-movflags", "+faststart", "-t", str(DUR), OUT])
print("done", OUT)
