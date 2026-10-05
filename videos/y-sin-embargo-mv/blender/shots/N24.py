"""N24 172.59-174.13  EXTREME CLOSE-UP, THE HAND: 85 mm, static: her right hand open toward the lens, palm up, fingers
spread, gold on the palm, haze behind (her face soft beyond it); the last note begins at 173.8 and the hand holds."""
import bpy, math
from mathutils import Vector
import common as C, anim as A
import grand as G, grandkit as GK


def build(S):
    env = G.build(S, house_lit=0.3, with_house=False)
    sz = env["stage_z"]
    hy = GK.at_mark(S, env)
    GK.pose_key(hy, S, S.t0 - 0.5, GK.HAND_GIVEN, {"l": (0.25, 0.1, 0.1), "r": (0.0, 0.8, 0.0)})
    GK.pose_key(hy, S, S.t1 + 0.5, dict(GK.HAND_GIVEN, upperarm_r=("dir", (-0.4, -0.85, -0.3))), {"l": (0.25, 0.1, 0.1), "r": (0.0, 0.9, 0.0)})
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="full")
    G.lights_level(env["rig"], 1, 1.0)
    bpy.context.scene.frame_set(S.fi(173.3))
    hand = C.bone_world(hy, "middle_01_r")
    head = C.bone_world(hy, "head")
    d = (hand - head); d.z = 0; d.normalize()
    cam = hand + d * 0.75 + Vector((0, 0, 0.12))
    S.camera(lens=85, loc=cam, target=(hand.x, hand.y, hand.z - 0.01), fstop=2.0, focus=(hand.x, hand.y, hand.z))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam - d * 0.06)
    pal = C.area_light("PalmGold", (hand.x + 0.2, hand.y - 0.5, hand.z + 0.6), (hand.x, hand.y, hand.z), 60, "#ffc06a", 0.4)
    pal.data.volume_factor = 0.0
