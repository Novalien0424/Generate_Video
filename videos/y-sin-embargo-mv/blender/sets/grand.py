"""The international stage: a grand Buenos Aires opera-house theatre (Teatro Colón-like, unnamed) and its wing.

STAGE CONVENTION (shared with the livehouse, see lib/rhymes.py): centre mark at (0, 0, STAGE_Z); house -Y;
upstage +Y; her entrance wing at -X. Returns anchors and the light rig so shots can key the light snap
at 152.14 s and the dimming in the coda.
"""
import bpy, bmesh, math, random
from mathutils import Vector
import common as C, kit as K, crowd

STAGE_Z = 1.1
HOUSE_C = Vector((0.0, -13.0, 0.0))   # centre of the horseshoe
TIER_R = 11.5                          # radius of the balcony fronts
TIERS = 6
TIER_Z0, TIER_DZ = 3.4, 2.55
ARC = (-200.0, 20.0)                   # degrees; the open end of the horseshoe faces the stage (+Y)
WING_POS = Vector((-8.1, 1.45, STAGE_Z))   # her FEET in the wing: upstage of leg 1, in the gap to leg 2   # offstage, upstage of the first leg: she enters through the gap


def _arc_pts(r, a0, a1, n, z=0.0, c=HOUSE_C):
    return [Vector((c.x + r * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))),
                    c.y + r * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1))), z)) for i in range(n)]


def _ribbon(name, pts_lo, pts_hi, material, col, close=False):
    """Quad strip between two polylines (same count)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    lo = [bm.verts.new(p) for p in pts_lo]
    hi = [bm.verts.new(p) for p in pts_hi]
    for i in range(len(lo) - 1):
        bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def _curved_wall(name, r, a0, a1, z0, z1, thick, material, col, n=120):
    """A curved wall segment of the horseshoe (solidified ribbon)."""
    o = _ribbon(name, _arc_pts(r, a0, a1, n, z0), _arc_pts(r, a0, a1, n, z1), material, col)
    s = o.modifiers.new("Solid", "SOLIDIFY"); s.thickness = thick; s.offset = 0
    return o


def _curtain(name, width, height, loc, material, col, folds=26, depth=0.16, rot_z=0.0, gather=0.0):
    """Velvet curtain: a grid with sine folds; gather>0 bunches folds toward x=0 edge (tied back)."""
    nx, nz = folds * 8, 24
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    grid = []
    for j in range(nz + 1):
        z = height * j / nz
        row = []
        for i in range(nx + 1):
            u = i / nx
            x = width * (u ** (1.0 + gather * (1 - z / height) * 0)) - width / 2
            amp = depth * (0.6 + 0.4 * math.sin(u * 7.3 + 1.1))
            y = amp * math.sin(2 * math.pi * folds * u)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.location = loc
    o.rotation_euler = (0, 0, rot_z)
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def _seat_mesh(col, mat):
    seat = K.box("seat_src", (0.5, 0.48, 0.12), (0, 0, 0.42), mat, col, bevel=0.03)
    back = K.box("seat_back", (0.5, 0.1, 0.55), (0, 0.24, 0.7), mat, col, bevel=0.03)
    s = K.join([seat, back], "seat_src")
    s.location = (0, 0, -100)
    return s


def _decimated(src, ratio, name, col):
    o = src.copy()
    o.data = src.data.copy()
    o.name = name
    col.objects.link(o)
    m = o.modifiers.new("Dec", "DECIMATE"); m.ratio = ratio
    bpy.context.view_layer.objects.active = o
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = me
    o.location = (0, 0, -100)
    o.hide_render = True
    o.hide_viewport = True
    return o


def build(S, house_lit=0.35, with_house=True, with_orchestra=True, seed=11):
    rnd = random.Random(seed)
    sc = S.sc
    col = K.collection("grand")
    C.world(sc, (0.002, 0.002, 0.003), 1.0)

    # ---------------------------------------------------------------- materials
    m_stage = C.mat("g_stage", "#0b0909", 0.16, spec=0.6)          # black painted stage, glossy (reflects the gold)
    m_riser = C.mat("g_riser_m", "#120c0a", 0.35)
    m_gold = K.gold("g_gold", 0.3)
    m_gold_dim = K.gold("g_gold_dim", 0.45)
    m_red = K.velvet("g_red_velvet", "#5c0710", 1.0)
    m_red_deep = K.velvet("g_red_deep", "#3a040a", 0.8)
    m_black = C.mat("g_black", "#020202", 1.0, spec=0.02)          # black masking velvet: absorbs light
    m_wall = K.plaster("g_wall", "#4a0d12", "#2a060a", 1.0, 0.8)
    m_box_glow = C.mat("g_box_glow", "#3a0a0c", 0.8, emission="#c8582a", strength=0.55)   # lit box interiors
    m_cream = K.plaster("g_cream", "#d8c7a4", "#9c8a68", 1.5, 0.7)
    m_seat = K.velvet("g_seat", "#4a060c", 0.7)

    # ---------------------------------------------------------------- stage
    K.box("g_stage_floor", (24, 14, 0.2), (0, 3.5, STAGE_Z - 0.1), m_stage, col)
    # curved apron edge (front lip) + its gold trim and footlight glow strip
    pts = [Vector((x, -2.6 + 0.05 * x * x / 7, STAGE_Z)) for x in [i * 0.25 - 7 for i in range(57)]]
    apr = _ribbon("g_apron_face", [p - Vector((0, 0, STAGE_Z)) for p in pts], pts, m_red_deep, col)
    me = bpy.data.meshes.new("g_apron_top"); bm = bmesh.new()
    a = [bm.verts.new(p) for p in pts]; b = [bm.verts.new((p.x, -0.9, STAGE_Z)) for p in pts]
    for i in range(len(a) - 1):
        bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bm.to_mesh(me); bm.free()
    at = bpy.data.objects.new("g_apron_top", me); col.objects.link(at); at.data.materials.append(m_stage)
    _ribbon("g_apron_trim", [p + Vector((0, -0.01, -0.12)) for p in pts], [p + Vector((0, -0.01, 0.0)) for p in pts], m_gold, col)

    # ---------------------------------------------------------------- proscenium arch
    pw, ph = 15.0, 10.5
    K.box("g_pros_L", (2.5, 1.2, ph + 3), (-pw / 2 - 1.25, -1.0, STAGE_Z + (ph + 3) / 2 - 1.1), m_wall, col)
    K.box("g_pros_R", (2.5, 1.2, ph + 3), (pw / 2 + 1.25, -1.0, STAGE_Z + (ph + 3) / 2 - 1.1), m_wall, col)
    K.box("g_pros_T", (pw + 5, 1.2, 4.0), (0, -1.0, STAGE_Z + ph + 2.0), m_wall, col)
    for i, (w, z) in enumerate(((0.35, 0.0), (0.18, 0.5))):
        K.box(f"g_frame_L{i}", (w, 0.3, ph), (-pw / 2 - w / 2 - z, -1.65, STAGE_Z + ph / 2), m_gold, col, bevel=0.03)
        K.box(f"g_frame_R{i}", (w, 0.3, ph), (pw / 2 + w / 2 + z, -1.65, STAGE_Z + ph / 2), m_gold, col, bevel=0.03)
        K.box(f"g_frame_T{i}", (pw + 2 * z + 2 * w, 0.3, w), (0, -1.65, STAGE_Z + ph + w / 2 + z), m_gold, col, bevel=0.03)
    # cartouche at the top centre
    K.sphere("g_cartouche", 0.7, (0, -1.75, STAGE_Z + ph + 1.3), m_gold, col)
    # main red curtain, open and gathered at both sides, with a swagged valance
    for side in (-1, 1):
        _curtain(f"g_main_{side}", 2.2, ph, (side * (pw / 2 - 1.0), -0.6, STAGE_Z), m_red, col, folds=16, depth=0.22)
    val = _curtain("g_valance", pw + 1, 1.6, (0, -0.65, STAGE_Z + ph - 1.6), m_red, col, folds=40, depth=0.12)
    K.box("g_valance_fringe", (pw + 1, 0.08, 0.12), (0, -0.75, STAGE_Z + ph - 1.62), m_gold, col)

    # ---------------------------------------------------------------- masking legs (her wing is behind the -X leg)
    for side in (-1, 1):
        for k, (x, y) in enumerate(((7.0, 0.6), (7.2, 2.8), (7.4, 5.0))):
            K.box(f"g_leg_{side}_{k}", (1.4, 0.06, ph), (side * (x + 0.7), y, STAGE_Z + ph / 2), m_black, col)
        K.box(f"g_border_{side}", (pw, 0.06, 1.8), (0, 1.5 + side * 1.6, STAGE_Z + ph - 0.9), m_black, col)
    # offstage wing floor/backstage wall (dark)
    K.box("g_wing_wall", (0.2, 10, 8), (-11.8, 2.0, STAGE_Z + 4), C.mat("g_wing_wall_m", "#0b0b0d", 0.9), col)
    K.box("g_road_case", (1.2, 0.6, 0.9), (-9.2, 3.4, STAGE_Z + 0.45), C.mat("g_case", "#121214", 0.5), col, bevel=0.02)

    # ---------------------------------------------------------------- upstage: red traveller curtain + orchestra riser
    _curtain("g_upstage_curtain", 18, ph + 1, (0, 8.6, STAGE_Z), m_red_deep, col, folds=40, depth=0.2)
    K.box("g_riser", (11, 3.0, 0.4), (0, 5.2, STAGE_Z + 0.2), m_riser, col)
    anchors = {"mark": Vector((0, 0, STAGE_Z)), "wing": WING_POS.copy(), "stage_z": STAGE_Z,
               "house_c": HOUSE_C.copy()}

    pool = crowd.append()
    if with_orchestra:
        m_inst = C.mat("g_instr", "#1b120c", 0.35)
        m_player = C.mat("g_player", "#050505", 0.9, spec=0.08)
        m_instr_black = C.mat("g_instr_k", "#060606", 0.25)
        # grand piano at stage right (+X), bandoneóns centre, strings left, bass at the back
        K.box("g_piano", (1.5, 2.3, 0.3), (3.8, 5.3, STAGE_Z + 1.05), m_instr_black, col, bevel=0.05)
        lid = K.box("g_piano_lid", (1.45, 2.2, 0.03), (3.45, 5.3, STAGE_Z + 1.65), m_instr_black, col, rot=(0, math.radians(-38), 0))
        for k in range(3):
            K.cyl(f"g_piano_leg{k}", 0.06, 0.7, (3.3 + (k % 2) * 1.0, 4.4 + (k // 2) * 1.8, STAGE_Z + 0.75), m_instr_black, col)
        players = [((-2.4, 5.0), 0), ((-1.2, 5.3), 1), ((0.0, 5.0), 3), ((1.2, 5.3), 2), ((2.3, 4.6), 1),
                   ((-3.8, 4.7), 0), ((-4.8, 5.4), 3)]
        for i, ((x, y), v) in enumerate(players):
            pl = crowd.place(pool[f"crowd_sit_{v}"], f"g_player{i}", (x, y, STAGE_Z + 0.4), rnd.uniform(-10, 10) - x * 3, 1.0, col)
            for sl in pl.material_slots:      # backlit silhouettes: near-black, the cyan rim does the drawing
                sl.link = "OBJECT"
                sl.material = m_player
            K.box(f"g_chair{i}", (0.44, 0.42, 0.05), (x, y + 0.16, STAGE_Z + 0.4 + 0.44), m_instr_black, col)
            K.box(f"g_chairback{i}", (0.42, 0.04, 0.45), (x, y + 0.36, STAGE_Z + 0.4 + 0.7), m_instr_black, col)
            if i < 4:  # bandoneóns on knees
                K.box(f"g_band{i}", (0.42, 0.22, 0.24), (x, y - 0.32, STAGE_Z + 0.4 + 0.6), m_instr_black, col, bevel=0.01)
            elif i == 4:  # double bass standing beside the player
                K.box(f"g_bass", (0.6, 0.25, 1.15), (x + 0.45, y - 0.25, STAGE_Z + 0.4 + 0.75), m_inst, col, bevel=0.12)
            else:  # violins on the shoulder
                K.box(f"g_vln{i}", (0.2, 0.36, 0.06), (x + 0.15, y - 0.22, STAGE_Z + 0.4 + 1.05), m_inst, col,
                      rot=(math.radians(30), 0, math.radians(-30)), bevel=0.02)
        for i, (x, y) in enumerate(((-3.0, 6.3), (-0.6, 6.4), (1.8, 6.3))):
            K.cyl(f"g_mstand{i}", 0.015, 1.1, (x, y - 0.9, STAGE_Z + 0.95), C.mat("g_ms", "#0a0a0a", 0.5), col)

    # ---------------------------------------------------------------- the house
    if with_house:
        hc = HOUSE_C
        # stalls floor (raked a little)
        floor = K.box("g_stalls", (30, 26, 0.2), (0, -14.0, -0.1), C.mat("g_carpet", "#2a0608", 0.9), col)
        # back + side walls: tall curved wall behind the tiers
        _curved_wall("g_house_wall", TIER_R + 3.8, ARC[0], ARC[1], 0, TIER_Z0, 0.3, m_wall, col)
        _curved_wall("g_house_wall_tiers", TIER_R + 3.8, ARC[0], ARC[1], TIER_Z0, TIER_Z0 + TIERS * TIER_DZ + 3, 0.3, m_box_glow, col)
        # dome ceiling with gold ribs
        bpy.ops.mesh.primitive_uv_sphere_add(radius=TIER_R + 3.8, location=(hc.x, hc.y, TIER_Z0 + TIERS * TIER_DZ + 1.5),
                                             segments=48, ring_count=24)
        dome = bpy.context.active_object; dome.name = "g_dome"; dome.scale = (1, 1, 0.35)
        # keep only the upper half: the lower half of the ellipsoid used to enclose the top tiers and block views
        import bmesh as _bm
        _b = _bm.new(); _b.from_mesh(dome.data)
        _bm.ops.delete(_b, geom=[v for v in _b.verts if v.co.z < -0.02], context="VERTS")
        _b.to_mesh(dome.data); _b.free()
        dome.data.materials.append(K.plaster("g_dome_m", "#3b1b12", "#1a0b07", 0.5, 0.8))
        for c_ in dome.users_collection: c_.objects.unlink(dome)
        col.objects.link(dome)
        for k in range(16):
            ang = k * math.pi / 8
            rib = K.box(f"g_rib{k}", (0.12, TIER_R + 3.6, 0.12),
                        (hc.x + math.cos(ang) * (TIER_R + 3.6) / 2, hc.y + math.sin(ang) * (TIER_R + 3.6) / 2,
                         TIER_Z0 + TIERS * TIER_DZ + 3.6), m_gold_dim, col, rot=(0, 0, ang - math.pi / 2))
        # chandelier: rings of small warm lights
        cz = TIER_Z0 + TIERS * TIER_DZ + 1.0
        m_bulb = C.emissive("g_bulb", "#ffd9a0", 9.0)
        for ring, (r, n, dz) in enumerate(((2.4, 36, 0.0), (1.8, 28, -0.6), (1.1, 18, -1.2), (0.5, 8, -1.8))):
            for k in range(n):
                a = 2 * math.pi * k / n
                K.sphere(f"g_ch{ring}_{k}", 0.07, (hc.x + r * math.cos(a), hc.y + r * math.sin(a), cz + dz), m_bulb, col, seg=8)
            K.cyl(f"g_ch_ring{ring}", r, 0.05, (hc.x, hc.y, cz + dz - 0.05), m_gold, col, verts=48)
        chl = C.point_light("g_chandelier", (hc.x, hc.y, cz - 1.0), 2500 * house_lit, "#ffcf8a", 1.2)
        # tiers
        seat = _seat_mesh(col, m_seat)
        far = {k: _decimated(pool[f"crowd_sit_{k}"], 0.12, f"g_far_sit_{k}", col) for k in range(4)}
        m_lamp = C.emissive("g_lamp", "#ffcf8e", 14.0)
        for t in range(TIERS):
            z = TIER_Z0 + t * TIER_DZ
            r = TIER_R + 0.15 * t
            # parapet: cream with gold rail + gold relief band
            _curved_wall(f"g_parapet{t}", r, ARC[0], ARC[1], z, z + 0.95, 0.16, m_cream, col)
            _curved_wall(f"g_rail{t}", r - 0.05, ARC[0], ARC[1], z + 0.92, z + 1.02, 0.22, m_gold, col)
            _curved_wall(f"g_relief{t}", r - 0.1, ARC[0], ARC[1], z + 0.25, z + 0.6, 0.04, m_gold_dim, col)
            # slab under the tier
            sl = _ribbon(f"g_slab{t}", _arc_pts(r, ARC[0], ARC[1], 120, z), _arc_pts(r + 3.6, ARC[0], ARC[1], 120, z), m_red_deep, col)
            # box partitions + lamps + audience
            n_boxes = 34
            for k in range(n_boxes):
                ang = ARC[0] + (ARC[1] - ARC[0]) * (k + 0.5) / n_boxes
                a = math.radians(ang)
                p = Vector((hc.x + (r + 0.05) * math.cos(a), hc.y + (r + 0.05) * math.sin(a), z + 1.15))
                K.sphere(f"g_lamp{t}_{k}", 0.05, p, m_lamp, col, seg=8)
                for row, dr in enumerate((0.8, 1.8)):
                    if rnd.random() < 0.12:
                        continue
                    q = Vector((hc.x + (r + dr) * math.cos(a + rnd.uniform(-0.02, 0.02)),
                                hc.y + (r + dr) * math.sin(a + rnd.uniform(-0.02, 0.02)), z + 0.12 * row))
                    face = math.degrees(math.atan2(0 - q.y, 0 - q.x)) + 90  # face the stage centre
                    crowd.place(far[rnd.randrange(4)], f"g_aud{t}_{k}_{row}", (q.x, q.y, q.z + 0.35 * row), face, rnd.uniform(0.95, 1.05), col)
        # stalls: arcs of seats with audience
        for rr in range(14):
            rad = 4.0 + rr * 0.95
            n = int(10 + rr * 2.2)
            for k in range(n):
                ang = -90 + (k - (n - 1) / 2) * (110 / max(n - 1, 1))
                a = math.radians(ang)
                q = Vector((0 + rad * math.cos(a) * 1.25, -3.6 + rad * math.sin(a), 0.0))
                if abs(q.x) > 12.5:
                    continue
                face = math.degrees(math.atan2(0 - q.y, 0 - q.x)) + 90
                K.instance(seat, f"g_seat{rr}_{k}", (q.x, q.y, 0.0), (0, 0, math.radians(face)), 1.0, col)
                if rnd.random() < 0.93:
                    src = pool[f"crowd_sit_{rnd.randrange(4)}"] if rr < 5 else far[rnd.randrange(4)]
                    crowd.place(src, f"g_st{rr}_{k}", (q.x, q.y, 0.0), face, rnd.uniform(0.95, 1.05), col)
        anchors["chandelier_light"] = chl

    # ---------------------------------------------------------------- light rig (keyable)
    rig = {}
    # FOH gold wash: from the first balcony rail toward the stage
    for i, x in enumerate((-6.0, -2.0, 2.0, 6.0)):
        rig[f"wash{i}"] = C.spot_light(f"g_wash{i}", (x, -12.0, 9.5), (x * 0.3, 0.8, STAGE_Z + 0.8), 9000, "#ffc472", 34, 0.5, 0.25)
    # her follow spot (warm, narrow, from the back of the house)
    rig["follow"] = C.spot_light("g_follow", (0.0, -22.0, 13.0), (0, 0, STAGE_Z + 1.2), 60000, "#ffd9a6", 6.5, 0.35, 0.05)
    # cyan backlights from upstage high: beams raking toward the house
    for i, x in enumerate((-4.5, -1.5, 1.5, 4.5)):
        rig[f"back{i}"] = C.spot_light(f"g_back{i}", (x, 7.5, STAGE_Z + 10.0), (x * 0.35, -0.5, STAGE_Z), 14000, "#59c8ff", 20, 0.3, 0.1)
    # red curtain rims + orchestra glow
    rig["curtain_rim_l"] = C.spot_light("g_cur_l", (-8.0, -0.3, STAGE_Z + 9), (-6.5, -0.5, STAGE_Z + 3), 3000, "#ff5a3c", 25, 0.6)
    rig["curtain_rim_r"] = C.spot_light("g_cur_r", (8.0, -0.3, STAGE_Z + 9), (6.5, -0.5, STAGE_Z + 3), 3000, "#ff5a3c", 25, 0.6)
    rig["upstage_glow"] = C.area_light("g_up_glow", (0, 7.6, STAGE_Z + 7), (0, 8.6, STAGE_Z + 2), 1500, "#ff4a30", 12, size_y=3)
    rig["orch_stand"] = C.area_light("g_orch", (0, 4.4, STAGE_Z + 2.4), (0, 5.4, STAGE_Z + 0.8), 300, "#ffcc88", 6, size_y=1)
    # house: warm spill so the tiers read
    rig["house_fill"] = C.area_light("g_house_fill", (0, -2.0, 7.0), (0, -16, 4.0), 2600 * house_lit, "#ffb070", 14, size_y=5)
    # front-of-house lights should not fog the house: only backlights and the follow spot make beams
    for name, ob in rig.items():
        if hasattr(ob.data, "volume_factor"):
            ob.data.volume_factor = 1.0 if name.startswith("back") else 0.35 if name == "follow" else 0.08
    # haze over stage and house
    hz = C.volume_haze(sc, density=0.009, color=(1.0, 0.97, 0.92), anisotropy=0.6, size=1, center=(0, 3.0, STAGE_Z + 6))
    hz.scale = (20, 13, 12)
    hz2 = C.volume_haze(sc, density=0.0006, color=(1.0, 0.95, 0.88), anisotropy=0.5, size=1, center=(0, -14, 9))
    hz2.scale = (34, 28, 20); hz2.name = "HazeHouse"
    anchors["rig"] = rig
    return anchors


def lights_level(rig, frame, level=1.0, keys=("wash", "follow", "back", "curtain", "upstage", "orch", "house"), base=None,
                 interp="CONSTANT"):
    """Key every rig light's energy at frame to level * its built energy (stored on first call)."""
    for name, ob in rig.items():
        if not any(name.startswith(k) for k in keys):
            continue
        L = ob.data
        if "base_energy" not in L:
            L["base_energy"] = L.energy
        L.energy = L["base_energy"] * level
        L.keyframe_insert("energy", frame=frame)
        if L.animation_data and L.animation_data.action:
            import anim as A
            for fc in A._fcurves(L.animation_data.action):
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - frame) < 0.01:
                        kp.interpolation = interp
