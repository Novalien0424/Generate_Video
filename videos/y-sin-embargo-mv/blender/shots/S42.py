"""S42 173.10-178.00  The closest shot, saved: 85 mm frontal, static. The last note (track ends 174.50),
then silence: eyes close, chest rising, her open hand comes to rest on her sternum. The house is still."""
import bpy, math
from mathutils import Vector
import common as C, anim as A
import grand as G, grandkit as GK


def build(S):
    env = G.build(S, house_lit=0.4)
    hy = GK.at_mark(S, env)
    GK.pose_key(hy, S, S.t0 - 0.5, GK.HAND_GIVEN, {"l": (0.25, 0.1, 0.1), "r": (0.0, 0.6, 0.0)})
    GK.pose_key(hy, S, 174.6, GK.HAND_GIVEN, {"l": (0.25, 0.1, 0.1), "r": (0.1, 0.4, 0.0)})
    GK.pose_key(hy, S, 176.4, dict(GK.STAND, **{"head": ("rot", (-2, 0, 0))}), {"l": (0.3, 0, 0.2), "r": (0.1, 0.2, 0.1)})
    GK.pose_key(hy, S, S.t1 + 0.5, dict(GK.STAND, **{"head": ("rot", (-1, 0, 1))}), {"l": (0.3, 0, 0.2), "r": (0.1, 0.2, 0.1)})
    tgt, con, cr = GK.sternum_ik(S, hy, "r")
    for t, v in ((S.t0 - 0.5, 0.0), (175.2, 0.0), (176.5, 1.0), (S.t1 + 0.5, 1.0)):
        A.key_value(con, "influence", S.fi(t), v); A.key_value(cr, "influence", S.fi(t), v)
    A.sing(hy, S, S.t0 - 0.5, 174.55, mode="full")
    A.set_face(hy, {"jawOpen": 0.02, "mouthFunnel": 0.0, "mouthLowerDownLeft": 0, "mouthLowerDownRight": 0,
                    "mouthUpperUpLeft": 0, "mouthUpperUpRight": 0}, S.fi(175.0))
    A.key_expression(hy, S.fi(S.t0 - 0.5), {"browInnerUp": 0.5})
    A.key_expression(hy, S.fi(174.6), {"browInnerUp": 0.5})
    A.key_expression(hy, S.fi(175.4), {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0, "browInnerUp": 0.3, "mouthSmileLeft": 0.12, "mouthSmileRight": 0.12})
    A.key_expression(hy, S.fi(S.t1 + 0.5), {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0, "browInnerUp": 0.2, "mouthSmileLeft": 0.18, "mouthSmileRight": 0.18})
    A.breathe(hy, S.fi(174.6), S.last, period=3.2, amp=1.8)
    bpy.context.scene.frame_set(S.fi(174.0))
    head = C.bone_world(hy, "head")
    cam = Vector((head.x + 0.1, head.y - 1.55, head.z + 0.0))
    S.camera(lens=85, loc=cam, target=(head.x, head.y, head.z - 0.04), fstop=2.0, focus=(head.x, head.y - 0.1, head.z + 0.08))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=(cam.x, cam.y + 0.03, cam.z))
    rig = env["rig"]
    G.lights_level(rig, 1, 1.0)
    G.lights_level(rig, S.fi(174.6), 1.0, keys=("follow", "wash"), interp="BEZIER")
    G.lights_level(rig, S.fi(177.2), 0.8, keys=("follow", "wash"), interp="BEZIER")
    GK.eye_light(S, hy, 1.6)
