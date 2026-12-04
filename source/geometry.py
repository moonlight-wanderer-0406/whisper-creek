"""Small mesh-building helpers. Blender coordinates are east, upstream, up."""
import bpy
import math
from mathutils import Vector
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
TEX=ROOT/"assets"/"textures"
materials={}

def material(name, color, texture=None, rough=.84, alpha=False, emission=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    bs=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=rough
    if texture:
        node=m.node_tree.nodes.new("ShaderNodeTexImage")
        node.image=bpy.data.images.load(str(TEX/texture),check_existing=True)
        m.node_tree.links.new(node.outputs["Color"],bs.inputs["Base Color"])
        if alpha:
            m.node_tree.links.new(node.outputs["Alpha"],bs.inputs["Alpha"])
            m.surface_render_method="DITHERED"
            m.use_backface_culling=False
    if emission:
        bs.inputs["Emission Color"].default_value=(*color,1)
        bs.inputs["Emission Strength"].default_value=emission
    materials[name]=m
    return m

class Mesh:
    def __init__(self):
        self.v=[]; self.f=[]; self.info=[]; self.colors=[]
    def vert(self,p,c=(1,1,1,1)):
        self.colors.append(c)
        self.v.append(tuple(p))
        return len(self.v)-1
    def face(self,indices,mat,uv=None,smooth=False):
        self.f.append(tuple(indices))
        self.info.append((mat,uv,smooth))
    def object(self,name,collection,loc=(0,0,0)):
        data=bpy.data.meshes.new(name)
        data.from_pydata(self.v,[],self.f)
        data.update()
        names=list(dict.fromkeys(i[0] for i in self.info))
        for m in names: data.materials.append(materials[m])
        ids={m:i for i,m in enumerate(names)}
        uvmap=data.uv_layers.new(name="Surface")
        uvdata=np.empty((len(data.loops),2),np.float32)
        for poly,(m,uv,sm),face in zip(data.polygons,self.info,self.f):
            poly.material_index=ids[m]; poly.use_smooth=sm
            if uv is None:
                n=poly.normal
                axes=(0,1) if abs(n.z)>.55 else ((0,2) if abs(n.y)>abs(n.x) else (1,2))
                uv=[(self.v[i][axes[0]]*.67,self.v[i][axes[1]]*.67) for i in face]
            uvdata[poly.loop_start:poly.loop_start+len(face)]=uv
        uvmap.uv.foreach_set("vector",uvdata.ravel())
        color=data.color_attributes.new(name="Tint",type="BYTE_COLOR",domain="POINT")
        color.data.foreach_set("color",np.asarray(self.colors,np.float32).ravel())
        data.color_attributes.active_color=color
        obj=bpy.data.objects.new(name,data)
        collection.objects.link(obj); obj.location=loc
        return obj
    def box(self,center,dims,mat,axes=None,tint=(1,1,1,1)):
        p=Vector(center); d=Vector(dims)*.5
        a,b,c=axes or (Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
        idx=[self.vert(p+a*(sx*d.x)+b*(sy*d.y)+c*(sz*d.z),tint)
             for sx,sy,sz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:self.face([idx[i] for i in face],mat)
    def tube(self,points,radii,mat,n=7,tint=(1,1,1,1)):
        points=[Vector(p) for p in points]
        rings=[]; lengths=[0]
        for k,p in enumerate(points):
            direction=(points[min(k+1,len(points)-1)]-points[max(0,k-1)]).normalized()
            if k==0: side=direction.cross(Vector((0,1,0)) if abs(direction.y)<.85 else Vector((1,0,0))).normalized()
            side=(side-direction*side.dot(direction)).normalized()
            up=direction.cross(side)
            rings.append([self.vert(p+radii[k]*(side*math.cos(i*math.tau/n)+up*math.sin(i*math.tau/n)),tint) for i in range(n)])
            if k: lengths.append(lengths[-1]+(p-points[k-1]).length)
        for k in range(len(rings)-1):
            for i in range(n):
                j=(i+1)%n
                uv=[(u,v*.75) for u,v in [(i/n,lengths[k]),((i+1)/n,lengths[k]),((i+1)/n,lengths[k+1]),(i/n,lengths[k+1])]]
                self.face((rings[k][i],rings[k][j],rings[k+1][j],rings[k+1][i]),mat,uv,True)
        self.face(rings[0][::-1],mat)
        self.face(rings[-1],mat)

def collection(name):
    c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c);return c

def linked(proto,name,c,pos,scale=(1,1,1),angle=0):
    ob=bpy.data.objects.new(name,proto.data)
    c.objects.link(ob);ob.location=pos;ob.rotation_euler.z=angle;ob.scale=scale
    return ob

def center(y): return .72*math.sin(y*.32+.4)+.58*math.sin(y*.15-1.1)
def width(y): return 2.48+.42*math.cos(y*.31+.7)+.21*math.sin(y*.72)
def waterline(y):return .012*y
def clamp(x):return max(0,min(1,x))
def smooth(x):
    t=clamp(x);return t*t*(3-2*t)
def ground(x,y):
    d=abs(x-center(y))/width(y)
    h=waterline(y)-.47+.12*math.sin(x*2+y*1.3)*math.cos(y*.8)+.11*math.cos(y*.95+x*1.7)
    bank=smooth((d-.60)/.93)
    relief=.79+.40*math.sin(y*.47+x*.7)+.23*math.cos(y*.8-x*.44)
    h+=bank*relief+.64*smooth((d-.91)/.69)
    h+=smooth((d-1)/2.3)*(.88*math.sin(y*.27+x*.71)+.5*math.cos(y*.34-x*.45))
    h+=2.5*math.exp(-((x+4.7)/4.9)**2-((y-13.8)/6.4)**2)*smooth((d-.85)/.63)
    h+=smooth((d-2.2)/4)*1.5
    h+=smooth((y-17)/14)*(2.5+.9*math.sin(x*.5))
    # The mill crossing is buried at its shoulders, with a banked path above the barrel.
    approach=math.exp(-((y-13.35)/3.85)**4)*smooth((abs(x-.10)-1.37)/2.05)
    h=max(h,h+(2.66+.10*math.cos(x*1.1)-h)*approach)
    # The buried spring continues behind the dark throat under the upstream hillside.
    spring_cover=smooth((y-16.52)/.30)*(1-smooth((y-17.5)/4.8))*(1-smooth((abs(x-.1)-1.42)/2.1))
    h=max(h,h+(2.62+.18*math.cos(x*.9)-h)*spring_cover)
    # A small level shelf holds the cut-stone footings on the left bank.
    shelf=smooth((3.7-abs(x+5.1))/.85)*smooth((3.25-abs(y-15.8))/.85)
    return h*(1-shelf)+3.56*shelf
