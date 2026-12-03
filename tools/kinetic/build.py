import subprocess,sys,json
U="/root/.claude/uploads/231ead6e-dee7-5411-a6a6-db32b35579dc/"
P=[U+"289b917e-copy_97E7D108-DBFF-4507-B901-41E5DA8C4DED.mov",U+"d18d66f9-copy_70523879-EBDD-4F68-ACFE-BACA0E52E5FB.mov",U+"ca2b233e-copy_B214F69B-2AD0-45E0-A225-F913B528093F.mov"]
cuts=[0,1.75,4.25,5.75,7.25,9.0,10.5,11.5,13.25,14.0,15.5,16.75,18.25,21.1]
# part, src, zoom, cx, cy, flip, push, wobble
shots=[(1,1.0,1.2,.33,.55,0,.10,0),
       (0,8.0,1.0,.5,.46,1,.08,0),
       (2,2.5,1.2,.35,.42,0,0,1),
       (1,6.5,1.6,.45,.30,0,0,1),
       (0,13.0,1.3,.45,.50,1,.05,1),
       (2,6.0,1.0,.5,.40,1,.10,0),
       (1,10.0,1.9,.42,.34,0,0,1),
       (0,17.0,1.0,.5,.40,0,-.20,0),
       (2,14.5,1.7,.35,.38,0,0,1),
       (1,13.0,1.25,.45,.50,1,.06,0),
       (2,9.0,1.0,.5,.45,0,.10,0),
       (0,21.0,1.5,.45,.32,0,0,1),
       (0,25.0,1.15,.45,.56,0,.12,0)]
BW,BH=1080,608
ins=[]; 
for p in P: ins+=["-i",p]
ins+=["-f","lavfi","-i","color=black:s=1080x1920:r=30:d=21.1","-loop","1","-i","emoji.png","-i","music.m4a"]
fc=[]
for i,(pi,s,z,cx,cy,fl,push,wob) in enumerate(shots):
    D=cuts[i+1]-cuts[i]
    w=int(720/z)//2*2; h=int(w*9/16)//2*2
    x=max(0,min(720-w,int(cx*720-w/2))); y=max(0,min(1280-h,int(cy*1280-h/2)))
    if fl: x=720-w-x
    f=[f"trim=start={s}:duration={D}","setpts=PTS-STARTPTS"]
    if fl: f.append("hflip")
    f+= [f"crop={w}:{h}:{x}:{y}",f"scale={BW}:{BH}:flags=lanczos"]
    if push:
        a,b=(1.0,1+push) if push>0 else (1-push,1.0)
        k=f"({a}+({b}-{a})*t/{D})"
        f+=[f"scale=w='2*trunc({BW}*{k}/2)':h='2*trunc({BH}*{k}/2)':eval=frame:flags=bicubic",f"crop={BW}:{BH}:(iw-{BW})/2:(ih-{BH})/2"]
    if wob:
        f+=[f"scale=1124:634:flags=bicubic",f"crop={BW}:{BH}:'22+14*sin(2*PI*0.55*t+{i})+5*sin(2*PI*1.7*t)':'13+9*sin(2*PI*0.45*t+{i*2})+3*sin(2*PI*1.3*t)'"]
    f.append("unsharp=5:5:0.5,setsar=1,fps=30")
    fc.append(f"[{pi}:v]"+",".join(f)+f"[c{i}]")
n=len(shots)
fc.append("".join(f"[c{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0,eq=contrast=1.1:brightness=0.02:gamma=1.12:saturation=0.95,vignette=PI/6,noise=alls=5:allf=t[band]")
fc.append("[3:v][band]overlay=0:656[bg]")
EM=json.load(open("emoji.json")); prev="bg"
for i,(cx,cy,sz,a,b) in enumerate(EM):
    fc.append(f"[4:v]scale={sz}:-1[e{i}];[{prev}][e{i}]overlay={cx}-w/2:{cy}-h/2:enable='between(t,{a},{b})'[o{i}]"); prev=f"o{i}"
fc.append(f"[{prev}]ass=kin.ass:fontsdir=../fonts/use,fade=t=out:st=20.5:d=0.6[v]")
cmd=["ffmpeg","-v","error","-y"]+ins+["-filter_complex",";".join(fc),"-map","[v]","-map","5:a",
 "-c:v","libx264","-preset","slow","-b:v","9M","-maxrate","12M","-bufsize","18M","-pix_fmt","yuv420p","-profile:v","high","-c:a","aac","-b:a","192k","-movflags","+faststart","-t","21.1",sys.argv[1]]
subprocess.run(cmd,check=True)
