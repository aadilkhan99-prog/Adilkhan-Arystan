import subprocess,sys
U="/root/.claude/uploads/231ead6e-dee7-5411-a6a6-db32b35579dc/"
P=[U+"2fd8f01c-copy_7CC47A79-49A5-4A34-AEE4-6FF52E2076A5.mov",U+"d1030803-copy_15095EFA-1222-41B6-A412-B33E49D016CF.mov",U+"d7fffb54-copy_071E9A3F-DCB2-4B08-B60A-ED67B7E57AA0.mov",U+"d665c75c-copy_1E8459F1-C6DE-48C2-9E0A-A017EDE73204.mov"]
cuts=[0,2.2,3.0,4.7,7.0,7.7,8.65,10.45,12.2,13.45,15.0,16.15,16.95,18.95,20.2]
# part, src, zoom, cx, cy, flip, push, wobble, speed
shots=[(3,5.5,1.0,.38,.50,0,.08,0,1.0),(1,15.0,1.5,.5,.50,0,0,1,1.0),(2,2.0,1.0,.4,.55,0,.06,0,1.0),(3,8.0,1.0,.38,.45,0,-.15,0,1.0),
 (2,6.0,1.5,.62,.53,0,0,1,1.0),(1,20.0,1.3,.5,.55,1,.04,0,1.0),(0,7.0,1.3,.45,.45,1,.06,0,1.0),(3,12.0,1.5,.36,.42,0,0,1,1.0),
 (2,9.0,1.0,.4,.55,1,.06,0,1.0),(0,11.5,1.5,.40,.35,0,0,1,1.0),(3,15.0,1.0,.38,.45,0,.12,0,1.0),(0,20.0,1.3,.40,.50,1,0,0,1.0),
 (0,24.0,1.2,.28,.60,0,.08,0,1.0),(0,26.3,1.5,.28,.58,0,.05,1,1.0)]
fc=[]
for i,(pi,s,z,cx,cy,fl,push,wob,sp) in enumerate(shots):
    D=round(cuts[i+1]-cuts[i],3)
    w=int(720/z)//2*2; h=int(1280/z)//2*2
    x=max(0,min(720-w,int(cx*720-w/2))); y=max(0,min(1280-h,int(cy*1280-h/2)))
    if fl: x=720-w-x
    f=[f"trim=start={s}:duration={round(D*sp+0.1,3)}",f"setpts=(PTS-STARTPTS)/{sp}"]
    if sp<1: f.append("minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1")
    else: f.append("fps=30")
    f.append(f"trim=duration={D},setpts=PTS-STARTPTS")
    if fl: f.append("hflip")
    f+=[f"crop={w}:{h}:{x}:{y}","scale=1080:1920:flags=lanczos"]
    if push:
        a,b=(1.0,1+push) if push>0 else (1-push,1.0)
        k=f"({a}+({b}-{a})*t/{D})"
        f+=[f"scale=w='2*trunc(1080*{k}/2)':h='2*trunc(1920*{k}/2)':eval=frame:flags=bicubic","crop=1080:1920:(iw-1080)/2:(ih-1920)/2"]
    if wob:
        f+=["scale=1124:2000:flags=bicubic",f"crop=1080:1920:'22+7*sin(2*PI*0.4*t+{i})+2*sin(2*PI*1.1*t)':'40+6*sin(2*PI*0.35*t+{i*2})+2*sin(2*PI*0.9*t)'"]
    f.append("unsharp=5:5:0.35,setsar=1,fps=30")
    fc.append(f"[{pi}:v]"+",".join(f)+f"[c{i}]")
n=len(shots)
fc.append("".join(f"[c{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0,curves=all='0/0.04 0.15/0.24 0.4/0.48 0.7/0.74 1/0.96',eq=contrast=1.05:saturation=0.85,colorbalance=bs=0.04:bm=0.02:rh=0.03,vignette=angle=PI/3.2:x0=w/2:y0=h*0.48,noise=alls=3:allf=t[g]")
fc.append("[4:v]fade=t=in:d=0.5:alpha=1[band];[g][band]overlay=0:(H-h)/2:shortest=1,ass=subs.ass:fontsdir=../fonts/use,fade=t=in:d=0.3,fade=t=out:st=19.7:d=0.5[v]")
cmd=["ffmpeg","-v","error","-y"]+sum([["-i",p] for p in P],[])+["-f","lavfi","-i","color=black:s=1080x340:r=30:d=20.2,format=rgba,geq=r=0:g=0:b=0:a='120*pow(sin(PI*Y/H),1.6)'","-i","audio.m4a",
 "-filter_complex",";".join(fc),"-map","[v]","-map","5:a","-c:v","libx264","-preset","slow","-b:v","9M","-maxrate","12M","-bufsize","18M","-pix_fmt","yuv420p","-profile:v","high","-c:a","aac","-b:a","192k","-movflags","+faststart","-t","20.2",sys.argv[1]]
subprocess.run(cmd,check=True)
