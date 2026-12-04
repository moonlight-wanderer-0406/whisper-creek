import math
import random
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from geometry import Mesh, ROOT, TEX, ground, width, center, waterline, smooth, clamp, linked, materials

def terrain(c):
    m=Mesh()
    across=np.r_[np.linspace(-68,-13,13,endpoint=False),np.linspace(-13,13,108,endpoint=False),np.linspace(13,68,14)]
    rows=np.r_[np.linspace(-53,-19,12,endpoint=False),np.linspace(-19,23,212,endpoint=False),np.linspace(23,72,37)]
    last=[]
    for y in rows:
        row=[]
        for dx in across:
            x=center(y)+dx
            h=ground(x,y)
            noise=(math.sin(x*3.1+y*.85)*math.cos(y*1.71)+math.sin(x*.96-y*2.87))*.029
            h+=noise*smooth((abs(dx)/width(y)-.85)/.31)
            value=.80+.13*math.sin(x*1.9+y*.85)*math.cos(y*1.3)+.055*math.sin(y*4.8-x*1.2)
            row.append(m.vert((x,y,h),(value,value,.92*value,1)))
        if last:
            for i in range(len(row)-1):
                xx=center(y)+.5*(across[i]+across[i+1])
                mat="River gravel" if ground(xx,y)<waterline(y)+.23 else "Moss and sward"
                ids=(last[i],last[i+1],row[i+1],row[i])
                scale=.62 if mat=="River gravel" else .385
                m.face(ids,mat,[(m.v[k][0]*scale,m.v[k][1]*scale) for k in ids],True)
        last=row
    m.object("Valley floor • gravel bed and rising banks",c)
    # Three irregular silhouettes recede beyond the brows of the wooded banks.
    for band,(distance,height) in enumerate([(48,8),(66,12),(83,16)]):
        ridge=Mesh();last=None
        for i in range(151):
            ang=i*math.tau/150
            radius=distance+2.7*math.sin(ang*5+band)
            crest=height+2.3*math.sin(ang*7+.9*band)+1.4*math.cos(ang*12.1)+.52*math.sin(ang*21)
            row=[ridge.vert((radius*s*math.cos(ang),radius*s*math.sin(ang),h)) for s,h in ((.80,-4),(1,crest),(1.15,crest*.72))]
            if last:
                for j in (0,1):ridge.face((last[j],row[j],row[j+1],last[j+1]),"Distant ridge",smooth=True)
            last=row
        ridge.object(f"Far wooded ridge {band+1}",c)

def stone_prototype(i,c,pebble=False):
    m=Mesh();bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2 if pebble else 3,radius=1)
    bm.verts.ensure_lookup_table()
    r=random.Random(16+i)
    phase=r.uniform(0,6); angle=r.uniform(.1,5)
    for v in bm.verts:
        x,y,z=v.co
        wave=1+.079*math.sin(3.8*x+2.3*y+phase)*math.cos(3.9*z-angle)+.049*math.cos(x*5.7-z*3+angle)
        flat=math.copysign(abs(z)**.82,z)
        tint=.88+.07*math.sin(x*4.1+y*2+phase)+.045*z
        m.vert((x*wave+.061*z,y*(wave+.039*math.sin(z*5)),flat*wave+.06*x),(tint,tint*.985,tint*.96,1))
    for f in bm.faces:
        uv=[(math.atan2(v.co.y,v.co.x)/math.tau+.5,math.asin(max(-1,min(1,v.co.z)))/math.pi+.5) for v in f.verts]
        if max(u for u,v in uv)-min(u for u,v in uv)>.5:uv=[(u+1 if u<.5 else u,v) for u,v in uv]
        m.face(tuple(v.index for v in f.verts),"Pebble" if pebble else "Stream granite",uv,True)
    bm.free()
    return m.object(("River pebble " if pebble else "Granite boulder ")+str(i+1),c)

def stones(c,proto):
    r=random.Random(918);pool=[stone_prototype(i,proto) for i in range(7)]
    small=[stone_prototype(i,proto,True) for i in range(4)]
    obstacles=[]
    def place(x,y,sx,sy,sz,z=None):
        base=ground(x,y)
        z=base+sz*r.uniform(.01,.28) if z is None else z
        form=r.choice(pool);angle=r.uniform(-.9,.9)
        linked(form,"Water-worn granite",c,(x,y,z),(sx,sy,sz),angle)
        if z+sz>waterline(y)-.06 and abs(x-center(y))<width(y)*1.22:
            obstacles.append((x,y,(sx+sy)/2,sx,sy,sz,z,angle,form))
    # An irregular stepping line alternates submerged slabs and pale exposed backs.
    for x,y,sx,sy,sz,top in [
        (-1.21,-6.0,.83,.61,.39,.23),(1.79,-4.12,.93,.64,.53,.44),(-.30,-2.72,.57,.40,.26,.13),
        (-2.03,-1.85,1.10,.78,.57,.48),(.75,.05,.86,.59,.41,.33),(-.88,1.73,.59,.43,.33,.21),
        (2.06,2.12,.99,.79,.62,.65),(.05,4.00,.68,.56,.41,.32),(-.88,6.11,.58,.39,.31,.24),
        (.46,8.09,.67,.49,.38,.31),(-.16,10.06,.44,.39,.32,.19)]:
        place(x+center(y)*.64,y,sx,sy,sz,waterline(y)+top-sz)
    for side in (-1,1):
        y=-19.
        while y<19:
            x=center(y)+side*width(y)*r.uniform(.91,1.32);s=r.uniform(.27,.80)
            if abs(x)<3.34 and 11.8<y<15.4:y+=1;continue
            place(x,y,s*r.uniform(.85,1.23),s*r.uniform(.68,1.16),s*r.uniform(.56,.91))
            y+=r.uniform(.55,1.71)
    for _ in range(130):
        y=r.uniform(-17,23);x=center(y)+r.choice([-1,1])*r.uniform(width(y)*1.12,10)
        if abs(x+5.1)<3 and abs(y-15.7)<3.8 or abs(x)<3.7 and 11<y<15.6:continue
        s=r.uniform(.14,.87);place(x,y,s,s*r.uniform(.55,1.0),s*r.uniform(.45,.8))
    for _ in range(3700):
        y=r.uniform(-16,16);x=center(y)+r.uniform(-1.21,1.21)*width(y)
        h=ground(x,y)
        if h>waterline(y)+.22:continue
        s=r.uniform(.028,.118)*(1.33 if abs(x-center(y))/width(y)>.83 else 1)
        linked(r.choice(small),"Shingle",c,(x,y,h+s*.28),(s*r.uniform(.80,1.4),s*r.uniform(.68,1.06),s*r.uniform(.42,.73)),r.uniform(0,math.tau))
    return obstacles

def normal_tile():
    # The two odd, slightly curved sets of wave crests repeat across the tile edges.
    n=512;v,u=np.mgrid[0:n,0:n]*(math.tau/n)
    r=np.random.default_rng(476)
    a=u+.11*np.sin(2*v+u)+.065*np.cos(4*v-u)+.024*np.sin(7*u+5*v)
    b=v+.13*np.sin(2*u-v)+.082*np.cos(2*v+u)+.045*np.sin(5*u-3*v)
    h=np.zeros_like(u)
    for i in range(46):
        k=int(r.integers(2,37));l=int(r.integers(-max(2,k//2),max(3,k//2)))
        h+=np.sin(l*a+k*b+r.uniform(0,math.tau))*r.uniform(.6,1.3)/(k**1.55)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*5.6
    dy=(np.roll(h,-1,0)-np.roll(h,1,0))*5.6
    norm=np.sqrt(dx*dx+dy*dy+1)
    pix=np.stack((.5-.5*dx/norm,.5-.5*dy/norm,.5+.5/norm,np.ones_like(h)),axis=-1)
    image=bpy.data.images.new("Baked creek ripple normals",width=n,height=n,alpha=False)
    image.colorspace_settings.name="Non-Color"
    image.pixels.foreach_set(pix.astype(np.float32).ravel())
    image.filepath_raw=str(TEX/"water-normal.png");image.file_format="PNG";image.save();image.pack()
    mat=materials["Clear creek water"];nodes=mat.node_tree.nodes
    bs=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
    bs.inputs["IOR"].default_value=1.333
    bs.inputs["Transmission Weight"].default_value=.80
    bs.inputs["Roughness"].default_value=.13
    tex=nodes.new("ShaderNodeTexImage");tex.image=image
    normal=nodes.new("ShaderNodeNormalMap");normal.inputs["Strength"].default_value=.73
    mat.node_tree.links.new(tex.outputs["Color"],normal.inputs["Color"])
    mat.node_tree.links.new(normal.outputs["Normal"],bs.inputs["Normal"])

def river(c,obstacles):
    normal_tile()
    contact_map(obstacles)
    m=Mesh();last=[]
    for y in np.linspace(-27,30,273):
        row=[];mid=center(y);w=width(y)
        for t in np.linspace(-1.48,1.48,37):
            x=mid+t*w;depth=clamp((waterline(y)-ground(x,y))/.80)
            dx=-.20*math.cos(y*.32+.4)-.09*math.cos(y*.15-1.1);wake=0
            for ox,oy,rad,*_ in obstacles:
                rx=(x-ox)/rad;ry=(y-oy)/rad
                if abs(rx)>3 or abs(ry)>4:continue
                dx+=max(-1,min(1,rx))*.85*math.exp(-rx*rx*.55-(ry-.42)**2*.74)
                wake=max(wake,math.exp(-abs(ry+.50)*.78-abs(abs(rx)-.83)*2.95))
            speed=.46+.43*max(0,1-t*t)+.11*math.cos(y*.67+t)
            row.append(m.vert((x,y,waterline(y)),(clamp(.5+dx*.43),speed,wake,depth)))
        if last:
            for j in range(len(row)-1):
                ids=(last[j],last[j+1],row[j+1],row[j])
                uv=[(m.v[i][0]*.25,m.v[i][1]*.25) for i in ids]
                m.face(ids,"Clear creek water",uv,True)
        last=row
    ob=m.object("Creek surface",c)
    ob.shape_key_add(name="Basis")
    for j in range(4):
        key=ob.shape_key_add(name=f"Current phase {j+1}")
        for i,(x,y,z) in enumerate(m.v):
            wake=m.colors[i][2]
            shift=(.015*math.sin(y*2.14+.87*math.sin(x*2.2+y*.78)+j*math.pi*.5)
                   +(.009+.015*wake)*math.sin(y*4.9+x*1.82+j*math.pi*.5))
            key.data[i].co.z=z+shift
        for frame in (1,25,49,73,97):
            key.value=1. if (frame-1)//24%4==j else 0.;key.keyframe_insert("value",frame=frame)
    ob["Flow data"]="Tint RGBA: lateral velocity, downstream speed, stone wake, water depth (0–0.8 m). UV: 4 m per tile."

def contact_map(obstacles):
    # Intersect each exported stone with the inclined water plane. Paint foam only
    # adjacent to the actual contact and send a pair of widening wakes downstream.
    w,h=640,1536
    xx=np.linspace(-6,6,w);yy=np.linspace(-22,16,h)
    field=np.zeros((h,w,4),np.float32);field[:,:,3]=1
    for x,y,rad,sx,sy,sz,z,angle,form in obstacles:
        cs,sn=math.cos(angle),math.sin(angle)
        mesh=form.data
        verts=np.array([v.co[:] for v in mesh.vertices])
        lx,ly=verts[:,0]*sx,verts[:,1]*sy
        world=np.column_stack((x+lx*cs-ly*sn,y+lx*sn+ly*cs,z+verts[:,2]*sz))
        dz=world[:,2]-.012*world[:,1]
        if dz.min()>0 or dz.max()<0:continue
        cuts=[]
        for edge in mesh.edges:
            i,j=edge.vertices
            if (dz[i]>0)==(dz[j]>0):continue
            cuts.append(world[i,:2]+(world[j,:2]-world[i,:2])*(dz[i]/(dz[i]-dz[j])))
        if len(cuts)<3:continue
        cuts=np.array(cuts);cx,cy=cuts.mean(axis=0);rel=cuts-[cx,cy]
        az=np.arctan2(rel[:,1],rel[:,0]);order=np.argsort(az);radii=np.linalg.norm(rel,axis=1)[order]
        ix=np.flatnonzero(abs(xx-cx)<rad*2.5+.2);iy=np.flatnonzero((yy>cy-rad*3.6-.35)&(yy<cy+rad*2+.22))
        if len(ix)==0 or len(iy)==0:continue
        dx=xx[ix][None,:]-cx;dy=yy[iy][:,None]-cy
        angle_map=np.arctan2(dy,dx)
        radius=np.interp(angle_map,az[order],radii,period=math.tau)
        delta=np.sqrt(dx*dx+dy*dy)-radius
        contact=np.exp(-((delta-.031)/(.043+.015*np.cos(angle_map*4)))**2)
        tail=np.maximum(0,-dy);span=radii.max()*.79+tail*.23
        wake=np.exp(-((abs(dx)-span)/(.075+tail*.053))**2-tail/(rad*1.95+.05))*(dy<0)
        index=np.ix_(iy,ix)
        for channel,data in ((0,contact),(1,wake),(2,np.exp(-np.maximum(delta,0)/(rad*.48+.01)))):
            layer=field[:,:,channel];layer[index]=np.maximum(layer[index],data)
    img=bpy.data.images.new("Stone contacts and lee eddies",width=w,height=h,alpha=False)
    img.use_fake_user=True
    img.colorspace_settings.name="Non-Color";img.pixels.foreach_set(field.ravel())
    img.filepath_raw=str(TEX/"stone-contacts.png");img.file_format="PNG";img.save();img.pack()
