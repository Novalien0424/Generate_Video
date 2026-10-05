"""N22 169.62-171.13  AUDIENCE REVEAL from the top balcony: 24 mm from the sixth tier, static: audience silhouettes in
the foreground lean forward onto the rail; the beams converge down through the haze to her tiny lit figure, arms open."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, crowd
import grand as G, grandkit as GK


def build(S):
    env = G.build(S, house_lit=0.4)
    sz = env["stage_z"]
    hy = GK.at_mark(S, env)
    GK.pose_key(hy, S, S.t0 - 0.5, GK.ARMS_OPEN, {"l": (0.05, 0.7, 0), "r": (0.05, 0.7, 0)})
    GK.pose_key(hy, S, S.t1 + 0.5, dict(GK.ARMS_OPEN, head=("rot", (-12, 0, 0))), {"l": (0.05, 0.7, 0), "r": (0.05, 0.7, 0)})
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="full")
    G.lights_level(env["rig"], 1, 1.0)
    hc = env["house_c"]
    top = G.TIER_Z0 + (G.TIERS - 1) * G.TIER_DZ
    r = G.TIER_R + 0.15 * (G.TIERS - 1)
    cam = Vector((hc.x + 0.6, hc.y - (r + 0.75), top + 2.05))
    # two near silhouettes leaning on the rail in the foreground (left and right of frame)
    pool = {n: bpy.data.objects[n] for n in ("crowd_desk_1", "crowd_desk_2")}   # already appended by the grand set
    for k, (dx, src) in enumerate(((-0.75, "crowd_desk_1"), (0.95, "crowd_desk_2"))):
        o = crowd.place(pool[src], f"near_aud{k}", (cam.x + dx, cam.y + 0.45, top + 0.12), 0, 1.0)
    for ob in list(bpy.data.objects):          # balcony lamps right in front of the lens would bloom over the frame
        if ob.name.startswith("g_lamp") and (ob.location - cam).length < 3.0:
            ob.hide_render = True
    S.camera(lens=24, loc=cam, target=(0, 0, sz + 0.6), fstop=8.0, focus=(0, 0, sz + 1.0))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0, 0.15, -0.03)))
