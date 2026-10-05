"""S19 (71.42-74.37) Instrumental verse, build to 74.37. Night rain. Medium wide, 35 mm, slow truck right from the
street: Hsiao-yun runs left to right under the arcade past the parked scooters to the livehouse's basement stair
(a narrow opening along the shop wall, an open-mic poster with the microphone image at its head, light coming up
from the door below). A stop at the top step, then down: she sinks behind the stair's low wall and is gone on 73.89.
Deviation: no jacket in the hy17 model, so no 'jacket clutched shut'; she runs with free arms (mocap jog-stop)."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import street as SET

JOG = "104_10__jogstop__120fps"
WALK = "82_08"


def build(S):
    arc = [(15.25, 1.45, 92, 2), (16.95, 1.35, 87, 5), (12.3, 1.4, 90, 0), (23.1, 1.4, 88, 3), (24.85, 1.45, 93, 6)]
    env = SET.build(S, state="night", rain_box=((12.0, -3.2, 0.0), (25.0, -0.1, 4.6)), rain_count=900,
                    city=False, fill_scale=0.15, haze_density=0.006, scooter_skip=((11.0, 28.0),), arcade_scooters=arc)
    rm = bpy.data.materials.get("Rain_mat")
    if rm:
        b = rm.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Strength"].default_value = 0.015
        b.inputs["Alpha"].default_value = 0.12
    SET.make_rain("EaveDrips", (13.0, -0.2, 0.15), (25.0, -0.08, 3.25), count=500, speed=7.5, length=0.2,
                  strength=0.03, alpha=0.2, radius=0.001, seed=9, wind=(0.0, 0.0))
    st = env["stair"]
    x0 = st["x0"]
    path_y = (st["y0"] + st["y1"]) / 2
    sc = S.sc
    zf = SET.ARC_Z

    # ------------------------------------------------------------------ run (jog-stop, sped up 1.25x) to the stair head
    hy = S.char("hy17", loc=(0, 0, zf), rot_deg=90)
    speed = 1.25
    t_clip0 = 72.92 - 2.6 / speed                           # the stop lands at ~72.9
    F0 = int(math.floor(S.f(t_clip0)))
    A.mocap(hy, JOG, F0, src_from_s=0.0, src_dur_s=2.6, place=(x0 - 0.2 - 4.1, path_y), heading_deg=90)
    hy.location.z = zf
    n = int(round(2.6 * C.FPS))
    SET.scale_keys(hy, F0, F0 + n, F0, 1.0 / speed)
    bpy.context.view_layer.update()
    # where does she stop? shift so her pelvis stops just before the top step
    f_stop = F0 + n / speed
    sc.frame_set(int(round(f_stop)))
    p = hy.matrix_world @ hy.pose.bones["pelvis"].head
    hy.location.x += (x0 - 0.12) - p.x
    hy.location.y += path_y - p.y
    bpy.context.view_layer.update()
    SET.fix_mocap_hips(hy, max(S.first, F0), int(f_stop) + 1)     # local workaround: torso yaw from the retarget

    # ------------------------------------------------------------------ the beat at the top, then down (walk start, sped up)
    f_walk = int(round(S.f(73.32)))         # ~0.4 s beat at the top step, then down; gone on ~73.89
    f_end = SET.chain_clip(hy, WALK, f_walk, 9.1, 2.4, speed=1.2)
    SET.fix_mocap_hips(hy, f_walk, min(int(f_end), S.last + 1))
    A.set_interp(hy, "BEZIER", "EASE_IN_OUT")
    # sink down the steps: object Z follows the pelvis x past the top step (legs are behind the low wall)
    for f in range(f_walk - 2, int(S.last) + 2):
        sc.frame_set(f)
        px = (hy.matrix_world @ hy.pose.bones["pelvis"].head).x
        d = max(0.0, px - (x0 - 0.05))
        s_ = min(1.0, d / 0.18)
        drop = d * (0.55 + 0.45 * s_ * s_) * 1.02
        hy.location.z = zf - drop
        hy.keyframe_insert("location", index=2, frame=f)
    for fc in A._fcurves(hy.animation_data.action):
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

    # the beat at the top: she looks down the stairs (head/neck layered on the held stop pose)
    sc.frame_set(int(round(S.f(73.0))))
    for t, nx in ((72.98, 0.0), (73.15, 13.0), (73.27, 5.0)):
        f = int(round(S.f(t)))
        sc.frame_set(f)
        pbn, pbh = hy.pose.bones["neck_01"], hy.pose.bones["head"]
        from mathutils import Quaternion as _Q
        base_n, base_h = pbn.rotation_quaternion.copy(), pbh.rotation_quaternion.copy()
        pbn.rotation_quaternion = base_n @ _Q((1, 0, 0), math.radians(nx * 0.4))
        pbh.rotation_quaternion = base_h @ _Q((1, 0, 0), math.radians(nx * 0.6))
        pbn.keyframe_insert("rotation_quaternion", frame=f)
        pbh.keyframe_insert("rotation_quaternion", frame=f)

    # face: set, determined (small in frame; pose carries it)
    A.key_expression(hy, S.first, "determined", 0.6)
    A.key_expression(hy, S.fi(73.0), "determined", 0.8, extra={"eyeLookDownLeft": 0.5, "eyeLookDownRight": 0.5})
    A.blinks(hy, S.first, S.last, seed=19, every=(1.8, 2.6))

    # ------------------------------------------------------------------ light: cold neon from the street side on her
    k = C.area_light("S19_Key", (17.0, -1.6, 2.9), (19.0, 2.85, 1.3), 34.0, "#bfeff0", 2.0, size_y=0.6)
    k.data.volume_factor = 0.05
    m = C.area_light("S19_Magenta", (21.5, -2.2, 2.6), (19.0, 2.8, 1.2), 20.0, "#ff4fb0", 1.2)
    m.data.volume_factor = 0.05

    # ------------------------------------------------------------------ camera: 35 mm, slow truck right, eye level
    S.camera(lens=38, loc=(17.4, -4.1, 1.5), target=(18.0, 2.8, 1.1), fstop=4.0)
    S.cam.data.dof.focus_object = S.cam_aim
    S.cam_key(S.t0 - 0.5, loc=(17.4, -4.1, 1.5), target=(18.0, 2.8, 1.1))
    S.cam_key(S.t1 + 0.5, loc=(19.3, -4.05, 1.48), target=(20.4, 2.85, 0.98))
