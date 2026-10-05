"""S18 (67.43-71.42) Instrumental verse, building to 74.37. Crossing the threshold.
Low (knee height and below), on the front door from inside: the parents' shoes in a row in the foreground; her
bare feet come to the door, her right hand finds the knob and turns it slowly (the latch gives on 69.94); the door
opens a crack and the stairwell's cold fluorescent lays a slab across the floor and the shoes; she slips through
with her own shoes in her other hand; the door closes without a sound."""
import bpy, math
from mathutils import Vector, Matrix, Euler
import common as C, anim as A, kit as K, props as P
import apartment as SET

CLICK = 69.94


def build(S):
    env = SET.build(S, state="night", hall_light=True, ring_on=False, with_rain=False, front_hinge="north")
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]
    piv = env["front_door"]
    z_closed = piv.rotation_euler.z
    # an outward (push) door: a crack first, then wide enough to slip through sideways
    z_crack = z_closed - math.radians(14)
    z_open = z_closed - math.radians(62)
    # the parents' shoes: nearer the camera for this shot (foreground row along the partition)
    for k, (nm, s_) in enumerate(env["shoes"].items()):
        s_.location = (-3.4 + k * 0.13 + (0.02 if k % 2 else 0), SET.HALL_Y1 - 0.11, 0.0)
    # ------------------------------------------------------------ Hsiao-yun to the door
    hy = S.char("hy17", loc=(0, 0, 0), rot_deg=-90)
    SET.char_home(hy, shoes_off=True, top_color="#1d2638")
    stop = (-3.2, 1.74)
    f0, f1 = SET.walk(hy, S.first, "82_08", 9.5, 1.6, None, 272, speed=0.85, end_xy=stop)
    f_arr = int(round(f1)) + 5
    SET.settle(hy, f_arr, yaw_deg=0)

    def girl(fr, sp=(6, 0, 0), head=(10, 0, 0), extra=None):
        p = {"spine_02": ("rot", sp), "head": ("rot", head), **SET.ARMS_DOWN}
        if extra:
            p.update(extra)
        A.apply_pose(hy, p)
        A.hand_shape(hy, "l", 0.6, thumb=0.5)
        A.hand_shape(hy, "r", 0.45, thumb=0.4)
        A.key_pose(hy, fr)
    girl(f_arr)
    girl(f(68.6), sp=(8, 0, 0), head=(14, 6, 0))
    girl(f(69.6), sp=(9, 0, 0), head=(16, 8, 0))
    girl(f(CLICK) + 4, sp=(7, 0, 0), head=(10, 4, 0))
    # step out through the crack (west), turning a little sideways
    t_out = 70.6
    girl(f(t_out) - 3, sp=(6, 0, 0), head=(6, 0, 0))
    p_out = SET.body_axes(hy, f(t_out) - 3)[0]
    SET.walk(hy, f(t_out), "82_08", 9.5, 1.4, (p_out.x, p_out.y), 287, speed=0.9)
    # the door: still -> turned latch (69.94) -> a crack (38 deg) -> closes silently behind her
    SET.key_obj(piv, S.first, rot=(0, 0, z_closed))
    SET.key_obj(piv, f(CLICK) + 1, rot=(0, 0, z_closed))
    SET.key_obj(piv, f(70.25), rot=(0, 0, z_crack))
    SET.key_obj(piv, f(70.7), rot=(0, 0, z_open))
    SET.key_obj(piv, f(71.2), rot=(0, 0, z_open))
    SET.key_obj(piv, f(71.95), rot=(0, 0, z_closed))
    SET.fix_object_keys(piv)
    knob = bpy.data.objects[env["front_knob_in"]]     # inner-face knob (the door's south edge)
    SET.key_obj(knob, f(68.6), rot=(0, 0, 0))
    SET.key_obj(knob, f(CLICK), rot=(0, math.radians(-50), 0))
    SET.key_obj(knob, f(CLICK) + 10, rot=(0, math.radians(-50), 0))
    SET.key_obj(knob, f(CLICK) + 16, rot=(0, 0, 0))
    SET.fix_object_keys(knob)
    # left hand on the knob (follows it as the door swings), off when she slips through
    ikk = SET.IK(hy, "l", S.first)
    sc.frame_set(f(68.2))
    h0 = SET.hand_point(hy, "l", f(68.2), along=0.0)
    ikk.at(f(68.2), loc=h0, infl=0.0)
    for fr in range(f(68.6), f(70.6) + 1, 2):
        sc.frame_set(fr)
        kw = knob.matrix_world.translation.copy()
        ikk.palm(fr, kw + Vector((0.075, 0.0, -0.01)), Vector((-1, 0, 0)), palm_dir=(0, -1, 0))
    ikk.at(f(70.85), infl=0.0, rot_infl=0.0)
    SET.fix_object_keys(ikk.tgt)
    # her shoes in her right hand, low at her side (she shifted them to free the hand nearest the knob)
    shoes = [SET.shoe(f"HerShoe{k}", "flat", col, M, 0.23) for k in range(2)]
    iks = SET.IK(hy, "r", S.first)
    for fr in range(S.first, S.last + 1, 2):
        p, fwd_h, left_h = SET.body_axes(hy, fr)
        hp = p - left_h * 0.2 + fwd_h * 0.04 + Vector((0, 0, -0.08))
        iks.palm(fr, hp, Vector((0, 0, -1)), palm_dir=left_h)
        yaw = math.atan2(fwd_h.y, fwd_h.x)
        for k, s_ in enumerate(shoes):
            s_.rotation_mode = "XYZ"
            s_.rotation_euler = Euler((math.radians(-90), 0, yaw + math.pi / 2), "XYZ")
            s_.keyframe_insert("rotation_euler", frame=fr)
            SET.key_obj(s_, fr, loc=hp + Vector((0, 0, -0.2)) - left_h * (0.015 + 0.035 * k) - fwd_h * 0.03)
    for o in shoes + [iks.tgt]:
        SET.fix_object_keys(o)
    # ------------------------------------------------------------ camera: low, the shoes in the foreground
    cam = Vector((-1.42, 2.15, 0.45))
    aim = Vector((-3.55, 1.68, 0.52))
    S.camera(lens=35, loc=cam, target=aim, fstop=2.8, focus=Vector((-3.3, 1.95, 0.6)))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0.0, 0.0, -0.005)))
    # a faint cold fill so the inside of the door reads before it opens
    fl = C.area_light("Door_fill", (-1.4, 1.7, 2.4), (-3.5, 1.9, 0.5), 28.0, "#8fa6be", 1.0)
    fl.data.volume_factor = 0.0
