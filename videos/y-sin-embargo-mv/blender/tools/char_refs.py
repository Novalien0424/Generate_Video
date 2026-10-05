import bpy, sys, math, os
sys.path.insert(0, "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender/lib")
import common as C, anim as A
cid = sys.argv[sys.argv.index("--")+1]
OUT = "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/deliverables/character_refs"
sc = C.new_scene(); C.render_setup(sc, "final", (1080, 1350)); sc.eevee.taa_render_samples = 48
C.world(sc, (0.32, 0.32, 0.34), 1.0)
arm = C.load_char(cid)[0]; A.reset_pose(arm)
A.apply_pose(arm, {"upperarm_l": ("dir", (0.22, 0.02, -1)), "lowerarm_l": ("dir", (0.12, -0.1, -1)),
                   "upperarm_r": ("dir", (-0.22, 0.02, -1)), "lowerarm_r": ("dir", (-0.12, -0.1, -1))})
A.hand_shape(arm, "l", 0.3, thumb=0.2); A.hand_shape(arm, "r", 0.3, thumb=0.2)
if cid in ("hai",):
    pass
head = C.bone_world(arm, "head"); top = head.z + 0.25
C.area_light("Key", (-2.2, -3.0, 2.8), (0, 0, 1.1), 700, "#fff3e6", 3.0)
C.area_light("Fill", (2.6, -2.4, 1.6), (0, 0, 1.0), 300, "#e6eeff", 3.0)
C.area_light("Rim", (0.0, 3.0, 2.6), (0, 0, 1.3), 500, "#ffffff", 2.0)
floor = bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.active_object.data.materials.append(C.mat("floor", "#4a4a4e", 0.8))
cam = C.camera(lens=50, loc=(0, -5.5, top * 0.52), target=(0, 0, top * 0.5))
views = [("front", 0), ("three_quarter", 35), ("side", 90), ("back", 180)]
for name, deg in views:
    a = math.radians(deg)
    arm.rotation_euler = (0, 0, a)
    sc.render.filepath = os.path.join(OUT, f"{cid}_{name}.png"); bpy.ops.render.render(write_still=True)
arm.rotation_euler = (0, 0, 0)
sc.render.resolution_x, sc.render.resolution_y = 1080, 1080
cam.data.lens = 105
for name, deg in (("face_front", 0), ("face_34", 35)):
    arm.rotation_euler = (0, 0, math.radians(deg))
    bpy.context.view_layer.update()
    h = C.bone_world(arm, "head")
    cam.location = (0, -1.5, h.z + 0.06); C.look_at(cam, (0, 0, h.z + 0.04))
    sc.render.filepath = os.path.join(OUT, f"{cid}_{name}.png"); bpy.ops.render.render(write_still=True)
