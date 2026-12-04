import bpy, sys, json
from mathutils import Matrix
from pathlib import Path
sys.path.insert(0,str(Path.home()/".agents/skills/blender-asset-qa/scripts"))
import qa_check
out=Path(bpy.data.filepath).parents[1]/"work"
placed=[o for o in bpy.context.scene.objects if o.type=="MESH"]
assert all(o.matrix_world.to_3x3().determinant()>0 for o in placed)
unique={o.data.name:o for o in placed}
forms=[]
for name,ob in unique.items():
    copy=bpy.data.objects.new("Inspect "+name,ob.data)
    bpy.context.scene.collection.objects.link(copy);forms.append(copy.name)
bpy.context.view_layer.update()
r=qa_check.run(objects=forms,profile="game",max_tris=100000)
(out/"asset-qa.json").write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf8")
print("Asset audit",r["pass"],"errors",r["errors"],"warnings",len(r["warnings"]))
print("Forms",len(unique),"placed",len(placed),"triangles",sum(sum(len(f.vertices)-2 for f in o.data.polygons) for o in unique.values()))
for name in ["Old mill leat","Keeper's cottage"]:
    ob=next(o for o in placed if o.name.startswith(name))
    test=qa_check.run(objects=[ob.name],profile="render",eps=.0003,tol=.002)
    (out/("structure-"+name[:3]+".json")).write_text(json.dumps(test,ensure_ascii=False,indent=2),encoding="utf8")
    print("Structure",name,len(test["errors"]),str(test["errors"])[:320],len(test["warnings"]))
print("Packed images",[(i.name,bool(i.packed_file)) for i in bpy.data.images if i.type=="IMAGE" and i.has_data])
