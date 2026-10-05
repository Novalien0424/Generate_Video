"""S04 (13.49-15.93) Intro B. Insert: the stakes made physical.
Slightly top-down 50 mm on the dinner table: the father's tired hands slide banknotes one by one from a small
stack into the tuition envelope; the mother's hand sets a steel thermos of soup beside it (on the 14.95 beat),
like an apology. The rice cooker's orange pilot light glows at the frame edge."""
import bpy, math
from mathutils import Vector, Matrix, Euler
import common as C, anim as A, kit as K, props as P
import apartment as SET


def build(S):
    env = SET.build(S, state="night")
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]
    T = SET.T
    # ------------------------------------------------------------ the father, leaning over his hands
    fx, fy, fr_ = SET.SEATS["father"]
    fa = S.char("father", loc=(fx, fy, 0), rot_deg=fr_)
    SET.char_home(fa)
    base = SET.seat(fa, fx, fy, fr_, lean=14)
    rr = math.radians(fr_)
    fwd = Vector((math.sin(rr), -math.cos(rr), 0))
    left = Vector((math.cos(rr), math.sin(rr), 0))
    pose = dict(base)
    pose.update({"spine_02": ("rot", (14, 0, 0)), "spine_03": ("rot", (10, 0, 0)), "neck_01": ("rot", (14, 0, 0)), "head": ("rot", (22, 0, 0))})
    A.apply_pose(fa, pose)
    A.key_pose(fa, S.first)
    A.key_pose(fa, S.last)
    sc.frame_set(S.first)
    pel = C.bone_world(fa, "pelvis")
    H0 = Vector((pel.x, pel.y, T.z)) + fwd * 0.5
    env_loc = H0 - left * 0.08 + fwd * 0.02
    envl = SET.envelope("Envelope", (env_loc.x, env_loc.y, T.z), math.degrees(rr) + 90 + 180, col, M)
    # the open end faces his left (toward the stack): envelope local -X -> world 'left'
    envl.rotation_euler.z = math.atan2(-left.y, -left.x)
    stack_c = H0 + left * 0.16 + fwd * 0.0
    notes = []
    for i in range(9):
        n = SET.banknote(f"Note{i}", col, M)
        n.location = (stack_c.x + 0.002 * ((i * 7) % 3 - 1), stack_c.y + 0.002 * ((i * 5) % 3 - 1), T.z + 0.0006 + 0.0009 * i)
        n.rotation_euler = (0, 0, math.atan2(left.y, left.x) + math.radians((i * 13) % 7 - 3))
        notes.append(n)
    # transfers: top note -> pinched by the right hand -> slid into the envelope mouth
    mouth = env_loc + left * 0.125
    inside = env_loc - left * 0.02
    times = [13.15, 13.65, 14.15, 14.65, 15.15, 15.65, 16.15]
    ikr = SET.IK(fa, "r", S.first)
    ikl = SET.IK(fa, "l", S.first)
    # left hand rests on the stack (palm down, fingers toward the envelope side)
    lw = stack_c + left * 0.07 + fwd * 0.06 + Vector((0, 0, 0.05))
    ikl.palm(S.first, lw, (-left * 0.6 + fwd * 0.6 + Vector((0, 0, -0.4))).normalized())
    ikl.palm(S.last, lw + Vector((0, 0, 0.003)), (-left * 0.6 + fwd * 0.6 + Vector((0, 0, -0.4))).normalized())
    rfing = (left * 0.75 + fwd * 0.45 + Vector((0, 0, -0.45))).normalized()
    def rw(p, lift=0.0):
        return p - rfing * 0.13 + Vector((0, 0, 0.03 + lift))
    ikr.palm(S.first, rw(stack_c, 0.03), rfing)
    for k, t in enumerate(times):
        n = notes[len(notes) - 1 - k]
        a, b, c, d = f(t - 0.12), f(t + 0.05), f(t + 0.25), f(t + 0.38)
        top = Vector(n.location)
        # hand to the stack, pinch, lift and carry to the mouth, slide in, back
        ikr.palm(a, rw(top, 0.02), rfing)
        ikr.palm(a + 3, rw(top), rfing)
        lift = top + Vector((0, 0, 0.02)) - left * 0.05
        SET.key_obj(n, a + 3, loc=top)
        SET.key_obj(n, b, loc=lift)
        at_mouth = mouth + left * 0.08 + Vector((0, 0, 0.012))
        SET.key_obj(n, c, loc=at_mouth)
        ikr.palm(b, rw(lift), rfing)
        ikr.palm(c, rw(at_mouth - left * 0.06), rfing)
        SET.key_obj(n, d, loc=inside + Vector((0, 0, 0.004)))
        ikr.palm(d, rw(mouth - left * 0.02, 0.005), rfing)
        if a + 3 > S.first:
            SET.key_obj(n, S.first, loc=top)
    for n in notes:
        SET.fix_object_keys(n, "LINEAR")
    for t in (ikr.tgt, ikl.tgt):
        SET.fix_object_keys(t)
    A.hand_shape(fa, "r", 0.35, thumb=0.6)
    A.hand_shape(fa, "l", 0.15, thumb=0.2)
    for fr in (S.first, S.last):
        for side in ("l", "r"):
            for fn in ("thumb", "index", "middle", "ring", "pinky"):
                for j in (1, 2, 3):
                    fa.pose.bones[f"{fn}_0{j}_{side}"].keyframe_insert("rotation_quaternion", frame=fr)
    # ------------------------------------------------------------ the mother's hand with the thermos
    mo = S.char("mother", loc=(T.x + 0.3, T.y - 0.5, 0), rot_deg=-140)
    SET.char_home(mo)
    A.apply_pose(mo, {"spine_01": ("rot", (8, 0, 0)), "spine_02": ("rot", (12, 0, 0)), "head": ("rot", (18, 0, 0)), **SET.ARMS_DOWN})
    A.hand_shape(mo, "r", 0.55, thumb=0.5)
    A.key_pose(mo, S.first)
    A.apply_pose(mo, {"spine_01": ("rot", (18, 0, 0)), "spine_02": ("rot", (22, 0, 4)), "head": ("rot", (20, 0, 0)), **SET.ARMS_DOWN})
    A.hand_shape(mo, "r", 0.55, thumb=0.5)
    A.key_pose(mo, f(14.95))
    A.hand_shape(mo, "r", 0.3, thumb=0.2)
    A.key_pose(mo, f(15.5))
    A.key_pose(mo, S.last)
    th, lid = SET.thermos("Thermos", (0, 0, 0), col, M)
    put = Vector((env_loc.x - 0.02, env_loc.y - 0.19, T.z))
    ikm = SET.IK(mo, "r", S.first)
    sc.frame_set(S.first)
    shm = C.bone_world(mo, "upperarm_r")
    palm_dir = Vector((put.x - shm.x, put.y - shm.y, 0)).normalized()
    side_dir = Vector((0, 0, 1)).cross(palm_dir)
    grip = lambda p: p - palm_dir * 0.062 + Vector((0, 0, 0.1)) + side_dir * 0.01
    start = put + Vector((0.22, -0.3, 0.14))
    path = [(S.first, start, 1.0), (f(14.1), start, 1.0), (f(14.6), put + Vector((0.04, -0.04, 0.05)), 1.0),
            (f(14.95), put, 1.0), (f(15.25), put, 1.0)]
    for fr, p, infl in path:
        SET.key_obj(th, fr, loc=p)
        ikm.palm(fr, grip(p), -side_dir, palm_dir=palm_dir, infl=infl, rot_infl=infl)
    SET.key_obj(th, S.last, loc=put)
    away = put + Vector((0.12, -0.12, 0.1))
    ikm.palm(f(15.55), grip(away), -side_dir, palm_dir=palm_dir, infl=1.0, rot_infl=1.0)
    ikm.palm(f(16.0), grip(away + Vector((0.25, -0.2, 0.0))), -side_dir, palm_dir=palm_dir, infl=1.0, rot_infl=1.0)
    SET.fix_object_keys(th)
    SET.fix_object_keys(ikm.tgt)
    st = SET.steam("ThermosSteam", (0, 0, 0.21), radius=0.035, height=0.2, density=1.5, col=col)
    st.parent = th
    # ------------------------------------------------------------ camera: slightly top-down 3/4, the pilot at the edge
    cam = Vector((-1.35, 3.3, 1.38))
    aim = Vector((-2.05, 3.5, 0.76))
    S.camera(lens=50, loc=cam, target=aim, fstop=3.2, focus=env_loc + Vector((0, 0, 0.02)))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((-0.01, -0.01, -0.006)))
