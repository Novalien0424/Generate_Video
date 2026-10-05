"""N20 166.56-168.09  THE ORCHESTRA: 50 mm, static, from the stage: the tango orchestra as backlit silhouettes in the
haze; on the accent the bandoneonists' bellows stretch wide (the rhyme with Uncle Hai), the bows rise together."""
import bpy, math
from mathutils import Vector
import common as C, anim as A
import grand as G


def build(S):
    env = G.build(S, house_lit=0.3)
    sz = env["stage_z"]
    rig = env["rig"]
    G.lights_level(rig, 1, 1.0)
    G.lights_level(rig, 1, 0.0, keys=("follow", "wash", "orch", "house"))   # front off: the orchestra stays silhouettes
    G.lights_level(rig, 1, 1.6, keys=("back",))
    G.lights_level(rig, 1, 2.6, keys=("upstage",))                  # brighter red curtain behind them
    # cyan rims from behind the players, raking toward the lens: crisp backlit silhouettes, not black holes
    for i, x in enumerate((-2.6, -0.4, 1.8)):
        r = C.spot_light(f"OrchRim{i}", (x, 7.9, sz + 2.6), (x + 0.6, 4.6, sz + 1.1), 2200, "#6fd2ff", 34, 0.6, 0.15)
        r.data.volume_factor = 0.8
    C.volume_haze(S.sc, density=0.013, color=(1, 0.95, 0.95), anisotropy=0.6, size=1, center=(0, 5.5, sz + 2)).scale = (10, 6, 5)
    # bellows: the bandoneon boxes stretch along X on the accent (167.3) and breathe back
    for i in range(4):
        b = bpy.data.objects.get(f"g_band{i}")
        if not b:
            continue
        for t, k in ((S.t0 - 0.5, 1.0), (167.0, 1.15), (167.35, 1.9), (167.9, 1.6), (S.t1 + 0.5, 1.25)):
            b.scale = (k, 1, 1); b.keyframe_insert("scale", frame=S.fi(t + 0.04 * i))
    for i in (5, 6):
        v = bpy.data.objects.get(f"g_vln{i}")
        if v:
            base = v.rotation_euler.copy()
            for t, d in ((S.t0 - 0.5, 0), (167.1, 0), (167.35, 12), (S.t1 + 0.5, 6)):
                v.rotation_euler = (base.x + math.radians(d), base.y, base.z); v.keyframe_insert("rotation_euler", frame=S.fi(t))
    S.camera(lens=50, loc=(0.9, 1.6, sz + 1.25), target=(-0.6, 5.4, sz + 1.0), fstop=2.8, focus=(-0.6, 5.1, sz + 1.0))
    S.cam_key(S.t0 - 0.5, loc=(0.9, 1.6, sz + 1.25))
    S.cam_key(S.t1 + 0.5, loc=(0.85, 1.9, sz + 1.28))
