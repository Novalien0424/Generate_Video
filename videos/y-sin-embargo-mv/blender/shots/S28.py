"""S28 109.04-114.08 livehouse: close, 85 mm, high angle (shrinking her), static. Her eyes go down; tears glint
on the lower lids; the mouth shapes go small; the voice thins toward humming. The fist in the skirt at the
bottom of frame. The spot is a tight disc now; the edges of her face fall into black."""
import bpy, math
from mathutils import Vector
import common as C, anim as A
import livehouse as SET


def build(S):
    env = SET.build(S, state="show")
    stand = SET.mic(S, env["col"])
    hy = SET.her_at_mic(S, env, stand)
    SET.key_spot(S, env["spot"], fist=env.get("fist_pt"))
    sz = SET.STAGE_Z
    tgt = Vector((-0.09, -0.09, sz + 1.12))
    el, az = math.radians(34), math.radians(-12)
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam = tgt + d * 2.45
    S.camera(lens=85, loc=cam, target=tgt, fstop=2.8, focus=SET.eyes_center(hy))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0, 0.02, -0.01)))
    SET.catchlight("S28_Catch", cam, SET.eyes_center(hy), energy=2.0, size=0.25)
    glints, wet = SET.tear_glints(hy, strength=0.0)
    node = wet.node_tree.nodes["Principled BSDF"]
    for t, v in ((S.t0 - 0.5, 0.0), (110.2, 0.0), (111.2, 1.6), (S.t1 + 0.5, 2.2)):
        node.inputs["Emission Strength"].default_value = v
        node.inputs["Emission Strength"].keyframe_insert("default_value", frame=S.f(t))
