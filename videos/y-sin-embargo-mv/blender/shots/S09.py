"""S09 (30.26-35.27) Vocal passage 1. Her misbelief as an action: hide the voice under noise.
Medium 50 mm from behind her left shoulder toward the sink; the kitchen doorway is a dark rectangle at frame
right with the mother standing in it, a silhouette against the cold hallway. Hsiao-yun senses the stillness:
without stopping the hum she turns the tap up (the stream thickens, roars), lowers her head and keeps humming
under it, her back to the door. On 31.74 the slippers turn and walk away. She keeps the tap running; a glance up
at the black window (the doorway's reflection), then down again."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K, props as P
import apartment as SET

STOP = (0.06, 1.62)
TAP = 30.95


def build(S):
    env = SET.build(S, state="night", kitchen_slab=True, with_rain=False)
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]

    def head_extra(t):
        if t < TAP:
            return (0, 0, 0)
        if 32.3 <= t <= 33.3:
            return (-4, 0, -10)          # the glance up at the black window
        return (8, 0, 0)                  # head lowered under the noise

    hy, bw, ikl, ikr = SET.sink_girl(S, env, 30.26, 35.27, sway_amp=0.6, head_extra=head_extra, tap_turn=TAP,
                                     lean_extra=lambda t: 6 if t > TAP else 0)
    w = SET.kitchen_fx(S, env)
    # the stream thickens when she turns the tap up
    SET.key_obj(w, f(TAP) - 1, scale=(1, 1, 1))
    SET.key_obj(w, f(TAP) + 5, scale=(2.4, 2.4, 1))
    SET.fix_object_keys(w)
    look = {"eyeLookDownLeft": 0.45, "eyeLookDownRight": 0.45}
    A.key_expression(hy, S.first, "soft", 0.8, extra=look)
    A.key_expression(hy, f(30.7), {"browInnerUp": 0.25, "mouthPressLeft": 0.2, "mouthPressRight": 0.2}, 1.0, extra=look)
    A.key_expression(hy, f(31.3), "lips_pressed", 0.5, extra={"eyeLookDownLeft": 0.6, "eyeLookDownRight": 0.6})
    A.key_expression(hy, f(32.4), "lips_pressed", 0.5, extra={"eyeLookUpLeft": 0.3, "eyeLookUpRight": 0.3, "eyeLookOutRight": 0.4, "eyeLookInLeft": 0.4})
    A.key_expression(hy, f(33.2), "lips_pressed", 0.5, extra={"eyeLookDownLeft": 0.6, "eyeLookDownRight": 0.6})
    A.key_expression(hy, S.last, "soft", 0.6, extra={"eyeLookDownLeft": 0.6, "eyeLookDownRight": 0.6, "eyeBlinkLeft": 0.4, "eyeBlinkRight": 0.4})
    A.blinks(hy, S.first, S.last, seed=12, closed_ranges=())
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="hum")
    # ------------------------------------------------------------ the mother in the doorway, then away (31.74)
    mo = S.char("mother", loc=(STOP[0], STOP[1], 0), rot_deg=-90)
    SET.slippers(mo)
    sc.frame_set(S.first)
    SET.settle(mo, S.first, yaw_deg=180 - 18 + 0)
    A.apply_pose(mo, {"spine_02": ("rot", (2, -5, 0)), "head": ("rot", (10, -30, 0)), **SET.ARMS_DOWN})
    A.key_pose(mo, S.first)
    A.apply_pose(mo, {"spine_02": ("rot", (3, -4, 0)), "head": ("rot", (12, -26, 0)), **SET.ARMS_DOWN})
    A.key_pose(mo, f(31.3))
    t_turn0, t_turn1 = 31.74, 32.2
    A.key_pose(mo, f(t_turn0))
    SET.settle(mo, f(t_turn0), yaw_deg=0)
    A.apply_pose(mo, {"spine_02": ("rot", (4, 0, 0)), "head": ("rot", (6, 0, 6)), **SET.ARMS_DOWN})
    A.key_pose(mo, f(t_turn1))
    p_out = SET.body_axes(mo, f(t_turn1))[0]
    SET.walk(mo, f(t_turn1) + 3, "82_08", 9.5, 2.6, (p_out.x, p_out.y), 270, speed=1.0)
    # ------------------------------------------------------------ camera: behind her left shoulder, door at frame right
    cam = Vector((0.5, -1.92, 1.52))
    aim = Vector((-0.12, 0.25, 1.18))
    head = SET.face_point(hy, f(31.0))
    S.camera(lens=50, loc=cam, target=aim, fstop=2.8, focus=head)
    S.cam_key(S.t0 - 0.5, loc=cam, target=aim)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((-0.04, 0.05, -0.01)), target=aim + Vector((-0.02, 0.0, -0.02)))
    # cold hallway behind the door: the mother reads as a silhouette against it
    sl = C.area_light("Hall_back", (-0.9, 1.75, 2.3), (0.4, 1.4, 0.6), 30.0, "#b2cad6", 0.6)
    sl.data.volume_factor = 0.1
    SET.catchlight(S, hy, energy=0.8, color="#ffcf9a", dist=0.5, side=-0.3, up=0.05)
