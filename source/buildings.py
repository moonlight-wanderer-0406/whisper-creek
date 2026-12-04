import math
import random
from mathutils import Vector
from geometry import Mesh, ground

def make_arch(c):
    rng=random.Random(209); m=Mesh()
    x0,y0=.10,12.0
    radius,spring=1.14,.52
    def archpoint(r,a,y):return (x0+r*math.cos(a),y,spring+r*math.sin(a))
    def voussoir(a,b,inner,outer,ya,yb,mat):
        ids=[m.vert(archpoint(r,t,y)) for y in (ya,yb) for r,t in ((inner,a),(outer,a),(outer,b),(inner,b))]
        for f in ((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)):
            m.face([ids[i] for i in f],mat)
    for i in range(17):
        a=math.pi*i/17;b=math.pi*(i+1)/17
        voussoir(a,b,radius,radius+.39,y0+.02,y0+4.65,"Arch masonry")
        voussoir(a+.006,b-.006,radius-.045,radius+rng.uniform(.416,.472),y0-rng.uniform(.055,.115),y0+.056,"Cut limestone")
        pts=[archpoint(radius+.37,a,y0+.06), archpoint(radius+.37,b,y0+.06)]
        ids=[m.vert((x,y,z)) for y in (y0+.06,y0+3.04) for x,_,z in (pts[0],pts[1],(pts[1][0],0,2.49),(pts[0][0],0,2.49))]
        for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6)):
            m.face([ids[j] for j in f],"Arch masonry")
    for sign in (-1,1):
        m.box((x0+sign*(radius+.19),y0+1.56,.01),(.38,3.14,1.02),"Arch masonry")
        for j in range(2):m.box((x0+sign*(radius+.17),y0-.015,.09+j*.28),(.43,.19,.27),"Cut limestone")
        m.box((x0+sign*2.36,y0+1.56,.932),(1.72,3.08,3.10),"Arch masonry")
    m.box((x0,y0+1.57,2.53),(6.56,3.20,.19),"Cut limestone")
    for side in (0,1):
        for i in range(12):
            x=x0+(i-5.5)*.55
            m.box((x,y0+side*3.03+.09,2.69+rng.uniform(-.025,.025)),(.54,.30,rng.uniform(.19,.26)),"Arch masonry")
    # Soil has built up across the old crossing; moss rolls over the coping in patches.
    last=[]
    for i in range(36):
        x=x0-3.34+i*.19
        fringe=.11+.06*math.sin(x*5)+.055*math.sin(x*9+.7)
        row=[]
        for y,h in [(y0-.055,2.76-fringe),(y0+.05,2.80),(y0+.46,2.70),(y0+1.6,2.67),(y0+2.57,2.72),(y0+3.13,2.79)]:
            row.append(m.vert((x,y,h+.036*math.sin(x*3.7)+.023*math.sin(x*9.1+y))))
        if last:
            for k in range(len(row)-1):
                m.face((last[k],row[k],row[k+1],last[k+1]),"Moss and sward",smooth=True)
        last=row
    last=[]
    for k in range(13):
        t=k/12;y=y0+3.04+t*1.95
        row=[]
        for j in range(25):
            u=j/12-1;x=x0+u*3.05
            top=2.65-.04*t+.10*math.sin(x*2.6+y*1.2)
            side=ground(x,y)-.045
            factor=max(0,min(1,(abs(u)-.47)/.53))
            height=top*(1-factor)+side*factor
            row.append(m.vert((x,y,height)))
        if last:
            for j in range(24):m.face((last[j],last[j+1],row[j+1],row[j]),"Moss and sward",smooth=True)
        last=row
    # The return bends underground; a dark backing is visible from the downstream reach.
    m.box((x0,y0+4.60,.72),(2.54,.21,2.36),"Tunnel shade")
    m.object("Old mill leat • stone arch",c)

def make_house(c):
    rng=random.Random(455);m=Mesh()
    cx,cy,z=-5.0,15.7,3.91
    def box(x,y,h,w,d,t,mat,axes=None,tint=(1,1,1,1)):m.box((x,y,h),(w,d,t),mat,axes,tint)
    box(0,0,-.25,4.65,3.52,.5,"Arch masonry")
    box(0,0,.05,4.8,3.67,.15,"Dark timber")
    ht=2.60
    windows=[(-1.36,1.14,.98,.97),(1.32,1.14,.98,.97)]
    door=(0,.0,.84,2.03)
    def front_row(z1,z2,holes,y):
        intervals=[(-2.32,2.32)]
        for x,bottom,w,h in holes:
            if z1>=bottom+h or z2<=bottom:continue
            ranges=[]
            for lo,hi in intervals:
                if x-w/2>lo:ranges.append((lo,min(hi,x-w/2)))
                if x+w/2<hi:ranges.append((max(lo,x+w/2),hi))
            intervals=ranges
        for lo,hi in intervals:
            if hi>lo:box((hi+lo)/2,y,(z1+z2)/2,hi-lo,.14,z2-z1-.003,"Honey siding")
    for i in range(18):
        z1=.12+i*.14;z2=z1+.14
        front_row(z1,z2,windows+[door],-1.77)
        front_row(z1,z2,[],1.77)
        for sign in (-1,1):
            box(sign*2.31,0,(z1+z2)/2,.13,3.50,.138,"Honey siding")
    for x in (-2.33,2.33):
        for y in (-1.79,1.79):box(x,y,1.38,.15,.15,2.69,"Dark timber")
    for x,bottom,w,h in windows:
        box(x,-1.72,bottom+h/2,w+.012,.065,h+.012,"Lamplit window")
        for side in (-1,1):
            box(x+side*w*.5,-1.83,bottom+h*.5,.092,.18,h+.12,"Window timber")
            box(x+side*(w*.5+.17),-1.825,bottom+h*.5,.22,.09,h,"Green shutters")
            for k in range(7):
                box(x+side*(w*.5+.17),-1.886,bottom+.09+k*.135,.182,.045,.033,"Dark timber")
        for zz in (bottom,bottom+h):box(x,-1.85,zz,w+.18,.18,.075,"Window timber")
        box(x,-1.78,bottom+h*.5,.035,.065,h,"Window timber")
        box(x,-1.78,bottom+h*.53,w,.065,.04,"Window timber")
        box(x,-1.89,bottom-.09,w+.29,.29,.09,"Dark timber")
    box(0,-1.71,1.04,.82,.13,2.01,"Dark timber")
    for x in (-.44,.44):box(x,-1.83,1.02,.09,.16,2.04,"Window timber")
    box(0,-1.838,2.05,.96,.15,.10,"Window timber")
    box(0,-1.79,1.45,.50,.04,.64,"Lamplit window")
    box(0,-1.83,1.45,.035,.04,.67,"Window timber")
    box(0,-1.83,1.45,.52,.04,.035,"Window timber")
    box(.28,-1.806,.95,.047,.084,.08,"Brass")
    box(0,-2.42,.005,5.13,1.43,.18,"Dark timber")
    for i in range(18):box(-2.445+i*.287,-2.42,.114,.279,1.474,.063,"Porch boards")
    for x in (-2.42,2.42,-.74,.74):
        wx=cx+x*math.cos(.095)+2.99*math.sin(.095)
        wy=cy+x*math.sin(.095)-2.99*math.cos(.095)
        drop=max(.52,z-ground(wx,wy)+.40)
        box(x,-2.99,-drop/2,.22,.22,drop,"Dark timber")
        box(x,-2.99,1.30,.11,.11,2.39,"Window timber")
    for s in (-1,1):
        box(s*1.59,-2.99,.93,1.62,.115,.09,"Window timber")
        for j in range(6):box(s*(.84+.284*j),-2.99,.56,.045,.055,.72,"Dark timber")
    for i in range(4):
        y=-3.19-i*.245;top=.02-i*.14
        box(0,y,top-.054,1.43,.29,.108,"Porch boards")
        box(0,y,top-.40,1.30,.248,.65,"Arch masonry")
    # Continuous gable caps, projecting eaves, raised metal seams and ridge flashing.
    for side in (-1,1):
        ids=[m.vert((side*2.337,y,h)) for y,h in ((-1.78,ht),(1.78,ht),(0,3.94))]
        m.face(ids if side>0 else ids[::-1],"Honey siding")
    for sy in (-1,1):
        axis=Vector((0,sy,-.67)).normalized()
        ax=Vector((sy,0,0)); normal=ax.cross(axis)
        axes=(ax,axis,normal)
        box(0,sy*1.10,3.22,5.40,2.66,.15,"Patina roof",axes)
        for i in range(22):
            box(-2.65+i*.252,sy*1.10,3.30,.026,2.66,.045,"Roof seams",axes)
        for s in (-1,1):box(s*2.66,sy*1.10,3.15,.11,2.70,.18,"Window timber",axes)
        box(0,sy*2.19,2.46,5.48,.12,.16,"Window timber")
    box(0,0,3.995,5.49,.18,.115,"Roof seams")
    porch_axes=(Vector((1,0,0)),Vector((0,1,.23)).normalized(),Vector((0,-.23,1)).normalized())
    box(0,-2.48,2.55,5.46,1.69,.11,"Patina roof",porch_axes)
    box(0,-3.29,2.34,5.51,.11,.15,"Window timber")
    box(1.49,.69,3.89,.51,.59,1.58,"Arch masonry")
    box(1.49,.69,4.72,.63,.72,.15,"Cut limestone")
    for xx in (-.54,.54):
        box(xx,-1.92,1.92,.12,.15,.24,"Lamplit window")
        box(xx,-1.92,2.06,.18,.19,.055,"Dark timber")
    ob=m.object("Keeper's cottage • porch, shutters and folded roof",c,(cx,cy,z))
    ob.rotation_euler.z=.095
