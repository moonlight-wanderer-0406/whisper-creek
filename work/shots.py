import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path.home()/".agents/skills/blender-asset-qa/scripts"));import review_shots
out=Path(bpy.data.filepath).parents[1]/"work"
obs=[o.name for o in bpy.context.scene.objects if o.name.startswith(("Keeper's cottage","Old mill leat"))]
for mode in ("material","wire"):
 review_shots.run(objects=obs,out=str(out/f"construction-{mode}.png"),views=["front","back","three_quarter"],mode=mode,res=320)
print("SHEET_DONE")
