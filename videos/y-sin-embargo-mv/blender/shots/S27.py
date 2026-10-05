"""S27 104.05-109.04 livehouse. THE ONE DOLLY ZOOM: medium close, frontal, slightly high. The camera pulls back
while the lens zooms in (35 -> 85 mm, the shot list's '85 to 35' read as the vertigo pair), eased over the
whole shot, so she stays the same size while the brick wall and the string lights behind her swell and close
in. Her eyes dart, the mouth shapes thin, the fist white in the skirt; the iris tightens again at 107.00."""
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
    # framing target: between her eyes and her chin, a touch to her left of the mic
    tgt = Vector((0.0, -0.1, sz + 1.33))
    # direction from her face to the camera: frontal, 14 deg high, 7 deg to her left (clears the mic)
    el, az = math.radians(8), math.radians(13)
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    L0, L1 = 35.0, 85.0
    D0 = 1.05
    D1 = D0 * L1 / L0
    t_a, t_b = S.t0 - 0.5, S.t1 + 0.5
    S.camera(lens=L0, loc=tgt + d * D0, target=tgt, fstop=4.0, focus=SET.eyes_center(hy))
    S.cam_key(t_a, loc=tgt + d * D0, target=tgt, lens=L0)
    S.cam_key(t_b, loc=tgt + d * D1, target=tgt, lens=L1)
    # make lens and distance share one easing curve (constant subject size): bake every frame
    cam = S.cam
    for f in range(S.first, S.last + 1):
        u = (f - S.f(t_a)) / (S.f(t_b) - S.f(t_a))
        u = max(0.0, min(1.0, u))
        e = u * u * (3 - 2 * u)
        lens = L0 + (L1 - L0) * e
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        cam.location = tgt + d * (D0 * lens / L0)
        cam.keyframe_insert("location", frame=f)
    SET.catchlight("S27_Catch", tgt + d * 1.5, SET.eyes_center(hy), energy=2.5, size=0.3)
    SET.tear_glints(hy, strength=0.0)
    # a faint grazing wash on the brick behind her so the wall's swelling (the vertigo) reads
    wash = C.area_light("S27_BrickWash", (0.0, 0.9, 3.05), (0.0, 1.45, 1.6), 22, "#cfd6e6", 2.4)
    wash.data.size_y = 0.2
    wash.data.volume_factor = 0.0
