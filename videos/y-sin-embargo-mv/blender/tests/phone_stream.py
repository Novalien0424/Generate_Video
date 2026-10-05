"""Render the 'live stream' seen on the father's phone in the coda (S43-S47): her in the warm pool,
singing softly, a broadcast-style medium shot from the house. Frame k of the sequence = song time
177.50 + (k-1)/24 s (k = 1..528 -> 177.50..199.46)."""
import bpy, sys, os, math
sys.path.insert(0, "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender/lib")
sys.path.insert(0, "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender/sets")
sys.path.insert(0, "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender/shots")
from mathutils import Vector
import shotkit, common as C, anim as A
import grand as G, grandkit as GK
S = shotkit.ShotCtx("S45", "preview")
env = G.build(S, house_lit=0.25)
hy = GK.at_mark(S, env)
T0, T1 = 177.5, 199.46
REST = dict(GK.STAND, **{"upperarm_r": ("dir", (-0.25, -0.15, -1)), "lowerarm_r": ("dir", (-0.05, -0.75, -0.6)),
                         "upperarm_l": ("dir", (0.25, -0.1, -1)), "lowerarm_l": ("dir", (0.1, -0.5, -0.8))})
for k, t in enumerate((T0, 184.0, 190.0, T1)):
    GK.pose_key(hy, S, t, dict(REST, head=("rot", (-4, 0, (-2 if k % 2 else 2)))), {"l": (0.35, 0, 0.2), "r": (0.3, 0.1, 0.2)})
A.key_expression(hy, S.fi(T0), {"mouthSmileLeft": 0.15, "mouthSmileRight": 0.15, "browInnerUp": 0.15})
A.sing(hy, S, 178.0, 195.0, mode="soft")
A.blinks(hy, S.fi(T0), S.fi(T1), seed=99)
head = C.bone_world(hy, "head")
S.camera(lens=70, loc=(0.6, -9.5, env["stage_z"] + 1.9), target=(0, 0, env["stage_z"] + 1.2), fstop=4.0, focus=(0, 0, env["stage_z"] + 1.3))
rig = env["rig"]
G.lights_level(rig, 1, 0.4, keys=("wash", "back", "curtain", "upstage", "orch", "house"))
G.lights_level(rig, 1, 0.6, keys=("follow",))
sc = S.sc
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 360, 100
sc.eevee.taa_render_samples = 12
out = "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender/textures/phone_screen"
f0 = S.fi(T0)
n = int(round((T1 - T0) * 24)) + 1
for k in range(n):
    sc.frame_set(f0 + k)
    sc.render.filepath = os.path.join(out, f"f_{k + 1:04d}.png")
    bpy.ops.render.render(write_still=True)
print("PHONE_DONE", n)
