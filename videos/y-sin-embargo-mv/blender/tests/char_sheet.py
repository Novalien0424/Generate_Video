import bpy, sys, math, os
sys.path.insert(0, "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender/lib")
import common as C, anim as A
cid = sys.argv[sys.argv.index("--")+1]; out = sys.argv[sys.argv.index("--")+2]
sc = C.new_scene(); C.render_setup(sc, "final", (1280, 720))
C.world(sc, (0.02, 0.022, 0.03), 1.0)
arm, body, objs = C.load_char(cid)
A.reset_pose(arm)
A.apply_pose(arm, {"upperarm_l": ("dir", (0.18, 0.02, -1)), "lowerarm_l": ("dir", (0.1, -0.12, -1)),
                   "upperarm_r": ("dir", (-0.18, 0.02, -1)), "lowerarm_r": ("dir", (-0.1, -0.12, -1))})
A.hand_shape(arm, "l", curl=0.25, thumb=0.2); A.hand_shape(arm, "r", curl=0.25, thumb=0.2)
head = C.bone_world(arm, "head"); hz = head.z
C.area_light("Key", (-1.6, -2.2, hz + 0.6), (0, 0, hz - 0.2), 260, "#ffe2c4", 1.2)
C.area_light("Fill", (2.0, -1.8, hz - 0.2), (0, 0, hz - 0.3), 70, "#c9d8ff", 2.0)
C.area_light("Rim", (0.6, 1.8, hz + 0.5), (0, 0, hz), 220, "#ffd2a8", 0.8)
bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.active_object.data.materials.append(C.mat("floor", "#2a2a2e", 0.7))
cam = C.camera(lens=35, loc=(0, -4.2, hz * 0.55), target=(0, 0, hz * 0.52))
sc.render.filepath = f"{out}_body.png"; bpy.ops.render.render(write_still=True)
cam.location = (2.6, -3.2, hz*0.55); C.look_at(cam, (0,0,hz*0.52))
sc.render.filepath = f"{out}_body34.png"; bpy.ops.render.render(write_still=True)
cam.data.lens = 85
faces = [("neutral", {}), ("fear", A.EXPR["fear"]), ("sad", A.EXPR["tearful"]),
         ("sing", {"jawOpen": 0.55, "mouthFunnel": 0.15, "browInnerUp": 0.45, "mouthLowerDownLeft":0.2,"mouthLowerDownRight":0.2}),
         ("hum", {"eyeBlinkLeft": 1, "eyeBlinkRight": 1, "mouthPressLeft": 0.2, "mouthPressRight": 0.2}),
         ("joy", A.EXPR["joy"])]
faces = faces if cid.startswith("hy") else [faces[0], faces[2], faces[5]]
for i, (n, vals) in enumerate(faces):
    A.set_face(arm, {k: 0.0 for k in A.ALL_EXPR_KEYS + ["eyeBlinkLeft","eyeBlinkRight","eyeWideLeft","eyeWideRight"]})
    A.set_face(arm, vals)
    ang = math.radians(-25 if i % 2 else 0)
    cam.location = (0.95*math.sin(ang), -0.95*math.cos(ang), hz + 0.07); C.look_at(cam, (0, 0, hz + 0.06))
    sc.render.filepath = f"{out}_face_{i}_{n}.png"; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=f"{out}.blend")
