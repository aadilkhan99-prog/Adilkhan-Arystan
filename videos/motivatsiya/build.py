import math, os
P = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
FONTS = ""
for w in (900, 600):
    for sub, rng in (("latin", "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"),
                     ("cyrillic", "U+0301, U+0400-045F, U+0490-0491, U+04B0-04B1, U+2116"),
                     ("cyrillic-ext", "U+0460-052F, U+1C80-1C8A, U+20B4, U+2DE0-2DFF, U+A640-A69F, U+FE2E-FE2F")):
        FONTS += f"@font-face{{font-family:'Track Sans';font-weight:{w};font-style:normal;src:url('assets/fonts/montserrat-{w}-{sub}.woff2') format('woff2');unicode-range:{rng};}}\n"

TOKENS = """
  --track:#B83A1B; --track-dark:#9E2F14; --line:#FFFFFF; --ink:#FFFFFF;
  --gold:#FFD21F; --wall:#F1EEE8; --wall-ink:#1E1E1E; --asphalt:#55585C;
"""

def track_bg(pfx, ys=(150, 390, 630, 870)):
    # running-track rubber: flat red + fine rubber grain, white lane lines
    lanes = "".join(f'<div class="{pfx}-lane" style="top:{y}px"></div>' for y in ys)
    return f'<div class="{pfx}-ground"></div>{lanes}'

def track_css(pfx):
    return f"""
  #{pfx}-root .{pfx}-ground{{position:absolute;inset:0;background-color:var(--track);
    background-image:radial-gradient(rgba(0,0,0,.16) 1px,transparent 1.4px),radial-gradient(rgba(255,255,255,.07) 1px,transparent 1.4px);
    background-size:7px 7px,11px 11px;background-position:0 0,3px 5px;}}
  #{pfx}-root .{pfx}-lane{{position:absolute;left:0;width:{W}px;height:8px;background:var(--line);opacity:.92;}}
"""

def scene(sid, dur, css, body, js):
    html = f"""<template>
  <style>
  {FONTS}
  #root{{position:absolute;inset:0;overflow:hidden;font-family:'Track Sans',sans-serif;{TOKENS}}}
  #root *{{box-sizing:border-box;margin:0;padding:0}}
  {css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
  <div id="{sid}-root" style="position:absolute;inset:0">
{body}
  </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""
    open(f"{P}/compositions/{sid}.html", "w").write(html)

SLAM = "{scale:1.22,opacity:0},{scale:1,opacity:1,duration:0.22,ease:'power4.out'}"

# ---------- S1 hook: "Күн сайын / 1% / жақсар" on the track
scene("hook", 3.2, track_css("hook") + """
  .hook-small{position:absolute;left:150px;font-weight:600;font-size:64px;color:var(--ink);letter-spacing:-.01em}
  .hook-big{position:absolute;left:130px;top:170px;font-weight:900;font-size:440px;line-height:1;color:var(--ink);letter-spacing:-.05em;transform-origin:0% 60%}
""", track_bg("hook",(150,620,880)) + """
    <div id="hook-a" class="hook-small" style="top:60px">Күн сайын</div>
    <div id="hook-big" class="hook-big">1%</div>
    <div id="hook-b" class="hook-small" style="top:900px;left:150px;font-weight:900;font-size:110px">жақсар</div>
""", f"""
    tl.fromTo("#hook-big",{{scale:1.12,opacity:1}},{{scale:1,duration:0.22,ease:'power4.out'}},0);
    tl.fromTo("#hook-a",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.3,ease:'power3.out'}},0.35);
    tl.fromTo("#hook-b",{{x:-90,opacity:0}},{{x:0,opacity:1,duration:0.3,ease:'power3.out'}},0.9);
""")

# ---------- S2 tension: day 1, line barely moves. "Ешкім байқамайды"
scene("quiet", 3.6, track_css("quiet") + """
  .q-day{position:absolute;left:150px;top:40px;font-weight:900;font-size:96px;color:var(--ink)}
  .q-num{position:absolute;right:150px;top:410px;font-weight:900;font-size:180px;color:var(--ink);text-align:right}
  .q-say{position:absolute;left:150px;top:690px;font-weight:900;font-size:120px;color:var(--ink);letter-spacing:-.02em}
  #quiet-runner{position:absolute;left:150px;top:560px;width:56px;height:56px;border-radius:50%;background:var(--ink)}
""", track_bg("quiet",(170,380,650,870)) + """
    <div id="quiet-day" class="q-day">1-күн</div>
    <div id="quiet-runner"></div>
    <div id="quiet-num" class="q-num">1,01</div>
    <div id="quiet-say" class="q-say">Ешкім байқамайды</div>
""", f"""
    tl.fromTo("#quiet-day",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.25,ease:'power3.out'}},0.05);
    tl.fromTo("#quiet-runner",{{x:0}},{{x:22,duration:2.6,ease:'none'}},0.2);
    tl.fromTo("#quiet-num",{SLAM},0.45);
    tl.fromTo("#quiet-say",{{x:-80,opacity:0}},{{x:0,opacity:1,duration:0.3,ease:'power3.out'}},1.2);
""")

# ---------- S3 build: 365-day wall calendar fills. "Бірақ сен тоқтамайсың"
cols, rows, cell, gap = 33, 12, 34, 8   # 396 slots, first 365 used
gx, gy = 150, 300
cells = []
for i in range(365):
    r, c = divmod(i, cols)
    cells.append(f'<i style="left:{gx + c*(cell+gap)}px;top:{gy + r*(cell+gap)}px"></i>')
scene("days", 5.6, f"""
  #days-root{{background:var(--wall)}}
  #days-grid i{{position:absolute;width:{cell}px;height:{cell}px;border:3px solid #CFC9BF;border-radius:4px;background:transparent}}
  #days-grid i.on{{background:var(--track);border-color:var(--track)}}
  .d-say{{position:absolute;left:150px;top:80px;font-weight:900;font-size:110px;color:var(--wall-ink);letter-spacing:-.02em}}
  .d-count{{position:absolute;right:150px;top:840px;font-weight:900;font-size:150px;color:var(--track);text-align:right;font-variant-numeric:tabular-nums}}
""", f"""
    <div id="days-say" class="d-say">Бірақ сен тоқтамайсың</div>
    <div id="days-grid">{''.join(cells)}</div>
    <div id="days-count" class="d-count">1-күн</div>
""", """
    const cells = document.querySelectorAll("#days-grid i");
    const count = document.querySelector("#days-count");
    const st = { n: 1 };
    const paint = () => {
      const n = Math.round(st.n);
      cells.forEach((c, i) => c.classList.toggle("on", i < n));
      count.textContent = n + "-күн";
    };
    tl.fromTo("#days-say",{x:-80,opacity:0},{x:0,opacity:1,duration:0.3,ease:'power3.out'},0.05);
    tl.fromTo(st,{n:1},{n:365,duration:4.3,ease:'power2.in',onUpdate:paint,onStart:paint},0.5);
    tl.set({}, {}, 5.59);
    paint();
""")

# ---------- S4 payoff: compounding curve + 37,8
cw, ch = 1620, 720
cx0, cy0 = 150, 950
pts = []
for k in range(0, 101):
    x = k / 100
    y = (1.01 ** (365 * x) - 1) / (1.01 ** 365 - 1)
    pts.append(f"{cx0 + x*cw:.1f},{cy0 - y*ch:.1f}")
path = "M" + " L".join(pts)
scene("payoff", 5.2, track_css("payoff") + """
  .p-eq{position:absolute;left:150px;top:40px;font-weight:600;font-size:64px;color:var(--ink)}
  .p-big{position:absolute;left:130px;top:170px;font-weight:900;font-size:300px;line-height:1;color:var(--gold);letter-spacing:-.04em;font-variant-numeric:tabular-nums;transform-origin:0% 60%}
  .p-say{position:absolute;left:150px;top:500px;font-weight:900;font-size:84px;color:var(--ink)}
  #payoff-svg{position:absolute;left:0;top:0}
""", track_bg("payoff",(140,1010)) + f"""
    <svg id="payoff-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
      <path id="payoff-curve" d="{path}" fill="none" stroke="#FFD21F" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>
      <circle id="payoff-dot" cx="{cx0+cw}" cy="{cy0-ch}" r="30" fill="#FFD21F"/>
    </svg>
    <div id="payoff-eq" class="p-eq">1,01 × 365 күн</div>
    <div id="payoff-big" class="p-big">1,0</div>
    <div id="payoff-say" class="p-say">Бір жылда — 37 есе алға</div>
""", """
    const curve = document.querySelector("#payoff-curve");
    const len = curve.getTotalLength();
    const big = document.querySelector("#payoff-big");
    const st = { v: 1 };
    const show = () => { big.textContent = st.v.toFixed(1).replace(".", ","); };
    tl.fromTo(curve,{strokeDasharray:len,strokeDashoffset:len},{strokeDashoffset:0,duration:1.6,ease:'power2.in'},0);
    tl.fromTo("#payoff-dot",{scale:0,transformOrigin:'50% 50%'},{scale:1,duration:0.2,ease:'back.out(3)'},1.55);
    tl.fromTo("#payoff-eq",{opacity:0},{opacity:1,duration:0.2},0.1);
    tl.fromTo(st,{v:1},{v:37.8,duration:1.6,ease:'power2.in',onUpdate:show,onStart:show},0);
    tl.fromTo("#payoff-big",{scale:1},{scale:1.08,duration:0.12,ease:'power2.out',yoyo:true,repeat:1},1.6);
    tl.fromTo("#payoff-say",{x:-80,opacity:0},{x:0,opacity:1,duration:0.3,ease:'power3.out'},2.1);
    show();
""")

# ---------- S5 contrast: 0,99 -> 0,03 on grey asphalt
pts2 = []
for k in range(0, 101):
    x = k / 100
    y = 0.99 ** (365 * x)
    pts2.append(f"{150 + x*1620:.1f},{860 - y*360:.1f}")
path2 = "M" + " L".join(pts2)
scene("slip", 3.4, """
  #slip-root{background-color:var(--asphalt);background-image:radial-gradient(rgba(0,0,0,.18) 1px,transparent 1.5px),radial-gradient(rgba(255,255,255,.08) 1px,transparent 1.5px);background-size:6px 6px,9px 9px;background-position:0 0,2px 4px}
  .s-say{position:absolute;left:150px;top:80px;font-weight:900;font-size:96px;color:var(--ink);letter-spacing:-.02em}
  .s-num{position:absolute;right:150px;top:560px;font-weight:900;font-size:220px;color:var(--ink);opacity:.85;text-align:right}
  .s-eq{position:absolute;right:150px;top:490px;font-weight:600;font-size:56px;color:var(--ink);text-align:right}
  #slip-svg{position:absolute;left:0;top:0}
""", f"""
    <div id="slip-say" class="s-say">Ал күн сайын 1% артқа кетсең</div>
    <svg id="slip-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
      <path id="slip-curve" d="{path2}" fill="none" stroke="#FFFFFF" stroke-opacity=".7" stroke-width="16" stroke-linecap="round"/>
    </svg>
    <div id="slip-eq" class="s-eq">0,99 × 365 күн</div>
    <div id="slip-num" class="s-num">0,03</div>
""", f"""
    const c2 = document.querySelector("#slip-curve");
    const l2 = c2.getTotalLength();
    tl.fromTo("#slip-say",{{x:-80,opacity:0}},{{x:0,opacity:1,duration:0.3,ease:'power3.out'}},0.05);
    tl.fromTo(c2,{{strokeDasharray:l2,strokeDashoffset:l2}},{{strokeDashoffset:0,duration:1.4,ease:'power2.out'}},0.3);
    tl.fromTo("#slip-eq",{{opacity:0}},{{opacity:1,duration:0.2}},1.2);
    tl.fromTo("#slip-num",{SLAM},1.5);
""")

# ---------- S6 claim + end card
scene("start", 4.5, track_css("start") + """
  .e-a{position:absolute;left:150px;top:180px;font-weight:900;font-size:150px;color:var(--ink);letter-spacing:-.03em;line-height:1.05}
  .e-b{position:absolute;left:135px;top:350px;font-weight:900;font-size:250px;color:var(--ink);letter-spacing:-.05em;line-height:1;transform-origin:0% 60%}
  #start-bar{position:absolute;left:150px;top:690px;width:1240px;height:40px;background:var(--gold);transform-origin:0% 50%}
""", track_bg("start",(140,790,960)) + """
    <div id="start-a" class="e-a clip" data-start="0" data-duration="1.65" data-track-index="1">Кішкентай қадам.<br>Үлкен нәтиже.</div>
    <div id="start-bwrap" class="clip" data-start="1.7" data-duration="2.8" data-track-index="1" style="position:absolute;inset:0">
      <div id="start-b" class="e-b">Бүгін баста</div>
      <div id="start-bar"></div>
    </div>
""", f"""
    tl.fromTo("#start-a",{{opacity:0}},{{opacity:1,duration:0.15}},0.05);
    tl.fromTo("#start-b",{SLAM},1.7);
    tl.fromTo("#start-bar",{{scaleX:0}},{{scaleX:1,duration:0.35,ease:'power3.out'}},1.95);
""")

# ---------- root
scenes = [("hook", 0, 3.2), ("quiet", 3.2, 3.6), ("days", 6.8, 5.6), ("payoff", 12.4, 5.2), ("slip", 17.6, 3.4), ("start", 21.0, 4.5)]
TOTAL = 25.5
hosts = "\n".join(
    f'      <div id="{s}" data-composition-id="{s}" data-composition-src="compositions/{s}.html" data-start="{a}" data-duration="{d}" data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>'
    for s, a, d in scenes)
# (id, file, start, duration, volume, media-start)
sfx = [
    ("sfx-pop1", "pop", 0.11, 0.6, 0.9, 0),
    ("sfx-cut1", "whoosh-short", 3.07, 0.5, 0.7, 0),
    ("sfx-pop2", "pop", 3.76, 0.6, 0.8, 0),
    ("sfx-cut2", "whoosh", 6.67, 0.5, 0.6, 0),
    ("sfx-rise", "riser", 14.0 - 3.47, 3.6, 0.32, 0),
    ("sfx-hit1", "impact-bass-1", 14.0 - 0.04, 2.0, 0.65, 0),
    ("sfx-cut3", "whoosh-cinematic", 17.6 - 0.5, 1.6, 0.6, 2.0),
    ("sfx-pop3", "pop", 19.21, 0.6, 0.8, 0),
    ("sfx-cut4", "whoosh-short", 20.87, 0.5, 0.7, 0),
    ("sfx-hit2", "impact-bass-2", 22.88, 2.5, 0.55, 0),
]
audio = "\n".join(
    f'      <audio id="{i}" class="clip" src="assets/sfx/{f}.mp3" data-start="{a:.2f}" data-duration="{d}" data-media-start="{m}" data-volume="{v}" data-track-index="{3 if i in ('sfx-pop2','sfx-hit1') else 2}"></audio>'
    for i, f, a, d, v, m in sfx)
root = f"""<!doctype html>
<html lang="kk">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #B83A1B; }}
      #root {{ width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
{hosts}
{audio}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(f"{P}/index.html", "w").write(root)
print("ok")
