import subprocess,sys
F="/root/.claude/uploads/231ead6e-dee7-5411-a6a6-db32b35579dc/d753cce9-copy_47563110-58A1-4832-88B2-EF65F57D4EF0.mov"
cuts=[0,3.0,5.1,6.9,9.2,11.7,13.5,14.4,16.5,19.7,23.3]
# src, zoom, cx, cy, flip, push(+in/-out), wobble
shots=[(0.4,1.0,.33,.45,0, .12,0),
       (11.0,1.7,.20,.56,0, .05,1),
       (18.9,1.15,.30,.45,1, .06,0),
       (20.7,2.3,.30,.31,0, .04,1),
       (2.5,1.0,.33,.45,0,-.20,0),
       (34.2,1.6,.27,.45,1, .05,1),
       (23.0,2.8,.30,.27,0, .00,1),
       (36.0,1.5,.27,.56,0, .05,1),
       (37.3,1.05,.30,.45,1, .08,0),
       (24.0,1.25,.28,.50,0, .15,0)]
fc=[f"[0:v]split={len(shots)}"+"".join(f"[s{i}]" for i in range(len(shots)))]
for i,(s,z,cx,cy,fl,push,wob) in enumerate(shots):
    D=cuts[i+1]-cuts[i]
    w=int(720/z)//2*2; h=int(1280/z)//2*2
    x=max(0,min(720-w,int(cx*720-w/2))); y=max(0,min(1280-h,int(cy*1280-h/2)))
    f=[f"trim=start={s}:duration={D}","setpts=PTS-STARTPTS"]
    if fl: f.append("hflip")
    f.append(f"crop={w}:{h}:{x if not fl else 720-w-x}:{y}")
    f.append("scale=1080:1920:flags=lanczos")
    if push:
        a,b=(1+push,1.0) if push<0 else (1.0,1+push)
        if push<0: a,b=1-push,1.0
        k=f"({a}+({b}-{a})*t/{D})"
        f.append(f"scale=w='2*trunc(1080*{k}/2)':h='2*trunc(1920*{k}/2)':eval=frame:flags=bicubic")
        f.append("crop=1080:1920:(iw-1080)/2:(ih-1920)/2")
    if wob:
        f.append("scale=1124:2000:flags=bicubic")
        f.append(f"crop=1080:1920:'22+14*sin(2*PI*0.55*t+{i})+5*sin(2*PI*1.7*t)':'40+12*sin(2*PI*0.45*t+{i*2})+4*sin(2*PI*1.3*t)'")
    f.append("unsharp=5:5:0.5,setsar=1,fps=30")
    fc.append(f"[s{i}]"+",".join(f)+f"[c{i}]")
fc.append("".join(f"[c{i}]" for i in range(len(shots)))+f"concat=n={len(shots)}:v=1:a=0,"
 "eq=contrast=1.18:brightness=-0.07:saturation=0.85:gamma=0.92,"
 "colorbalance=rs=-0.04:bs=0.06:rh=0.05:bh=-0.03,vignette=PI/4.5,noise=alls=7:allf=t[g]")
fc.append("[1:v]fade=t=in:d=0.6:alpha=1[band];[g][band]overlay=0:(H-h)/2:shortest=1,ass=caps.ass:fontsdir=fonts,fade=t=in:d=0.5,fade=t=out:st=22.6:d=0.7[v]")
cmd=["ffmpeg","-v","error","-y","-i",F,"-f","lavfi","-i","color=black:s=1080x360:d=23.3,format=rgba,geq=r=0:g=0:b=0:a='110*pow(sin(PI*Y/H),1.6)'",
 "-i","music.m4a","-filter_complex",";".join(fc),"-map","[v]","-map","2:a",
 "-c:v","libx264","-preset","slow","-b:v","9M","-maxrate","12M","-bufsize","18M","-pix_fmt","yuv420p","-profile:v","high","-c:a","aac","-b:a","192k","-movflags","+faststart","-t","23.3",sys.argv[1]]
subprocess.run(cmd,check=True)
