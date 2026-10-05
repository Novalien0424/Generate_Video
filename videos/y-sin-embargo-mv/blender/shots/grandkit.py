"""Helpers for the grand-theatre shots (S38-S42, S45, S49): her stance at the mark, gestures, eye light."""
import bpy, math
from mathutils import Vector
import common as C, anim as A

STAND = {"spine_01": ("rot", (-2, 0, 0)), "spine_03": ("rot", (-4, 0, 0)), "neck_01": ("rot", (-2, 0, 0)), "head": ("rot", (-5, 0, 0)),
         "upperarm_l": ("dir", (0.2, -0.02, -1)), "lowerarm_l": ("dir", (0.1, -0.2, -1)),
         "upperarm_r": ("dir", (-0.2, -0.02, -1)), "lowerarm_r": ("dir", (-0.1, -0.2, -1)),
         "thigh_l": ("dir", (0.04, 0.0, -1)), "thigh_r": ("dir", (-0.06, 0.02, -1))}

# both arms lifting open, palms forward (S40/S41 at ~166)
ARMS_OPEN = dict(STAND, **{"clavicle_l": ("rot", (0, 0, 4)), "clavicle_r": ("rot", (0, 0, -4)),
                           "upperarm_l": ("dir", (0.8, -0.35, -0.48)), "lowerarm_l": ("dir", (0.75, -0.62, -0.05), -60),
                           "upperarm_r": ("dir", (-0.8, -0.35, -0.48)), "lowerarm_r": ("dir", (-0.75, -0.62, -0.05), 60),
                           "spine_02": ("rot", (-3, 0, 0)), "spine_03": ("rot", (-7, 0, 0)), "head": ("rot", (-7, 0, 0))})
# the hand given: right arm reaching out to the house, palm up; left hand softly at her side
HAND_GIVEN = dict(STAND, **{"upperarm_r": ("dir", (-0.4, -0.8, -0.42)), "lowerarm_r": ("dir", (-0.25, -1, -0.02), 80),
                            "upperarm_l": ("dir", (0.35, -0.1, -1)), "lowerarm_l": ("dir", (0.2, -0.4, -0.8)),
                            "spine_03": ("rot", (-6, 0, -4)), "head": ("rot", (-8, 0, 0))})


def at_mark(S, env, cid="hy26"):
    sz = env["stage_z"]
    hy = S.char(cid, loc=(0, 0, sz), rot_deg=0)
    A.apply_pose(hy, STAND)
    A.hand_shape(hy, "l", 0.3, thumb=0.2); A.hand_shape(hy, "r", 0.3, thumb=0.2)
    return hy


def pose_key(hy, S, t, pose, hands=None):
    A.reset_pose(hy)
    A.apply_pose(hy, pose)
    for side, (curl, spread, thumb) in (hands or {"l": (0.3, 0, 0.2), "r": (0.3, 0, 0.2)}).items():
        A.hand_shape(hy, side, curl, spread=spread, thumb=thumb)
    A.key_pose(hy, S.fi(t))


def eye_light(S, hy, energy=1.5, color="#ffe6c8", dist=0.8):
    """Catchlight: a small soft source just beside the lens line, low energy."""
    head = C.bone_world(hy, "head")
    cam = S.cam.location
    d = (Vector(cam) - head).normalized()
    p = head + d * dist + Vector((0.12, 0, 0.08))
    l = C.area_light("EyeLight", p, (head.x, head.y, head.z + 0.08), energy, color, 0.25)
    l.data.volume_factor = 0.0
    return l


def sternum_ik(S, hy, side="r"):
    """IK target for a hand resting on the sternum (palm on the chest)."""
    tgt, con, cr, pole = A.ik_target(hy, side)
    chest = C.bone_world(hy, "spine_03", tail=True)
    tgt.location = (chest.x + (0.02 if side == "r" else -0.02), chest.y - 0.12, chest.z - 0.06)
    tgt.rotation_euler = (math.radians(90), 0, math.radians(90 if side == "r" else -90))
    return tgt, con, cr


def mic(env):
    """A vintage chrome stand mic beside her (house left of the mark), angled at her mouth; never in front of her face."""
    import props as P
    sz = env["stage_z"]
    m = P.mic_stand("GrandMic", height=1.42)
    m.location = (0.42, -0.42, sz)
    m.rotation_euler = (0, 0, math.radians(-35))
    return m
