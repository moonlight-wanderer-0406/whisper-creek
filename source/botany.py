"""Alder forks and compound sprays, creekside ferns, sedges and foxglove spires."""
import math
import random
from mathutils import Vector
from geometry import Mesh, linked, center, width, ground

TAU=math.tau
UP=Vector((0,0,1))
def direction(a): return Vector((math.cos(a),math.sin(a),0))

def spray(m,p,forward,length,width,twist,rng):
    f=forward.normalized()
    w=f.cross(UP)
    if w.length<.02:w=Vector((1,0,0))
    w.normalize()
    w=w*math.cos(twist)+f.cross(w)*math.sin(twist)
    mid=p+f*(length*.48)
    bright=rng.uniform(.70,1.)
    tint=(bright,rng.uniform(.83,1)*bright,rng.uniform(.73,.98)*bright,1)
    coords=[p-w*width*.31,p+w*width*.31,mid+w*width*.55,mid+f*length*.51+w*width*.55,
            mid+f*length*.51-w*width*.55,mid-w*width*.55]
    ids=[m.vert(q,tint) for q in coords]
    m.face([ids[i] for i in (0,1,2,5)],"Alder leaves",[(0,0),(1,0),(1,.48),(0,.48)],True)
    m.face([ids[i] for i in (5,2,3,4)],"Alder leaves",[(0,.48),(1,.48),(1,1),(0,1)],True)

def alder(index,c,shrub=False):
    r=random.Random(537+index+(140 if shrub else 0));m=Mesh()
    h=r.uniform(5.8,8.2); spread=r.uniform(2.05,3.04)
    lean=direction(r.random()*TAU)*r.uniform(.35,1.05)
    def trunk(t):return lean*t*t+Vector((.13*math.sin(t*5),.12*math.sin(t*6),t*h))
    m.tube([trunk(t) for t in (0,.08,.3,.53,.78,1)],[.215,.155,.133,.11,.069,.021],"Oak bark",9)
    for k in range(6):
        a=direction(k*TAU/6+r.random()*.4)
        m.tube([trunk(.037),a*.31+UP*.067,a*.69-UP*.06],[.144,.082,.027],"Oak bark",6)
    count=13 if not shrub else 11
    for i in range(count):
        t=.31+.62*(i+.35)/count
        a=i*2.399+r.uniform(-.55,.55);d=direction(a)
        length=spread*(1.02-.57*(t-.3)) *r.uniform(.77,1.26)
        start=trunk(t);mid=start+d*length*.44+UP*r.uniform(.43,.84)
        end=start+d*length+UP*r.uniform(.81,1.61)
        m.tube([start,mid,end],[.09*(1.3-t),.057*(1.4-t),.016],"Oak bark",6)
        for j in range(5):
            f=.31+j*.14
            base=mid.lerp(end,max(0,(f-.44)/.56)) if f>.44 else start.lerp(mid,f/.44)
            ad=a+(-1 if j%2 else 1)*r.uniform(.42,1.26)
            tw=direction(ad);tip=base+tw*r.uniform(.44,.94)+UP*r.uniform(.30,.83)
            m.tube([base,(base+tip)*.5+UP*.05,tip],[.028,.018,.005],"Oak bark",5)
            for q in range(5):
                angle=ad+r.uniform(-1.53,1.53)
                forward=direction(angle)+UP*r.uniform(-.8,1.15)
                origin=base.lerp(tip,.26+.155*q)
                spray(m,origin,forward,r.uniform(.85,1.48),r.uniform(.64,1.12),r.uniform(-.95,.95),r)
    name=("Underwood" if shrub else "Alder")+f" · form {index+1}"
    return m.object(name,c)

def fern(index,c):
    r=random.Random(110+index);m=Mesh()
    for i in range(10):
        d=direction(i*2.399+r.uniform(-.3,.3));side=UP.cross(d)
        length=r.uniform(.41,.86);lift=r.uniform(.25,.53)
        def point(t):return d*length*(t**1.4)+UP*(lift*math.sin(t*math.pi*.78))
        # Narrow tapered midrib, enough geometry to read against moving water.
        stem=[]
        for k in range(10):
            p=point(k/9);stem.append((m.vert(p-side*.006),m.vert(p+side*.006)))
        for k in range(9):m.face((*stem[k],stem[k+1][1],stem[k+1][0]),"Fern")
        for j in range(1,13):
            t=j/14;mid=point(t);l=.14*(math.sin(t*math.pi)**.59)*(length/.61)
            for s in (-1,1):
                reach=side*s*l+d*(.045+.09*t)
                bright=r.uniform(.66,1.0)
                col=(bright,bright,r.uniform(.60,.96),1)
                verts=[m.vert(p,col) for p in (mid,mid+reach*.45-d*.023,mid+reach+UP*.025,mid+reach*.51+d*.017+UP*.015)]
                m.face(verts,"Fern",smooth=True)
    return m.object(f"Lady fern · {index+1}",c)

def sedge(index,c):
    r=random.Random(index+430);m=Mesh()
    for i in range(29):
        a=r.random()*TAU;d=direction(a);side=d.cross(UP)
        p=direction(r.random()*TAU)*r.uniform(.01,.12);l=r.uniform(.17,.52);w=r.uniform(.009,.024)
        mid=p+UP*l*.69+d*l*.19;tip=p+UP*l+d*l*r.uniform(.35,.92)
        shade=r.uniform(.52,.99)
        ids=[m.vert(q,col) for q,col in ((p-side*w,(.38,.43,.28,1)),(p+side*w,(.38,.43,.28,1)),(mid+side*w*.55,(shade,shade,.8,1)),(tip,(.99,.98,.76,1)),(mid-side*w*.55,(shade,shade,.8,1)))]
        m.face([ids[j] for j in (0,1,2,4)],"Sedge")
        m.face([ids[j] for j in (4,2,3)],"Sedge")
    return m.object(f"Wood sedge · {index+1}",c)

def flowers(index,c):
    r=random.Random(90+index);m=Mesh()
    for k in range(3):
        d=direction(k*2.4);p=d*r.uniform(.05,.15);h=r.uniform(.46,.86)
        m.tube([p,p+d*.08+UP*h*.59,p+d*.13+UP*h],[.011,.008,.003],"Fern",5)
        for j in range(11):
            t=.43+.051*j;ang=j*2.4;side=direction(ang);cross=side.cross(UP)
            base=p+d*.13*t+UP*(t*h)
            tip=base+side*.072-UP*.023
            rim=[m.vert(tip+cross*(math.cos(i*TAU/6)*.025)+UP*(math.sin(i*TAU/6)*.033)) for i in range(6)]
            b=m.vert(base)
            for i in range(6):m.face((b,rim[(i+1)%6],rim[i]),"Foxglove" if index%2==0 else "Meadowsweet",smooth=True)
    return m.object(f"Flowering spires · {index+1}",c)

def populate(c,proto):
    r=random.Random(1274)
    trees=[alder(i,proto) for i in range(5)]
    shrubs=[alder(i,proto,True) for i in range(2)]
    ferns=[fern(i,proto) for i in range(3)]
    blades=[sedge(i,proto) for i in range(3)]
    blooms=[flowers(i,proto) for i in range(2)]
    def plant(pool,x,y,scale):
        p=r.choice(pool);s=scale
        return linked(p,p.name,c,(x,y,ground(x,y)-.026),(s*r.uniform(.9,1.08),s,s*r.uniform(.88,1.15)),r.uniform(0,TAU))
    # Framing trees leave a sightline from the creek to the low arch and the cottage windows.
    anchors=[(4.25,-4.8,1.03),(-5.2,-1.1,.94),(5.7,3.3,.99),(-6.8,5.8,.85),(-8.9,12.6,1.12),(5.3,10.8,.83),
             (4.6,17.2,.89),(-9.8,20.3,1.12),(-2.9,23.8,.94),(1.5,24,.94),(-6.4,26.3,1.1)]
    for x,y,s in anchors:plant(trees,x,y,s)
    points=[(x,y) for x,y,_ in anchors]
    for _ in range(1400):
        x=r.uniform(-43,43);y=r.uniform(-29,52)
        if abs(x-center(y))<4.5 or (-10<x<2.3 and 5<y<20.5):continue
        if any((x-a)**2+(y-b)**2<13.5 for a,b in points):continue
        points.append((x,y));plant(trees,x,y,r.uniform(.66,1.22))
        if len(points)>190:break
    for _ in range(150):
        y=r.uniform(-16,30);x=center(y)+r.choice([-1,1])*r.uniform(width(y)+1.2,12)
        if -8.6<x<-1.7 and 10<y<19:continue
        plant(shrubs,x,y,r.uniform(.12,.30))
    for _ in range(3100):
        y=r.uniform(-15,23)
        x=center(y)+r.choice([-1,1])*(width(y)*r.uniform(.91,2.15))
        if abs(x+5)<3.1 and abs(y-15.7)<3.6 or abs(x)<3.55 and 11.4<y<15.5:continue
        if ground(x,y)<.012*y+.07:continue
        plant(blades,x,y,r.uniform(.57,1.16))
    for _ in range(160):
        y=r.uniform(-14,23);x=center(y)+r.choice([-1,1])*width(y)*r.uniform(1.04,2.05)
        if abs(x+5)<3.4 and abs(y-15.7)<4 or abs(x)<3.7 and 11<y<15.5:continue
        plant(ferns,x,y,r.uniform(.63,1.29))
    for px,py in [(-3.8,-2.8),(3.4,2.9),(-2.95,4.7),(3.64,8),(-3.8,10.3),(4,-6.5)]:
        for j in range(8):
            x=px+r.uniform(-.57,.57);y=py+r.uniform(-.65,.65)
            if ground(x,y)>y*.012+.13:plant(blooms,x,y,r.uniform(.8,1.22))
    for _ in range(25):
        x=r.uniform(-3.1,3.3);y=r.uniform(12.08,14.97);s=r.uniform(.38,.71)
        linked(r.choice(blades),"Grass on mill crossing",c,(x,y,2.65),(s,s,s),r.uniform(0,TAU))
    for x in (-2.92,-2.49,-1.74,1.92,2.7):
        linked(r.choice(ferns),"Wall fern",c,(x,12.06,2.67),(.65,.65,.63),r.uniform(0,TAU))
    # A leaning alder on the near bank frames the roof across the water.
    m=Mesh()
    pts=[(4.58,-3.65,ground(4.58,-3.65)-.1),(4.31,-3.48,2.55),(3.65,-3.48,2.94),
         (2.66,-3.43,3.22),(1.74,-3.38,3.60),(.63,-3.19,4.03),(-.12,-3.29,4.31)]
    m.tube(pts,[.32,.27,.21,.16,.108,.066,.019],"Oak bark",11)
    for j in range(1,6):
        base=Vector(pts[j]);end=base+Vector((r.uniform(-.71,-.28),r.uniform(-.50,.63),r.uniform(.54,.97)))
        m.tube([base,base.lerp(end,.38)+UP*.07,end],[.072,.048,.009],"Oak bark",7)
        for i in range(8):
            f=direction(i*2.4)+UP*r.uniform(-.53,.61)
            spray(m,base.lerp(end,.3+.09*i),f,r.uniform(.48,.88),r.uniform(.38,.71),r.uniform(-.87,.75),r)
    m.object("Low alder • limb above the home camera",c)
