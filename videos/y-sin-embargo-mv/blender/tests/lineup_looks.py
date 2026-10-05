import bpy, sys, math
sys.path.insert(0, "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender/lib")
import common as C, anim as A
out = sys.argv[sys.argv.index("--")+1]
sc = C.new_scene(); C.render_setup(sc, "final", (1920, 1080)); C.world(sc, (0.025, 0.025, 0.032), 1.0)
ids = ["hy17", "hy17club", "hy20", "hy23", "hy26"]
arms = []
for i, cid in enumerate(ids):
    arm, body, objs = C.load_char(cid, location=((i - 2) * 0.75, 0, 0))
    A.reset_pose(arm)
    A.apply_pose(arm, {"upperarm_l": ("dir", (0.18, 0.02, -1)), "lowerarm_l": ("dir", (0.1, -0.12, -1)),
                       "upperarm_r": ("dir", (-0.18, 0.02, -1)), "lowerarm_r": ("dir", (-0.1, -0.12, -1))})
    A.hand_shape(arm, "l", curl=0.25, thumb=0.2); A.hand_shape(arm, "r", curl=0.25, thumb=0.2)
    arms.append(arm)
C.area_light("Key", (-2.5, -3.5, 2.6), (0, 0, 1.2), 900, "#ffe2c4", 2.5)
C.area_light("Fill", (3.0, -3.0, 1.4), (0, 0, 1.0), 260, "#c9d8ff", 3.0)
C.area_light("Rim", (0.5, 3.0, 2.8), (0, 0, 1.4), 700, "#ffd2a8", 2.0)
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.active_object.data.materials.append(C.mat("floor", "#2a2a2e", 0.7))
cam = C.camera(lens=40, loc=(0, -6.2, 1.0), target=(0, 0, 0.95))
sc.render.filepath = f"{out}_lineup.png"; bpy.ops.render.render(write_still=True)
cam.data.lens = 135; cam.location = (0, -7.0, 1.58); C.look_at(cam, (0, 0, 1.52))
sc.render.filepath = f"{out}_faces.png"; bpy.ops.render.render(write_still=True)
