"""S29 114.08-118.00 livehouse: extreme close, 85 mm, a fragment. Her lips close (humming), press shut at
117.66; a slow tilt down from the lips to the fist synced to the iris: at 118.00 the spot is a coin of white on
her fist in the skirt and the fist is the whole picture. The voice stops."""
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
    bpy.context.scene.frame_set(int(S.f(114.6)))
    lips = SET.mouth(hy)
    fist = env["fist_pt"]
    # camera off her right (the fist is on the near side; the mic sits left of her lips), crane down to the fist
    az = math.radians(-40)
    off = Vector((math.sin(az), -math.cos(az), 0.0))
    # travel ~0.45 m over 4.1 s at 1.2 m: peak ~0.32 frame widths/s (limit 1/3), ~7 deg/s (limit 8 at 85 mm)
    t_a = lips + Vector((0, 0, -0.01))
    t_b = fist + Vector((0, 0, 0.05))
    cam0 = t_a + off * 1.2 + Vector((0, 0, 0.02))
    cam1 = t_b + off * 1.2 + Vector((0, 0, 0.09))
    S.camera(lens=85, loc=cam0, target=t_a, fstop=2.8, focus=lips)
    S.cam_key(S.t0 - 0.5, loc=cam0, target=t_a)
    S.cam_key(114.5, loc=cam0 + Vector((0, 0, -0.005)), target=t_a + Vector((0, 0, -0.005)))
    S.cam_key(118.6, loc=cam1, target=t_b)
    fe = S.cam.data.dof.focus_object
    for t, p in ((S.t0 - 0.5, lips), (114.5, lips), (118.6, fist)):
        fe.location = p; fe.keyframe_insert("location", frame=S.f(t))
    A.set_interp(fe, "BEZIER", "EASE_IN_OUT")
    cam = cam0
    SET.catchlight("S29_Catch", cam, lips, energy=0.8, size=0.2)
