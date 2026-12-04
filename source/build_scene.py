"""Run with Blender in background or from the text editor to rebuild the creek."""
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import ROOT, collection, material
from landscape import terrain, stones, river
from buildings import make_arch, make_house
from botany import populate

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.unit_settings.system="METRIC"
scene.render.fps=24;scene.frame_start=1;scene.frame_end=96
for args in [
    ("Moss and sward",(.30,.38,.11),"sward.jpg"),("River gravel",(.38,.34,.26),"gravel.jpg"),
    ("Stream granite",(.66,.60,.45),"granite.jpg",.65),("Pebble",(.28,.26,.21),"granite.jpg",.63),
    ("Oak bark",(.18,.15,.09),"bark.jpg"),("Alder leaves",(.23,.34,.07),"alder.png",.91,True),
    ("Fern",(.13,.245,.039)),("Sedge",(.22,.32,.062)),("Foxglove",(.52,.15,.46)),("Meadowsweet",(.89,.78,.54)),
    ("Arch masonry",(.29,.32,.24),"masonry.jpg"),("Cut limestone",(.42,.43,.32),"granite.jpg"),
    ("Tunnel shade",(.012,.019,.016)),("Dark timber",(.105,.063,.033)),("Window timber",(.27,.19,.097)),
    ("Honey siding",(.51,.36,.19),"timber.jpg"),("Green shutters",(.105,.18,.14)),("Brass",(.48,.31,.095)),
    ("Lamplit window",(.92,.49,.13),None,.32,False,.65),("Patina roof",(.092,.20,.175),None,.65),
    ("Roof seams",(.114,.221,.184)),("Porch boards",(.38,.24,.12),"timber.jpg"),
    ("Clear creek water",(.074,.38,.30),None,.20),("Distant ridge",(.15,.235,.177))]:
    material(*args)
land=collection("01 | Valley and riverbed");stone=collection("02 | Water-worn stone")
wood=collection("03 | Riparian woods and understorey");arch=collection("04 | Mill leat and keeper's cottage")
flow=collection("05 | Authored current");rig=collection("06 | Studio camera and sun")
library=bpy.data.collections.new("Source forms • shared by grove and gravel instances")
terrain(land)
obstacles=stones(stone,library)
make_arch(arch);make_house(arch);populate(wood,library);river(flow,obstacles)
# Preserve prototypes as editable mesh datablocks through their placed instances.
cam=bpy.data.cameras.new("Creek level, upstream");camera=bpy.data.objects.new("Upstream camera",cam);rig.objects.link(camera)
camera.location=(.3,-8.9,1.83);camera.rotation_euler=(Vector((-.32,6.8,.38))-camera.location).to_track_quat("-Z","Y").to_euler()
cam.lens=29;scene.camera=camera
sun=bpy.data.lights.new("Dappled afternoon","SUN");sun.energy=3.2;sun.angle=math.radians(4)
light=bpy.data.objects.new("Dappled afternoon",sun);rig.objects.link(light)
light.rotation_euler=Vector((8,-13,-20)).to_track_quat("-Z","Y").to_euler()
scene.world=bpy.data.worlds.new("Afternoon haze");scene.world.color=(.36,.42,.47)
scene.render.engine="CYCLES";scene.cycles.samples=16;scene.render.resolution_x=1100;scene.render.resolution_y=760
scene.frame_set(1)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":area.spaces.active.region_3d.view_perspective="CAMERA"
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"blender"/"Whisper Creek.blend"),compress=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/"assets"/"creek.glb"),export_format="GLB",
                          export_vertex_color="ACTIVE",export_all_vertex_colors=False,
                          export_cameras=False,export_lights=False,export_morph_normal=False,
                          export_animations=True,export_animation_mode="ACTIONS")
print("WROTE creek with",len(scene.objects),"placed objects and",len(obstacles),"water contacts")
