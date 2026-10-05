"""S07 (22.50-27.75) Vocal passage 1 begins: secret joy, she hums only under noise.
The cramped kitchen at night; the range hood's one small warm bulb is the only light, a pool in the dark. Medium,
50 mm, from her left side and slightly behind, slow lateral track right: Hsiao-yun washes the dinner bowls at the
steel sink under the roaring hood, lips closed, humming (mouth from the vocal stem); her shoulders sway with the
water; on the 24.68 surge she closes her eyes. Steam in the warm pool; a sliver of cold hallway light at the door."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K, props as P
import apartment as SET



def build(S):
    env = SET.build(S, state="night", with_rain=False)
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]
    hy, bw, ikl, ikr = SET.sink_girl(S, env, 22.5, 27.75, head_extra=lambda t: (2 if t > 24.68 else 0, 0, 0))
    SET.kitchen_fx(S, env)
    # face: eyes on the bowl, then closed on the 24.68 surge; hum from the vocal stem
    look = {"eyeLookDownLeft": 0.5, "eyeLookDownRight": 0.5}
    A.key_expression(hy, S.first, "soft", 0.8, extra=look)
    A.key_expression(hy, f(24.5), "soft", 1.0, extra=look)
    A.key_expression(hy, f(24.68) + 2, "soft", 1.2, extra={"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0})
    A.key_expression(hy, S.last, "soft", 1.3, extra={"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0})
    A.blinks(hy, S.first, f(24.4), seed=7)
    A.sing(hy, S, 22.5, S.t1 + 0.5, mode="hum")
    # ------------------------------------------------------------ camera: her left side, slightly behind; truck right
    head = SET.face_point(hy, f(24.7))
    c_start = Vector((0.08, -1.82, 1.46))
    aim0 = Vector((head.x - 0.1, head.y, head.z - 0.16))
    right = Vector((1.0, 0.0, 0)).normalized()
    S.camera(lens=50, loc=c_start, target=aim0, fstop=2.4, focus=head)
    S.cam_key(S.t0 - 0.5, loc=c_start, target=aim0)
    S.cam_key(S.t1 + 0.5, loc=c_start + right * 0.36, target=aim0 + right * 0.24)
    # the cold sliver from the hallway door
    sl = C.area_light("Hall_sliver", (0.4, 1.75, 2.1), (0.15, 0.0, 0.4), 14.0, "#aac4d2", 0.35)
    sl.data.volume_factor = 0.2
    SET.catchlight(S, hy, energy=1.2, color="#ffcf9a", dist=0.5, side=-0.25, up=0.06)
