"""hai_kit: Uncle Hai's props and performance helpers, shared by every set he appears in (underpass, the street
corner). Import it from a set or a shot:  import hai_kit as HK  (blender/sets is on sys.path).

PROPS
  B = HK.build_bandoneon(name)            battered black bandoneon, mother-of-pearl buttons, pleated bellows with
                                          paper corners. B dict: root, core, R, L, bellows, corners, r_anchor, l_anchor.
  HK.bando_set(B, L, frame=None)          bellows length L metres (0.08 closed .. 0.63 full stretch), keyed if frame.
  HK.bando_strap(B, arm, ...)             standing play: instrument centred on a carrier parented to his torso;
                                          both end boxes move apart as the bellows open.
  HK.place_bando_on_lap(B, arm, ...)      seated play (right box on his right thigh).   HK.bando_in_case(B, case)
  HK.bando_pose(B, frame, L, tilt, lift, push, roll)   key the instrument (bellows + carrier-local pose).
  HK.orient_anchors(B)                    after placing: makes the strap anchors hand-shaped (IK targets ride them).
  case = HK.build_case(name, center, yaw_deg, lid_deg, postcard=True, pale=False, recorder=True)
         -> dict root, lid (pivot), rec (recorder dict), slot, card (the postcard object when taped in), parts
  rec  = HK.build_recorder(name)  -> dict root, rec/play/stop buttons, reels, led (material)
         HK.recorder_run(rec, f_on, f_off=None, ...)  reels turn + red light;  HK.press(button, frame)
  card = HK.build_postcard(name, wet=False, beads=0)   15 x 10 cm card, two faces: +Z = the painted grand
         theatre (faded), -Z = textures/postcard_back.png (NEVER GIVE UP). Flip it about local Y to show the back.
  HK.build_stool(name, loc, h)  HK.build_crate(name, center, yaw)  HK.build_puddle(name, center, rx, ry)
  HK.umbrella(name, loc)  HK.listener(pool, variant, name, loc, rot_deg, umbrella=True)   (crowd silhouettes)

UNCLE HAI
  H = HK.hai_load(S, rot_deg, loc, seated=True|False)   loads 'hai' with the scarf 'Loose' shape key and the
       scar (hidden). H: arm, scarf_key, scarf, scar.  Poses: HK.HAI_SEAT, HK.HAI_STAND, HK.HAI_CROUCH.
  HK.scarf_loosen(H, frame_a, frame_b)    keys the scarf opening and shows the scar from the moment it opens.
  HK.scarf_state(H, loose=True)           static state (scarf open + scar visible) for later shots.
  HK.play_soft(B, F, t0, t1, ...)          gentle breathing bellows keys (F = S.fi).
  HK.play_flat_out(B, F, t0, t_full, t1, ...)   the big phrase: bellows to the limit on t_full, whole instrument
                                          lifted and tilted.
  HK.hai_play_body(arm, F, t0, t1, mode='soft'|'flat_out', base=..., t_full=None)   torso/head performance keys.
  HK.button_flutter(arm, f0, f1, seed)    finger motion on the buttons.
  HK.bando_hand_tracks(arm, B, f0, f1, r_segments=None, l_segments=None)   bakes IK hand targets on the straps
                                          (optionally interleaved with other sources, e.g. the scarf knot).
  HK.tap_segments(arm, F, taps, side='r') segments for bake_track: two fingers tapped on his sternum at song times.
  HK.hai_rest_targets(arm), HK.hai_sternum_point(arm, side, out)   bone-riding hand sources.

GENERIC RIG HELPERS (used by the above, handy in shots)
  free_target, bake_track(tgt, [(fa, fb, src), ...], f0, f1), bone_point, obj_point, world_hand, hand_matrix,
  leg_ik, plant_feet, key_shape, key_loc, key_fingers/finger_hand, key_visible, swap_visible, parent_to_bone,
  wet_look(arm) (soaked clothes and hair, cool and never skin-like), sternum_target (her hand on her chest).

STAND-IN CORNER (until street.py has the corner):  env = HK.standin_corner(S, state='night')
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler, Quaternion
import numpy as np
import common as C
import kit as K
import anim as A


def _col():
    return K.collection("hai_kit")


def box_o(name, size, loc, mat=None, rot=(0, 0, 0), bevel=0.0):
    """Box whose ORIGIN stays at loc with rotation kept as object rotation (kit.box bakes both into the
    mesh, which breaks instancing and later rotation/parenting)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        m = o.modifiers.new("Bevel", "BEVEL"); m.width = bevel; m.segments = 2; m.limit_method = "ANGLE"
    if mat:
        o.data.materials.append(mat)
    return K._link(o, _col())


def _postcard_image(name="POSTCARD_img", w=600, h=400, faded=True, pale=False):
    """Procedural faded postcard of a grand theatre facade (no text). pale=True -> the pale rectangle left
    behind when the card is gone (unfaded lining colour)."""
    img = bpy.data.images.get(name)
    if img:
        return img
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, 1.0 - yy / h
    sky = np.stack([0.80 - 0.15 * v, 0.80 - 0.08 * v, 0.78 + 0.05 * v], -1)
    rgb = sky.copy()
    # building body
    body = (v < 0.62) & (v > 0.16) & (u > 0.08) & (u < 0.92)
    rgb[body] = (0.72, 0.62, 0.48)
    # central pediment / portico
    port = (u > 0.33) & (u < 0.67) & (v > 0.16) & (v < 0.68)
    rgb[port] = (0.78, 0.69, 0.54)
    ped = (v > 0.62) & (v < 0.62 + 0.14 * (1 - np.abs(u - 0.5) / 0.17)) & (np.abs(u - 0.5) < 0.17)
    rgb[ped] = (0.75, 0.66, 0.50)
    # dome
    dome = ((u - 0.5) ** 2 / 0.012 + (v - 0.70) ** 2 / 0.02 < 1) & (v > 0.68)
    rgb[dome] = (0.45, 0.55, 0.50)
    # columns
    for k in range(6):
        cu = 0.355 + k * 0.058
        rgb[(np.abs(u - cu) < 0.012) & (v > 0.20) & (v < 0.58)] = (0.88, 0.82, 0.70)
    # arched windows in the wings
    for k in range(5):
        for side in (0, 1):
            cu = (0.12 + k * 0.042) if side == 0 else (0.71 + k * 0.042)
            rgb[(np.abs(u - cu) < 0.012) & (v > 0.30) & (v < 0.48)] = (0.30, 0.25, 0.22)
            rgb[(np.abs(u - cu) < 0.012) & (v > 0.20) & (v < 0.26)] = (0.36, 0.30, 0.26)
    # plaza and warm lamp dots
    rgb[v < 0.16] = (0.55, 0.52, 0.47)
    for k in range(7):
        cu = 0.1 + k * 0.133
        rgb[((u - cu) ** 2 * 9 + (v - 0.2) ** 2 * 4 < 0.0004)] = (1.0, 0.85, 0.5)
    # white border
    bd = (u < 0.035) | (u > 0.965) | (v < 0.05) | (v > 0.95)
    rgb[bd] = (0.93, 0.90, 0.82)
    if faded:
        g = rgb.mean(-1, keepdims=True)
        rgb = rgb * 0.55 + g * 0.45
        rgb = rgb * np.array([1.0, 0.95, 0.82]) + 0.06
        # soft vignette stain
        rgb *= (1.0 - 0.18 * ((u - 0.5) ** 2 + (v - 0.5) ** 2)[..., None] * 2)
    rgb = np.clip(rgb, 0, 1) ** 2.2  # to linear
    px = np.concatenate([rgb, np.ones((h, w, 1), np.float32)], -1)[::-1].reshape(-1)
    img = bpy.data.images.new(name, w, h, alpha=False)
    img.pixels.foreach_set(px.astype(np.float32))
    img.pack()
    return img


def _img_mat(name, img, rough=0.7):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    b = nt.nodes["Principled BSDF"]
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def build_recorder(name="REC", playing_from=None):
    """Old portable cassette recorder: silver-grey body, smoked window with two white reels on top,
    six piano-key buttons along the front-top edge (REC red), a small red light, a dark speaker disc.
    Local frame: lies flat, long axis X (0.24), depth Y (0.14), height Z (0.065); buttons along -Y edge.
    Returns dict(root, rec_btn, stop_btn, play_btn, reels[2], led_mat)."""
    root = bpy.data.objects.new(name, None); _col().objects.link(root)
    body_m = C.mat(name + "_body", "#6f6f6c", 0.45, 0.4)
    trim_m = C.mat(name + "_trim", "#1a1a1b", 0.5)
    parts = []
    def P(o):
        o.parent = root
        parts.append(o)
        return o
    P(K.box(name + "_body", (0.24, 0.14, 0.06), (0, 0, 0.03), body_m, _col(), bevel=0.008))
    P(K.box(name + "_panel", (0.13, 0.085, 0.004), (0.035, 0.015, 0.061), trim_m, _col(), bevel=0.002))
    win = P(K.box(name + "_win", (0.1, 0.06, 0.003), (0.035, 0.015, 0.064),
                  C.mat(name + "_glass", "#2b2a28", 0.08, 0.0), _col()))
    reels = []
    for i, x in enumerate((0.01, 0.06)):
        r = P(K.cyl(f"{name}_reel{i}", 0.014, 0.004, (x, 0.015, 0.0665), C.mat(f"{name}_reelm{i}", "#e8e4da", 0.4),
                    _col(), verts=6))
        hub = K.cyl(f"{name}_hub{i}", 0.006, 0.006, (x, 0.015, 0.067), trim_m, _col(), verts=12)
        hub.parent = r
        # keep hub relative
        hub.matrix_parent_inverse = r.matrix_world.inverted()
        reels.append(r)
    # speaker disc (left)
    P(K.cyl(name + "_spk", 0.032, 0.004, (-0.075, 0.012, 0.0615), C.mat(name + "_spkm", "#151515", 0.7), _col(), verts=32))
    P(K.cyl(name + "_spk2", 0.018, 0.005, (-0.075, 0.012, 0.0618), C.mat(name + "_spkm2", "#3a3a38", 0.5), _col(), verts=24))
    # buttons along the -Y edge
    cols = ["#b0130f", "#1b1b1c", "#1b1b1c", "#1b1b1c", "#c9c7c0", "#1b1b1c"]  # REC, PLAY, REW, FF, STOP(light), PAUSE
    btns = []
    for i, c in enumerate(cols):
        x = 0.0 + (i - 2.5) * 0.026 + 0.035
        bt = P(K.box(f"{name}_btn{i}", (0.021, 0.03, 0.014), (x, -0.052, 0.064), C.mat(f"{name}_btnm{i}", c, 0.35),
                     _col(), bevel=0.002))
        btns.append(bt)
    led_m = C.mat(name + "_ledm", "#3a0a08", 0.3, emission="#ff2a1a", strength=0.0)
    P(K.sphere(name + "_led", 0.0035, (-0.095, -0.05, 0.0605), led_m, _col(), seg=10))
    # handle
    P(K.box(name + "_handle", (0.16, 0.012, 0.012), (0, 0.062, 0.075), trim_m, _col(), bevel=0.004))
    for x in (-0.08, 0.08):
        P(K.box(f"{name}_hpost{x}", (0.012, 0.012, 0.02), (x, 0.062, 0.065), trim_m, _col()))
    return {"root": root, "rec": btns[0], "play": btns[1], "stop": btns[4], "reels": reels, "led": led_m,
            "parts": parts}


def recorder_run(rec, f_on, f_off=None, f_end=10 ** 5, speed=2.2):
    """Reels turn (linear keys, seek-safe) from f_on to f_off, LED on while running."""
    for r in rec["reels"]:
        r.rotation_mode = "XYZ"
        r.rotation_euler = (0, 0, 0)
        r.keyframe_insert("rotation_euler", index=2, frame=f_on)
        stop = f_off if f_off is not None else f_end
        r.rotation_euler = (0, 0, -speed * (stop - f_on) / 24.0)
        r.keyframe_insert("rotation_euler", index=2, frame=stop)
        for fc in A._fcurves(r.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
            fc.extrapolation = "CONSTANT"
    b = rec["led"].node_tree.nodes["Principled BSDF"]
    s = b.inputs["Emission Strength"]
    for f, v in ((f_on - 1, 0.0), (f_on, 14.0)) + (((f_off, 14.0), (f_off + 1, 0.0)) if f_off else ()):
        s.default_value = v
        s.keyframe_insert("default_value", frame=f)
    ad = rec["led"].node_tree.animation_data
    if ad and ad.action:
        for fc in A._fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def press(btn, f, depth=0.006, hold=6):
    z = btn.location.z
    for ff, zz in ((f - 3, z), (f, z - depth), (f + hold, z - depth * (0.6 if hold > 20 else 0.0))):
        btn.location.z = zz
        btn.keyframe_insert("location", index=2, frame=ff)
    btn.location.z = z


def build_case(name="CASE", center=(0, 0), yaw_deg=0.0, lid_deg=100.0, postcard=True, pale=False, recorder=True):
    """Bandoneon case: black leatherette box with faded dark-red lining, lid hinged on the local +Y edge.
    Local frame: long axis X (0.66), depth Y (0.30), body height 0.25; the open lid rises along +Y and its
    INNER face looks toward -Y (so put the camera/person on the case's -Y side). yaw rotates about Z.
    Returns dict(root, lid, recorder, slot (bandoneon place), card)."""
    root = bpy.data.objects.new(name, None); _col().objects.link(root)
    Lx, Wy, H = 0.66, 0.30, 0.25
    shell = C.mat(name + "_shell", "#141312", 0.55)
    lining = K.velvet(name + "_lining", "#3b1416", sheen=0.4)
    brass = C.mat(name + "_brass", "#9a7a3e", 0.3, 0.9)
    parts = []
    def P(o, parent=root):
        o.parent = parent
        parts.append(o)
        return o
    t = 0.012
    P(K.box(name + "_bottom", (Lx, Wy, t), (0, 0, t / 2), shell, _col(), bevel=0.004))
    P(K.box(name + "_wf", (Lx, t, H), (0, -Wy / 2 + t / 2, H / 2), shell, _col(), bevel=0.004))
    P(K.box(name + "_wb", (Lx, t, H), (0, Wy / 2 - t / 2, H / 2), shell, _col(), bevel=0.004))
    P(K.box(name + "_wl", (t, Wy, H), (-Lx / 2 + t / 2, 0, H / 2), shell, _col(), bevel=0.004))
    P(K.box(name + "_wr", (t, Wy, H), (Lx / 2 - t / 2, 0, H / 2), shell, _col(), bevel=0.004))
    P(K.box(name + "_lin", (Lx - 2 * t, Wy - 2 * t, 0.01), (0, 0, t + 0.005), lining, _col()))
    # divider between instrument well (-X) and the recorder bay (+X)
    P(K.box(name + "_div", (0.012, Wy - 2 * t, 0.12), (0.08, 0, 0.07), lining, _col()))
    # latches on the front wall
    for x in (-0.2, 0.2):
        P(K.box(f"{name}_latch{x}", (0.04, 0.012, 0.03), (x, -Wy / 2 - 0.004, H - 0.03), brass, _col(), bevel=0.002))
    # lid: pivot at the back top edge
    piv = bpy.data.objects.new(name + "_lidpiv", None); _col().objects.link(piv)
    piv.parent = root
    piv.location = (0, Wy / 2, H)
    lid_t = 0.05
    lid = P(K.box(name + "_lid", (Lx, Wy, lid_t), (0, -Wy / 2, lid_t / 2), shell, _col(), bevel=0.006), piv)
    lid_in = P(K.box(name + "_lidin", (Lx - 0.03, Wy - 0.03, 0.006), (0, -Wy / 2, -0.001), lining, _col()), piv)
    piv.rotation_euler = (math.radians(-lid_deg), 0, 0)   # open: rotate back about the hinge (X axis)
    card = None
    if postcard or pale:
        # card on the lid lining (lid local: lining faces -Z when closed -> faces -Y/up when open)
        if postcard:
            card = build_postcard(name + "_card")
            card.location = (0.05, -Wy / 2 - 0.01, -0.0058)
            card.rotation_euler = (math.radians(180), 0, math.radians(180))
            P(card, piv)
            tape = C.mat(name + "_tape", "#d8cfa8", 0.45, alpha=0.75)
            for i, (dx, dy) in enumerate(((-0.07, -0.05), (0.07, -0.05), (-0.07, 0.05), (0.07, 0.05))):
                P(K.box(f"{name}_tape{i}", (0.03, 0.012, 0.0008), (0.05 + dx, -Wy / 2 - 0.01 + dy, -0.0062), tape, _col(),
                        rot=(0, 0, math.radians(35 if i % 2 else -35))), piv)
        else:
            pale_m = K.velvet(name + "_pale", "#7a4a42", sheen=0.3)
            P(K.plane(name + "_paleR", (0.15, 0.106), (0.05, -Wy / 2 - 0.01, -0.0052), pale_m, _col(),
                      rot=(math.radians(180), 0, 0)), piv)
            tape = C.mat(name + "_tape", "#cfc29a", 0.5, alpha=0.8)
            for i, (dx, dy) in enumerate(((-0.07, -0.05), (0.07, 0.05))):
                P(K.box(f"{name}_tape{i}", (0.022, 0.01, 0.0008), (0.05 + dx, -Wy / 2 - 0.01 + dy, -0.0058), tape, _col(),
                        rot=(0, 0, math.radians(35))), piv)
    rec = None
    if recorder:
        rec = build_recorder(name + "_REC")
        rec["root"].parent = root
        rec["root"].location = (0.2, -0.0, H - 0.072)
        P(K.box(name + "_bay", (0.27, Wy - 2 * t - 0.01, H - 0.072 - t), (0.2, 0, t + (H - 0.072 - t) / 2), lining, _col()))
        rec["root"].rotation_euler = (0, 0, 0)
    slot = bpy.data.objects.new(name + "_slot", None); _col().objects.link(slot)
    slot.parent = root
    slot.location = (-0.13, 0.0, t + 0.01)
    root.location = (center[0], center[1], 0.0)
    root.rotation_euler = (0, 0, math.radians(yaw_deg))
    bpy.context.view_layer.update()
    return {"root": root, "lid": piv, "rec": rec, "slot": slot, "card": card, "parts": parts}


CRATE_H = 0.27


def build_crate(name="CRATE", center=(0, 0), yaw_deg=0.0):
    """Old wooden fruit crate (slatted) the case sits on."""
    w = K.wood(name + "_wood", "#7a5a3a", "#4a3422", 5.0, 0.7)
    root = bpy.data.objects.new(name, None); _col().objects.link(root)
    Lx, Wy, H = 0.70, 0.36, CRATE_H
    parts = []
    for i, z in enumerate((0.04, 0.13, 0.22)):
        for sy in (-1, 1):
            o = K.box(f"{name}_sl{i}{sy}", (Lx, 0.014, 0.07), (0, sy * (Wy / 2 - 0.007), z), w, _col()); o.parent = root
        for sx in (-1, 1):
            o = K.box(f"{name}_se{i}{sx}", (0.014, Wy, 0.07), (sx * (Lx / 2 - 0.007), 0, z), w, _col()); o.parent = root
    top = K.box(name + "_top", (Lx, Wy, 0.016), (0, 0, H - 0.008), w, _col()); top.parent = root
    for sx in (-1, 1):
        for sy in (-1, 1):
            o = K.box(f"{name}_post{sx}{sy}", (0.03, 0.03, H), (sx * (Lx / 2 - 0.02), sy * (Wy / 2 - 0.02), H / 2), w, _col())
            o.parent = root
    root.location = (center[0], center[1], 0)
    root.rotation_euler = (0, 0, math.radians(yaw_deg))
    return root


def build_stool(name="STOOL", loc=(0, 0), h=0.44):
    w = K.wood(name + "_wood", "#6a4a30", "#3c2817", 6.0, 0.55)
    root = bpy.data.objects.new(name, None); _col().objects.link(root)
    top = K.cyl(name + "_top", 0.17, 0.035, (0, 0, h - 0.0175), w, _col(), verts=32, bevel=0.006)
    top.parent = root
    for i in range(4):
        a = math.radians(45 + 90 * i)
        x, y = 0.12 * math.cos(a), 0.12 * math.sin(a)
        lg = K.cyl(f"{name}_leg{i}", 0.017, h - 0.03, (x * 1.08, y * 1.08, (h - 0.03) / 2), w, _col(), verts=10,
                   rot=(-math.radians(4) * math.sin(a), math.radians(4) * math.cos(a), 0))
        lg.parent = root
    rg = K.cyl(name + "_rung", 0.01, 0.26, (0, 0, 0.16), w, _col(), rot=(0, math.radians(90), 0), verts=8)
    rg.parent = root
    root.location = (loc[0], loc[1], 0)
    return root


def build_bandoneon(name="BANDO"):
    """Battered black bandoneon. Local frame: the instrument's axis is local X; the RIGHT end box sits at
    the root (origin, extending to -X), the bellows run from x=0 to x=L (scale), the LEFT end box sits at
    x=L. Square section 0.22 (Y) x 0.22 (Z), centred on local Y/Z. Buttons (mother-of-pearl) on the outer
    side faces; straps' anchor empties for the hands: hand_r_anchor / hand_l_anchor.
    Use bando_set(B, L, frame) to key the bellows length (0.07 closed .. 0.62 full stretch)."""
    S_ = 0.22
    BD = 0.095
    root = bpy.data.objects.new(name, None); _col().objects.link(root)
    wood = C.mat(name + "_lacq", "#100e0d", 0.28, spec=0.7)
    worn = C.mat(name + "_worn", "#2a2320", 0.6)
    pearl = C.mat(name + "_pearl", "#ece6da", 0.18, spec=0.8)
    if "Coat Weight" in pearl.node_tree.nodes["Principled BSDF"].inputs:
        b = pearl.node_tree.nodes["Principled BSDF"]
        b.inputs["Coat Weight"].default_value = 0.6
        b.inputs["Coat Roughness"].default_value = 0.05
        if "Thin Film Thickness" in b.inputs:
            b.inputs["Thin Film Thickness"].default_value = 420.0
    metal = C.mat(name + "_metal", "#8c8576", 0.35, 0.85)
    leather = C.mat(name + "_strap", "#3a2618", 0.7)

    def endbox(nm, sign):
        """sign -1: right box (extends to -X from x=0); +1: left box (extends to +X from its origin)."""
        o = bpy.data.objects.new(nm, None); _col().objects.link(o)
        bx = K.box(nm + "_body", (BD, S_, S_), (sign * BD / 2, 0, 0), wood, _col(), bevel=0.012)
        bx.parent = o
        # worn edge frame on the bellows side
        fr = K.box(nm + "_frame", (0.012, S_ + 0.004, S_ + 0.004), (sign * 0.006, 0, 0), worn, _col(), bevel=0.003)
        fr.parent = o
        # decorative inlay square on the front face (-Y)
        inl = K.box(nm + "_inlay", (BD * 0.7, 0.003, S_ * 0.7), (sign * BD / 2, -S_ / 2 - 0.001, 0), metal, _col(), bevel=0.002)
        inl.parent = o
        inl2 = K.box(nm + "_inlay2", (BD * 0.55, 0.004, S_ * 0.55), (sign * BD / 2, -S_ / 2 - 0.0015, 0), wood, _col())
        inl2.parent = o
        # button board on the outer face: rows of pearl buttons (5 rows x 6)
        src = None
        for r in range(5):
            for c in range(6 if r % 2 == 0 else 5):
                y = -S_ / 2 + 0.035 + c * 0.03 + (0.015 if r % 2 else 0)
                z = -S_ / 2 + 0.045 + r * 0.033
                p = (sign * (BD + 0.004), y, z)
                if src is None:
                    src = K.cyl(nm + "_btn", 0.0075, 0.01, p, pearl, _col(), rot=(0, math.radians(90), 0), verts=12)
                    src.parent = o
                else:
                    ii = K.instance(src, f"{nm}_btn{r}_{c}", p, rot=(0, math.radians(90), 0), col=_col())
                    ii.parent = o
        # hand strap across the outer face
        st = K.box(nm + "_strap", (0.012, 0.05, S_ * 0.85), (sign * (BD + 0.012), S_ * 0.33, 0), leather, _col(), bevel=0.004)
        st.parent = o
        anc = bpy.data.objects.new(nm + "_anchor", None); _col().objects.link(anc)
        anc.parent = o
        anc.location = (sign * (BD + 0.06), 0.02, -0.02)
        return o, anc

    rbox, ranc = endbox(name + "_R", -1)
    rbox.parent = root
    lbox, lanc = endbox(name + "_L", +1)
    lbox.parent = root
    # bellows mesh for unit length along +X (0..1): pleats as alternating inset rings + paper corners
    n = 26
    bm = bmesh.new()
    rings = []
    for i in range(n + 1):
        x = i / n
        inset = 0.0 if i % 2 == 0 else 0.013
        h = S_ / 2 - 0.006 - inset
        ring = [bm.verts.new((x, sy * h, sz * h)) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        rings.append(ring)
    for i in range(n):
        a, b_ = rings[i], rings[i + 1]
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b_[(k + 1) % 4], b_[k]))
    me = bpy.data.meshes.new(name + "_bellows")
    bm.to_mesh(me); bm.free()
    bel = bpy.data.objects.new(name + "_bellows", me); _col().objects.link(bel)
    bel.parent = root
    bel_m = C.mat(name + "_bellm", "#141313", 0.42, spec=0.6)
    bel.data.materials.append(bel_m)
    # paper corners (pale, slightly worn) on each outer ridge
    corner_m = C.mat(name + "_corner", "#a89f8c", 0.6)
    csrc = None
    corners = []
    for i in range(0, n + 1, 2):
        x = i / n
        for k, (sy, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            p = (x, sy * (S_ / 2 - 0.012), sz * (S_ / 2 - 0.012))
            if csrc is None:
                csrc = box_o(name + "_pc", (0.012, 0.03, 0.03), p, corner_m, rot=(math.radians(45), 0, 0))
                o = csrc
            else:
                o = K.instance(csrc, f"{name}_pc{i}_{k}", p, rot=(math.radians(45), 0, 0), col=_col())
            corners.append((o, x))
            o.parent = root
    core = bpy.data.objects.new(name + "_core", None); _col().objects.link(core)
    core.parent = root
    for ch in list(root.children):
        if ch is not core:
            ch.parent = core
    B = {"root": root, "core": core, "centre": False, "R": rbox, "L": lbox, "bellows": bel, "corners": corners,
         "r_anchor": ranc, "l_anchor": lanc, "BD": BD, "S": S_}
    bando_set(B, 0.08)
    return B


def bando_set(B, L, frame=None):
    """Bellows length L (m). Moves the left box and the paper corners; keys if frame given."""
    B["bellows"].scale = (L, 1, 1)
    B["L"].location = (L, 0, 0)
    for o, x in B["corners"]:
        o.location.x = x * L
    if B.get("core") is not None:
        B["core"].location.x = -L / 2 if B.get("centre") else 0.0
        if frame is not None:
            B["core"].keyframe_insert("location", index=0, frame=frame)
    if frame is not None:
        B["bellows"].keyframe_insert("scale", index=0, frame=frame)
        B["L"].keyframe_insert("location", index=0, frame=frame)
        for o, x in B["corners"]:
            o.keyframe_insert("location", index=0, frame=frame)


def lower_to_seat(arm, seat_h=0.44, sit_back=0.0):
    """After a seated leg pose is applied (thighs forward), move the armature so the thighs rest on the seat
    (hip joint ~0.085 above the seat). Returns the dz applied."""
    bpy.context.view_layer.update()
    hip = (C.bone_world(arm, "thigh_l") + C.bone_world(arm, "thigh_r")) / 2
    dz = seat_h + 0.085 - hip.z
    arm.location.z += dz
    bpy.context.view_layer.update()
    return dz


def foot_z(arm):
    bpy.context.view_layer.update()
    return min(C.bone_world(arm, "foot_l").z, C.bone_world(arm, "foot_r").z,
               C.bone_world(arm, "ball_l").z, C.bone_world(arm, "ball_r").z)


SEAT_POSE = {
    "thigh_l": ("dir", (0.16, -1, -0.12)), "calf_l": ("dir", (0.02, 0.12, -1)), "foot_l": ("dir", (0.03, -1, -0.35)),
    "thigh_r": ("dir", (-0.16, -1, -0.12)), "calf_r": ("dir", (-0.02, 0.12, -1)), "foot_r": ("dir", (-0.03, -1, -0.35)),
}


def fingers(arm, side, curls, thumb=0.0, spread=0.0):
    """Per-finger curl: curls = dict finger -> 0..1 (index, middle, ring, pinky)."""
    for f in ("index", "middle", "ring", "pinky"):
        c = curls.get(f, 0.0)
        for j in (1, 2, 3):
            b = f"{f}_0{j}_{side}"
            if b not in arm.pose.bones:
                continue
            base = c * (55 if j == 1 else 80 if j == 2 else 60)
            sp = spread * {"index": -8, "middle": -2, "ring": 4, "pinky": 10}[f] if j == 1 else 0
            A.rot_bone(arm, b, (base, 0, sp if side == "l" else -sp))
    for j in (1, 2, 3):
        b = f"thumb_0{j}_{side}"
        if b in arm.pose.bones:
            ang = thumb * (35 if j == 1 else 40)
            A.rot_bone(arm, b, (0, 0, ang if side == "l" else -ang))


def finger_bones(side):
    return [f"{f}_0{j}_{side}" for f in ("thumb", "index", "middle", "ring", "pinky") for j in (1, 2, 3)]


def leg_ik(arm, side, name=None):
    """IK on calf_<side> (chain 2) to an empty at the ankle; pole in front of the knee; Copy Rotation
    on foot_<side> from the target (keyable influence). Returns (tgt, con, cr, pole)."""
    sc = bpy.context.scene
    nm = name or f"{arm.name}_LIK_{side}"
    tgt = bpy.data.objects.new(nm, None); tgt.empty_display_size = 0.06
    sc.collection.objects.link(tgt)
    foot = arm.pose.bones[f"foot_{side}"]
    tgt.matrix_world = arm.matrix_world @ foot.matrix
    pole = bpy.data.objects.new(nm + "_pole", None); sc.collection.objects.link(pole)
    knee = arm.matrix_world @ arm.pose.bones[f"calf_{side}"].head
    pole.location = knee + arm.matrix_world.to_3x3() @ Vector((0.0, -0.8, 0.0))
    pole.parent = arm
    pole.matrix_parent_inverse = arm.matrix_world.inverted()
    con = arm.pose.bones[f"calf_{side}"].constraints.new("IK")
    con.target = tgt
    con.pole_target = pole
    con.pole_angle = math.radians(-90)
    con.chain_count = 2
    con.use_tail = True
    cr = foot.constraints.new("COPY_ROTATION")
    cr.target = tgt
    cr.influence = 1.0
    return tgt, con, cr, pole


def bone_local_target(arm, bone, offset, name):
    """An empty parented to `bone` at an offset given in the CHARACTER frame (relative to the bone head)."""
    sc = bpy.context.scene
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.03
    sc.collection.objects.link(e)
    bpy.context.view_layer.update()
    head = C.bone_world(arm, bone)
    e.location = head + arm.matrix_world.to_3x3() @ Vector(offset)
    e.parent = arm
    e.parent_type = "BONE"
    e.parent_bone = bone
    bpy.context.view_layer.update()
    pb = arm.pose.bones[bone]
    e.matrix_parent_inverse = (arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))).inverted()
    e.location = head + arm.matrix_world.to_3x3() @ Vector(offset)
    bpy.context.view_layer.update()
    return e


def wet_look(arm, amount=1.0):
    """Soaked (S31-S36). Blouse: base colour mixed toward a cool grey-white #c4cbd4 (never warm or skin-like)
    and roughness ~0.45; its fold normals / weave bump are kept; alpha, transmission and subsurface untouched.
    Skirt: a little darker, roughness ~0.5. Hair: darker and glossier. Shoes untouched."""
    wet_white = C.srgb("#c4cbd4")
    for o in arm.children:
        if o.type != "MESH":
            continue
        n = o.name.lower()
        is_hair = "ponytail" in n or "hair" in n or "bob" in n
        is_suit = "suit" in n or "dress" in n
        if not (is_hair or is_suit):
            continue
        for sl in o.material_slots:
            m = sl.material
            if not m or not m.use_nodes:
                continue
            b = m.node_tree.nodes.get("Principled BSDF")
            if not b:
                continue
            m = m.copy(); sl.material = m
            b = m.node_tree.nodes.get("Principled BSDF")
            nt = m.node_tree
            r = b.inputs["Roughness"]
            bc = b.inputs["Base Color"]
            if is_suit:
                top = m.name.lower().rstrip(".0123456789").endswith("_top") or "_top" in m.name.lower()
                target_r = 0.45 if top else 0.5
                if r.is_linked:
                    nt.links.remove(r.links[0])
                r.default_value = target_r + (r.default_value - target_r) * (1 - amount) if not r.is_linked else target_r
                if top:
                    if bc.is_linked:
                        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
                        mx.inputs["Factor"].default_value = 0.85 * amount
                        mx.inputs[7].default_value = wet_white
                        nt.links.new(bc.links[0].from_socket, mx.inputs[6])
                        nt.links.new(mx.outputs[2], bc)
                    else:
                        c = bc.default_value
                        f = 0.85 * amount
                        bc.default_value = tuple(c[i] * (1 - f) + wet_white[i] * f for i in range(3)) + (1,)
                else:
                    k = 1 - 0.25 * amount
                    if bc.is_linked:
                        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
                        mx.inputs["Factor"].default_value = 1.0
                        mx.inputs[7].default_value = (k, k, k, 1)
                        nt.links.new(bc.links[0].from_socket, mx.inputs[6]); nt.links.new(mx.outputs[2], bc)
                    else:
                        c = bc.default_value
                        bc.default_value = (c[0] * k, c[1] * k, c[2] * k, 1)
            else:   # hair
                kr = 1 - 0.45 * amount
                if not r.is_linked:
                    r.default_value = r.default_value * kr
                else:
                    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
                    mm.inputs[1].default_value = kr
                    nt.links.new(r.links[0].from_socket, mm.inputs[0]); nt.links.new(mm.outputs[0], r)
                k = 1 - 0.3 * amount
                if bc.is_linked:
                    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
                    mx.inputs["Factor"].default_value = 1.0
                    mx.inputs[7].default_value = (k, k, k, 1)
                    nt.links.new(bc.links[0].from_socket, mx.inputs[6]); nt.links.new(mx.outputs[2], bc)
                else:
                    c = bc.default_value
                    bc.default_value = (c[0] * k, c[1] * k, c[2] * k, 1)


def scarf_loosen_key(arm):
    """Shape key 'Loose' on the scarf: the front of the scarf drops ~6 cm and opens away from the throat
    so the throat shows. Returns the key block (animate .value)."""
    sc = next(o for o in arm.children if o.type == "MESH" and "scarf" in o.name)
    if not sc.data.shape_keys:
        sc.shape_key_add(name="Basis")
    kb = sc.shape_key_add(name="Loose")
    # rest-space coordinates of the scarf (object space == armature rest space for MPFB)
    ys = np.array([v.co.y for v in sc.data.vertices])
    zs = np.array([v.co.z for v in sc.data.vertices])
    xs = np.array([v.co.x for v in sc.data.vertices])
    yc = (ys.min() + ys.max()) / 2
    front = np.clip((yc - ys) / (yc - ys.min()), 0, 1)      # 1 at the very front (-Y)
    zmax, zmin = zs.max(), zs.min()
    top = np.clip((zs - zmin) / (zmax - zmin), 0, 1)
    for i, v in enumerate(sc.data.vertices):
        w = front[i] ** 1.4
        kb.data[i].co = v.co + Vector((xs[i] * 0.25 * w, -0.03 * w - 0.01 * w * top[i], -0.065 * w * (0.5 + 0.5 * top[i])))
    kb.value = 0.0
    return kb, sc


def build_scar(arm, z_off=0.012, half_w=0.026):
    """Thin, slightly raised pale scar across the throat, parented to neck_01. Built at REST pose by ray-casting
    the evaluated body surface from in front of the throat (exact skin points), offset 1 mm outward, as a
    bevelled curve that tapers at both ends. Keep it hidden until the scarf loosens (scar_visibility)."""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    body = next(o for o in arm.children if o.get("char_body"))
    dg = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(body, dg)
    mwi = body.matrix_world.inverted()
    neck = C.bone_world(arm, "neck_01")
    M3 = arm.matrix_world.to_3x3()
    fwd = (M3 @ Vector((0, -1, 0))).normalized()
    side = (M3 @ Vector((1, 0, 0))).normalized()
    pts = []
    n = 11
    for k in range(n):
        s_ = -half_w + 2 * half_w * k / (n - 1)
        z = neck.z + z_off + s_ * 0.12
        origin = neck + side * s_ + fwd * 0.2
        origin.z = z
        o_l = mwi @ origin
        d_l = (mwi.to_3x3() @ (-fwd)).normalized()
        hit = bvh.ray_cast(o_l, d_l, 0.3)
        if hit[0] is None:
            continue
        p = body.matrix_world @ hit[0]
        nn = (body.matrix_world.to_3x3() @ hit[1]).normalized()
        pts.append(p + nn * 0.0009)
    cu = bpy.data.curves.new("HAI_scar", "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p.x, p.y, p.z, 1)
        t = i / max(1, len(pts) - 1)
        sp.points[i].radius = 0.25 + 0.75 * math.sin(math.pi * t) ** 0.6
    sp.use_endpoint_u = True
    sp.order_u = 3
    cu.bevel_depth = 0.0012
    cu.bevel_resolution = 2
    ob = bpy.data.objects.new("HAI_scar", cu)
    bpy.context.scene.collection.objects.link(ob)
    m = C.mat("HAI_scar_m", "#e8cbb8", 0.32, spec=0.6)
    cu.materials.append(m)
    parent_to_bone(ob, arm, "neck_01")
    return ob


def pencil_behind_ear(arm, side="r"):
    """Pencil stub behind the right ear, parented to the head bone."""
    m = C.mat("PENCIL_m", "#b8862f", 0.5)
    tip = C.mat("PENCIL_tip", "#2a2a2a", 0.4)
    head = C.bone_world(arm, "head")
    M3 = arm.matrix_world.to_3x3()
    sx = -1 if side == "r" else 1
    p = head + M3 @ Vector((sx * 0.072, 0.035, 0.085))
    o = K.cyl("PENCIL", 0.0042, 0.075, p, m, _col(), verts=6, rot=(math.radians(70), 0, arm.rotation_euler.z + math.radians(10 * sx)))
    t = K.cyl("PENCIL_tipo", 0.0025, 0.012, p, tip, _col(), verts=6, rot=o.rotation_euler.copy())
    t.parent = o
    t.matrix_parent_inverse = o.matrix_world.inverted()
    pb = arm.pose.bones["head"]
    bpy.context.view_layer.update()
    o.parent = arm; o.parent_type = "BONE"; o.parent_bone = "head"
    o.matrix_parent_inverse = (arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))).inverted()
    return o


def hand_matrix(fingers, palm, loc):
    """World matrix for a hand bone: local Y = fingers direction, local Z = palm normal (MPFB rig)."""
    y = Vector(fingers).normalized()
    z = Vector(palm)
    z = (z - y * z.dot(y)).normalized()
    x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4()
    M.translation = Vector(loc)
    return M


def char_dir(arm, d):
    """character-frame direction -> world."""
    return (arm.matrix_world.to_3x3() @ Vector(d)).normalized()


HAI_SEAT = dict(SEAT_POSE, **{
    "thigh_l": ("dir", (0.17, -1, -0.16)), "thigh_r": ("dir", (-0.17, -1, -0.16)),
    "calf_l": ("dir", (0.03, 0.1, -1)), "calf_r": ("dir", (-0.03, 0.1, -1)),
    "spine_01": ("rot", (-3, 0, 0)), "spine_02": ("rot", (4, 0, 0)), "spine_03": ("rot", (3, 0, 0)),
    "neck_01": ("rot", (4, 0, 0)), "head": ("rot", (2, 0, 0)),
    "upperarm_l": ("dir", (0.22, -0.35, -1)), "lowerarm_l": ("dir", (-0.1, -1, -0.35)),
    "upperarm_r": ("dir", (-0.22, -0.35, -1)), "lowerarm_r": ("dir", (0.1, -1, -0.35)),
})


def hai_load(S, rot_deg=-90.0, loc=None, scar=True, pencil=False, loosen=True, seated=True):
    """Load Uncle Hai seated on his stool. Returns dict(arm, scar, pencil, scarf_key, scarf)."""
    loc = loc or (0.0, 0.0, 0.0)
    arm = S.char("hai", loc=loc, rot_deg=rot_deg)
    H = {"arm": arm}
    if loosen:
        kb, sc = scarf_loosen_key(arm)
        H["scarf_key"], H["scarf"] = kb, sc
    if scar:
        H["scar"] = build_scar(arm)
    if seated:
        A.apply_pose(arm, HAI_SEAT)
        lower_to_seat(arm, 0.44)
    else:
        A.apply_pose(arm, HAI_STAND)
    A.hand_shape(arm, "l", 0.35, thumb=0.3); A.hand_shape(arm, "r", 0.35, thumb=0.3)
    if pencil:
        H["pencil"] = pencil_behind_ear(arm)
    H["dz"] = arm.location.z
    return H


def scar_visibility(scar, f_show):
    """The scar is hidden under the scarf until f_show (keyed hide_render, constant)."""
    for f, v in ((f_show - 1, True), (f_show, False)):
        scar.hide_render = v
        scar.keyframe_insert("hide_render", frame=f)
    scar.hide_viewport = False


def place_bando_on_lap(B, arm, open_L=0.24, tilt=0.0, fwd=0.29, up=0.15):
    """Right end box on his right thigh, bellows toward his left. Sets B['root'] transform (unkeyed)."""
    bpy.context.view_layer.update()
    hips = (C.bone_world(arm, "thigh_l") + C.bone_world(arm, "thigh_r")) / 2
    yaw = arm.rotation_euler.z
    # character frame: forward -Y, right -X
    right = char_dir(arm, (-1, 0, 0)); fw = char_dir(arm, (0, -1, 0))
    p = hips + fw * fwd + right * (open_L / 2 + 0.02) + Vector((0, 0, up))
    B["root"].location = p
    B["root"].rotation_euler = (0, -math.radians(tilt), yaw)
    bando_set(B, open_L)
    bpy.context.view_layer.update()
    return p


def bando_hands(B, arm):
    """IK both hands into the straps (targets = the instrument's anchor empties, oriented as hands).
    Returns {'r': (con, cr), 'l': (con, cr)} with influence 0 (key them)."""
    out = {}
    bpy.context.view_layer.update()
    for s, anc, sign in (("r", B["r_anchor"], -1), ("l", B["l_anchor"], 1)):
        tgt, con, cr, pole = A.ik_target(arm, s, pole_offset=(0.5, 0.35, -0.45))
        box = B["R"] if s == "r" else B["L"]
        Mb = box.matrix_world
        BD = B["BD"]
        wrist_local = Vector((sign * (BD + 0.035), 0.06, -0.05))
        loc = Mb @ wrist_local
        fingers = Mb.to_3x3() @ Vector((0, -0.55, 0.85))
        palm = Mb.to_3x3() @ Vector((-sign, 0, 0))
        anc.matrix_world = hand_matrix(fingers, palm, loc)
        con.target = anc
        cr.target = anc
        con.influence = 0.0
        cr.influence = 0.0
        bpy.data.objects.remove(tgt, do_unlink=True)
        out[s] = (con, cr, pole)
    return out


def key_inf(pairs, frame, v, rot=None):
    """Key IK (con) + copy-rotation (cr) influences."""
    con, cr = pairs[0], pairs[1]
    A.key_value(con, "influence", frame, v)
    A.key_value(cr, "influence", frame, v if rot is None else rot)


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def mat_of(src, frame=None):
    """src: Object (its world matrix), Matrix, or callable(frame)->Matrix."""
    if isinstance(src, bpy.types.Object):
        return src.matrix_world.copy()
    if callable(src):
        return src(frame)
    return Matrix(src)


def blend_mat(A_, B_, t):
    la, ra, _ = A_.decompose()
    lb, rb, _ = B_.decompose()
    l = la.lerp(lb, t)
    r = ra.slerp(rb, t)
    M = r.to_matrix().to_4x4()
    M.translation = l
    return M


def bake_track(tgt, segments, f0, f1, step=1, offset_fn=None):
    """Key an IK target (empty) every `step` frames from f0..f1. segments: ordered list of (fa, fb, src);
    between fb of one segment and fa of the next the target blends (smoothstep) from one source to the next.
    offset_fn(frame) -> Vector added to the location (e.g. tapping, writing jitter)."""
    sc = bpy.context.scene
    tgt.rotation_mode = "QUATERNION"
    frames = list(range(int(f0), int(f1) + 1, step))
    if frames[-1] != int(f1):
        frames.append(int(f1))
    out = []
    for f in frames:
        sc.frame_set(f)
        M = None
        for i, (fa, fb, src) in enumerate(segments):
            if fa <= f <= fb:
                M = mat_of(src, f)
                break
            if i + 1 < len(segments):
                na = segments[i + 1][0]
                if fb < f < na:
                    t = _smooth((f - fb) / max(1, na - fb))
                    M = blend_mat(mat_of(src, f), mat_of(segments[i + 1][2], f), t)
                    break
        if M is None:
            M = mat_of(segments[0][2], f) if f < segments[0][0] else mat_of(segments[-1][2], f)
        out.append((f, M))
    for f, M in out:
        l, r, _ = M.decompose()
        if offset_fn:
            l = l + Vector(offset_fn(f))
        tgt.location = l
        tgt.rotation_quaternion = r
        tgt.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("rotation_quaternion", frame=f)
    if tgt.animation_data and tgt.animation_data.action:
        for fc in A._fcurves(tgt.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR" if step == 1 else "BEZIER"


def free_target(arm, side, pole_offset=(0.0, 0.6, -0.3), name=None):
    """IK + copy-rotation on a free empty (to be baked with bake_track). Influences 1."""
    tgt, con, cr, pole = A.ik_target(arm, side, name=name, pole_offset=pole_offset)
    con.influence = 1.0
    cr.influence = 1.0
    tgt.rotation_mode = "QUATERNION"
    return tgt, con, cr, pole


def bone_point(arm, bone, offset_char, fingers_char=None, palm_char=None):
    """callable(frame)->Matrix: a point riding on `bone`, offset given in the character frame at rest
    orientation of that bone, with a hand orientation (character-frame dirs) carried by the bone."""
    pb = arm.pose.bones[bone]
    rest = (arm.matrix_world @ pb.bone.matrix_local)
    off_local = rest.inverted().to_3x3() @ (arm.matrix_world.to_3x3() @ Vector(offset_char))
    if fingers_char is not None:
        Mh = hand_matrix(arm.matrix_world.to_3x3() @ Vector(fingers_char), arm.matrix_world.to_3x3() @ Vector(palm_char),
                         (0, 0, 0)).to_3x3()
        rot_local = rest.to_3x3().inverted() @ Mh
    else:
        rot_local = None

    def fn(frame):
        bpy.context.view_layer.update()
        Mb = arm.matrix_world @ pb.matrix
        # pose matrix includes rest; offset expressed in the bone's rest-local frame
        Mb3 = Mb.to_3x3().normalized()
        loc = Mb.translation + Mb3 @ off_local
        R = (Mb3 @ rot_local) if rot_local is not None else Mb3
        M = R.to_4x4()
        M.translation = loc
        return M
    return fn


def world_hand(loc, fingers, palm):
    return hand_matrix(Vector(fingers), Vector(palm), Vector(loc))


def key_visible(obj, keys):
    """keys: [(frame, visible)] constant keys on hide_render for obj and all its children."""
    for o in [obj] + list(obj.children_recursive):
        for f, vis in keys:
            o.hide_render = not vis
            o.keyframe_insert("hide_render", frame=f)
        for fc in A._fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def swap_visible(obj_a, obj_b, f):
    """obj_a visible before f, obj_b from f (constant keys on hide_render, children included)."""
    if obj_a is not None:
        key_visible(obj_a, [(f - 1, True), (f, False)])
    if obj_b is not None:
        key_visible(obj_b, [(f - 1, False), (f, True)])


def parent_to_bone(ob, arm, bone):
    """Parent keeping the current world transform."""
    bpy.context.view_layer.update()
    Mw = ob.matrix_world.copy()
    pb = arm.pose.bones[bone]
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    ob.matrix_parent_inverse = (arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))).inverted()
    ob.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    # matrix_parent_inverse makes basis identity == current bone pose; restore the world transform
    ob.matrix_world = Mw
    return ob


def orient_anchors(B):
    """Orient the strap anchors as hands (wrist position, fingers toward the front/top of the box, palm on
    the box's outer face), at the instrument's current pose; they then ride with the boxes."""
    bpy.context.view_layer.update()
    BD = B["BD"]
    for anc, box, sign in ((B["r_anchor"], B["R"], -1), (B["l_anchor"], B["L"], 1)):
        Mb = box.matrix_world
        loc = Mb @ Vector((sign * (BD + 0.035), 0.06, -0.05))
        fingers = Mb.to_3x3() @ Vector((0, -0.55, 0.85))
        palm = Mb.to_3x3() @ Vector((-sign, 0, 0))
        anc.matrix_world = hand_matrix(fingers, palm, loc)
    bpy.context.view_layer.update()


def sternum_target(arm, side="r", name=None, press=0.0):
    """IK target for a hand pressed flat on the sternum: an empty parented to spine_03 (rides the breath and
    the torso), oriented as a hand (fingers up and across, palm on the chest). Returns (tgt, con, cr)."""
    tgt, con, cr, pole = A.ik_target(arm, side, name=name or f"{arm.name}_STERN_{side}", pole_offset=(0.1, 0.5, -0.5))
    sx = -1 if side == "r" else 1
    bpy.context.view_layer.update()
    sp = arm.pose.bones["spine_03"]
    Ms = arm.matrix_world @ sp.matrix
    M3 = arm.matrix_world.to_3x3()
    # chest surface point in the character frame relative to spine_03 head
    chest = Ms.translation + M3 @ Vector((sx * 0.045, -0.105 + press, 0.115))
    fingers = M3 @ Vector((-sx * 0.55, -0.1, 0.85))
    palm = M3 @ Vector((0, 1, 0))
    tgt.matrix_world = hand_matrix(fingers, palm, chest)
    parent_to_bone(tgt, arm, "spine_03")
    con.influence = 0.0
    cr.influence = 0.0
    return tgt, con, cr, pole


def crouch_setup(arm):
    """Leg IK with both feet planted where they stand now (world). Lower the body by keying
    arm.location.z (and a small forward shift); the feet stay put. Returns {'l':(tgt,con,cr,pole),'r':...}."""
    bpy.context.view_layer.update()
    L = {}
    for s in ("l", "r"):
        L[s] = leg_ik(arm, s)
    return L


def key_loc(ob, frame, loc):
    ob.location = loc
    ob.keyframe_insert("location", frame=frame)


HY_STAND = {
    "upperarm_l": ("dir", (0.16, 0.03, -1)), "lowerarm_l": ("dir", (0.08, -0.12, -1)),
    "upperarm_r": ("dir", (-0.16, 0.03, -1)), "lowerarm_r": ("dir", (-0.08, -0.12, -1)),
    "spine_02": ("rot", (2, 0, 0)), "spine_03": ("rot", (3, 0, 0)), "neck_01": ("rot", (3, 0, 0)),
}


HY_CROUCH = {
    "spine_01": ("rot", (14, 0, 0)), "spine_02": ("rot", (10, 0, 0)), "spine_03": ("rot", (4, 0, 0)),
    "neck_01": ("rot", (-4, 0, 0)), "head": ("rot", (-6, 0, 0)),
    "upperarm_l": ("dir", (0.22, -0.25, -1)), "lowerarm_l": ("dir", (-0.12, -0.7, -0.65)),
    "upperarm_r": ("dir", (-0.22, -0.25, -1)), "lowerarm_r": ("dir", (0.12, -0.7, -0.65)),
}


def hai_rest_targets(arm):
    """bone_point sources for Hai's hands resting on his thighs (thigh rest frame: Y down the thigh)."""
    return {
        "r": bone_point(arm, "thigh_r", (-0.03, -0.075, -0.17), fingers_char=(0.1, 0, -1), palm_char=(0, 1, 0)),
        "l": bone_point(arm, "thigh_l", (0.03, -0.075, -0.17), fingers_char=(-0.1, 0, -1), palm_char=(0, 1, 0)),
    }


def hai_sternum_point(arm, side="r", out=0.0):
    """Two-finger tap / hand on chest source for Hai (spine_03 frame)."""
    sx = -1 if side == "r" else 1
    return bone_point(arm, "spine_03", (sx * 0.06, -0.15 - out, 0.06), fingers_char=(-sx * 0.6, -0.2, 0.8),
                      palm_char=(0, 1, 0))


def hy_load(S, loc, rot_deg=90.0, wet=True):
    hy = S.char("hy17", loc=loc, rot_deg=rot_deg)
    if wet:
        wet_look(hy, 1.0)
    return hy


def key_shape(arm, frame, pose, hands=None, base=None):
    A.reset_pose(arm)
    p = dict(base or {}); p.update(pose)
    A.apply_pose(arm, p)
    if hands:
        for s, v in hands.items():
            if isinstance(v, dict):
                fingers(arm, s, v.get("curls", {}), thumb=v.get("thumb", 0.2), spread=v.get("spread", 0.0))
            else:
                A.hand_shape(arm, s, v, thumb=0.25)
    A.key_pose(arm, frame)


def obj_center(ob):
    bpy.context.view_layer.update()
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return sum(bb, Vector()) / 8


def finger_hand(arm, side, kind):
    """Named hand shapes: 'point' (index out), 'two' (index+middle out), 'rest', 'flat', 'grip', 'open'."""
    shapes = {
        "point": ({"index": 0.05, "middle": 0.65, "ring": 0.75, "pinky": 0.8}, 0.5),
        "two": ({"index": 0.0, "middle": 0.05, "ring": 0.8, "pinky": 0.85}, 0.55),
        "rest": ({"index": 0.3, "middle": 0.35, "ring": 0.4, "pinky": 0.45}, 0.25),
        "flat": ({"index": 0.05, "middle": 0.05, "ring": 0.08, "pinky": 0.1}, 0.1),
        "grip": ({"index": 0.55, "middle": 0.6, "ring": 0.65, "pinky": 0.7}, 0.6),
        "open": ({"index": 0.0, "middle": 0.0, "ring": 0.02, "pinky": 0.05}, 0.0),
        "palm_flat": ({"index": -0.18, "middle": -0.18, "ring": -0.15, "pinky": -0.12}, -0.35),
        "loose": ({"index": 0.2, "middle": 0.25, "ring": 0.3, "pinky": 0.35}, 0.15),
        "fist": ({"index": 0.85, "middle": 0.9, "ring": 0.9, "pinky": 0.9}, 0.7),
    }
    c, t = shapes[kind]
    fingers(arm, side, c, thumb=t, spread=0.25 if kind == "open" else 0.0)


def key_fingers(arm, frame, l=None, r=None):
    bones = []
    if l:
        finger_hand(arm, "l", l); bones += finger_bones("l")
    if r:
        finger_hand(arm, "r", r); bones += finger_bones("r")
    if bones:
        A.key_pose(arm, frame, bones=bones)


def bando_in_case(B, case, L=0.09):
    """Closed bandoneon lying in the case's instrument well (its axis along the case's long axis)."""
    bpy.context.view_layer.update()
    slot = case["slot"].matrix_world.translation.copy()
    yaw = case["root"].matrix_world.to_euler().z
    ax = Vector((math.cos(yaw), math.sin(yaw), 0))
    B["root"].location = slot - ax * (L / 2) + Vector((0, 0, 0.115))
    B["root"].rotation_euler = (0, 0, yaw)
    bando_set(B, L)
    bpy.context.view_layer.update()


def obj_point(obj, loc_local, fingers_local, palm_local):
    """callable(frame)->Matrix: a hand riding on an object (local offsets/directions in the object's frame)."""
    Ml = hand_matrix(Vector(fingers_local), Vector(palm_local), Vector(loc_local))

    def fn(frame):
        bpy.context.view_layer.update()
        M = obj.matrix_world.copy()
        # remove scale
        l, r, _ = M.decompose()
        Mn = r.to_matrix().to_4x4(); Mn.translation = l
        return Mn @ Ml
    return fn


def key_lid(case, frame, deg):
    piv = case["lid"]
    piv.rotation_euler = (math.radians(-deg), 0, 0)
    piv.keyframe_insert("rotation_euler", index=0, frame=frame)


def commuter(pool, name, variant, path, rot_deg, f_of, bob=0.02, smooth_z=True):
    """A crowd silhouette translating along `path` [(t_song, (x, y, z))] with a gentle step bob
    (deterministic). f_of = S.fi. Returns the object."""
    import crowd
    o = crowd.place(pool[variant], name, path[0][1], rot_z_deg=rot_deg)
    for i, (t, p) in enumerate(path):
        o.location = p
        o.keyframe_insert("location", frame=f_of(t))
    for fc in A._fcurves(o.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    if bob:
        for fc in A._fcurves(o.animation_data.action):
            if fc.data_path == "location" and fc.array_index == 2:
                m = fc.modifiers.new("NOISE"); m.scale = 6.0; m.strength = bob; m.phase = hash(name) % 50
    return o


def retime_action(arm, f0, speed):
    """Speed up (speed>1) all keys of the armature's action at frames >= f0 (keeps f0 fixed)."""
    act = arm.animation_data.action
    for fc in A._fcurves(act):
        for kp in fc.keyframe_points:
            if kp.co.x >= f0:
                for attr in ("co", "handle_left", "handle_right"):
                    v = getattr(kp, attr)
                    v.x = f0 + (v.x - f0) / speed
        fc.update()


def hang_from_hand(obj, arm, side, frame, drop=0.36):
    """Hang an object (origin at its base) from the hand at `frame` and attach it from then on."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    pb = arm.pose.bones[f"hand_{side}"]
    Mh = arm.matrix_world @ pb.matrix
    p = Mh.translation + Mh.to_3x3().normalized().col[1] * 0.06
    obj.location = (p.x, p.y, p.z - drop)
    obj.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    A.attach(obj, arm, f"hand_{side}", frame_on=frame)

# ============================================================================ postcard (two faces)
CARD_W, CARD_H = 0.15, 0.10


def _card_mat(name, img, wet=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    src = t.outputs["Color"]
    if wet:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        mx.inputs[7].default_value = (0.86, 0.85, 0.83, 1)
        nt.links.new(src, mx.inputs[6]); src = mx.outputs[2]
    nt.links.new(src, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.3 if wet else 0.72
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.6 if wet else 0.3
    return m


def build_postcard(name="POSTCARD", wet=False, beads=0, seed=7, curl_deg=0.0):
    """The postcard as ONE object (origin at its centre, 15 x 10 cm in local XY). +Z face = the painted grand
    theatre (faded); -Z face = textures/postcard_back.png (NEVER GIVE UP), mapped so it reads upright when the
    card is flipped 180 degrees about its local Y axis and seen from above. wet=True: glossier, slightly darker
    card; beads = number of water beads per face."""
    front = _postcard_image()
    back = bpy.data.images.load(os.path.join(C.ROOT, "textures", "postcard_back.png"), check_existing=True)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    nx, ny = 12, 8
    t = 0.00018
    hx, hy = CARD_W / 2, CARD_H / 2
    for face, z, mi in (("front", t, 0), ("back", -t, 1)):
        grid = [[bm.verts.new((-hx + CARD_W * i / nx, -hy + CARD_H * j / ny, z)) for j in range(ny + 1)] for i in range(nx + 1)]
        for i in range(nx):
            for j in range(ny):
                q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                if face == "back":
                    q = q[::-1]
                f = bm.faces.new(q)
                f.material_index = mi
                for l in f.loops:
                    x, y = l.vert.co.x, l.vert.co.y
                    l[uv].uv = (x / CARD_W + 0.5, y / CARD_H + 0.5) if face == "front" else (0.5 - x / CARD_W, y / CARD_H + 0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    _col().objects.link(ob)
    ob.data.materials.append(_card_mat(name + "_front", front, wet))
    bm_ = _card_mat(name + "_back", back, wet)
    # keep the faded ballpoint legible under the amber lamp: a touch more saturation in the blue ink
    nt = bm_.node_tree
    tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 1.9
    hsv.inputs["Value"].default_value = 0.97
    link = next(l for l in nt.links if l.from_node == tex and l.from_socket.name == "Color")
    to = link.to_socket
    nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], to)
    ob.data.materials.append(bm_)
    if curl_deg:
        sd = ob.modifiers.new("Curl", "SIMPLE_DEFORM"); sd.deform_method = "BEND"; sd.deform_axis = "Y"
        sd.angle = math.radians(curl_deg)
    if beads:
        wm = bpy.data.materials.get("HK_water_bead") or C.mat("HK_water_bead", "#dfe6ea", 0.02, spec=0.9, alpha=0.35)
        wm.surface_render_method = "DITHERED"
        rnd = random.Random(seed)
        for side in (1, -1):
            for k in range(beads):
                r = rnd.uniform(0.0012, 0.0028)
                p = (rnd.uniform(-hx * 0.9, hx * 0.9), rnd.uniform(-hy * 0.9, hy * 0.9), side * (t + r * 0.25))
                bd = K.sphere(f"{name}_bead{side}_{k}", r, p, wm, _col(), seg=10)
                bd.scale = (1, 1, 0.35)
                bd.parent = ob
    return ob


# ============================================================================ puddle, umbrellas, listeners
def build_puddle(name="PUDDLE", center=(0, 0, 0), rx=0.45, ry=0.3, seed=3, rain=True):
    """Irregular rain puddle: a flat dark mirror 2 mm above the ground with moving rain-dimple normals."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    bm = bmesh.new()
    c = bm.verts.new((0, 0, 0))
    ring = []
    n = 40
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + 0.16 * math.sin(3 * a + ph[0]) + 0.08 * math.sin(5 * a + ph[1]) + 0.05 * math.sin(9 * a + ph[2])
        ring.append(bm.verts.new((rx * r * math.cos(a), ry * r * math.sin(a), 0)))
    for i in range(n):
        bm.faces.new((c, ring[i], ring[(i + 1) % n]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); _col().objects.link(ob)
    ob.location = Vector(center) + Vector((0, 0, 0.002))
    m = bpy.data.materials.new(name + "_water"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.012, 0.013, 0.015, 1)
    b.inputs["Roughness"].default_value = 0.02
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.8
    if rain:
        v = nt.nodes.new("ShaderNodeValue"); v.outputs[0].driver_add("default_value").driver.expression = "frame/24.0*1.6"
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.voronoi_dimensions = "4D"; vo.inputs["Scale"].default_value = 22
        nt.links.new(tc.outputs["Object"], vo.inputs["Vector"]); nt.links.new(v.outputs[0], vo.inputs["W"])
        rings = nt.nodes.new("ShaderNodeMath"); rings.operation = "SINE"
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 90.0
        nt.links.new(vo.outputs["Distance"], mul.inputs[0]); nt.links.new(mul.outputs[0], rings.inputs[0])
        fade = nt.nodes.new("ShaderNodeMath"); fade.operation = "MULTIPLY"
        inv = nt.nodes.new("ShaderNodeMapRange"); inv.inputs["From Min"].default_value = 0.0
        inv.inputs["From Max"].default_value = 0.12; inv.inputs["To Min"].default_value = 1.0; inv.inputs["To Max"].default_value = 0.0
        nt.links.new(vo.outputs["Distance"], inv.inputs["Value"])
        nt.links.new(rings.outputs[0], fade.inputs[0]); nt.links.new(inv.outputs[0], fade.inputs[1])
        bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
        bump.inputs["Distance"].default_value = 0.002
        nt.links.new(fade.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    ob.data.materials.append(m)
    return ob


def umbrella(name, loc, r=0.5, h=0.26, tilt=(0.0, 0.0), color="#0b0b0d"):
    """Black umbrella (8 panels + shaft), canopy apex at loc + h. tilt = (x_deg, y_deg)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=8, radius1=r, radius2=0.012, depth=h)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    can = bpy.data.objects.new(name, me); _col().objects.link(can)
    m = bpy.data.materials.get("HK_umbrella") or C.mat("HK_umbrella", color, 0.28, spec=0.6)
    can.data.materials.append(m)
    sol = can.modifiers.new("Solid", "SOLIDIFY"); sol.thickness = 0.004
    shaft = K.cyl(name + "_shaft", 0.007, 0.85, (0, 0, -0.42 + h / 2), C.mat(name + "_sh", "#1b1b1b", 0.4, 0.6), _col(), verts=8)
    shaft.parent = can
    can.location = Vector(loc)
    can.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), 0)
    return can


def listener(pool, variant, name, loc, rot_deg, with_umbrella=True, umb_tilt=(6.0, 0.0), seed=0):
    """A crowd silhouette standing to listen, optionally under a black umbrella held over the head."""
    import crowd
    o = crowd.place(pool[variant], name, Vector(loc), rot_z_deg=rot_deg)
    u = None
    if with_umbrella:
        rnd = random.Random(seed + 13)
        bpy.context.view_layer.update()
        top = max((o.matrix_world @ Vector(c)).z for c in o.bound_box)
        u = umbrella(name + "_umb", Vector(loc) + Vector((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), top + 0.12)),
                     r=rnd.uniform(0.46, 0.55), tilt=(umb_tilt[0] + rnd.uniform(-4, 4), umb_tilt[1] + rnd.uniform(-4, 4)))
        u.parent = o
        u.matrix_parent_inverse = o.matrix_world.inverted()
    return o, u


# ============================================================================ Uncle Hai standing / crouching
HAI_STAND = {
    "spine_01": ("rot", (0, 0, 0)), "spine_02": ("rot", (3, 0, 0)), "spine_03": ("rot", (2, 0, 0)),
    "neck_01": ("rot", (3, 0, 0)), "head": ("rot", (2, 0, 0)),
    "upperarm_l": ("dir", (0.2, -0.25, -1)), "lowerarm_l": ("dir", (-0.1, -1, -0.2)),
    "upperarm_r": ("dir", (-0.2, -0.25, -1)), "lowerarm_r": ("dir", (0.1, -1, -0.2)),
}
HAI_CROUCH = {  # with planted feet (plant_feet) and the armature lowered ~0.42 m
    "spine_01": ("rot", (22, 0, 0)), "spine_02": ("rot", (12, 0, 0)), "spine_03": ("rot", (6, 0, 0)),
    "neck_01": ("rot", (-6, 0, 0)), "head": ("rot", (-8, 0, 0)),
    "upperarm_l": ("dir", (0.3, -0.4, -1)), "lowerarm_l": ("dir", (-0.1, -1, -0.3)),
    "upperarm_r": ("dir", (-0.3, -0.4, -1)), "lowerarm_r": ("dir", (0.1, -1, -0.3)),
}


def plant_feet(arm, spread_knees=0.0):
    """Leg IK with both feet planted where they are now (world). spread_knees moves the knee poles outward
    (metres) for a wide squat. Returns {'l': (tgt, con, cr, pole), 'r': ...}."""
    bpy.context.view_layer.update()
    L = {s: leg_ik(arm, s) for s in ("l", "r")}
    if spread_knees:
        M3 = arm.matrix_world.to_3x3()
        for s, sx in (("l", 1), ("r", -1)):
            pole = L[s][3]
            pole.matrix_world.translation = pole.matrix_world.translation + M3 @ Vector((sx * spread_knees, 0, 0))
    return L


def scarf_loosen(H, fa, fb):
    """Scarf opens between frames fa..fb (shape key), the scar appears from the moment it starts to open."""
    kb = H["scarf_key"]
    for f, v in ((fa - 6, 0.0), (fa, 0.0), (fb, 1.0)):
        kb.value = v
        kb.keyframe_insert("value", frame=f)
    scar_visibility(H["scar"], int(fa + (fb - fa) * 0.35))


def scarf_state(H, loose=True):
    H["scarf_key"].value = 1.0 if loose else 0.0
    H["scar"].hide_render = not loose


# ============================================================================ the instrument in play
def bando_strap(B, arm, bone="spine_03", down=0.2, fwd=0.24, L=0.09):
    """Standing play: the instrument centred on a carrier empty parented to `bone` (default: in front of his
    belly), its axis across his body (right box at his right). Both boxes move apart as the bellows open.
    Then key with bando_pose(B, frame, ...)."""
    B["centre"] = True
    bando_set(B, L)
    bpy.context.view_layer.update()
    sp = C.bone_world(arm, bone)
    M3 = arm.matrix_world.to_3x3()
    p = sp + M3 @ Vector((0, -fwd, -down))
    car = bpy.data.objects.new(B["root"].name + "_carrier", None); _col().objects.link(car)
    car.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(arm.rotation_euler.z, 4, "Z")
    parent_to_bone(car, arm, bone)
    root = B["root"]
    root.parent = car
    root.matrix_parent_inverse = Matrix.Identity(4)
    root.location = (0, 0, 0)
    root.rotation_euler = (0, 0, 0)
    B["carrier"] = car
    bpy.context.view_layer.update()
    orient_anchors(B)
    return car


def bando_pose(B, frame, L=None, tilt=0.0, lift=0.0, push=0.0, roll=0.0, side=0.0):
    """Key the instrument at `frame`: bellows length L, and (strapped/carrier mode) its local pose: tilt (deg,
    the left end rises), lift (m up), push (m forward, away from his body), roll (deg about its axis)."""
    if L is not None:
        bando_set(B, L, frame)
    if B.get("carrier") is not None:
        r = B["root"]
        r.location = (side, -push, lift)
        r.rotation_euler = (math.radians(roll), -math.radians(tilt), 0)
        r.keyframe_insert("location", frame=frame)
        r.keyframe_insert("rotation_euler", frame=frame)


def _smooth_interp(B):
    for ob in [B["root"], B["bellows"], B["L"], B.get("core")] + [o for o, _ in B["corners"]]:
        if ob is not None:
            A.set_interp(ob, "BEZIER", "AUTO")


def play_soft(B, F, t0, t1, L0=0.16, amp=0.07, period=1.03, seed=1, tilt=3.0):
    """Gentle playing: the bellows breathe in and out on a ~1 s phrase, small tilt and lift."""
    rnd = random.Random(seed)
    t = t0
    k = 0
    while t <= t1 + 1e-6:
        ph = 1 if k % 2 else -1
        L = max(0.09, L0 + ph * amp * rnd.uniform(0.7, 1.0))
        bando_pose(B, F(t), L=L, tilt=tilt * (L / 0.3), lift=0.01 * ph, push=0.0)
        t += period * rnd.uniform(0.85, 1.15)
        k += 1
    _smooth_interp(B)


def play_flat_out(B, F, t0, t_full, t1, L_start=0.12, L_full=0.63, tilt_full=16.0, lift_full=0.09, seed=2):
    """The big phrase: the bellows open in two pushes to the limit exactly on t_full (song time), the whole
    instrument lifted and tilted with him, then breathing hard at near-full stretch until t1."""
    rnd = random.Random(seed)
    mid = t0 + (t_full - t0) * 0.45
    keys = [(t0, L_start, 2, 0.0, 0.0), (mid - 0.15, 0.36, 7, 0.03, 0.02), (mid + 0.08, 0.3, 5, 0.025, 0.02),
            (t_full, L_full, tilt_full, lift_full, 0.05)]
    t = t_full
    k = 0
    while t < t1:
        t += rnd.uniform(0.32, 0.45)
        k += 1
        L = L_full - (0.08 + 0.05 * rnd.random()) * (k % 2)
        keys.append((t, L, tilt_full * (0.75 + 0.25 * (k % 2 == 0)), lift_full * (0.8 + 0.2 * (k % 2 == 0)), 0.04))
    for t, L, tl, lf, pu in keys:
        bando_pose(B, F(t), L=L, tilt=tl, lift=lf, push=pu, roll=rnd.uniform(-3, 3))
    _smooth_interp(B)
    return keys


def hai_play_body(arm, F, t0, t1, mode="soft", base=None, t_full=None, seed=5, step=0.42, extra=None):
    """Torso / neck / head performance keys (arms are on IK). soft: small sway with the phrases. flat_out: the
    whole body in it, swaying wider, rising onto the bellows; head thrown back around t_full."""
    rnd = random.Random(seed)
    base = base or HAI_STAND
    bones = [b for b in A.ORDER if b in arm.pose.bones and not b.startswith(("upperarm", "lowerarm", "hand", "thigh",
                                                                               "calf", "foot", "ball", "clavicle"))]
    t = t0
    k = 0
    while t <= t1 + 1e-6:
        s = 1 if k % 2 else -1
        if mode == "soft":
            p = {"spine_02": ("rot", (4 + 2 * rnd.random(), 3 * s, 2 * s)), "spine_03": ("rot", (3, 2 * s, 0)),
                 "neck_01": ("rot", (5, 0, 0)), "head": ("rot", (8, 6 * s, -4 * s))}
        else:
            near = 0.0 if t_full is None else max(0.0, 1.0 - abs(t - t_full) / 0.6)
            p = {"spine_01": ("rot", (-4 * near, 0, 0)),
                 "spine_02": ("rot", (8 - 14 * near + 3 * rnd.random(), 5 * s, 3 * s)),
                 "spine_03": ("rot", (5 - 10 * near, 4 * s, 2 * s)),
                 "neck_01": ("rot", (4 - 14 * near, 0, 0)),
                 "head": ("rot", (8 - 26 * near, 12 * s, -9 * s))}
        if extra:
            p.update(extra(t) or {})
        A.reset_pose(arm)
        pp = dict(base); pp.update(p)
        A.apply_pose(arm, pp)
        A.key_pose(arm, F(t), bones=bones)
        t += step * rnd.uniform(0.85, 1.15)
        k += 1


def button_flutter(arm, f0, f1, seed=7, every=3):
    rnd = random.Random(seed)
    for f in range(int(f0), int(f1) + 1, every):
        for s in ("l", "r"):
            fingers(arm, s, {k: 0.22 + 0.38 * rnd.random() for k in ("index", "middle", "ring", "pinky")}, thumb=0.35)
            A.key_pose(arm, f, bones=finger_bones(s))


def bando_hand_tracks(arm, B, f0, f1, r_segments=None, l_segments=None, step=1):
    """Hands in the straps: free IK targets baked onto the instrument's anchors. Pass r_segments / l_segments
    (bake_track segment lists) to interleave other sources (scarf knot, sternum taps...). Returns (tr, tl)."""
    tr, *_ = free_target(arm, "r", pole_offset=(0.5, 0.35, -0.45))
    tl, *_ = free_target(arm, "l", pole_offset=(0.5, 0.35, -0.45))
    bake_track(tr, r_segments or [(f0, f1, B["r_anchor"])], f0, f1, step=step)
    bake_track(tl, l_segments or [(f0, f1, B["l_anchor"])], f0, f1, step=step)
    return tr, tl


def tap_segments(arm, F, taps, side="r", lead=0.28, out=0.04, hold_after=0.35):
    """bake_track segments for two fingers tapped on his own sternum at the given song times (each tap lands
    exactly on its time). Combine with key_fingers(arm, F(taps[0]-lead), r='two')."""
    s_out = hai_sternum_point(arm, side, out=out)
    s_in = hai_sternum_point(arm, side, out=0.0)
    segs = [(F(taps[0] - lead), F(taps[0] - lead * 0.6), s_out)]
    for i, t in enumerate(taps):
        segs.append((F(t), F(t) + 1, s_in))
        if i + 1 < len(taps):
            mid = (t + taps[i + 1]) / 2
            segs.append((F(mid), F(mid) + 1, s_out))
    segs.append((F(taps[-1] + 0.12), F(taps[-1] + hold_after), s_in))
    return segs


# ============================================================================ Hsiao-yun kneeling (N04-N08)
def hy_kneel(arm, upright=True):
    """Kneel on both knees where she stands: leg IK targets on the ground behind the knees (insteps flat,
    soles up), armature lowered. Returns legs dict. Key arm.location to animate rising (with the targets)."""
    bpy.context.view_layer.update()
    M3 = arm.matrix_world.to_3x3()
    fw = (M3 @ Vector((0, -1, 0))).normalized()
    base = Vector((arm.location.x, arm.location.y, arm.location.z))
    hip_rest = (C.bone_world(arm, "thigh_l") + C.bone_world(arm, "thigh_r")) / 2
    hip_h = 0.47 if upright else 0.36
    dz = (base.z + hip_h) - hip_rest.z
    legs = {s: leg_ik(arm, s) for s in ("l", "r")}
    arm.location.z += dz
    for s, sx in (("l", 1), ("r", -1)):
        tgt = legs[s][0]
        side = M3 @ Vector((sx * 0.1, 0, 0))
        ankle = base + side - fw * (0.33 if upright else 0.3) + Vector((0, 0, 0.075))
        tgt.matrix_world = hand_matrix(-fw + Vector((0, 0, -0.15)), Vector((0, 0, 1)) + fw * 0.3, ankle)
        pole = legs[s][3]
        pole.matrix_world.translation = base + side * 1.4 + fw * 1.0 + Vector((0, 0, 0.1))
    bpy.context.view_layer.update()
    return legs


HY_KNEEL = {
    "spine_01": ("rot", (6, 0, 0)), "spine_02": ("rot", (8, 0, 0)), "spine_03": ("rot", (8, 0, 0)),
    "neck_01": ("rot", (8, 0, 0)), "head": ("rot", (10, 0, 0)),
    "upperarm_l": ("dir", (0.22, -0.2, -1)), "lowerarm_l": ("dir", (-0.05, -0.6, -0.8)),
    "upperarm_r": ("dir", (-0.22, -0.2, -1)), "lowerarm_r": ("dir", (0.05, -0.6, -0.8)),
}


# ============================================================================ stand-in street corner
def _wet_tiles(name, color="#4a4844", size=0.3, wet=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.5
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = size
    br.inputs["Row Height"].default_value = size * 0.5; br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Color1"].default_value = C.srgb(color); br.inputs["Color2"].default_value = tuple(x * 0.82 for x in C.srgb(color)[:3]) + (1,)
    br.inputs["Mortar"].default_value = C.srgb("#151413")
    nt.links.new(geo.outputs["Position"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.9; nz.inputs["Detail"].default_value = 5
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.45; rr.inputs["From Max"].default_value = 0.6
    rr.inputs["To Min"].default_value = 0.03; rr.inputs["To Max"].default_value = 0.45 - 0.2 * wet
    nt.links.new(nz.outputs["Fac"], rr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    gr = nt.nodes.new("ShaderNodeMath"); gr.operation = "MULTIPLY"; gr.inputs[1].default_value = 0.8
    nt.links.new(br.outputs["Fac"], gr.inputs[0])
    nt.links.new(rr.outputs[0], mx.inputs[0]); nt.links.new(gr.outputs[0], mx.inputs[1])
    nt.links.new(mx.outputs[0], b.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; bump.invert = True
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def standin_corner(S, state="night", rain=True, crowd_ring=0):
    """A block-out of Uncle Hai's corner (until street.py has it): the end of the arcade (pillars along y = 0,
    walkway toward +Y, shutters at y = 3.5) at x = 0, a small plaza beyond it (+X) at sidewalk level z = 0.15,
    one streetlamp, a shuttered shop under an illegible neon sign on the corner building's side wall, buildings
    across the side street and the main street, wet ground, rain in the lamp's cone.
    She arrives running +X under the arcade; the collision is at the plaza edge. Anchors:
      ground_z, lamp (lamp head), lamp_target, hai (his standing spot, he faces -X), her (her kneeling spot,
      she faces +X), puddle (puddle centre), back_dir (unit vector back down the arcade = -X), arcade_mid."""
    night = state == "night"
    col = K.collection("hk_corner")
    G = 0.15
    def box(n, x0, x1, y0, y1, z0, z1, m):
        return K.box(n, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, col)
    plaster = K.plaster("HKC_plaster", "#8d877b", "#4c4840", scale=1.2, rough=0.85, grime=0.45)
    plaster2 = K.plaster("HKC_plaster2", "#6f7a76", "#3c4241", scale=1.2, rough=0.85, grime=0.45)
    tile_wall = K.tiles("HKC_tilewall", "#b8b2a2", grout="#3a3833", scale=(30, 30), rough=0.4)
    dark = C.mat("HKC_dark", "#0b0c0e", 0.8)
    shutter = K.plaster("HKC_shutter", "#6a706e", "#353a39", scale=6, rough=0.55, grime=0.5)
    floor = _wet_tiles("HKC_floor", "#55524c", 0.3, 0.9 if night else 0.6)
    asphalt = K.wet_ground("HKC_asphalt", "#16171a", scale=1.2, puddles=0.5 if night else 0.6)
    # ground: plaza + arcade floor at G, streets at 0
    box("HKC_plaza", -40, 9.0, -3.0, 4.0, -0.2, G, floor)
    box("HKC_street_main", -40, 60, -16, -3.0, -0.3, 0.0, asphalt)
    box("HKC_street_side", 9.0, 16.0, -3.0, 40, -0.3, 0.0, asphalt)
    box("HKC_curb1", -40, 9.0, -3.12, -3.0, 0.0, G, C.mat("HKC_curb", "#7c7a74", 0.6))
    box("HKC_curb2", 9.0, 9.12, -3.0, 40, 0.0, G, C.mat("HKC_curb", "#7c7a74", 0.6))
    # corner building (x < 0): arcade ground floor, upper floors
    box("HKC_arc_ceiling", -40, 0.0, 0.0, 3.5, 3.4, 3.6, plaster)
    box("HKC_upper", -40, 0.0, 0.0, 12.0, 3.6, 16.0, plaster)
    box("HKC_shopwall", -40, 0.0, 3.5, 12.0, G, 3.4, shutter)
    box("HKC_sidewall", -0.3, 0.0, 3.5, 12.0, G, 3.4, tile_wall)
    for i, x in enumerate((-16.3, -12.3, -8.3, -4.3, -0.3)):
        box(f"HKC_pillar{i}", x - 0.3, x + 0.3, 0.0, 0.6, G, 3.4, tile_wall)
    # upper floor windows (glowing / dark blocks), across the side street and the main street
    rnd = random.Random(19)
    for i in range(18):
        x = -rnd.uniform(1.0, 26.0); z = rnd.uniform(4.2, 15.0)
        lit = night and rnd.random() < 0.55
        c = rnd.choice(["#ffd59a", "#bcd6ff", "#9fe8ff"]) if lit else "#16181b"
        K.box(f"HKC_win{i}", (rnd.uniform(0.9, 1.4), 0.06, rnd.uniform(0.9, 1.2)), (x, -0.03, z),
              C.emissive(f"HKC_winm{i}", c, rnd.uniform(1.2, 3.0)) if lit else C.mat(f"HKC_winm{i}", c, 0.2), col)
    box("HKC_across_side", 16.0, 30.0, -3.0, 30.0, 0.0, 18.0, plaster2)
    box("HKC_across_main", -40, 60, -30, -16.0, 0.0, 20.0, plaster2)
    for i in range(30):
        lit = night and rnd.random() < 0.6
        c = rnd.choice(["#ffcf8e", "#b9d3ff", "#ff7fbf", "#6ff2e0"]) if lit else "#1a1c1f"
        if rnd.random() < 0.5:
            K.box(f"HKC_aw{i}", (0.06, rnd.uniform(0.7, 1.1), rnd.uniform(0.6, 0.9)), (15.97, rnd.uniform(-2, 24), rnd.uniform(3.5, 17)),
                  C.emissive(f"HKC_awm{i}", c, rnd.uniform(0.6, 1.6)) if lit else C.mat(f"HKC_awm{i}", c, 0.2), col)
        else:
            K.box(f"HKC_bw{i}", (rnd.uniform(0.7, 1.1), 0.06, rnd.uniform(0.6, 0.9)), (rnd.uniform(-30, 40), -15.97, rnd.uniform(3.5, 18)),
                  C.emissive(f"HKC_bwm{i}", c, rnd.uniform(0.6, 1.6)) if lit else C.mat(f"HKC_bwm{i}", c, 0.2), col)
    for i in range(6):
        K.box(f"HKC_shopx{i}", (0.06, 2.6, 2.2), (15.96, -1.0 + i * 3.2, 1.1),
              C.emissive(f"HKC_shopx_m{i}", rnd.choice(["#ffd7a0", "#cfe7ff", "#7ff0e0"]), rnd.uniform(0.4, 1.2)) if night and i % 2 == 0
              else shutter, col)
    # the shuttered shop on the corner building's side wall (faces +X) under an illegible buzzing neon sign
    K.box("HKC_cornershutter", (0.05, 2.6, 2.4), (0.03, 5.2, G + 1.2), shutter, col)
    neon_on = night
    K.box("HKC_neonbox", (0.12, 2.2, 0.55), (0.08, 5.2, 2.95), dark, col)
    K.box("HKC_neon1", (0.03, 1.6, 0.07), (0.15, 5.0, 3.05), C.emissive("HKC_neon_m", "#ff4fa0", 9.0 if neon_on else 0.0), col)
    K.box("HKC_neon2", (0.03, 0.5, 0.25), (0.15, 6.0, 2.92), C.emissive("HKC_neon_t", "#3ff0d8", 8.0 if neon_on else 0.0), col)
    # arcade blade signs + cold tubes under the arcade (the teal/magenta she ran through)
    for i, (x, c) in enumerate(((-6.3, "#3ff0d8"), (-10.3, "#ff4fa0"), (-14.3, "#9fd8ff"))):
        K.box(f"HKC_blade{i}", (0.6, 0.08, 1.4), (x, -0.05, 2.5), C.emissive(f"HKC_blade_m{i}", c, 5.0 if night else 0.3), col)
    lights = []
    if night:
        for i, x in enumerate((-2.3, -6.3, -10.3, -14.3)):
            K.box(f"HKC_tube{i}", (1.2, 0.05, 0.04), (x, 2.0, 3.37), C.emissive(f"HKC_tube_m{i}", "#d8fff2", 10.0), col)
            l = C.area_light(f"HKC_tubeL{i}", (x, 2.0, 3.3), (x, 2.0, 0.0), 40.0, "#cdf3ea", 1.2)
            l.data.volume_factor = 0.1
        tl = C.area_light("HKC_tealrim", (-1.6, 1.4, 3.0), (2.2, 0.5, 1.2), 170.0, "#47d8d0", 1.2)
        tl.data.volume_factor = 0.12
        # cold street light far down the side street + a magenta sign across: cool colour behind him
        far = C.area_light("HKC_farcool", (12.5, 6.0, 5.5), (6.0, 0.5, 0.5), 900.0, "#7fa8ff", 3.0)
        far.data.volume_factor = 0.25
        K.box("HKC_acrossneon", (0.08, 2.4, 0.6), (15.9, 2.0, 3.6), C.emissive("HKC_acrossneon_m", "#ff4fa0", 7.0), col)
        K.box("HKC_acrossneon2", (0.08, 0.9, 1.6), (15.9, -1.5, 3.2), C.emissive("HKC_acrossneon_m2", "#3ff0d8", 6.0), col)
        an = C.area_light("HKC_acrossneonL", (15.5, 2.0, 3.6), (8.0, 1.0, 0.0), 110.0, "#ff4fa0", 2.4)
        an.data.volume_factor = 0.2
        mg = C.area_light("HKC_magenta", (0.4, 5.0, 3.0), (2.0, 1.0, 0.8), 60.0, "#ff4fa0", 1.4)
        mg.data.volume_factor = 0.1
    # the streetlamp: pole, arm, sodium head
    lamp = Vector((3.55, 0.35, 4.1))
    pole_xy = Vector((3.98, -0.05))
    metal = C.mat("HKC_pole", "#2a2d2f", 0.45, 0.7)
    K.cyl("HKC_pole", 0.07, 4.5, (pole_xy.x, pole_xy.y, 2.25 + G), metal, col, verts=16)
    d = Vector((lamp.x - pole_xy.x, lamp.y - pole_xy.y, 0))
    K.cyl("HKC_arm", 0.03, d.length + 0.1, ((lamp.x + pole_xy.x) / 2, (lamp.y + pole_xy.y) / 2, lamp.z + 0.18), metal, col,
          rot=(0, math.radians(90), math.atan2(d.y, d.x)), verts=10)
    K.box("HKC_head", (0.5, 0.26, 0.12), (lamp.x, lamp.y, lamp.z + 0.1), metal, col, bevel=0.03)
    K.box("HKC_bulb", (0.38, 0.18, 0.02), (lamp.x, lamp.y, lamp.z + 0.035),
          C.emissive("HKC_bulb_m", "#ffb45a", 40.0 if night else 0.0) if night else C.mat("HKC_bulb_off", "#b9b2a4", 0.2), col)
    env = {"ground_z": G, "lamp": lamp, "hai": Vector((2.62, 0.5, G)), "her": Vector((1.45, 0.62, G)),
           "puddle": Vector((2.2, 0.16, G)), "back_dir": Vector((-1, 0, 0)), "arcade_mid": Vector((-6.0, 2.0, G)),
           "col": col}
    if night:
        C.world(S.sc, (0.006, 0.008, 0.014), 1.0)
        sp = C.spot_light("HKC_lampspot", lamp, (lamp.x - 1.0, lamp.y + 0.05, G), 620.0, "#ffa548", angle=74, blend=0.4, radius=0.15)
        sp.data.volume_factor = 1.0
        env["lampspot"] = sp
        hz = C.volume_haze(S.sc, density=0.012, color=(0.9, 0.92, 1.0), anisotropy=0.45, size=30, center=(2.0, 0.0, 3.0))
        hz.scale = (30, 30, 7)
        cone = C.volume_haze(S.sc, density=0.035, color=(1.0, 0.92, 0.82), anisotropy=0.55, size=5, center=(lamp.x, lamp.y + 0.2, 2.3))
        cone.name = "HKC_conehaze"; cone.scale = (4.0, 4.0, 4.6)
        sky = C.area_light("HKC_sky", (3.0, -6.0, 18.0), (2.0, 0.0, 0.0), 420.0, "#3d5788", 20.0)
        sky.data.volume_factor = 0.05
        cool = C.area_light("HKC_coolfill", (-2.5, -4.0, 2.5), (2.0, 0.6, 1.0), 60.0, "#5f8fb0", 3.0)
        cool.data.volume_factor = 0.0
        if rain:
            env["rain"] = _rain_box("HKC_rain", (-0.4, -4.0, G), (8.5, 4.0, 7.5), count=5000)
            env["rain_cone"] = _rain_box("HKC_rain_cone", (lamp.x - 1.2, lamp.y - 1.2, G), (lamp.x + 1.2, lamp.y + 1.4, lamp.z), count=1200,
                                        strength=0.6)
            env["drips"] = _rain_box("HKC_drips", (-16.6, -0.15, G), (0.0, 0.05, 3.4), count=260, strength=0.35, speed=6.5)
    else:
        C.world(S.sc, (0.25, 0.27, 0.3), 1.0)
        sun = C.area_light("HKC_daysky", (3.0, -8.0, 14.0), (2.0, 0.5, 0.0), 3500.0, "#dfe6ee", 16.0)
        sun.data.volume_factor = 0.3
        gold = C.area_light("HKC_daygold", (30.0, -20.0, 10.0), (2.0, 0.5, 1.0), 2500.0, "#ffd29a", 6.0)
        gold.data.volume_factor = 0.5
        hz = C.volume_haze(S.sc, density=0.008, color=(1.0, 0.95, 0.88), anisotropy=0.4, size=30, center=(2.0, 0.0, 3.0))
        hz.scale = (30, 30, 7)
    return env


def _rain_box(name, mn, mx, count=3000, strength=0.25, speed=8.5):
    """Seek-safe rain streaks (local implementation: kit.rain's Mesh Line socket was renamed in Blender 5.2)."""
    mn, mx = Vector(mn), Vector(mx)
    size = mx - mn
    me = bpy.data.meshes.new(name)
    o = bpy.data.objects.new(name, me)
    _col().objects.link(o)
    o.location = mn
    rnd = random.Random(hash(name) % 1000)
    bm = bmesh.new()
    for i in range(count):
        bm.verts.new((rnd.random() * size.x, rnd.random() * size.y, rnd.random() * size.z))
    bm.to_mesh(me); bm.free()
    mod = o.modifiers.new("Rain", "NODES")
    ng = bpy.data.node_groups.new(name + "_GN", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    pos = N.new("GeometryNodeInputPosition")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(pos.outputs[0], sep.inputs[0])
    sf = N.new("GeometryNodeInputSceneTime")
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = speed
    L.new(sf.outputs["Seconds"], mul.inputs[0])
    sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    L.new(sep.outputs["Z"], sub.inputs[0]); L.new(mul.outputs[0], sub.inputs[1])
    md = N.new("ShaderNodeMath"); md.operation = "FLOORED_MODULO"; md.inputs[1].default_value = size.z
    L.new(sub.outputs[0], md.inputs[0])
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(sep.outputs["X"], comb.inputs["X"]); L.new(sep.outputs["Y"], comb.inputs["Y"]); L.new(md.outputs[0], comb.inputs["Z"])
    setp = N.new("GeometryNodeSetPosition")
    L.new(gi.outputs[0], setp.inputs["Geometry"]); L.new(comb.outputs[0], setp.inputs["Position"])
    line = N.new("GeometryNodeMeshLine"); line.mode = "END_POINTS"
    line.inputs["Count"].default_value = 2
    (line.inputs.get("End Location") or line.inputs.get("Offset")).default_value = (0.02, 0, 0.3)
    m2c = N.new("GeometryNodeMeshToCurve"); L.new(line.outputs[0], m2c.inputs[0])
    prof = N.new("GeometryNodeCurvePrimitiveCircle"); prof.inputs["Resolution"].default_value = 4
    prof.inputs["Radius"].default_value = 0.0008
    c2m = N.new("GeometryNodeCurveToMesh"); L.new(m2c.outputs[0], c2m.inputs["Curve"]); L.new(prof.outputs["Curve"], c2m.inputs["Profile Curve"])
    pts = N.new("GeometryNodeMeshToPoints"); L.new(setp.outputs[0], pts.inputs[0])
    inst = N.new("GeometryNodeInstanceOnPoints")
    L.new(pts.outputs[0], inst.inputs["Points"]); L.new(c2m.outputs[0], inst.inputs["Instance"])
    sm = N.new("GeometryNodeSetMaterial")
    rm = bpy.data.materials.new(name + "_mat"); rm.use_nodes = True
    rb = rm.node_tree.nodes["Principled BSDF"]
    rb.inputs["Base Color"].default_value = C.srgb("#d0d8e6")
    rb.inputs["Emission Color"].default_value = C.srgb("#d0d8e6"); rb.inputs["Emission Strength"].default_value = strength
    rb.inputs["Alpha"].default_value = 0.25
    rm.surface_render_method = "BLENDED"
    sm.inputs["Material"].default_value = rm
    real = N.new("GeometryNodeRealizeInstances")
    L.new(inst.outputs[0], real.inputs[0]); L.new(real.outputs[0], sm.inputs["Geometry"]); L.new(sm.outputs[0], go.inputs[0])
    mod.node_group = ng
    o.visible_shadow = False
    return o


def corner_env(S, state="night", rain=True, standin=False, fill_scale=1.0):
    """Uncle Hai's corner: street.build_corner (the street builder's set) when available, else the stand-in.
    Returns the set's env plus these kit anchors (world): ground_z, lamp (lamp head), hai (his spot after the
    stagger) + hai_rot, her (her kneeling spot) + her_rot, her_stand, puddle, recorder_land, stool, back_dir
    (unit vector back down the arcade), and 'street' (the street module or None).
    fill_scale scales the street's big city fills (CityGlow, RoofRim) (1.0 = as the street builder set it; lower
    it only if a close angle reads too grey)."""
    if not standin:
        try:
            import street
            if hasattr(street, "build_corner"):
                env = street.build_corner(S, state=state, rain=rain, fill_scale=fill_scale)
                c = env["corner"]
                env.update({"ground_z": street.ARC_Z, "lamp": c["lamp_head"].copy(), "hai": c["hai_after"].copy(),
                            "hai_rot": c["hai_after_rot"], "her": c["kneel"].copy(), "her_rot": c["kneel_rot"],
                            "her_stand": c["her_stand"].copy(), "puddle": c["puddle"].copy(),
                            "recorder_land": c["recorder_land"].copy(), "stool": c["stool"].copy(),
                            "back_dir": Vector((-1, 0, 0)), "street": street, "has_puddles": True})
                return env
        except Exception as e:
            import traceback; traceback.print_exc()
            print("corner_env: street.build_corner failed, using the stand-in:", e)
    env = standin_corner(S, state=state, rain=rain)
    env.update({"hai_rot": -90.0, "her_rot": 90.0, "her_stand": env["her"].copy(), "recorder_land": None,
                "stool": env["hai"] + Vector((0.55, 0.55, 0)), "street": None, "has_puddles": False})
    return env


def corner_after_collision(env, postcard=True, card_in_puddle=True, card_offset=(0.0, 0.0)):
    """His things after the collision (N05-N10): stool on its side, the case tipped with the lid flopped open
    (pale rectangle where the card was), the recorder on its side on the pavement (light dead), the postcard
    face-up in the puddle. Uses the corner anchors (stool, recorder_land, puddle). Returns dict stool, case, rec,
    card, puddle (None when the set already has its puddles)."""
    G = env["ground_z"]
    hai = env["hai"]
    st0 = env.get("stool") or (hai + Vector((0.55, 0.55, 0)))
    out = {}
    st = build_stool("STOOL", (st0.x + 0.3, st0.y + 0.35), 0.44)
    st.location.z = G + 0.17
    st.rotation_euler = (math.radians(88), 0, math.radians(30))
    out["stool"] = st
    case = build_case("CASE", (st0.x - 0.15, st0.y + 0.62), 160.0, lid_deg=150.0, postcard=False, pale=True, recorder=False)
    case["root"].location.z = G + 0.02
    case["root"].rotation_euler = (math.radians(-8), math.radians(4), math.radians(160))
    out["case"] = case
    rec = build_recorder("REC")
    p = env.get("recorder_land") or Vector((hai.x - 0.42, hai.y + 0.36, G))
    rec["root"].location = (p.x, p.y, G + 0.07)
    rec["root"].rotation_euler = (math.radians(-90), 0, math.radians(-25))   # on its back edge, buttons up-ish
    out["rec"] = rec
    out["puddle"] = None if env.get("has_puddles") else build_puddle("PUDDLE", env["puddle"], 0.42, 0.3, seed=5)
    if postcard:
        card = build_postcard("POSTCARD", wet=True, beads=7)
        pc = env["puddle"]
        card.location = (pc.x - 0.02 + card_offset[0], pc.y + 0.02 + card_offset[1], G + 0.004)
        card.rotation_euler = (0, 0, math.radians(-12))
        out["card"] = card
    return out



def darken_crowd(objs=None, color="#070708"):
    """Silhouettes only: give crowd bodies one dark matte material (umbrellas untouched). objs default: every
    object whose name starts with Listener_/StepIn_/LISTEN."""
    m = bpy.data.materials.get("HK_crowd_dark") or C.mat("HK_crowd_dark", color, 0.85, spec=0.2)
    if objs is None:
        objs = [o for o in bpy.data.objects if o.name.startswith(("Listener_", "StepIn_", "LISTEN")) and o.type == "MESH"
                and "umb" not in o.name.lower()]
    for o in objs:
        if o.type != "MESH" or "umb" in o.name.lower():
            continue
        me = o.data.copy() if o.data.users > 1 else o.data
        o.data = me
        for i in range(len(me.materials)):
            me.materials[i] = m
    return objs


def trim_shadows(center, radius=22.0, keep=()):
    """EEVEE's shadow tile pool overflows with the whole street lit ("Shadow buffer full" -> random missing
    shadows). Turning far lights' shadows off is NOT safe (they shine through the buildings), so lights farther
    than `radius` from `center` are switched off entirely (their emissive fixtures still glow); the big city fills
    (size > 8 m) and names in `keep` stay. Also enlarges the shadow pool. Returns the number switched off."""
    sc = bpy.context.scene
    ee = sc.eevee
    if hasattr(ee, "shadow_pool_size"):
        items = [i.identifier for i in ee.bl_rna.properties["shadow_pool_size"].enum_items]
        ee.shadow_pool_size = "1024" if "1024" in items else items[-1]
    bpy.context.view_layer.update()          # lights created this build still sit at the origin until updated
    c = Vector(center)
    n = 0
    for o in bpy.data.objects:
        if o.type != "LIGHT" or o.name in keep or o.data.type == "SUN":
            continue
        if getattr(o.data, "size", 0) > 8.0:
            continue
        if (o.matrix_world.translation - c).length > radius:
            o.hide_render = True
            n += 1
    return n
