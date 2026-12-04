import bpy,sys
from pathlib import Path
from mathutils import Matrix
skill=Path.home()/".agents/skills/blender-asset-qa/scripts";sys.path.insert(0,str(skill))
src=(skill/"qa_check.py").read_text(encoding="utf8")
token="    zf = _describe(zf_pairs)"
add="""
    for gi,gj in sorted(set(tuple(sorted((tri_meta[a][1],tri_meta[b][1]))) for a,b in zf_pairs)):
        lo=lambda g:tuple(round(v,3) for v in island_info[g]["center"])
        print("COPLANAR",lo(gi),lo(gj))
"""
ns={"__name__":"diagnostics","__file__":str(skill/"qa_check.py")};exec(src.replace(token,add+token),ns)
for prefix in ["Keeper's cottage","Old mill leat"]:
 ob=next(o for o in bpy.context.scene.objects if o.name.startswith(prefix));ob.matrix_world=Matrix.Identity(4);bpy.context.view_layer.update()
 rep=ns["run"](objects=[ob.name],profile="render",eps=.0003,tol=.002)
 print("FLOAT",[f["center"] for f in rep["floating"]])
print("PACK",[(i.name,len(i.packed_files)) for i in bpy.data.images])
