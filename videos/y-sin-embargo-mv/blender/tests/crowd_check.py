import bpy, sys, math
sys.path.insert(0, "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender/lib")
import common as C
sc = bpy.context.scene; C.render_setup(sc, "final", (1920, 540)); sc.eevee.taa_render_samples=16
C.world(sc, (0.05,0.05,0.06), 1)
for i,o in enumerate(sorted([o for o in bpy.data.objects if o.name.startswith("crowd_")], key=lambda o:o.name)):
    o.location = ((i-7.5)*0.75, 0, 0)
C.area_light("K", (-3,-6,4), (0,0,1), 3000, "#ffffff", 6)
cam = C.camera(lens=24, loc=(0,-9,1.2), target=(0,0,0.9))
sc.render.filepath="/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender/tests/crowd.png"; bpy.ops.render.render(write_still=True)
