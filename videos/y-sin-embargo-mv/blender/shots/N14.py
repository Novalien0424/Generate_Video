"""N14 152.14-156.00  MATCH CUT on her turn (from N13): the wing of a grand theatre in Buenos Aires, nine years later.
The first frame repeats RHYME A exactly as the livehouse built it in S37 (camera, lens and her placement
relative to her feet), so the cut changes only her age, her dress and the light. The stage lights snap on
ON the cut (frame S.cut_first). She stands, breathes out, then walks out of the wing into the gold; the
camera follows low behind her and rises into a crane as the hall opens; the lens widens 35 -> 24 mm."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import grand as G

# rhyme A relative to her feet, measured from the livehouse S21/S37 frame (see lib/rhymes.py)
CAM_REL = Vector((-2.25, 0.42, 1.30))
AIM_REL = Vector((1.50, -0.25, 1.05))


def build(S):
    env = G.build(S, house_lit=0.4)
    sz = env["stage_z"]
    feet = Vector((env["wing"].x, env["wing"].y, sz))
    hy = S.char("hy26", loc=(feet.x, feet.y, sz), rot_deg=80)
    # CMU 82_08: standing quietly until ~8.4 s into the clip, then a calm walk. Start 1.5 s before the walk.
    heading = 90 + math.degrees(math.atan2(-feet.y, -feet.x))   # toward the centre mark
    A.mocap(hy, "82_08", S.first, src_from_s=6.9, src_dur_s=6.0, place=(feet.x, feet.y), heading_deg=heading)
    A.key_expression(hy, S.first, "soft", 0.6)
    A.blinks(hy, S.first, S.last, seed=38)
    cam0, aim0 = feet + CAM_REL, feet + AIM_REL
    S.camera(lens=35, loc=cam0, target=aim0, fstop=4.0, focus=(feet.x + 0.1, feet.y, sz + 1.4))
    S.cam_key(S.t0 - 0.5, loc=cam0, target=aim0, lens=35)
    S.cam_key(152.95, loc=cam0, target=aim0, lens=35)
    pts = {}
    for t in (153.9, 154.9, 156.5):
        bpy.context.scene.frame_set(S.fi(t))
        pts[t] = C.bone_world(hy, "pelvis")
    # follow her through the gap between the legs: camera keeps the gap's y (no collision with the legs),
    # tracks her x and rises; the aim swings from the gap toward the house as the hall opens
    gy = cam0.y
    p = pts[153.9]
    S.cam_key(153.9, loc=(p.x - 2.2, gy, sz + 1.5), target=(p.x + 2.2, p.y - 1.2, sz + 1.25), lens=32)
    p = pts[154.9]
    S.cam_key(154.9, loc=(p.x - 2.3, gy, sz + 2.1), target=(p.x + 1.8, p.y - 2.4, sz + 1.3), lens=28)
    p = pts[156.5]
    S.cam_key(156.5, loc=(p.x - 2.5, gy, sz + 2.7), target=(p.x + 1.3, p.y - 3.0, sz + 0.9), lens=24)
    S.cam.data.dof.focus_object = hy
    S.cam.data.dof.focus_subtarget = "head"
    # light snap ON THE CUT: dark wing before, full gold after
    rig = env["rig"]
    G.lights_level(rig, 1, 0.0)
    G.lights_level(rig, S.cut_first, 1.0)
    if "chandelier_light" in env:
        L = env["chandelier_light"].data; base = L.energy
        L.energy = 0.0; L.keyframe_insert("energy", frame=1)
        L.energy = base; L.keyframe_insert("energy", frame=S.cut_first)
        A.set_interp(L, "CONSTANT")
    # dim blue cue light so the pre-cut handles are not pure black (matches the livehouse wing darkness)
    wl = C.point_light("wing_cue", (feet.x - 1.6, feet.y + 1.2, sz + 2.2), 18, "#5b78a8", 0.3)
    wl.data.volume_factor = 0.0
    # the wall of gold through the gap between the legs, rimming her from the front
    gap = C.area_light("gap_glow", (feet.x + 2.8, feet.y + 0.1, sz + 2.2), (feet.x, feet.y, sz + 1.3), 900, "#ffbf6a", 1.4, size_y=3.5)
    gap.data.volume_factor = 0.3
    gap.data.energy = 0.0; gap.data.keyframe_insert("energy", frame=1)
    gap.data.energy = 900; gap.data.keyframe_insert("energy", frame=S.cut_first)
    A.set_interp(gap.data, "CONSTANT")
