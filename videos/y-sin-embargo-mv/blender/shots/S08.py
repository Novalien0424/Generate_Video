"""S08 (27.75-30.26) Vocal passage 1. Suspense: we know, she doesn't.
Low 35 mm at ankle height in the dark hallway: the kitchen door throws a warm slab across the floor; out of the
cold-lit far end the mother's slippers come along the hallway toward it and stop on 28.26, just outside the slab.
Hold. Her weight settles, a heel lifts and lowers - the stop is a listening. The humming continues from inside."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K, props as P
import apartment as SET

STOP = (0.06, 1.62)


def build(S):
    env = SET.build(S, state="night", kitchen_slab=True, with_rain=False)
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]
    mo = S.char("mother", loc=(0, 0, 0), rot_deg=90)
    SET.slippers(mo)
    f0, f1 = SET.walk(mo, S.first, "82_08", 9.5, 0.8, None, 90, speed=0.95, end_xy=STOP)
    f_stop = f(28.26)
    # settle into a standing stop, body turned a little toward the kitchen door (south)
    SET.settle(mo, f_stop, yaw_deg=-18)
    A.apply_pose(mo, {"spine_02": ("rot", (2, -4, 0)), "head": ("rot", (8, -24, 0)), **SET.ARMS_DOWN})
    A.key_pose(mo, f_stop)
    # listening: weight onto the right foot, the left heel lifts a little, then settles
    A.apply_pose(mo, {"pelvis": ("rot", (0, 0, 0)), "spine_02": ("rot", (2, -5, 0)), "head": ("rot", (10, -28, 0)),
                      "thigh_l": ("dir", (0.12, -0.08, -1)), "calf_l": ("dir", (0.1, 0.12, -1)), **SET.ARMS_DOWN})
    A.key_pose(mo, f(29.3))
    A.apply_pose(mo, {"spine_02": ("rot", (2, -5, 0)), "head": ("rot", (10, -30, 0)), **SET.ARMS_DOWN})
    A.key_pose(mo, f(30.2))
    A.key_pose(mo, S.last)
    # a little settle between the walk's last frame and the stop pose so the feet don't skate
    SET.interp_linear_range(mo, f0, f1)
    # ------------------------------------------------------------ camera: ankle height, looking west along the hall
    cam = Vector((1.75, 1.78, 0.11))
    aim = Vector((-1.2, 1.6, 0.22))
    S.camera(lens=35, loc=cam, target=aim, fstop=2.8, focus=Vector((STOP[0], STOP[1], 0.1)))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((-0.02, 0.0, 0.0)))
    # the cold far end (dining light spilling into the entry)
    l = C.area_light("Hall_far", (-1.6, 2.9, 2.3), (-1.4, 1.7, 0.0), 18.0, "#bcd6d0", 1.0)
    l.data.volume_factor = 0.1
