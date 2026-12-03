from fontTools.ttLib import TTFont
from PIL import ImageFont
import json
FD="/tmp/claude-0/-home-user-Adilkhan-Arystan/231ead6e-dee7-5411-a6a6-db32b35579dc/scratchpad/fonts/use/"
FONTS={ # key: (file, ass family, bold, scaleX)
 "H":(FD+"Unbounded-Black.ttf","Unbounded Black",0,118),
 "C":(FD+"Oswald-Bold.ttf","Oswald Bold",0,100),
 "S":(FD+"Pacifico-Regular.ttf","Pacifico",0,100),
 "L":("/usr/share/fonts/opentype/inter/Inter-Light.otf","Inter Light",0,100),
 "B":("/usr/share/fonts/opentype/inter/Inter-Bold.otf","Inter",1,100),
 "I":(FD+"CormorantGaramond-Italic.ttf","Cormorant Garamond Italic",0,100)}
W="&HFFFFFF&"; Y="&H00D4FF&"
# text, font, cx, cy, width, color, tin, tout
G=[]
def g(tout,items):
    for it in items: G.append(it+(tout,))
g(1.65,[("Меняйся","C",670,424,386,W,0.0),("или","S",788,532,159,Y,0.5),("сдохни","H",540,640,653,W,0.75)])
g(4.15,[("а","S",211,335,86,Y,1.75),("я","B",302,340,48,W,2.0),("ненавижу","H",540,437,605,W,2.25),("проигрывать","L",670,521,478,W,2.75)])
g(8.95,[("ненавижу","H",670,305,648,W,4.25),("я","L",367,394,43,Y,5.5),("ненавижу","C",580,389,346,W,5.5),
 ("проигрывать","S",467,464,578,W,5.75),("да же","H",770,521,270,Y,6.25),("сильнее","L",778,575,250,W,6.5),
 ("чем","B",251,586,202,W,6.75),("хочу","H",500,594,232,W,7.0),("выиграть","C",540,1268,594,Y,7.25),
 ("и","S",540,1358,43,W,8.0),("В ЭТОМ","L",540,1439,216,W,8.0),("разница","S",540,1512,256,W,8.25)])
g(10.45,[("только","H",386,427,262,W,9.0),("и","H",540,505,68,Y,9.25),("СЛЫШНО","L",675,594,405,W,9.25)])
g(11.45,[("ла..","H",351,1363,186,Y,9.75),("ла..","S",594,1517,203,Y,10.0),("ла..","S",869,1334,127,Y,10.25),
 ("ла..","S",391,564,149,Y,10.5),("ЛА..","H",702,424,391,Y,11.0)])
g(12.95,[("как","H",395,380,200,Y,11.5),("будто","H",462,445,185,W,11.5),("это","S",665,405,175,W,11.75),
 ("обычное","S",408,517,300,W,12.0),("дело","C",540,592,238,W,12.0)])
g(13.95,[("это","S",312,507,150,W,13.25),("не так","H",538,585,450,Y,13.25)])
g(16.65,[("это","L",325,357,105,W,14.0),("процесс","C",540,350,298,Y,14.0),("это","L",297,1357,100,W,14.5),
 ("процесс","S",572,1357,400,Y,14.5),("это","L",200,562,82,W,15.5),("процесс","H",552,637,700,Y,15.75)])
g(19.95,[("я","S",305,450,68,Y,16.75),("доведу","H",630,442,528,W,17.0),("это","I",717,512,115,W,17.25),
 ("дело","L",665,572,160,W,17.5),("до","S",550,637,80,Y,17.75),("конца","H",540,1275,185,W,17.75),
 ("что","H",270,1342,258,W,18.25),("бы","S",462,1372,78,W,18.5),("не","L",577,1380,72,Y,18.75),("случилось","I",735,1435,283,W,18.75)])
def ts(t): return f"0:{int(t//60):02d}:{t%60:05.2f}"
cache={}
def fsfor(text,k,w):
    path,fam,b,sx=FONTS[k]
    if path not in cache:
        f=TTFont(path); o=f["OS/2"]; cache[path]=f["head"].unitsPerEm/(o.usWinAscent+o.usWinDescent)
    em=cache[path]*100
    L=ImageFont.truetype(path,int(em)).getlength(text)*sx/100
    return round(100*w/L)
out=["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","WrapStyle: 2","",
"[V4+ Styles]","Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: T,Inter,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0,2,5,0,0,0,1","",
"[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for (txt,k,cx,cy,w,col,tin,tout) in G:
    path,fam,b,sx=FONTS[k]; fs=fsfor(txt,k,w)
    pop=f"\\fscx{int(sx*1.25)}\\fscy125\\t(0,140,\\fscx{sx}\\fscy100)"
    out.append(f"Dialogue: 0,{ts(tin)},{ts(tout)},T,,0,0,0,,{{\\an5\\pos({cx},{cy})\\fn{fam}\\b{b}\\fs{fs}\\c{col}\\fad(70,0){pop}}}{txt}")
open("kin.ass","w").write("\n".join(out)+"\n")
# emoji overlays: (cx,cy,size,tin,tout)
EM=[(208,1363,60,9.75,11.45),(424,1517,86,10.0,11.45),(750,1334,65,10.25,11.45),(262,564,75,10.5,11.45),(418,424,108,11.0,11.45)]
json.dump(EM,open("emoji.json","w"))
print(len(G),"words")
