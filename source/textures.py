"""Prepare CC0 surface scans and paint the transparent alder branch atlas."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import math
import random
import sys
import time
import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

OUT = Path(__file__).resolve().parents[1] / "assets" / "textures"
OUT.mkdir(parents=True, exist_ok=True)
scans = {
    "sward": "aerial_grass_rock", "gravel": "dry_river_pebbles",
    "granite": "rock_boulder_dry", "bark": "jolcham_oak_bark_01",
    "timber": "brown_planks_03", "masonry": "mossy_stone_wall",
}

def fetch(item):
    name, asset = item
    dest = OUT / (name + ".jpg")
    if dest.exists() and "--refresh" not in sys.argv:
        return
    for attempt in range(4):
        try:
            meta = requests.get("https://api.polyhaven.com/files/" + asset, timeout=25).json()
            channel = next(meta[k] for k in ("diff", "Diffuse", "color", "col") if k in meta)
            opts = channel["1k"]
            link = opts.get("jpg") or opts.get("png")
            result = requests.get(link["url"], timeout=50)
            result.raise_for_status()
            img = Image.open(BytesIO(result.content)).convert("RGB").resize((768,768), Image.Resampling.LANCZOS)
            if name == "granite":
                # Water-worn pale granite, retaining the scan's mineral variation.
                img = ImageOps.colorize(ImageOps.grayscale(img), "#8c8a7b", "#e9e2d0",
                                        blackpoint=15, whitepoint=206)
            if name == "sward":
                gray = ImageEnhance.Contrast(ImageOps.grayscale(img)).enhance(.85)
                img = ImageOps.colorize(gray, "#435a2d", "#cfca76", blackpoint=14, whitepoint=164)
            if name == "timber":
                img=ImageOps.colorize(ImageOps.grayscale(img).transpose(Image.Transpose.ROTATE_90),"#856e4f","#d9c490",blackpoint=29,whitepoint=192)
            if name == "masonry":
                img=ImageOps.colorize(ImageOps.grayscale(img),"#40483a","#c4bd9f",blackpoint=25,whitepoint=152)
            img.save(dest, quality=88, optimize=True)
            return
        except Exception:
            if attempt == 3: raise
            time.sleep(1)

def paint_spray():
    rng = random.Random(534)
    size = 768
    img = Image.new("RGBA",(size,size))
    d = ImageDraw.Draw(img)
    def line(a,b,c,w): d.line([a,b],fill=c,width=w)
    def leaf(base,angle,length,width):
        dx,dy = math.cos(angle),math.sin(angle)
        def pos(t,n): return (base[0]+dx*length*t-dy*n,base[1]+dy*length*t+dx*n)
        shade=rng.uniform(.72,1.18)
        green=tuple(min(252,int(k*shade)) for k in (119,148,63))
        def tone(f):return tuple(min(255,int(k*f)) for k in green)+(255,)
        for side,mult in [(1,1),(-1,.82)]:
            edge=[pos(0,0)]
            for i in range(1,16):
                t=i/16
                edge.append(pos(t,side*width*(math.sin(math.pi*t)**.9)*(1.0 if i%2 else .91)))
            edge += [pos(1,0), pos(.4,0)]
            d.polygon(edge,fill=tone(mult))
        line(pos(.04,0),pos(.92,0),tone(1.19),2)
        for t in (.22,.39,.55,.69):
            for side in (-1,1):
                line(pos(t,0),pos(t+.18,width*.63*side),tone(1.05),1)
    root=(382,749); end=(363,70)
    line(root,end,(98,91,52,255),7)
    for k in range(6):
        y=660-98*k
        for side in (-1,1):
            start=(380+(k-3)*-3,y+rng.uniform(-15,15))
            tip=(start[0]+side*(210-18*k+rng.uniform(-30,28)),start[1]-rng.uniform(98,160))
            line(start,tip,(94,91,53,255),4)
            ang=math.atan2(tip[1]-start[1],tip[0]-start[0])
            for j in range(1,6):
                t=j/6
                p=(start[0]+(tip[0]-start[0])*t, start[1]+(tip[1]-start[1])*t)
                for s in (-1,1):
                    a=ang+s*rng.uniform(.52,1.12)
                    leaf(p,a,rng.uniform(48,82)*(1-.04*k),rng.uniform(12,20))
            leaf(tip,ang,54,11)
    leaf(end,-1.64,55,15)
    img.resize((512,512),Image.Resampling.LANCZOS).save(OUT/"alder.png", optimize=True)

if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(fetch,scans.items()))
    paint_spray()
