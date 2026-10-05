"""N03 (122.83-129.64) Surge 122.83. Night rain. The street door at the top of the livehouse's basement stairs bursts
open and she comes out under the arcade (static, 50 mm, three-quarter, eye level), stops with a hand on a pillar,
breathing; on 124.83 her head lifts: ahead through the rain, a thin tinny hum under a bandoneon (her own voice, the
tape on his corner). She runs anyway, left to right; the camera picks her up in a truck along the arcade past pillars
and scooters, neon in the wet; at 128.69 she slows to a jog, looking ahead: the corner's amber is coming up at frame
right. She is soaked (green club dress, hair down)."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K
import street as SET
import hai_kit as HK

JOG = "104_10__jogstop__120fps"
RUN = "111_24__run__120fps"


def build(S):
    env = SET.build_corner(S, state="night", rain_count=6200)
    sc = S.sc
    F = S.fi
    G = SET.ARC_Z
    f0, f1 = S.first, S.last
    st = env["stair"]
    door = bpy.data.objects["LH_doorpivot"]
    # the door: shut, bursts open on 123.0, bounces back a little
    for t, d in ((S.t0 - 0.5, 0.0), (122.97, 0.0), (123.14, -112.0), (123.45, -86.0), (123.9, -95.0), (S.t1 + 0.5, -95.0)):
        door.rotation_euler = (0, 0, math.radians(d))
        door.keyframe_insert("rotation_euler", frame=S.f(t))
    A.set_interp(door, "BEZIER", "EASE_OUT")

    # ------------------------------------------------------------------ her
    hy = S.char("hy17club", loc=(0, 0, G), rot_deg=0)
    HK.wet_look(hy, 1.0)
    pil = Vector((18.0, 0.3, G))                       # the pillar she catches (x 17.7..18.3, y 0..0.6)
    start = Vector((st["x0"] + 0.15, (st["y0"] + st["y1"]) / 2, G))
    stop = Vector((18.62, 0.98, G))
    d = stop - start
    head_A = math.degrees(math.atan2(d.y, d.x)) + 90.0
    tA0 = 122.97
    durA = 1.75
    A.mocap(hy, JOG, F(tA0), src_from_s=0.8, src_dur_s=durA, place=(start.x, start.y), heading_deg=head_A)
    hy.location.z = G
    bpy.context.view_layer.update()
    fA1 = F(tA0) + int(round(durA * C.FPS))
    sc.frame_set(fA1); bpy.context.view_layer.update()
    p_end = hy.matrix_world @ hy.pose.bones["pelvis"].head
    # scale her stopping distance onto the planned stop (keep the start)
    hy.location.x += 0.0
    # hidden before the door opens (she is on the stairs below)
    for f, v in ((f0, True), (F(tA0) - 1, True), (F(tA0), False)):
        for o in [hy] + list(hy.children):
            o.hide_render = v
            o.keyframe_insert("hide_render", frame=f)
    # ---- the stop at the pillar: right hand on the pillar's corner, breathing, head down; 124.83 the head lifts
    tgt, con, cr, pole = A.ik_target(hy, "r", name="HyIK_r")
    pole.parent = None
    corner_pt = Vector((pil.x + 0.31, pil.y + 0.31, G + 1.12))
    tgt.location = corner_pt
    for t, v in ((S.t0 - 0.5, 0.0), (123.55, 0.0), (123.78, 1.0), (125.05, 1.0), (125.25, 0.0)):
        A.key_value(con, "influence", F(t), v)
    sc.frame_set(F(123.9)); bpy.context.view_layer.update()
    pole.location = C.bone_world(hy, "lowerarm_r") + Vector((0.3, 0.4, -0.2))
    bones_up = ["spine_01", "spine_02", "spine_03", "neck_01", "head"]

    def upper(t, sx, sz, nx, ny, hx, hy_, hz=0.0):
        sc.frame_set(F(t)); bpy.context.view_layer.update()
        for b, r in (("spine_02", (sx, 0, sz)), ("spine_03", (sx * 0.7, 0, sz * 0.6)), ("neck_01", (nx, ny * 0.4, 0)),
                     ("head", (hx, hy_, hz))):
            pb = hy.pose.bones[b]
            pb.rotation_mode = "QUATERNION"
            from mathutils import Euler as Eu
            pb.rotation_quaternion = pb.rotation_quaternion @ Eu([math.radians(a) for a in r], "XYZ").to_quaternion()
            pb.keyframe_insert("rotation_quaternion", frame=F(t))
    # layered on the held stop pose: breathing heavily, head down, then the lift toward the sound (+X, her left)
    upper(123.95, 8, 0, 6, 0, 10, 0)
    upper(124.35, 12, 0, 8, 0, 16, 0)
    upper(124.7, 9, 0, 6, 0, 12, 0)
    upper(124.98, 2, -4, -4, 20, -6, 35, 4)
    upper(125.12, 0, -6, -6, 26, -8, 42, 6)

    # ---- she runs anyway: run (left to right along the arcade), then slows to a jog near the corner
    tB0 = 125.22
    fB1 = SET.chain_clip_dir(hy, RUN, F(tB0), 0.4, 2.6, speed=1.3, heading_deg=90.0)
    fC0 = int(round(fB1)) + 1
    fC1 = SET.chain_clip_dir(hy, JOG, fC0, 0.0, 1.2, speed=1.1, heading_deg=90.0)
    fD0 = int(round(fC1)) + 1
    SET.chain_clip_dir(hy, "82_08", fD0, 9.9, 3.0, speed=1.45, heading_deg=90.0)     # slows, looking ahead
    # drift from the pillar out onto the arcade's walking line (y = 1.35) over the first steps
    sc.frame_set(F(tB0)); bpy.context.view_layer.update()
    y_start = (hy.matrix_world @ hy.pose.bones["pelvis"].head).y
    dy = SET.CORNER["arcade_y"] + 0.05 - y_start
    SET.ramp_pelvis_keys(hy, F(tB0), 0.8 * C.FPS, (0.0, dy, 0.0))
    # keep her on the arcade line (the run clip drifts a little in y)
    A.set_interp(hy, "LINEAR")
    for f in range(F(tB0), f1 + 2):
        sc.frame_set(f); bpy.context.view_layer.update()
    A.key_expression(hy, f0, "fear", 0.6, extra={"mouthPressLeft": 0.25, "mouthPressRight": 0.25})
    A.key_expression(hy, F(124.3), "tearful", 0.6, extra={"jawOpen": 0.12})
    A.key_expression(hy, F(124.9), "wonder", 0.8)
    A.key_expression(hy, F(126.0), "determined", 0.4, extra={"browInnerUp": 0.35})
    A.key_expression(hy, f1, "wonder", 0.5, extra={"browInnerUp": 0.4})
    A.blinks(hy, f0, f1, seed=33, every=(1.6, 2.6))

    # where is she when (for the camera)?
    pos = {}
    for t in (124.0, 125.2, 126.2, 127.2, 128.2, 128.69, 129.64, 130.1):
        sc.frame_set(F(t)); bpy.context.view_layer.update()
        pos[t] = hy.matrix_world @ hy.pose.bones["pelvis"].head
    print("N03_POS", {k: tuple(round(c, 2) for c in v) for k, v in pos.items()})

    # ------------------------------------------------------------------ light on her face at the pillar (neon spill)
    k = C.area_light("N03_Key", (17.6, -1.6, 2.1), (18.6, 1.0, 1.4), 20.0, "#3fe0d0", 1.4)
    k.data.volume_factor = 0.05
    m = C.area_light("N03_Mag", (20.4, -1.3, 2.4), (18.6, 1.0, 1.4), 10.0, "#ff4fb0", 1.0)
    m.data.volume_factor = 0.05

    # ------------------------------------------------------------------ camera: static three-quarter, then the truck right
    cy, cz = -3.6, 1.5
    c0 = Vector((19.35, cy, cz)); a0 = Vector((19.15, 1.3, 1.25))
    S.camera(lens=50, loc=c0, target=a0, fstop=2.8, focus=(18.6, 1.0, 1.3))
    S.cam_key(S.t0 - 0.5, loc=c0, target=a0)
    S.cam_key(125.25, loc=c0 + Vector((0.02, 0, 0)), target=a0)
    for t in (126.7, 127.7, 128.7, 129.64, 130.1):
        sc.frame_set(F(t)); bpy.context.view_layer.update()
        pos[t] = hy.matrix_world @ hy.pose.bones["pelvis"].head
    for t, lead in ((126.7, 0.5), (127.7, 0.6), (128.7, 0.8), (129.64, 1.05), (130.1, 1.15)):
        p = pos[t]
        S.cam_key(t, loc=(max(19.4, p.x - 0.25), cy, cz), target=(p.x + lead, 1.4, 1.25))
    # focus follows her
    fe = S.cam.data.dof.focus_object
    for t in (124.0, 125.2, 126.2, 127.2, 128.2, 129.64, 130.1):
        fe.location = pos[t] + Vector((0, 0, 0.4))
        fe.keyframe_insert("location", frame=F(t))
