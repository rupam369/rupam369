#!/usr/bin/env python3
"""Generate NEXUS animated GIF assets for Rupam Pradhan's GitHub profile."""
from __future__ import annotations
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
W, H, FRAMES = 1280, 320, 40
DURATION = 90
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

def ft(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()

KICK, NAME, ROLE, SUB, MICRO = ft(MONO, 12), ft(BOLD, 52), ft(REG, 17), ft(REG, 13), ft(MONO, 10)
TRACES = [
    [(620,90),(710,90),(750,130),(830,130)],
    [(610,236),(720,236),(775,190),(850,190)],
    [(720,45),(785,45),(825,85),(905,85)],
    [(700,282),(790,282),(835,238),(910,238)]
]

def blend(a,b,t):
    return tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))

def make_bg():
    im=Image.new("RGB",(W,H)); p=im.load()
    for x in range(W):
        t=x/(W-1); base=blend((5,13,29),(7,27,57),t)
        for y in range(H):
            g=max(0.0,1-math.sqrt(((x-1000)/520)**2+((y-155)/300)**2))
            p[x,y]=tuple(min(255,int(base[k]+g*(8,28,55)[k])) for k in range(3))
    d=ImageDraw.Draw(im,"RGBA")
    for x in range(24,W,40): d.line((x,0,x,H),fill=(75,145,215,14))
    for y in range(20,H,40): d.line((0,y,W,y),fill=(75,145,215,14))
    for x in range(760,1240,20): d.line((x,14,x,20),fill=(116,186,238,28))
    return im

BASE=make_bg()

def render(i):
    ph=2*math.pi*i/FRAMES
    im=BASE.convert("RGBA")
    glow=Image.new("RGBA",(W,H),(0,0,0,0))
    gd=ImageDraw.Draw(glow,"RGBA")
    # Soft light trails and packets moving along circuit routes.
    for j,path in enumerate(TRACES):
        gd.line(path,fill=(38,132,235,74),width=3,joint="curve")
        t=(i/FRAMES+j*.23)%1
        seg=min(int(t*(len(path)-1)),len(path)-2)
        u=t*(len(path)-1)-seg
        x=path[seg][0]*(1-u)+path[seg+1][0]*u
        y=path[seg][1]*(1-u)+path[seg+1][1]*u
        gd.ellipse((x-10,y-10,x+10,y+10),fill=(70,170,255,105))
    cx,cy=1035,160
    for r,a in [(118,42),(96,86),(73,95),(53,70)]:
        gd.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(58,160,250,a),width=3)
    scan=760+(i/FRAMES)*450
    gd.line((scan,24,scan,296),fill=(75,177,255,65),width=4)
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(13)))
    d=ImageDraw.Draw(im,"RGBA")
    # Crisp circuit architecture on top of the soft glow.
    for path in TRACES:
        d.line(path,fill=(56,148,231,165),width=1,joint="curve")
        for x,y in (path[0],path[-1]):
            d.ellipse((x-2,y-2,x+2,y+2),fill=(140,224,255,235))
    for r,col in [(118,(64,158,238,145)),(96,(79,183,250,190)),(73,(83,198,255,175)),(53,(48,124,206,170))]:
        d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=col,width=1)
    for start,extent,r,col in [
        (ph*180/math.pi,78,118,(112,225,255,255)),
        (220-ph*180/math.pi,48,96,(73,164,255,245)),
        (ph*180/math.pi+120,30,73,(153,235,255,240))
    ]:
        d.arc((cx-r,cy-r,cx+r,cy+r),start=start,end=start+extent,fill=col,width=3)
    # Instrument ticks and orbiting sensor nodes.
    for n in range(48):
        a=2*math.pi*n/48
        r1,r2=(129,136) if n%4==0 else (131,134)
        d.line((cx+math.cos(a)*r1,cy+math.sin(a)*r1,
                cx+math.cos(a)*r2,cy+math.sin(a)*r2),fill=(90,176,235,125))
    for n in range(4):
        a=ph+n*math.pi/2
        x,y=cx+math.cos(a)*118,cy+math.sin(a)*118
        d.ellipse((x-4,y-4,x+4,y+4),fill=(196,243,255,255),outline=(50,157,255,255),width=2)
    # Central processor mark and pins.
    d.rounded_rectangle((cx-29,cy-29,cx+29,cy+29),radius=8,
                        fill=(7,24,48,255),outline=(113,220,255,255),width=2)
    d.rounded_rectangle((cx-20,cy-20,cx+20,cy+20),radius=5,outline=(53,142,235,235),width=1)
    for k in range(4):
        off=-17+k*11
        d.line((cx-38,cy+off,cx-29,cy+off),fill=(126,221,255,240),width=2)
        d.line((cx+29,cy+off,cx+38,cy+off),fill=(126,221,255,240),width=2)
        d.line((cx+off,cy-38,cx+off,cy-29),fill=(126,221,255,240),width=2)
        d.line((cx+off,cy+29,cx+off,cy+38),fill=(126,221,255,240),width=2)
    d.text((cx-11,cy-9),"AI",font=ft(BOLD,17),fill=(223,248,255,255))
    # Crisp packets move along the signal traces.
    for j,path in enumerate(TRACES):
        t=(i/FRAMES+j*.23)%1
        seg=min(int(t*(len(path)-1)),len(path)-2)
        u=t*(len(path)-1)-seg
        x=path[seg][0]*(1-u)+path[seg+1][0]*u
        y=path[seg][1]*(1-u)+path[seg+1][1]*u
        d.ellipse((x-3,y-3,x+3,y+3),fill=(194,243,255,255))
        d.ellipse((x-7,y-7,x+7,y+7),outline=(74,177,255,175))
    d.line((scan,24,scan,296),fill=(75,177,255,35),width=1)
    # Stable brand typography.
    d.rounded_rectangle((34,28,285,53),radius=12,fill=(11,34,62,195),outline=(47,125,203,105))
    d.text((49,35),"NEXUS  /  ENGINEERING PROFILE",font=KICK,fill=(111,197,245,255))
    d.text((42,88),"RUPAM PRADHAN",font=NAME,fill=(235,245,255,255))
    d.rounded_rectangle((45,157,242,161),radius=2,fill=(34,119,225,255))
    d.rounded_rectangle((245,157,281,161),radius=2,fill=(83,214,255,190))
    d.text((43,181),"AIoT  /  ROBOTICS  /  EMBEDDED SYSTEMS  /  AI",font=ROLE,fill=(145,205,245,255))
    d.text((45,222),"BUILDING INTELLIGENT SYSTEMS THROUGH EXPERIMENTS",font=SUB,fill=(130,158,190,245))
    d.text((45,281),"LEARN  ·  BUILD  ·  ITERATE",font=MICRO,fill=(93,150,203,230))
    d.text((866,20),"SIGNAL / 01",font=MICRO,fill=(90,154,204,175))
    d.text((1140,285),"CORE ONLINE",font=MICRO,fill=(94,190,231,200))
    return im.convert("RGB")

def save_gif(frames,path,duration):
    sample=Image.new("RGB",(W,H*min(4,len(frames))))
    for n,f in enumerate(frames[:4]):
        sample.paste(f,(0,n*H))
    palette=sample.quantize(colors=128,method=Image.Quantize.MEDIANCUT)
    indexed=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    indexed[0].save(path,save_all=True,append_images=indexed[1:],
                    duration=duration,loop=0,optimize=True,disposal=2)

def make_divider():
    frames=[]; ww,hh,count=1280,42,32
    for i in range(count):
        t=i/count
        im=Image.new("RGB",(ww,hh),(5,13,29))
        d=ImageDraw.Draw(im,"RGBA")
        d.line((0,21,ww,21),fill=(45,105,160,85),width=1)
        for x in range(0,ww,24):
            d.line((x,16,x,26),fill=(60,128,190,35))
        c=int(t*ww)
        layer=Image.new("RGBA",(ww,hh),(0,0,0,0))
        ld=ImageDraw.Draw(layer,"RGBA")
        ld.line((max(0,c-110),21,min(ww,c+5),21),fill=(68,177,255,205),width=3)
        ld.ellipse((c-6,15,c+6,27),fill=(110,224,255,225))
        im=im.convert("RGBA")
        im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(5)))
        d=ImageDraw.Draw(im,"RGBA")
        d.line((max(0,c-110),21,min(ww,c+5),21),fill=(78,180,255,185),width=1)
        d.ellipse((c-2,19,c+2,23),fill=(196,242,255,255))
        frames.append(im.convert("RGB"))
    save_gif(frames,ASSETS/"nexus-divider.gif",80)

def main():
    save_gif([render(i) for i in range(FRAMES)],ASSETS/"nexus-hero.gif",DURATION)
    make_divider()
    for p in sorted(ASSETS.glob("*.gif")):
        print(f"{p}: {p.stat().st_size:,} bytes")

if __name__=="__main__":
    main()
