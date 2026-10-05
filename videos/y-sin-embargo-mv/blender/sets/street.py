"""STREET set: an old 1970s Taipei block (five-storey tiled walk-ups), its covered arcade (騎樓), rooftops,
the city behind, and the livehouse's basement stair. Shots: S01, S06, S19, S50.

World layout (metres). The street is toward -Y, the facades face -Y and stand on y = 0.
  * Arcade: pillars on the street line (y 0..0.6) every 4 m, walkway y 0.6..3.5, shop shutters at y = 3.5,
    arcade floor top z = 0.15, arcade ceiling z = 3.4.
  * Floors: 2F starts at z = 3.6, floor-to-floor 3.0 m (4F = 9.6, roof of the main block = 15.6).
  * Main block (the Lins'): x -6..6, bays centred at x = -4, 0, 4. HER WINDOW is 4F, bay x = 0:
    aluminium sliding window 1.2 w x 1.1 h, sill z = 10.5, glass plane y = 0.10, white iron grille
    15 cm outside the glass (front plane y = -0.05): vertical bars every 12 cm + one band of curls
    whose centre sits at 0.78 of the window height (above a standing adult's head).
  * Livehouse basement stair: in the arcade of the right-hand block (x 14..26), a floor opening along the
    shop wall (x 19.4..22.6, y 2.25..3.45) with a low tiled wall on its street side; steps go DOWN toward +X.

build(S, state="night"|"morning", ...) returns a dict of named anchors (Vectors).
Everything is deterministic (seeded) and seek-safe.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
import common as C
import kit as K

FLOOR0 = 3.6          # 2F floor level
FH = 3.0              # floor to floor
ARC_Z = 0.15          # arcade floor top
ARC_CEIL = 3.4
ARC_D = 3.5           # arcade depth (shutters at y = ARC_D)
HER = dict(x=0.0, floor=4, w=1.2, h=1.1, sill=0.85, w1x=2.81)
# The Lin flat (matches sets/apartment.py): apartment x maps to street x as  x_street = LIN_C - x_apt,
# y_street = 5.4 - y_apt (their street is +Y, ours is -Y). Desk window W2 at street x 0, dining window W1 at 2.81.
LIN_C = 0.95
# Uncle Hai's corner (revision 2): the arcade of the main street ends at PLAZA_X0 (the corner building R3's east
# wall); a small triangular plaza; the side street runs north (+Y) between the plaza's diagonal curb and R4 (x >= SIDE_X1).
PLAZA_X0 = 31.5
SIDE_X1 = 40.0
SIDE_X0_FAR = 33.0


def floor_z(f):
    """Floor level of storey f (f = 2.. upper floors; 1 = arcade)."""
    return ARC_Z if f == 1 else FLOOR0 + (f - 2) * FH


# ============================================================================ mesh builder
class MB:
    """Collects primitives into one bmesh with material indices (fast, no bpy.ops)."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def _mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    @staticmethod
    def _M(center, rot, scale):
        return Matrix.Translation(center) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1.0))

    def _tag(self, verts, m, smooth=False):
        idx = self._mi(m)
        faces = {f for v in verts for f in v.link_faces}
        for f in faces:
            f.material_index = idx
            f.smooth = smooth and len(f.verts) == 4
        return faces

    def box(self, size, center, m, rot=(0, 0, 0)):
        r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=self._M(Vector(center), rot, size))
        return self._tag(r["verts"], m)

    def cyl(self, radius, depth, center, m, rot=(0, 0, 0), segs=12, r2=None, smooth=True):
        r = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius,
                                  radius2=radius if r2 is None else r2, depth=depth,
                                  matrix=self._M(Vector(center), rot, (1, 1, 1)))
        return self._tag(r["verts"], m, smooth)

    def sphere(self, radius, center, m, scale=(1, 1, 1), segs=16):
        r = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=max(6, segs // 2), radius=radius,
                                      matrix=self._M(Vector(center), (0, 0, 0), scale))
        idx = self._mi(m)
        for f in {f for v in r["verts"] for f in v.link_faces}:
            f.material_index = idx
            f.smooth = True

    def quad(self, pts, m):
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self._mi(m)
        return f

    def tube(self, pts, radius, m, segs=6):
        """Sweep a polyline (list of 3D points) with a small round section."""
        idx = self._mi(m)
        rings = []
        n = len(pts)
        for i, p in enumerate(pts):
            p = Vector(p)
            a = Vector(pts[max(0, i - 1)]); b = Vector(pts[min(n - 1, i + 1)])
            t = (b - a).normalized()
            up = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
            u = t.cross(up).normalized(); w = t.cross(u).normalized()
            ring = [self.bm.verts.new(p + radius * (math.cos(2 * math.pi * k / segs) * u + math.sin(2 * math.pi * k / segs) * w))
                    for k in range(segs)]
            rings.append(ring)
        for i in range(n - 1):
            for k in range(segs):
                f = self.bm.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
                f.material_index = idx
                f.smooth = True

    def obj(self, name, col=None, hide=False):
        me = bpy.data.meshes.new(name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        (col or bpy.context.scene.collection).objects.link(o)
        if hide:
            o.hide_render = True
            o.hide_viewport = True
            o.location = (0, 0, -500)
        return o


def inst(src, name, loc, rot=(0, 0, 0), scale=1.0, col=None, mat=None):
    """Linked duplicate; optional per-object material on slot 0."""
    o = src.copy()
    o.name = name
    o.hide_render = False
    o.hide_viewport = False
    o.location = loc
    o.rotation_euler = rot
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    (col or bpy.context.scene.collection).objects.link(o)
    if mat is not None:
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = mat
    return o


# ============================================================================ materials
_MCACHE = {}


def _cached(key, fn):
    if key not in _MCACHE or _MCACHE[key].name not in bpy.data.materials:
        _MCACHE[key] = fn()
    return _MCACHE[key]


def tile_mat(name, color, tile=0.075, wet=0.5, streak=0.55, grout=0.8, plane="xz", var=0.07, seed=0.0,
             rough=0.55):
    """Small ceramic mosaic tiles in world space, low contrast (no moire), rain streaks running down,
    soft grime. plane 'xz' for walls (u = x + y so side walls continue the pattern), 'xy' for floors."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    comb = N.new("ShaderNodeCombineXYZ")
    if plane == "xz":
        add = N.new("ShaderNodeMath"); add.operation = "ADD"
        L.new(sep.outputs[0], add.inputs[0]); L.new(sep.outputs[1], add.inputs[1])
        L.new(add.outputs[0], comb.inputs[0]); L.new(sep.outputs[2], comb.inputs[1])
        u_out, v_out = add.outputs[0], sep.outputs[2]
    else:
        L.new(sep.outputs[0], comb.inputs[0]); L.new(sep.outputs[1], comb.inputs[1])
        u_out, v_out = sep.outputs[0], sep.outputs[1]
    comb.inputs[2].default_value = seed
    c = C.srgb(color)
    br = N.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0 / tile
    br.inputs["Brick Width"].default_value = 1.0
    br.inputs["Row Height"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.06
    br.inputs["Mortar Smooth"].default_value = 0.4
    br.inputs["Color1"].default_value = c
    br.inputs["Color2"].default_value = tuple(x * (1 - var) for x in c[:3]) + (1,)
    br.inputs["Mortar"].default_value = tuple(x * grout for x in c[:3]) + (1,)
    L.new(comb.outputs[0], br.inputs["Vector"])
    # rain streaks: noise squeezed vertically
    sc = N.new("ShaderNodeCombineXYZ")
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 3.2
    mv = N.new("ShaderNodeMath"); mv.operation = "MULTIPLY"; mv.inputs[1].default_value = 0.22
    L.new(u_out, mu.inputs[0]); L.new(v_out, mv.inputs[0])
    L.new(mu.outputs[0], sc.inputs[0]); L.new(mv.outputs[0], sc.inputs[1]); sc.inputs[2].default_value = seed + 3.1
    ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.0; ns.inputs["Detail"].default_value = 3.0
    L.new(sc.outputs[0], ns.inputs["Vector"])
    rs = N.new("ShaderNodeMapRange"); rs.inputs["From Min"].default_value = 0.45; rs.inputs["From Max"].default_value = 0.7
    rs.inputs["To Min"].default_value = 1.0; rs.inputs["To Max"].default_value = 1.0 - streak
    L.new(ns.outputs["Fac"], rs.inputs["Value"])
    # broad grime
    ng = N.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 0.35; ng.inputs["Detail"].default_value = 2.0
    L.new(comb.outputs[0], ng.inputs["Vector"])
    rg = N.new("ShaderNodeMapRange"); rg.inputs["To Min"].default_value = 0.72; rg.inputs["To Max"].default_value = 1.08
    L.new(ng.outputs["Fac"], rg.inputs["Value"])
    m1 = N.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.blend_type = "MULTIPLY"; m1.inputs["Factor"].default_value = 1.0
    L.new(br.outputs["Color"], m1.inputs["A"]); L.new(rs.outputs["Result"], m1.inputs["B"])
    m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs["Factor"].default_value = 1.0
    L.new(m1.outputs["Result"], m2.inputs["A"]); L.new(rg.outputs["Result"], m2.inputs["B"])
    L.new(m2.outputs["Result"], b.inputs["Base Color"])
    # roughness: wet tiles shiny, grout and streaks rougher
    rr = N.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = rough * (1 - 0.7 * wet)
    rr.inputs["To Max"].default_value = 0.85
    L.new(br.outputs["Fac"], rr.inputs["Value"])
    L.new(rr.outputs["Result"], b.inputs["Roughness"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.12; bump.invert = True
    bump.inputs["Distance"].default_value = 0.002
    L.new(br.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def corrugated(name, color, rough=0.45, metal=0.3, period=0.076, axis="x", strength=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = C.srgb(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    w = N.new("ShaderNodeMath"); w.operation = "SINE"
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 2 * math.pi / period
    L.new(sep.outputs["XYZ".index(axis.upper())], mul.inputs[0]); L.new(mul.outputs[0], w.inputs[0])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = strength; bump.inputs["Distance"].default_value = 0.01
    L.new(w.outputs[0], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    # soft rust/grime
    ng = N.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 1.2
    L.new(geo.outputs["Position"], ng.inputs["Vector"])
    rg = N.new("ShaderNodeMapRange"); rg.inputs["To Min"].default_value = 0.65; rg.inputs["To Max"].default_value = 1.1
    L.new(ng.outputs["Fac"], rg.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1
    mx.inputs["A"].default_value = C.srgb(color)
    L.new(rg.outputs["Result"], mx.inputs["B"]); L.new(mx.outputs["Result"], b.inputs["Base Color"])
    return m


def room_mat(name, base="#24272b", emit="#000000", strength=0.0, flicker=0.0, seed=1, glow_back=True):
    """Interior card material: dark walls + emission that grows toward the back (room light)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = C.srgb(base)
    b.inputs["Roughness"].default_value = 0.8
    if strength > 0:
        tc = N.new("ShaderNodeTexCoord")
        sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
        rr = N.new("ShaderNodeMapRange")
        rr.inputs["From Min"].default_value = 0.0; rr.inputs["From Max"].default_value = 2.4
        rr.inputs["To Min"].default_value = 0.25 if glow_back else 1.0; rr.inputs["To Max"].default_value = 1.0
        L.new(sep.outputs[1], rr.inputs["Value"])
        val = N.new("ShaderNodeValue"); val.name = "Strength"; val.outputs[0].default_value = strength
        mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        L.new(rr.outputs["Result"], mul.inputs[0]); L.new(val.outputs[0], mul.inputs[1])
        b.inputs["Emission Color"].default_value = C.srgb(emit)
        L.new(mul.outputs[0], b.inputs["Emission Strength"])
        if flicker:
            val.outputs[0].keyframe_insert("default_value", frame=1)
            act = nt.animation_data.action
            from anim import _fcurves
            for fc in _fcurves(act):
                if "Strength" in fc.data_path:
                    mod = fc.modifiers.new("NOISE")
                    mod.scale = 3.5
                    mod.strength = flicker
                    mod.phase = seed * 7.3
                    mod.depth = 1
    return m


def sign_mat(name, color, color2=None, strength=6.0, border="#0b0c0e", stripe=None, circle=None, haxis="x"):
    """Illegible glowing sign face: gradient fill, dark border, optional stripe band and a disc (no text).
    Works on boxes using Generated coordinates."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = C.srgb("#202224")
    b.inputs["Roughness"].default_value = 0.4
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    g = N.new("ShaderNodeValToRGB")
    g.color_ramp.elements[0].color = C.srgb(color2 or color)
    g.color_ramp.elements[1].color = C.srgb(color)
    L.new(sep.outputs[2], g.inputs["Fac"])
    col_out = g.outputs["Color"]
    if stripe:
        # horizontal band (fraction range of height)
        a = N.new("ShaderNodeMath"); a.operation = "GREATER_THAN"; a.inputs[1].default_value = stripe[0]
        bb = N.new("ShaderNodeMath"); bb.operation = "LESS_THAN"; bb.inputs[1].default_value = stripe[1]
        L.new(sep.outputs[2], a.inputs[0]); L.new(sep.outputs[2], bb.inputs[0])
        mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(a.outputs[0], mm.inputs[0]); L.new(bb.outputs[0], mm.inputs[1])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mm.outputs[0], mx.inputs["Factor"])
        L.new(col_out, mx.inputs["A"]); mx.inputs["B"].default_value = C.srgb(stripe[2])
        col_out = mx.outputs["Result"]
    if circle:
        # disc at (0.5, circle[0]) in the (y or x, z) plane of a thin box: use max of x/y as the horizontal coord
        cy, r, ccol = circle
        cmb = N.new("ShaderNodeCombineXYZ")
        L.new(sep.outputs[0 if haxis == "x" else 1], cmb.inputs[0]); L.new(sep.outputs[2], cmb.inputs[1])
        d = N.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; L.new(cmb.outputs[0], d.inputs[0])
        d.inputs[1].default_value = (0.5, cy, 0)
        lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = r
        L.new(d.outputs["Value"], lt.inputs[0])
        mx2 = N.new("ShaderNodeMix"); mx2.data_type = "RGBA"; L.new(lt.outputs[0], mx2.inputs["Factor"])
        L.new(col_out, mx2.inputs["A"]); mx2.inputs["B"].default_value = C.srgb(ccol)
        col_out = mx2.outputs["Result"]
    L.new(col_out, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    return m


def sky_world(sc, zenith, horizon, ground, strength=1.0, warm_dir=None, warm=None):
    w = bpy.data.worlds.new("StreetSky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    N, L = nt.nodes, nt.links
    bg = N["Background"]
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = C.srgb(ground)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = C.srgb(zenith)
    e = ramp.color_ramp.elements.new(0.5); e.color = C.srgb(horizon)
    e2 = ramp.color_ramp.elements.new(0.49); e2.color = C.srgb(ground)
    # z of a direction vector in Generated world coords is -1..1 -> map to 0..1
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1.0; mr.inputs["From Max"].default_value = 1.0
    L.new(sep.outputs[2], mr.inputs["Value"]); L.new(mr.outputs["Result"], ramp.inputs["Fac"])
    col = ramp.outputs["Color"]
    if warm_dir is not None:
        d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"
        L.new(tc.outputs["Generated"], d.inputs[0]); d.inputs[1].default_value = Vector(warm_dir).normalized()
        p = N.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 6.0
        cl = N.new("ShaderNodeMath"); cl.operation = "MAXIMUM"; cl.inputs[1].default_value = 0.0
        L.new(d.outputs["Value"], cl.inputs[0]); L.new(cl.outputs[0], p.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "ADD"
        L.new(p.outputs[0], mx.inputs["Factor"]); L.new(col, mx.inputs["A"]); mx.inputs["B"].default_value = C.srgb(warm)
        col = mx.outputs["Result"]
    L.new(col, bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


# ============================================================================ components
class Mats:
    def __init__(self, state):
        night = state == "night"
        self.night = night
        wet = 0.75 if night else 0.45
        self.alu = C.mat("alu", "#a9afb3", rough=0.32, metal=0.85)
        self.alu_dark = C.mat("alu_dark", "#6f7376", rough=0.4, metal=0.7)
        self.glass = C.mat("win_glass", "#b9c6cc", rough=0.05, alpha=0.14 if night else 0.3, spec=0.8)
        self.glass.surface_render_method = "BLENDED"
        self.iron_white = C.mat("iron_white", "#e4e1d8", rough=0.42 if night else 0.5)
        self.iron_green = C.mat("iron_green", "#56635d", rough=0.5, metal=0.2)
        self.iron_rust = C.mat("iron_rust", "#5a4a40", rough=0.6, metal=0.2)
        self.concrete = K.plaster("concrete", "#8e8c86", "#6c6a65", scale=1.0)
        self.parapet = tile_mat("parapet_tile", "#a8a296", tile=0.09, wet=wet, streak=0.65)
        self.slab = C.mat("slab", "#7c7a74", rough=0.85)
        self.hood = corrugated("hood_sheet", "#6f8b88", rough=0.38 if night else 0.42, metal=0.35, axis="x")
        self.hood2 = corrugated("hood_sheet2", "#9a9690", rough=0.4, metal=0.4, axis="x")
        self.shed = corrugated("shed_sheet", "#cfd2cd", rough=0.45, metal=0.3, axis="x")
        self.shed_roof = corrugated("shed_roof", "#3f6f86", rough=0.35, metal=0.4, axis="x")
        self.tank = C.mat("tank_steel", "#cfd3d6", rough=0.2 if night else 0.18, metal=1.0)
        self.tank_stand = C.mat("tank_stand", "#3b3e40", rough=0.55, metal=0.5)
        self.ac = C.mat("ac_body", "#cdc6b4", rough=0.55)
        self.ac_grill = C.mat("ac_grill", "#4a4a46", rough=0.6)
        self.shutter = corrugated("shutter", "#7f8487", rough=0.42, metal=0.55, axis="z", period=0.09, strength=0.5)
        self.shutter_box = C.mat("shutter_box", "#5b5f62", rough=0.5, metal=0.4)
        self.pillar = tile_mat("pillar_tile", "#6a6862", tile=0.1, wet=wet, streak=0.3, grout=0.85, seed=4)
        self.arc_floor = tile_mat("arcade_floor", "#7b766e", tile=0.3, wet=wet, streak=0.0, grout=0.75, plane="xy",
                                  rough=0.5, seed=8)
        self.arc_ceil = K.plaster("arcade_ceiling", "#6e6d68", "#4e4d49", scale=0.8)
        self.street = K.wet_ground("asphalt", "#16181b", scale=0.35, puddles=0.5 if night else 0.62)
        self.curb = C.mat("curb", "#6a6862", rough=0.6)
        self.paint_y = C.mat("paint_yellow", "#b89a2e", rough=0.5)
        self.paint_r = C.mat("paint_red", "#8a2a24", rough=0.5)
        self.rubber = C.mat("rubber", "#121212", rough=0.7)
        self.chrome = C.mat("chrome", "#c8ccd0", rough=0.12, metal=1.0)
        self.seat = C.mat("scooter_seat", "#151515", rough=0.35)
        self.pot = C.mat("pot", "#7a4b35", rough=0.7)
        self.leaf = C.mat("leaf", "#2f4a2a", rough=0.7)
        self.cloth = [C.mat(f"cloth_{i}", c, rough=0.85) for i, c in enumerate(
            ["#d9d6cf", "#8fa6b8", "#6d6f73", "#7e3a3a", "#b49a5c", "#c9c3b6", "#4c5a6b", "#a7836d"])]
        self.poster = None


def window_unit(M, w=1.2, h=1.1, style="curl", depth=0.05, name="WinA"):
    """Frame + two sliding sashes with glass + outer iron grille. Origin at the hole centre on the wall face
    (y = 0). Glass plane at y = 0.10; grille front plane at y = -depth (15 cm outside the glass for depth .05).
    style: 'curl' (her style: bars every 12 cm + a band of curls), 'plain', or 'box' (deep box + hood)."""
    mb = MB()
    a, g = M.alu, M.glass
    iron = M.iron_white if style == "curl" else (M.iron_green if style == "plain" else M.iron_white)
    fy = 0.10
    pr = 0.035
    # outer frame
    mb.box((w, 0.06, pr), (0, fy, -h / 2 + pr / 2), a)
    mb.box((w, 0.06, pr), (0, fy, h / 2 - pr / 2), a)
    mb.box((pr, 0.06, h), (-w / 2 + pr / 2, fy, 0), a)
    mb.box((pr, 0.06, h), (w / 2 - pr / 2, fy, 0), a)
    # sashes (left on outer track y-0.015, right on inner track y+0.015)
    sw = w / 2 + 0.015
    for sx, sy in ((-w / 4 + 0.004, fy - 0.014), (w / 4 - 0.004, fy + 0.014)):
        mb.box((sw - 0.04, 0.025, 0.03), (sx, sy, -h / 2 + pr + 0.015), a)
        mb.box((sw - 0.04, 0.025, 0.03), (sx, sy, h / 2 - pr - 0.015), a)
        mb.box((0.03, 0.025, h - 2 * pr), (sx - sw / 2 + 0.035, sy, 0), a)
        mb.box((0.03, 0.025, h - 2 * pr), (sx + sw / 2 - 0.035, sy, 0), a)
        mb.box((sw - 0.1, 0.004, h - 2 * pr - 0.06), (sx, sy, 0), g)
    _grille(mb, iron, w, h, depth, style)
    return mb.obj(name, hide=True)


def _grille(mb, iron, w, h, depth, style):
    gw, gh = w + 0.10, h + 0.10
    yf = -depth
    fb = 0.03  # flat bar
    if style == "box":
        yf = -0.38
    # front frame
    mb.box((gw, 0.012, fb), (0, yf, -gh / 2), iron)
    mb.box((gw, 0.012, fb), (0, yf, gh / 2), iron)
    mb.box((fb, 0.012, gh), (-gw / 2, yf, 0), iron)
    mb.box((fb, 0.012, gh), (gw / 2, yf, 0), iron)
    # returns to the wall
    dd = -yf
    for sx in (-gw / 2, gw / 2):
        for sz in (-gh / 2, gh / 2):
            mb.box((0.02, dd, 0.02), (sx, yf / 2, sz), iron)
    if style == "box":
        # side bars and bottom tray
        for sx in (-gw / 2, gw / 2):
            for k in range(1, 4):
                mb.box((0.012, 0.012, gh), (sx, yf * k / 4, 0), iron)
        mb.box((gw, dd, 0.012), (0, yf / 2, -gh / 2), iron)
    # vertical bars every 12 cm
    n = int(gw / 0.12)
    x0 = -(n - 1) * 0.12 / 2
    for i in range(n):
        mb.box((0.012, 0.012, gh), (x0 + i * 0.12, yf, 0), iron)
    if style == "curl":
        zc = -gh / 2 + 0.62 * gh
        mb.box((gw, 0.01, 0.016), (0, yf, zc - 0.06), iron)
        mb.box((gw, 0.01, 0.016), (0, yf, zc + 0.06), iron)
        for i in range(n - 1):
            cx = x0 + (i + 0.5) * 0.12
            pts = [(cx + 0.034 * math.cos(2 * math.pi * k / 16), yf, zc + 0.034 * math.sin(2 * math.pi * k / 16)) for k in range(17)]
            mb.tube(pts, 0.0045, iron, segs=5)
    else:
        for zz in (-gh / 2 + 0.3 * gh, -gh / 2 + 0.7 * gh):
            mb.box((gw, 0.012, 0.02), (0, yf, zz), iron)
    if style == "box":
        # rain hood (sloped corrugated sheet)
        pass


def hood(mb, mat, w, d, z, x=0.0, drop=0.18):
    ang = math.atan2(drop, d)
    mb.box((w + 0.2, math.hypot(d, drop), 0.012), (x, -d / 2, z - drop / 2), mat, rot=(-ang, 0, 0))


def balcony_cage(M, w=3.2, h=2.5, d=0.85, laundry=True, seed=0, name="Cage"):
    """Balcony cage hung on the facade: origin at the wall face, floor level. Bars every 12 cm, a solid
    apron panel, a corrugated rain hood, a laundry pole with plain clothes."""
    rnd = random.Random(seed)
    mb = MB()
    iron = M.iron_white if seed % 3 else M.iron_green
    yf = -d
    # floor tray
    mb.box((w, d, 0.04), (0, -d / 2, 0.02), M.slab)
    # apron
    mb.box((w, 0.03, 0.95), (0, yf, 0.5), M.parapet)
    for sx in (-w / 2, w / 2):
        mb.box((0.03, d, 0.95), (sx, -d / 2, 0.5), M.parapet)
    # bars above the apron
    top = h
    n = int(w / 0.12)
    x0 = -(n - 1) * 0.12 / 2
    for i in range(n):
        mb.box((0.012, 0.012, top - 0.95), (x0 + i * 0.12, yf, 0.95 + (top - 0.95) / 2), iron)
    for k in range(int(d / 0.12)):
        for sx in (-w / 2, w / 2):
            mb.box((0.012, 0.012, top - 0.95), (sx, -0.06 - k * 0.12, 0.95 + (top - 0.95) / 2), iron)
    for zz in (0.97, top):
        mb.box((w, 0.02, 0.03), (0, yf, zz), iron)
        for sx in (-w / 2, w / 2):
            mb.box((0.02, d, 0.03), (sx, -d / 2, zz), iron)
    hood(mb, M.hood if seed % 2 else M.hood2, w, d + 0.15, top + 0.25, drop=0.22)
    # laundry pole + clothes
    if laundry:
        zp = top - 0.18
        mb.cyl(0.012, w - 0.1, (0, -d * 0.55, zp), M.chrome, rot=(0, math.pi / 2, 0), segs=8)
        xs = -w / 2 + 0.25
        while xs < w / 2 - 0.3:
            kind = rnd.random()
            cm = M.cloth[rnd.randrange(len(M.cloth))]
            if kind < 0.45:
                _shirt(mb, cm, (xs + 0.25, -d * 0.55, zp), rnd)
                xs += rnd.uniform(0.5, 0.65)
            elif kind < 0.8:
                tw = rnd.uniform(0.3, 0.5); th = rnd.uniform(0.5, 0.8)
                mb.box((tw, 0.006, th), (xs + tw / 2, -d * 0.55, zp - th / 2), cm, rot=(0, 0, rnd.uniform(-0.1, 0.1)))
                xs += tw + rnd.uniform(0.08, 0.2)
            else:
                xs += rnd.uniform(0.2, 0.4)
    return mb.obj(name, hide=True)


def _shirt(mb, m, top, rnd, size=1.0):
    x, y, z = top
    s = size * rnd.uniform(0.9, 1.1)
    rot = (0, 0, rnd.uniform(-0.12, 0.12))
    mb.box((0.46 * s, 0.006, 0.6 * s), (x, y, z - 0.33 * s), m, rot=rot)       # body
    mb.box((0.2 * s, 0.006, 0.2 * s), (x - 0.3 * s, y, z - 0.13 * s), m, rot=(0, 0.6, rot[2]))  # sleeves
    mb.box((0.2 * s, 0.006, 0.2 * s), (x + 0.3 * s, y, z - 0.13 * s), m, rot=(0, -0.6, rot[2]))


def laundry_pole(M, length=1.7, seed=0, name="Pole"):
    """Outside drying rack: a pole parallel to the facade on two brackets, ~35 cm out, plain clothes."""
    rnd = random.Random(seed)
    mb = MB()
    mb.cyl(0.014, length, (0, -0.36, 0), M.chrome, rot=(0, math.pi / 2, 0), segs=8)
    for sx in (-length / 2 + 0.1, length / 2 - 0.1):
        mb.box((0.02, 0.36, 0.02), (sx, -0.18, 0), M.chrome)
    xx = -length / 2 + 0.15
    while xx < length / 2 - 0.3:
        cm = M.cloth[rnd.randrange(len(M.cloth))]
        if rnd.random() < 0.5:
            _shirt(mb, cm, (xx + 0.25, -0.36, -0.01), rnd, size=0.85)
            xx += 0.52
        else:
            tw = rnd.uniform(0.28, 0.4)
            mb.box((tw, 0.006, 0.62), (xx + tw / 2, -0.36, -0.32), cm, rot=(0, 0, rnd.uniform(-0.05, 0.05)))
            xx += tw + 0.1
    return mb.obj(name, hide=True)


def ac_unit(M, name="AC"):
    """Window-type air conditioner with its bracket: origin at the wall face; it sticks out toward -Y."""
    mb = MB()
    mb.box((0.66, 0.42, 0.44), (0, -0.2, 0), M.ac)
    mb.box((0.6, 0.01, 0.36), (0, -0.415, 0.0), M.ac_grill)
    mb.box((0.05, 0.42, 0.04), (-0.28, -0.2, -0.25), M.iron_rust)
    mb.box((0.05, 0.42, 0.04), (0.28, -0.2, -0.25), M.iron_rust)
    mb.box((0.04, 0.03, 0.4), (-0.28, -0.4, -0.42), M.iron_rust, rot=(0.7, 0, 0))
    mb.box((0.04, 0.03, 0.4), (0.28, -0.4, -0.42), M.iron_rust, rot=(0.7, 0, 0))
    return mb.obj(name, hide=True)


def water_tank(M, name="Tank", horizontal=False):
    mb = MB()
    if horizontal:
        mb.cyl(0.55, 1.6, (0, 0, 1.0), M.tank, rot=(0, math.pi / 2, 0), segs=28)
        for sx in (-0.5, 0.5):
            mb.box((0.08, 0.9, 0.45), (sx, 0, 0.25), M.tank_stand)
    else:
        mb.cyl(0.55, 1.3, (0, 0, 1.25 + 0.65), M.tank, segs=28)
        mb.sphere(0.55, (0, 0, 2.55), M.tank, scale=(1, 1, 0.32), segs=24)
        mb.cyl(0.08, 0.12, (0, 0, 2.78), M.tank, segs=12)
        for sx in (-0.45, 0.45):
            for sy in (-0.45, 0.45):
                mb.box((0.06, 0.06, 1.25), (sx, sy, 0.625), M.tank_stand)
        mb.box((1.05, 1.05, 0.06), (0, 0, 1.24), M.tank_stand)
        mb.box((1.0, 0.05, 0.05), (0, 0.45, 0.5), M.tank_stand)
        mb.box((1.0, 0.05, 0.05), (0, -0.45, 0.5), M.tank_stand)
        mb.cyl(0.025, 1.6, (0.3, 0.6, 0.8), M.tank_stand, segs=8)
    return mb.obj(name, hide=True)


def scooter(M, color, name="Scooter"):
    """Parked 125cc step-through scooter (Taipei commuter), side profile reads well: origin on the ground under
    its middle, front toward -Y. Rounded shapes from scaled spheres; no fine detail."""
    paint = C.mat(name + "_paint", color, rough=0.25, spec=0.6)
    dark = C.mat("scooter_dark", "#18191b", rough=0.45)
    mb = MB()
    # wheels: tyre + rim, front and rear
    for wy in (-0.64, 0.6):
        mb.cyl(0.225, 0.1, (0, wy, 0.225), M.rubber, rot=(0, math.pi / 2, 0), segs=24)
        mb.cyl(0.13, 0.11, (0, wy, 0.225), M.chrome, rot=(0, math.pi / 2, 0), segs=18)
    # front fork and fender
    mb.cyl(0.022, 0.62, (0, -0.58, 0.55), dark, rot=(0.32, 0, 0), segs=8)
    mb.sphere(0.2, (0, -0.64, 0.46), paint, scale=(0.36, 1.15, 0.22), segs=16)
    # floorboard and leg shield (a slim apron leaning forward)
    mb.box((0.3, 0.52, 0.07), (0, -0.04, 0.33), dark)
    mb.box((0.36, 0.06, 0.66), (0, -0.37, 0.7), paint, rot=(0.22, 0, 0))
    mb.box((0.3, 0.1, 0.3), (0, -0.33, 0.45), paint)
    # head cowl, headlight, handlebar, mirrors
    mb.sphere(0.15, (0, -0.48, 1.04), paint, scale=(1.0, 1.15, 0.6), segs=18)
    mb.sphere(0.06, (0, -0.63, 1.04), M.chrome, scale=(1.2, 0.5, 0.8), segs=12)
    mb.cyl(0.013, 0.7, (0, -0.42, 1.12), dark, rot=(0, math.pi / 2, 0), segs=8)
    for sx in (-0.25, 0.25):
        mb.cyl(0.005, 0.2, (sx, -0.42, 1.22), M.chrome, segs=6)
        mb.sphere(0.03, (sx, -0.43, 1.33), M.chrome, scale=(1.3, 0.35, 0.9), segs=12)
    # rear body (egg), seat (loaf), tail light, rack, exhaust
    mb.box((0.3, 0.62, 0.16), (0, 0.24, 0.45), dark)
    mb.sphere(0.4, (0, 0.34, 0.62), paint, scale=(0.46, 1.12, 0.4), segs=22)
    mb.sphere(0.4, (0, 0.26, 0.78), M.seat, scale=(0.36, 0.78, 0.11), segs=18)
    mb.sphere(0.05, (0, 0.76, 0.66), C.mat(name + "_tail", "#6a0e0e", rough=0.3), scale=(1.6, 0.5, 0.6), segs=10)
    mb.box((0.26, 0.24, 0.02), (0, 0.66, 0.9), dark)
    mb.cyl(0.04, 0.45, (-0.17, 0.48, 0.3), M.chrome, rot=(math.pi / 2 - 0.12, 0, 0), segs=10)
    o = mb.obj(name, hide=True)
    mod = o.modifiers.new("Bevel", "BEVEL"); mod.width = 0.025; mod.segments = 3; mod.limit_method = "ANGLE"
    mod.harden_normals = True
    return o


def blade_sign(M, height, depth, color, color2, stripe, circle, strength, name):
    """Vertical sign box sticking out from the facade (perpendicular, faces +-X). Origin at the wall,
    bottom of the box. Illegible: gradient + band + disc only."""
    mb = MB()
    sm = sign_mat(name + "_face", color, color2, strength, stripe=stripe, circle=circle, haxis="y")
    mb.box((0.22, depth, height), (0, -depth / 2 - 0.15, height / 2), sm)
    mb.box((0.26, depth + 0.04, 0.06), (0, -depth / 2 - 0.15, height + 0.03), M.alu_dark)
    mb.box((0.26, depth + 0.04, 0.06), (0, -depth / 2 - 0.15, -0.03), M.alu_dark)
    for zz in (0.3, height - 0.3):
        mb.box((0.04, 0.2, 0.04), (0, -0.08, zz), M.alu_dark)
    return mb.obj(name)


# ============================================================================ building
class Building:
    def __init__(self, name, x0, x1, floors, tile, seed, layout=None, roof=True, fh=FH, depth=12.0):
        self.name, self.x0, self.x1, self.floors = name, x0, x1, floors
        self.tile, self.seed, self.layout, self.roof, self.fh, self.depth = tile, seed, layout, roof, fh, depth

    @property
    def top(self):
        return FLOOR0 + (self.floors - 1) * self.fh

    def bays(self):
        n = int(round((self.x1 - self.x0) / 4.0))
        bw = (self.x1 - self.x0) / n
        return [self.x0 + bw * (i + 0.5) for i in range(n)], bw


def _facade(name, x0, x1, z0, z1, holes, mat, col, y=0.0, reveal=0.22):
    """Facade plane with rectangular holes (x0, x1, z0, z1) and reveals. Faces -Y."""
    xs = sorted({x0, x1} | {h[0] for h in holes} | {h[1] for h in holes})
    zs = sorted({z0, z1} | {h[2] for h in holes} | {h[3] for h in holes})
    bm = bmesh.new()
    vm = {}

    def V(x, yy, z):
        k = (round(x, 4), round(yy, 4), round(z, 4))
        if k not in vm:
            vm[k] = bm.verts.new((x, yy, z))
        return vm[k]

    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(h[0] < cx < h[1] and h[2] < cz < h[3] for h in holes):
                continue
            bm.faces.new((V(xs[i], y, zs[j]), V(xs[i + 1], y, zs[j]), V(xs[i + 1], y, zs[j + 1]), V(xs[i], y, zs[j + 1])))
    for (a, b, c, d) in holes:
        r = reveal
        bm.faces.new((V(a, y, c), V(a, y + r, c), V(b, y + r, c), V(b, y, c)))          # sill (up)
        bm.faces.new((V(a, y, d), V(b, y, d), V(b, y + r, d), V(a, y + r, d)))          # head (down)
        bm.faces.new((V(a, y, c), V(a, y, d), V(a, y + r, d), V(a, y + r, c)))          # left jamb
        bm.faces.new((V(b, y, c), V(b, y + r, c), V(b, y + r, d), V(b, y, d)))          # right jamb
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    return o


# ============================================================================ the set
def build(S, state="night", rain=True, rain_box=None, rain_count=9000, fill_scale=1.0, haze_density=None, hero_room=True, city=True, arcade_lights=True,
          scooter_skip=(), detail_x=(-30, 34), neon=True, haze=True, arcade_scooters=()):
    """Build the street. state 'night' (rain, neon, TV flicker, her cold desk lamp) or 'morning'
    (after rain, low gold sun, her window open). Returns anchors."""
    night = state == "night"
    rnd = random.Random(1970)
    col = K.collection("Street")
    colI = K.collection("Street_inst")
    M = Mats(state)
    env = {}

    # ------------------------------------------------------------------ buildings
    B = [
        Building("L3", -38, -22, 6, ("#7e7a70", 0.8), 31),
        Building("L2", -22, -14, 4, ("#8a6a55", 0.85), 11),
        Building("L1", -14, -6, 6, ("#7f8a83", 0.8), 12),
        Building("Main", -6, 6, 5, ("#b8b0a0", 0.8), 13),
        Building("R1", 6, 14, 5, ("#c2a898", 0.8), 14, fh=2.9),
        Building("R2", 14, 26, 7, ("#c9c5bb", 0.82), 15),
        Building("R3", 26, PLAZA_X0, 4, ("#7d5444", 0.85), 16),
        Building("R4", SIDE_X1, 54, 5, ("#b9b2a2", 0.82), 17),
    ]
    units = {
        "A": window_unit(M, 1.2, 1.1, "curl", name="WinA_src"),
        "Ap": window_unit(M, 1.2, 1.1, "plain", name="WinAp_src"),
        "B": window_unit(M, 1.8, 1.3, "box", name="WinB_src"),
    }
    # hood for box grilles
    mbh = MB(); hood(mbh, M.hood, 1.9, 0.5, 0.0, drop=0.16); hood_src = mbh.obj("HoodB_src", hide=True)
    cages = [balcony_cage(M, laundry=(k % 3 != 2), seed=k, name=f"Cage_src{k}") for k in range(4)]
    ac = ac_unit(M, "AC_src")
    pole_src = laundry_pole(M, seed=3, name="Pole_src")
    room_src = _room_card_src()
    # interior card materials per state
    if night:
        RM = {
            "dark": room_mat("room_dark", "#1a1c1f"),
            "dark2": room_mat("room_dark2", "#23262a"),
            "tv1": room_mat("room_tv1", "#1c2030", "#4a72e0", 0.24, flicker=0.2, seed=1),
            "tv2": room_mat("room_tv2", "#1c2030", "#6080e6", 0.2, flicker=0.17, seed=2),
            "tv3": room_mat("room_tv3", "#1c2030", "#5a8ee8", 0.22, flicker=0.2, seed=3),
            "fluo": room_mat("room_fluo", "#2b3230", "#bfe6dc", 0.35, glow_back=False),
            "warm": room_mat("room_warm", "#2b2620", "#ffb36b", 0.3),
        }
        weights = [("dark", 30), ("dark2", 18), ("tv1", 9), ("tv2", 8), ("tv3", 7), ("fluo", 8), ("warm", 2)]
    else:
        RM = {
            "dark": room_mat("room_day1", "#4a4a46"),
            "dark2": room_mat("room_day2", "#5a5852"),
            "dim": room_mat("room_day3", "#3c3a36"),
        }
        weights = [("dark", 40), ("dark2", 30), ("dim", 30)]
    pool = [k for k, w in weights for _ in range(w)]

    shutters_info = []
    for bd in B:
        brnd = random.Random(bd.seed)
        tmat = tile_mat(f"tile_{bd.name}", bd.tile[0], tile=0.09 if bd.name != "R2" else 0.14,
                        wet=0.75 if night else 0.45, streak=0.32 if night else 0.14, grout=(min(0.93, bd.tile[1] + 0.1) if night else 0.97), seed=bd.seed * 1.7)
        centers, bw = bd.bays()
        holes = []
        placements = []  # (kind, x, floor, zc)
        for f in range(2, bd.floors + 1):
            zf = FLOOR0 + (f - 2) * bd.fh
            for bi, bx in enumerate(centers):
                if bd.name == "Main":
                    kind = {0: {2: "B", 3: "C", 4: "B", 5: "B"}, 1: {2: "A", 3: "A", 4: "W2", 5: "A"},
                            2: {2: "C", 3: "C", 4: "W1", 5: "C"}}[bi][f]
                    if kind == "W1":
                        bx = HER["w1x"]
                else:
                    r = brnd.random()
                    kind = "C" if r < 0.3 else ("B" if r < 0.6 else ("A" if r < 0.85 else "Ap"))
                if kind in ("W1", "W2"):
                    hz0, hz1 = zf + HER["sill"], zf + HER["sill"] + HER["h"]
                    hw = HER["w"]
                elif kind in ("A", "Ap"):
                    hz0, hz1 = zf + 0.9, zf + 2.0
                    hw = 1.2
                elif kind == "B":
                    hz0, hz1 = zf + 0.8, zf + 2.1
                    hw = 1.8
                else:
                    hz0, hz1 = zf + 0.05, zf + 2.15
                    hw = 2.4
                holes.append((bx - hw / 2, bx + hw / 2, hz0, hz1))
                placements.append((kind, bx, f, zf, hz0, hz1, hw))
        top = bd.top
        fac = _facade(f"Facade_{bd.name}", bd.x0, bd.x1, FLOOR0 - 0.2, top + 0.0, holes, tmat, col)
        # arcade apron band (2F slab edge) and side walls / roof
        K.box(f"Apron_{bd.name}", (bd.x1 - bd.x0, 0.25, 0.45), ((bd.x0 + bd.x1) / 2, -0.02, ARC_CEIL + 0.02), M.concrete, col)
        K.box(f"Mass_{bd.name}", (bd.x1 - bd.x0 - 0.02, bd.depth - 2.9, top - ARC_CEIL), ((bd.x0 + bd.x1) / 2, 2.9 + (bd.depth - 2.9) / 2, (top + ARC_CEIL) / 2), M.slab, col)
        for sx in (bd.x0, bd.x1):
            K.plane(f"Side_{bd.name}_{sx}", (bd.depth, top - FLOOR0 + 0.2), (sx, bd.depth / 2, (top + FLOOR0 - 0.2) / 2), tmat, col, rot=(math.pi / 2, 0, math.pi / 2))
        # roof slab + parapet + railing
        K.box(f"Roof_{bd.name}", (bd.x1 - bd.x0, bd.depth, 0.2), ((bd.x0 + bd.x1) / 2, bd.depth / 2, top + 0.1), M.slab, col)
        mbp = MB()
        pw = bd.x1 - bd.x0
        mbp.box((pw, 0.16, 0.95), ((bd.x0 + bd.x1) / 2, 0.08, top + 0.2 + 0.475), M.parapet)
        mbp.box((pw + 0.04, 0.22, 0.05), ((bd.x0 + bd.x1) / 2, 0.08, top + 1.17), M.concrete)
        for sx in (bd.x0 + 0.08, bd.x1 - 0.08):
            mbp.box((0.16, bd.depth, 0.95), (sx, bd.depth / 2, top + 0.675), M.parapet)
        rail = M.iron_green if bd.seed % 2 else M.iron_rust
        nposts = int(pw / 1.5) + 1
        for i in range(nposts):
            px = bd.x0 + 0.1 + i * (pw - 0.2) / max(1, nposts - 1)
            mbp.box((0.04, 0.04, 0.8), (px, 0.08, top + 1.6), rail)
        for zz in (top + 1.62, top + 1.98):
            mbp.box((pw - 0.1, 0.035, 0.035), ((bd.x0 + bd.x1) / 2, 0.08, zz), rail)
        mbp.obj(f"Parapet_{bd.name}", col)
        bd.placements = placements
        # windows, cages, AC
        for (kind, bx, f, zf, hz0, hz1, hw) in placements:
            is_her = kind in ("W1", "W2")
            zc = (hz0 + hz1) / 2
            tag = f"{bd.name}_{f}_{bx:.0f}"
            if kind in ("A", "Ap", "B", "W1", "W2"):
                if not is_her:
                    inst(units[kind], f"Win_{tag}", (bx, 0, zc), col=colI)
                    if kind == "B":
                        inst(hood_src, f"Hood_{tag}", (bx, 0.0, hz1 + 0.3), col=colI)
                # AC beside some windows (sticks out under the sill)
                if brnd.random() < (0.55 if kind != "B" else 0.35) and not is_her and not (bd.name == "Main" and f == 4):
                    side = 1 if brnd.random() < 0.5 else -1
                    inst(ac, f"AC_{tag}", (bx + side * (hw / 2 + 0.55), 0, hz0 + 0.25), col=colI)
            else:
                inst(cages[brnd.randrange(4)], f"Cage_{tag}", (bx, 0, zf + 0.02), col=colI)
            if is_her:
                continue
            # interior card
            stt = pool[brnd.randrange(len(pool))]
            if bd.name == "Main":
                stt = {(-4, 2): "dark", (-4, 3): "tv2", (-4, 4): "dark2", (-4, 5): "dark", (0, 2): "dark2", (0, 3): "dark",
                       (0, 5): "dark", (4, 2): "fluo", (4, 3): "dark", (4, 4): "dark", (4, 5): "tv3"}.get((round(bx), f), stt)
                if not night:
                    stt = "dark" if (round(bx) + f) % 2 else "dim"
            inst(room_src, f"Room_{tag}", (bx, 0.22, zf), scale=(max(hw + 0.6, 2.2) / 2.2, 1, 1), col=colI, mat=RM[stt])
        # morning: a laundry pole sticking out of some A windows
        if not night:
            for (kind, bx, f, zf, hz0, hz1, hw) in placements:
                if kind in ("A", "Ap") and ((bd.name == "Main" and f == 5) or brnd.random() < 0.25):
                    inst(pole_src, f"Pole_{bd.name}_{f}_{bx:.0f}", (bx, -0.05, hz1 - 0.08), col=colI)
        # arcade: pillars, ceiling, floor, shutters
        n_p = int(round((bd.x1 - bd.x0) / 4.0))
        for i in range(n_p + 1):
            px = bd.x0 + i * (bd.x1 - bd.x0) / n_p
            if abs(px - PLAZA_X0) < 0.01:
                px = PLAZA_X0 - 0.3          # the arcade's last pillar, flush with the corner building
            elif abs(px - SIDE_X1) < 0.01:
                px = SIDE_X1 + 0.3
            if any(abs(px - p) < 0.01 for p in env.get("_pillars", [])):
                continue
            K.box(f"Pillar_{bd.name}_{i}", (0.6, 0.6, ARC_CEIL), (px, 0.3, ARC_CEIL / 2), M.pillar, col)
            env.setdefault("_pillars", []).append(px)
        K.box(f"ArcCeil_{bd.name}", (bd.x1 - bd.x0, ARC_D + 0.1, 0.2), ((bd.x0 + bd.x1) / 2, ARC_D / 2, ARC_CEIL + 0.1), M.arc_ceil, col)
        for bx in centers:
            shutters_info.append((bd.name, bx, bw))

    # main mass behind ground floor (shops)
    for (xa, xb) in ((-38, PLAZA_X0), (SIDE_X1, 54)):
        K.box(f"ShopMass_{xa:.0f}", (xb - xa, 9, ARC_CEIL), ((xa + xb) / 2, ARC_D + 0.05 + 4.5, ARC_CEIL / 2), M.slab, col)
    # arcade floor: built around the livehouse stair opening
    sx0, sx1 = 19.4, 22.6
    sy0, sy1 = 2.25, 3.45
    for (xa, xb, ya, yb) in ((-38, sx0, 0.0, ARC_D), (sx1, PLAZA_X0, 0.0, ARC_D), (sx0, sx1, 0.0, sy0 - 0.12),
                             (SIDE_X1, 54, 0.0, ARC_D)):
        K.box(f"ArcFloor_{xa:.0f}_{ya:.1f}", (xb - xa, yb - ya, 0.65), ((xa + xb) / 2, (ya + yb) / 2, ARC_Z - 0.325), M.arc_floor, col)
    K.box("ArcFloor_stairback", (sx1 - sx0, 0.06, 0.65), ((sx0 + sx1) / 2, ARC_D - 0.02, ARC_Z - 0.325), M.arc_floor, col)
    env["stair"] = dict(x0=sx0, x1=sx1, y0=sy0, y1=sy1, rise=0.2, run=0.25)
    _livehouse_stair(M, col, sx0, sx1, sy0, sy1, night)
    # shutters
    for (bn, bx, bw) in shutters_info:
        if bn == "R2" and abs(bx - 20) < 2.1:
            # the livehouse frontage: plain dark wall + poster + small sign (built in _livehouse_stair)
            continue
        mbS = MB()
        mbS.box((bw - 0.7, 0.08, ARC_CEIL - 0.6), (bx, ARC_D + 0.04, (ARC_CEIL - 0.6) / 2 + ARC_Z), M.shutter)
        mbS.box((bw - 0.5, 0.3, 0.42), (bx, ARC_D - 0.08, ARC_CEIL - 0.3), M.shutter_box)
        mbS.obj(f"Shutter_{bn}_{bx:.0f}", col)

    # ------------------------------------------------------------------ street
    K.plane("Street", (120, 40), (0, -20, 0.0), M.street, col)
    for (xa, xb) in ((-38, PLAZA_X0), (SIDE_X1, 54)):
        K.box(f"Curb_{xa:.0f}", (xb - xa, 0.18, 0.16), ((xa + xb) / 2, -0.09, 0.08), M.curb, col)
        K.box(f"CurbLine_{xa:.0f}", (xb - xa, 0.1, 0.004), ((xa + xb) / 2, -0.28, 0.002), M.paint_r if night else M.paint_y, col)
    K.box("LaneLine", (92, 0.12, 0.004), (8, -6.5, 0.002), M.paint_y, col)
    env["corner"] = _corner(S, M, col, night)

    # scooters along the curb (perpendicular, rear to the curb)
    colors = ["#e8e6e0", "#1b1c1e", "#8a1f22", "#b9bcc0", "#6f9fb8", "#d9cfb4", "#2d3b4f", "#e8e6e0"]
    srcs = [scooter(M, c, f"Scooter_src{i}") for i, c in enumerate(colors)]
    xg = -33.0
    k = 0
    srnd = random.Random(77)
    while xg < 30.6:
        if not any(a <= xg <= b for (a, b) in scooter_skip):
            s = srcs[srnd.randrange(len(srcs))]
            inst(s, f"Scooter_{k}", (xg, -1.25 + srnd.uniform(-0.08, 0.08), 0.0),
                 rot=(0, 0, math.radians(srnd.uniform(-12, 12))), col=colI)
            k += 1
        xg += srnd.uniform(0.72, 0.95)
        if srnd.random() < 0.12:
            xg += srnd.uniform(1.0, 2.2)
    for i, (ax, ay, arot, ci) in enumerate(arcade_scooters):
        inst(srcs[ci % len(srcs)], f"ArcScooter_{i}", (ax, ay, ARC_Z), rot=(0, 0, math.radians(arot)), col=colI)

    # ------------------------------------------------------------------ rooftops
    tank_v = water_tank(M, "TankV_src")
    tank_h = water_tank(M, "TankH_src", horizontal=True)
    for bd in B:
        top = bd.top + 0.2
        r2 = random.Random(bd.seed + 5)
        cx = (bd.x0 + bd.x1) / 2
        if bd.name == "Main":
            for i, (tx, ty) in enumerate(((-2.4, 2.4), (-1.0, 2.6), (0.9, 2.3))):
                inst(tank_v, f"Tank_Main_{i}", (tx, ty, top), rot=(0, 0, 0.3 * i), col=colI)
            inst(tank_h, "TankH_Main", (3.4, 2.8, top), col=colI)
            _shed(M, col, 1.0, 5.8, 6.5, 11.6, top, 2.4, "Shed_Main", dark=True)
        else:
            nt = r2.randrange(1, 4)
            for i in range(nt):
                inst(tank_v, f"Tank_{bd.name}_{i}", (bd.x0 + 1.5 + r2.random() * (bd.x1 - bd.x0 - 3), r2.uniform(2.2, 4.0), top),
                     rot=(0, 0, r2.random()), col=colI)
            if r2.random() < 0.75:
                w = r2.uniform(4, (bd.x1 - bd.x0) - 1.5)
                x0 = bd.x0 + r2.uniform(0.4, (bd.x1 - bd.x0) - w - 0.4)
                _shed(M, col, x0, x0 + w, r2.uniform(4.5, 6.5), bd.depth - 0.4, top, r2.uniform(2.3, 2.8), f"Shed_{bd.name}")

    # ------------------------------------------------------------------ signs (illegible, glowing at night)
    st = 1.0 if night else 0.0
    signs = [
        # x, z0, height, depth, color, color2, stripe, circle
        (-6.0, 4.0, 5.2, 0.85, "#17d6c4", "#0a7f86", (0.62, 0.7, "#e9fff9"), (0.85, 0.09, "#ff3fa8")),
        (6.0, 3.9, 6.6, 0.9, "#f4f1ea", "#d8d2c6", (0.1, 0.22, "#d0202e"), (0.82, 0.12, "#2a4fd6")),
        (-14.0, 4.2, 4.2, 0.8, "#ff3aa8", "#9a1a6a", (0.3, 0.36, "#ffd9f0"), None),
        (14.0, 4.1, 7.5, 0.95, "#f6f3ec", "#e3dccd", (0.72, 0.84, "#1d58c9"), (0.3, 0.1, "#2a4fd6")),
        (-22.0, 3.9, 3.6, 0.75, "#ffb347", "#c45f17", None, (0.7, 0.12, "#fff2d8")),
        (26.0, 4.0, 4.5, 0.8, "#21c7ff", "#0b5ea8", (0.45, 0.52, "#e8faff"), None),
    ]
    sign_objs = []
    for i, (x, z0, hh, dd, c1, c2, stp, cir) in enumerate(signs):
        o = blade_sign(M, hh, dd, c1, c2, stp, cir, 7.0 * st + 0.0, f"Blade_{i}")
        o.location = (x, 0, z0)
        if not night:
            # daytime: unlit painted boxes
            mm = o.data.materials[0]
            bsdf = mm.node_tree.nodes["Principled BSDF"]
            for l in list(bsdf.inputs["Emission Color"].links):
                mm.node_tree.links.new(l.from_socket, bsdf.inputs["Base Color"])
            bsdf.inputs["Emission Strength"].default_value = 0.0
        sign_objs.append(o)
    # flat signboards over the arcade (2F apron), one per bay on some buildings
    boards = [(-10, "#0fb3a6", "#063f3f"), (-2.0, "#d8d4ca", "#a9a398"), (10, "#ff2f8f", "#5a0b35"), (-18, "#ffe08a", "#b07a1f"),
              (30, "#e9f2ff", "#9fb5d6")]
    for i, (x, c1, c2) in enumerate(boards):
        sm = sign_mat(f"Board_{i}_m", c1, c2, 4.5 * st, stripe=(0.15, 0.3, "#111214") if i % 2 else None)
        if not night:
            bsdf = sm.node_tree.nodes["Principled BSDF"]
            for l in list(bsdf.inputs["Emission Color"].links):
                sm.node_tree.links.new(l.from_socket, bsdf.inputs["Base Color"])
            bsdf.inputs["Emission Strength"].default_value = 0.0
        K.box(f"Board_{i}", (3.2, 0.18, 0.75), (x, -0.25, ARC_CEIL + 0.62), sm, col)
    env["signs"] = sign_objs

    # ------------------------------------------------------------------ her window + room
    hx, hf = HER["x"], HER["floor"]
    zf = floor_z(hf)
    sill = zf + HER["sill"]
    w1 = HER["w1x"]
    env["her_window"] = Vector((hx, 0.0, sill + HER["h"] / 2))           # W2, the desk window
    env["w1_window"] = Vector((w1, 0.0, sill + HER["h"] / 2))           # W1, the dining window
    env["her_sill"] = Vector((w1, 0.1, sill))                           # (W1 sill: the mother leans here)
    env["her_floor_z"] = zf
    env["w2_parts"] = _lin_window(M, col, "W2", hx, sill, "closed")
    env["w1_parts"] = _lin_window(M, col, "W1", w1, sill, "closed" if night else "open")
    if hero_room:
        env.update(_lin_flat(M, col, zf, night))

    # ------------------------------------------------------------------ arcade practicals
    if arcade_lights and night:
        _arcade_lights(M, col, env)

    # ------------------------------------------------------------------ small lightbox signs on pillars (arcade colour)
    for (px, c1, c2) in ((-10.0, "#ff3fae", "#a0205f"), (6.0, "#2fe0cf", "#0c7d78"), (14.0, "#2fe0cf", "#0c7d78"),
                         (18.0, "#ff3fae", "#a0205f"), (26.0, "#ffb347", "#c46a1a")):
        lm = sign_mat(f"Lightbox_{px}_m", c1, c2, 4.0 if night else 0.0, stripe=(0.2, 0.32, "#1a1418"), haxis="y")
        if not night:
            bsdf = lm.node_tree.nodes["Principled BSDF"]
            for l in list(bsdf.inputs["Emission Color"].links):
                lm.node_tree.links.new(l.from_socket, bsdf.inputs["Base Color"])
        K.box(f"Lightbox_{px}", (0.16, 0.55, 0.8), (px, 1.0, 2.55), lm, col)
        K.box(f"LightboxArm_{px}", (0.05, 0.4, 0.05), (px, 0.62, 2.95), M.alu_dark, col)
        if night:
            for sd in (-1, 1):
                ll = C.area_light(f"Lightbox_{px}_L{sd}", (px + sd * 0.1, 1.0, 2.55), (px + sd * 2.0, 1.4, 0.4), 25.0, c1, 0.5, size_y=0.8)
                ll.data.volume_factor = 0.15

    # ------------------------------------------------------------------ the flyer pillar (S06): pillar at x=-2
    env.update(_flyer_ledge(M, col, -2.0))

    # ------------------------------------------------------------------ city behind
    if city:
        _city(M, col, night)

    # ------------------------------------------------------------------ light & atmosphere
    if night:
        _night_lights(S, M, col, env, neon, fill_scale)
        if rain:
            rb = rain_box or ((-10, -14, 4), (10, -0.4, 24))
            make_rain("Rain", rb[0], rb[1], count=rain_count, speed=9.5, length=0.32, color="#c9d6e6", strength=0.06,
                      seed=11, col=col, wind=(0.6, 0.0), alpha=0.22, radius=0.0011)
        if haze:
            hz = C.volume_haze(S.sc, density=haze_density or 0.012, color=(0.75, 0.82, 0.9), anisotropy=0.5, size=70, center=(0, -10, 10))
            hz.scale = (70, 30, 30)
    else:
        _morning_lights(S, M, col, env)
        if haze:
            hz = C.volume_haze(S.sc, density=0.0055, color=(1.0, 0.92, 0.82), anisotropy=0.65, size=160, center=(0, 30, 20))
            hz.scale = (160, 120, 40)
        _steam(col)
    if hasattr(S.sc.eevee, "shadow_pool_size"):
        S.sc.eevee.shadow_pool_size = "1024"
    if hasattr(S.sc.eevee, "volumetric_end"):
        S.sc.eevee.volumetric_end = 120.0 if night else 220.0
        S.sc.eevee.volumetric_start = 0.5
    env.pop("_pillars", None)
    return env


def _room_card_src():
    """Open box behind a window (no front face): 2.2 w x 2.6 d x 2.75 h, origin at front-bottom centre."""
    bm = bmesh.new()
    w, d, h = 2.2, 2.6, 2.75
    v = [bm.verts.new(p) for p in [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, d, 0), (-w / 2, d, 0),
                                   (-w / 2, 0, h), (w / 2, 0, h), (w / 2, d, h), (-w / 2, d, h)]]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)):
        bm.faces.new([v[i] for i in f])
    me = bpy.data.meshes.new("RoomCard")
    bm.to_mesh(me); bm.free()
    me.materials.append(C.mat("room_default", "#202225"))
    o = bpy.data.objects.new("RoomCard_src", me)
    bpy.context.scene.collection.objects.link(o)
    o.hide_render = True; o.hide_viewport = True; o.location = (0, 0, -500)
    return o


def _shed(M, col, x0, x1, y0, y1, z, h, name, dark=False):
    mb = MB()
    mb.box((x1 - x0, y1 - y0, h), ((x0 + x1) / 2, (y0 + y1) / 2, z + h / 2), M.shed_roof if dark else M.shed)
    ang = 0.08
    mb.box((x1 - x0 + 0.3, y1 - y0 + 0.4, 0.04), ((x0 + x1) / 2, (y0 + y1) / 2, z + h + 0.12), M.shed_roof, rot=(ang, 0, 0))
    mb.box((0.9, 0.04, 2.0), (x0 + 1.0, y0 - 0.01, z + 1.0), M.iron_rust)
    mb.obj(name, col)


def _lin_window(M, col, name, cx, sill, state):
    """The Lins' aluminium sliding window, 1.2 x 1.1 m, glass at y 0.10, exactly as sets/apartment.py builds it
    (mirrored into street coordinates): outer frame 45 mm, two sashes on tracks y 0.12 (inner) / 0.08 (outer);
    'open' = the inner sash slides behind the outer one, opening the RIGHT half as seen from the street.
    White iron grille 15 cm outside the glass (y -0.05): flat-bar frame, returns to the wall at three heights,
    round bars every gw/11 (~12 cm), a band of ring curls at 0.62 of the grille height."""
    W, Hh = HER["w"], HER["h"]
    z0, z1 = sill, sill + Hh
    fr = 0.045
    gy = 0.10
    mb = MB()
    a = M.alu
    for size, loc in (((W, 0.09, fr), (cx, gy, z1 - fr / 2)), ((W, 0.09, fr), (cx, gy, z0 + fr / 2)),
                      ((fr, 0.09, Hh), (cx - W / 2 + fr / 2, gy, (z0 + z1) / 2)), ((fr, 0.09, Hh), (cx + W / 2 - fr / 2, gy, (z0 + z1) / 2))):
        mb.box(size, loc, a)
    mb.box((W + 0.1, 0.12, 0.03), (cx, 0.23, z0 - 0.015), C.mat("enamel_sill", "#e8e6df", rough=0.4))
    mb.box((W + 0.1, 0.14, 0.03), (cx, -0.05, z0 - 0.03), M.concrete)
    _lin_grille(mb, M.iron_white, cx, sill)
    mb.obj(f"{name}_frame", col)
    sashes = []
    sw = W / 2 + 0.03
    # sash 0: inner track (y 0.12), starts on the right half; sash 1: outer track (y 0.08), left half
    for i, (sx, sy) in enumerate(((cx + W / 2 - sw / 2, gy + 0.02), (cx - W / 2 + sw / 2, gy - 0.02))):
        if state == "open" and i == 0:
            sx = cx - W / 2 + sw / 2 + 0.02
        mbs = MB()
        for size, loc in (((sw, 0.03, 0.035), (0, 0, Hh / 2 - fr - 0.0175)), ((sw, 0.03, 0.035), (0, 0, -Hh / 2 + fr + 0.0175)),
                          ((0.035, 0.03, Hh - 2 * fr), (-sw / 2 + 0.0175, 0, 0)), ((0.035, 0.03, Hh - 2 * fr), (sw / 2 - 0.0175, 0, 0))):
            mbs.box(size, loc, a)
        mbs.box((sw - 0.06, 0.006, Hh - 2 * fr - 0.06), (0, 0, 0), M.glass)
        o = mbs.obj(f"{name}_sash{i}", col)
        o.location = (sx, sy, (z0 + z1) / 2)
        sashes.append(o)
    return sashes


def _lin_grille(mb, iron, cx, sill):
    W, Hh = HER["w"], HER["h"]
    gw, gh = W + 0.1, Hh + 0.1
    x0, x1 = cx - gw / 2, cx + gw / 2
    z0, z1 = sill - 0.05, sill + Hh + 0.05
    y = -0.05
    fb = 0.022
    for size, loc in (((gw, 0.012, fb), (cx, y, z1)), ((gw, 0.012, fb), (cx, y, z0)),
                      ((fb, 0.012, gh), (x0, y, (z0 + z1) / 2)), ((fb, 0.012, gh), (x1, y, (z0 + z1) / 2))):
        mb.box(size, loc, iron)
    for xx in (x0, x1):
        for zz in (z0, (z0 + z1) / 2, z1):
            mb.box((0.012, 0.07, 0.012), (xx, y / 2 + 0.005, zz), iron)
    n = int(round(gw / 0.12))
    for i in range(1, n):
        mb.cyl(0.006, gh, (x0 + i * gw / n, y, (z0 + z1) / 2), iron, segs=8)
    zb = z0 + gh * 0.62
    for dz in (-0.06, 0.06):
        mb.box((gw, 0.01, 0.016), (cx, y, zb + dz), iron)
    for i in range(n):
        xc = x0 + (i + 0.5) * gw / n
        pts = [(xc + 0.034 * math.cos(2 * math.pi * k / 20), y, zb + 0.034 * math.sin(2 * math.pi * k / 20)) for k in range(21)]
        mb.tube(pts, 0.0045, iron, segs=6)


def _lin_flat(M, col, zf, night):
    """Interior behind W2 (her room) and W1 (dining), laid out like sets/apartment.py (mirrored): her desk under W2,
    chair behind it (she faces the window), white LED lamp at the desk's left end (seen from the street), workbook
    stacks; the dining's round table 1.7 m behind W1. Returns anchors."""
    out = {}
    D = 2.78                    # room depth (apartment: north rooms y 2.42..5.2)
    y0, y1 = 0.2, 0.2 + D
    xa, xp0, xp1, xb = LIN_C - 3.0, LIN_C + 0.0, LIN_C + 0.12, LIN_C + 3.6     # her room xa..xp0, dining xp1..xb
    Hc = 2.7
    wall = C.mat("lin_wall", "#a9b3a8" if night else "#cdb796", rough=0.85)
    floorm = K.wood("lin_floor", "#6a5240", "#4a3626", 3.0, 0.5)
    mb = MB()
    mb.box((xb - xa, D, 0.04), ((xa + xb) / 2, (y0 + y1) / 2, zf - 0.02), floorm)
    mb.box((xb - xa, D, 0.04), ((xa + xb) / 2, (y0 + y1) / 2, zf + Hc + 0.02), C.mat("lin_ceiling", "#c9ccc4", rough=0.9))
    mb.box((xb - xa, 0.05, Hc), ((xa + xb) / 2, y1 + 0.025, zf + Hc / 2), wall)
    mb.box((0.05, D, Hc), (xa - 0.025, (y0 + y1) / 2, zf + Hc / 2), wall)
    mb.box((0.05, D, Hc), (xb + 0.025, (y0 + y1) / 2, zf + Hc / 2), wall)
    mb.box((xp1 - xp0, D, Hc), ((xp0 + xp1) / 2, (y0 + y1) / 2, zf + Hc / 2), wall)        # partition
    mb.obj("LinShell", col)
    holes = [(c - HER["w"] / 2, c + HER["w"] / 2, zf + HER["sill"], zf + HER["sill"] + HER["h"]) for c in (HER["x"], HER["w1x"])]
    _facade("LinInnerWall", xa, xb, zf, zf + Hc, holes, wall, col, y=y0 + 0.001, reveal=0.0005)
    # ---- her room: desk under W2 (x -0.65..0.65, y 0.21..0.76), drawers on the left, chair, books, lamp
    deskm = K.wood("lin_desk", "#8b6b4e", "#6a4e36", 5.0, 0.45)
    dz = zf + 0.75
    mb = MB()
    mb.box((1.3, 0.55, 0.03), (0.0, 0.485, dz - 0.015), deskm)
    mb.box((0.4, 0.53, 0.72), (-0.44, 0.485, zf + 0.36), deskm)
    mb.box((0.03, 0.53, 0.72), (0.63, 0.485, zf + 0.36), deskm)
    rr = random.Random(5)
    papers = [C.mat(f"lin_book_{i}", c, rough=0.8) for i, c in enumerate(["#d8d2c4", "#c3cbd0", "#b9a98e", "#e6e1d6", "#8a9aa8", "#a65a4a"])]
    for (bx, by, n) in ((0.56, 0.62, 13), (0.52, 0.34, 9), (0.08, 0.32, 8), (-0.5, 0.51, 5)):
        zz = dz
        for k in range(n):
            th = rr.uniform(0.012, 0.03)
            mb.box((0.21 + rr.uniform(-0.02, 0.02), 0.28 + rr.uniform(-0.02, 0.02), th), (bx, by, zz + th / 2),
                   papers[rr.randrange(len(papers))], rot=(0, 0, rr.uniform(-0.06, 0.06)))
            zz += th
    mb.box((0.42, 0.3, 0.008), (-0.02, 0.56, dz + 0.004), papers[3], rot=(0, 0, 0.05))          # open exam book
    chairm = C.mat("lin_chair", "#3b3d40", rough=0.6)
    cxh, cyh = 0.0, 1.04
    mb.box((0.42, 0.4, 0.04), (cxh, cyh, zf + 0.46), chairm)
    mb.box((0.4, 0.04, 0.44), (cxh, cyh + 0.2, zf + 0.7), chairm)
    for lx in (cxh - 0.18, cxh + 0.18):
        for ly in (cyh - 0.17, cyh + 0.17):
            mb.box((0.03, 0.03, 0.45), (lx, ly, zf + 0.225), M.alu_dark)
    # bed along her room's far wall, a wardrobe (dark shapes only)
    mb.box((0.95, 1.9, 0.45), (xa + 0.55, y1 - 1.05, zf + 0.225), C.mat("lin_bed", "#7d8a96", rough=0.9))
    mb.box((0.6, 0.55, 1.9), (xa + 0.35, y0 + 0.35, zf + 0.95), deskm)
    # ---- dining: round table (r 0.5) 1.7 m behind W1, stools, rice cooker on a cabinet
    w1 = HER["w1x"]
    tbl = K.wood("lin_table", "#7a5a40", "#5a402c", 4.0, 0.4)
    ty = 5.4 - 3.50
    mb.cyl(0.5, 0.04, (w1, ty, zf + 0.72), tbl, segs=40)
    mb.cyl(0.05, 0.7, (w1, ty, zf + 0.35), M.alu_dark, segs=12)
    for ang in (30, 150, 270):
        a_ = math.radians(ang)
        mb.cyl(0.17, 0.04, (w1 + 0.68 * math.cos(a_), ty + 0.68 * math.sin(a_), zf + 0.45), chairm, segs=20)
        mb.cyl(0.02, 0.44, (w1 + 0.68 * math.cos(a_), ty + 0.68 * math.sin(a_), zf + 0.22), M.alu_dark, segs=8)
    mb.box((0.9, 0.45, 0.85), (xb - 0.5, y1 - 0.3, zf + 0.425), deskm)
    mb.obj("LinFurniture", col)
    rc = K.cyl("RiceCooker", 0.14, 0.24, (xb - 0.5, y1 - 0.3, zf + 0.97), C.mat("ricecooker", "#d9d4c8", rough=0.4), col)
    K.sphere("RiceCooker_pilot", 0.008, (xb - 0.5, y1 - 0.44, zf + 0.92), C.emissive("pilot", "#ff7a1a", 25.0), col)
    # desk lamp (white LED arm lamp) at the desk's left end, head over the exam book
    lamp_m = C.mat("lin_lamp", "#e9eae6", rough=0.35)
    mbl = MB()
    bxl, byl = -0.53, 0.33
    head = Vector((-0.16, 0.48, dz + 0.47))
    mbl.cyl(0.07, 0.02, (bxl, byl, dz + 0.01), lamp_m, segs=20)
    mid = Vector((bxl, byl, dz + 0.4))
    mbl.tube([(bxl, byl, dz + 0.02), tuple(mid), tuple(head + Vector((-0.1, 0, 0.02)))], 0.009, lamp_m, segs=6)
    mbl.box((0.26, 0.07, 0.025), tuple(head), lamp_m)
    mbl.obj("DeskLamp", col)
    K.box("DeskLamp_glow", (0.22, 0.05, 0.004), (head.x, head.y, head.z - 0.014), C.emissive("lamp_led", "#f3f8ff", 30.0 if night else 0.0), col)
    out.update({
        "lamp_head": head, "desk_top_z": dz, "seat": Vector((cxh, cyh, zf)), "chair": Vector((cxh, cyh, zf + 0.48)),
        "desk": Vector((0.0, 0.485, dz)), "book_open": Vector((-0.02, 0.56, dz + 0.008)),
        "table_top": Vector((w1, ty, zf + 0.74)), "mother_spot": Vector((w1 + 0.3, 0.62, zf)),
    })
    if night:
        l = C.spot_light("DeskLampLight", head + Vector((0, 0, -0.02)), (head.x - 0.03, head.y + 0.1, dz), 220.0, "#eef4ff",
                         angle=125, blend=0.7, radius=0.03)
        l.data.volume_factor = 0.1
        b = C.area_light("DeskBounce", (0.0, 1.3, zf + 2.55), (0.0, 0.8, zf), 90.0, "#dfe9f2", 1.4)
        b.data.volume_factor = 0.05
        out["lamp_light"] = l
        # the dining is dark (ring light off at this moment); a faint hallway spill from the back
        h = C.area_light("DiningSpill", (w1 + 0.4, y1 - 0.1, zf + 2.0), (w1, y0, zf + 0.8), 4.0, "#bfd8cf", 1.0)
        h.data.volume_factor = 0.0
    else:
        # the phone propped against the soy sauce on the table (her performance), its glow faint behind the mother
        soy = K.cyl("SoySauce", 0.03, 0.17, (w1 - 0.12, ty + 0.12, zf + 0.825), C.mat("soy", "#2a1408", rough=0.2), col)
        ph = K.box("TablePhone", (0.072, 0.008, 0.15), (w1 - 0.12, ty + 0.06, zf + 0.81), C.mat("phone_case", "#1a1a1e", 0.35), col)
        scr = K.box("TablePhone_scr", (0.066, 0.002, 0.142), (w1 - 0.12, ty + 0.055, zf + 0.81), C.emissive("phone_glow", "#ffd9a0", 8.0), col)
        for o in (ph, scr):
            o.rotation_euler = (math.radians(-16), 0, 0)
        K.cyl("FruitPlate", 0.11, 0.015, (w1 + 0.15, ty - 0.05, zf + 0.75), C.mat("plate", "#eceae4", rough=0.3), col)
    return out


def _flyer_ledge(M, col, px):
    """A small grey meter box bolted to the -X face of the arcade pillar at x=px; flyers sit on its top."""
    top = 1.06
    mb = MB()
    boxm = C.mat("meterbox", "#7d817f", rough=0.5, metal=0.3)
    mb.box((0.26, 0.34, 0.42), (px - 0.3 - 0.13, 0.36, top - 0.21), boxm)
    mb.box((0.27, 0.35, 0.02), (px - 0.3 - 0.13, 0.36, top - 0.01), C.mat("meterbox_lid", "#6a6e6c", rough=0.45, metal=0.3))
    mb.obj("FlyerLedge", col)
    return {"flyer_stack": Vector((px - 0.3 - 0.13, 0.36, top)), "flyer_pillar_x": px}


def _livehouse_stair(M, col, x0, x1, y0, y1, night):
    """Opening in the arcade floor; steps down toward +X; a tiled low wall on the street side; light from below."""
    mb = MB()
    lw = tile_mat("stair_wall_tile", "#6e7f7a", tile=0.1, wet=0.3, streak=0.2, seed=21)
    stepm = C.mat("stair_step", "#5d5a55", rough=0.6)
    # low wall (street side) and the end wall at the head (x0) is open (entrance)
    mb.box((x1 - x0 + 0.12, 0.12, 1.08), ((x0 + x1) / 2 + 0.06, y0 - 0.06, ARC_Z + 0.54 - 0.0), lw)
    mb.box((x1 - x0 + 0.16, 0.18, 0.04), ((x0 + x1) / 2 + 0.06, y0 - 0.06, ARC_Z + 1.1), M.concrete)
    for k in range(5):
        mb.box((0.035, 0.035, 0.32), (x0 + 0.05 + k * (x1 - x0) / 4, y0 - 0.06, ARC_Z + 1.28), M.iron_green)
    mb.cyl(0.022, x1 - x0 + 0.1, ((x0 + x1) / 2, y0 - 0.06, ARC_Z + 1.44), M.iron_green, rot=(0, math.pi / 2, 0), segs=10)
    # pit walls (go down)
    depth = 3.4
    mb.box((x1 - x0 + 2.0, 0.1, depth), ((x0 + x1) / 2 + 1.0, y0 - 0.06, ARC_Z - depth / 2 - 0.0), lw)
    mb.box((x1 - x0 + 2.0, 0.1, depth), ((x0 + x1) / 2 + 1.0, y1 + 0.08, ARC_Z - depth / 2 - 0.002), lw)
    mb.box((0.1, y1 - y0 + 0.2, depth), (x0 - 0.05, (y0 + y1) / 2, ARC_Z - depth / 2), lw)
    # steps down toward +X
    rise, run = 0.2, 0.25
    n = 13
    for i in range(n):
        top = ARC_Z - (i + 1) * rise
        mb.box((run, y1 - y0, 0.2), (x0 + i * run + run / 2, (y0 + y1) / 2, top - 0.1), stepm)
        mb.box((run + 0.02, y1 - y0, 0.02), (x0 + i * run + run / 2, (y0 + y1) / 2, top + 0.0), C.mat("nosing", "#8a8780", rough=0.4, metal=0.3))
    # bottom landing + door
    xb = x0 + n * run
    mb.box((1.4, y1 - y0, 0.2), (xb + 0.7, (y0 + y1) / 2, ARC_Z - n * rise - 0.1), stepm)
    door = C.mat("livehouse_door", "#2a1e1a", rough=0.5)
    mb.box((0.06, 0.95, 2.05), (xb + 1.35, (y0 + y1) / 2, ARC_Z - n * rise + 1.02), door)
    # ceiling over the lower stair (under the arcade floor)
    mb.box((x1 - x0 + 2.0, y1 - y0 + 0.2, 0.2), ((x1 + xb + 1.4) / 2, (y0 + y1) / 2, ARC_Z - 0.75), M.slab)
    # frontage wall above the opening (instead of a shutter) with the open-mic poster and a small light sign
    wall = tile_mat("livehouse_front", "#2f3236", tile=0.12, wet=0.2, streak=0.2, seed=33)
    mb.box((4.0 - 0.6, 0.1, ARC_CEIL - ARC_Z), ((x0 + x1) / 2 - 0.3, 3.55, ARC_Z + (ARC_CEIL - ARC_Z) / 2), wall)
    mb.obj("LivehouseStair", col)
    # poster: the same open-mic flyer image (microphone), pasted at the stair head
    import props as P
    for k, (px, pz, s) in enumerate(((x0 + 0.35, ARC_Z + 1.55, 2.2), (x0 + 0.95, ARC_Z + 1.62, 2.2))):
        fl = P.flyer(f"Poster_{k}", "flat")
        fl.modifiers["Curl"].angle = 0.0
        fl.scale = (s, s, s)
        fl.location = (px, ARC_D - 0.005, pz)
        fl.rotation_euler = (math.radians(90), 0, 0)
        for c in fl.users_collection:
            c.objects.unlink(fl)
        col.objects.link(fl)
    # the street door at the top of the stair: a framed metal door across the head (x = x0), hinged on the wall side.
    # Default: open, folded back against the shop wall (S19). Shots key env["stair_door"].rotation_euler.z.
    dm = C.mat("lh_door_metal", "#3d4448", rough=0.45, metal=0.5)
    fr = MB()
    fr.box((0.08, 0.08, 2.15), (x0 - 0.04, y0 - 0.04, ARC_Z + 1.075), dm)
    fr.box((0.08, y1 - y0 + 0.16, 0.1), (x0 - 0.04, (y0 + y1) / 2, ARC_Z + 2.15), dm)
    fr.obj("LH_doorframe", col)
    piv = bpy.data.objects.new("LH_doorpivot", None); col.objects.link(piv)
    piv.location = (x0 - 0.04, y1 - 0.02, ARC_Z)
    lf = MB()
    w = y1 - y0 - 0.06
    lf.box((0.045, w, 2.04), (0.0, -w / 2, 1.04), dm)
    lf.box((0.05, w - 0.25, 0.9), (0.0, -w / 2, 1.45), C.mat("lh_door_glass", "#9fb3c0", rough=0.15, alpha=0.6))
    lf.box((0.06, 0.04, 0.18), (-0.04, -w + 0.1, 1.0), M.chrome)
    leaf = lf.obj("LH_doorleaf", col)
    leaf.parent = piv
    piv.rotation_euler = (0, 0, math.radians(-92))      # open against the wall (toward -X)
    # light sign over the opening (illegible glowing box)
    sm = sign_mat("LH_sign", "#ffb85c", "#d9782a", 5.0 if night else 0.0, stripe=(0.38, 0.62, "#2a1a12"))
    K.box("LH_sign", (0.9, 0.14, 0.42), (x0 + 1.9, ARC_D - 0.1, ARC_CEIL - 0.45), sm, col)
    # light from below (warm white from the door, a dim bulb mid-stair)
    if night:
        l1 = C.area_light("LH_door_glow", (xb + 1.2, (y0 + y1) / 2, ARC_Z - n * rise + 1.6), (x0, (y0 + y1) / 2, ARC_Z + 1.0),
                          140.0, "#ffe7c4", 0.9)
        l1.data.volume_factor = 0.3
        bulb = C.point_light("LH_bulb", (x0 + 1.2, y1 - 0.2, ARC_Z - 0.35), 25.0, "#ffd8a0", 0.03)
        bulb.data.volume_factor = 0.3
        K.sphere("LH_bulb_glass", 0.035, (x0 + 1.2, y1 - 0.2, ARC_Z - 0.35), C.emissive("bulb_m", "#ffe1b0", 40.0), col)
        l2 = C.area_light("LH_up", (x0 + 1.4, (y0 + y1) / 2, ARC_Z - 0.6), (x0 + 1.4, y1 + 0.1, ARC_Z + 1.4), 260.0, "#f4eee2", 1.6)
        l2.data.volume_factor = 0.2


def _arcade_lights(M, col, env):
    # fluorescent tubes under the arcade ceiling (some bays), cold cyan-grey
    for i, x in enumerate((-30, -18, -10, 2.0, 8, 16, 24, 29.2)):
        t = K.tube_light(f"ArcTube_{i}", 1.2, (x, 1.4, ARC_CEIL - 0.05), color="#d9f2ea", strength=14.0, col=col, light_energy=None)
        l = C.area_light(f"ArcTube_{i}_L", (x, 1.4, ARC_CEIL - 0.12), (x, 1.4, 0), 70.0, "#cfeee6", 1.2, size_y=0.12)
        l.data.volume_factor = 0.15
    # the warm bulb over a closed shutter (S06), left of the flyer pillar
    bx, bz = -3.75, 2.42
    K.sphere("ShutterBulb", 0.035, (bx, ARC_D - 0.35, bz), C.emissive("shutter_bulb", "#ffcf8f", 60.0), col)
    K.cyl("ShutterBulb_wire", 0.004, ARC_CEIL - bz, (bx, ARC_D - 0.35, (ARC_CEIL + bz) / 2), C.mat("wire", "#111111"), col)
    l = C.point_light("ShutterBulbLight", (bx, ARC_D - 0.42, bz - 0.03), 30.0, "#ffb86b", 0.04)
    l.data.volume_factor = 0.3
    env["warm_bulb"] = Vector((bx, ARC_D - 0.35, bz))
    # a convenience store glow further down (open), cold white
    K.box("Store_glow", (3.0, 0.05, 2.4), (-26, ARC_D + 0.02, ARC_Z + 1.3), C.emissive("store_m", "#dfeef8", 1.6), col)
    s = C.area_light("Store_L", (-26, ARC_D - 0.2, 1.8), (-26, -2, 0.3), 150.0, "#e6f2ff", 2.8, size_y=2.0)
    s.data.volume_factor = 0.2


def _night_lights(S, M, col, env, neon, fill_scale=1.0):
    # sky glow: low, dark teal-grey with a hint of magenta city glow
    sky_world(S.sc, "#06080e", "#2a3342", "#0a0b0e", strength=1.0, warm_dir=(0, 1, 0.08), warm="#3a1a30")
    if neon:
        for (x, z, c, e, aim_y) in ((-6.0, 6.0, "#19d8c6", 900, 0.0), (6.0, 7.0, "#fff4ea", 700, 0.0),
                                    (-14.0, 6.0, "#ff36a6", 900, 0.0), (14.0, 7.5, "#eaf0ff", 700, 0.0),
                                    (-22.0, 5.5, "#ffa64a", 500, 0.0), (26.0, 6.0, "#28b8ff", 700, 0.0)):
            for sd in (-1, 1):
                l = C.area_light(f"Neon_{x}_{sd}", (x + sd * 0.35, -0.7, z), (x + sd * 3.0, -1.0, z - 1.0), e * 4.0, c, 0.6, size_y=3.0)
                l.data.volume_factor = 0.6
        # signboard spill onto the street/arcade
        for (x, c, e) in ((-10, "#14c2b0", 500), (10, "#ff2f8f", 500), (-18, "#ffd27a", 300), (-2.0, "#e8e4da", 260), (30, "#dfeaff", 300)):
            l = C.area_light(f"BoardSpill_{x}", (x, -0.7, ARC_CEIL + 0.5), (x, -3.5, 0.0), e * 3.0, c, 3.0, size_y=0.6)
            l.data.volume_factor = 0.4
    # street light (cold LED) on a pole across the street side, over the road
    pole_m = C.mat("pole", "#3a3d40", rough=0.5, metal=0.6)
    K.cyl("StreetPole", 0.09, 8.5, (-9.0, -0.5, 4.25), pole_m, col)
    K.box("StreetArm", (0.1, 2.2, 0.1), (-9.0, -1.6, 8.4), pole_m, col)
    K.box("StreetHead", (0.3, 0.6, 0.12), (-9.0, -2.7, 8.35), C.emissive("streethead", "#e9f1ff", 25.0), col)
    l = C.spot_light("StreetLED", (-9.0, -2.7, 8.25), (-9.0, -3.5, 0), 3500, "#dfe9ff", angle=95, blend=0.5, radius=0.2)
    l.data.volume_factor = 0.5
    l2 = C.spot_light("StreetLED2", (22.0, -2.7, 8.25), (22.0, -3.5, 0), 2500, "#dfe9ff", angle=95, blend=0.5, radius=0.2)
    l2.data.volume_factor = 0.5
    K.cyl("StreetPole2", 0.09, 8.5, (22.0, -0.5, 4.25), pole_m, col)
    K.box("StreetArm2", (0.1, 2.2, 0.1), (22.0, -1.6, 8.4), pole_m, col)
    K.box("StreetHead2", (0.3, 0.6, 0.12), (22.0, -2.7, 8.35), C.emissive("streethead2", "#e9f1ff", 25.0), col)
    # cold moon-ish fill on the upper facades so the wall of windows reads (rain sky)
    f = C.area_light("CityGlow", (0, -45, 14), (0, 0, 9), 22000 * fill_scale, "#55688a", 60, size_y=24)
    f.data.volume_factor = 0.0
    r = C.area_light("RoofRim", (0, 40, 30), (0, 0, 16), 16000 * fill_scale, "#6a7ea0", 40, size_y=10)
    r.data.volume_factor = 0.0
    # rooftop billboard on a building behind: rims the water tanks, a graphic glow in the opening frame
    bb_m = sign_mat("Billboard_m", "#ff4fae", "#b0206e", 5.0, stripe=(0.12, 0.22, "#ffe6f4"), circle=(0.62, 0.22, "#ffffff"))
    K.box("Billboard", (7.0, 0.3, 2.8), (8.5, 19.0, 21.4), bb_m, col)
    lat = C.mat("lattice", "#202224", rough=0.6, metal=0.5)
    for bx in (5.5, 8.5, 11.5):
        K.box(f"BillboardLeg_{bx}", (0.15, 0.15, 3.0), (bx, 19.3, 18.6), lat, col)
    r = C.area_light("BillboardLight", (8.5, 18.6, 21.4), (2.0, 2.0, 17.0), 3200, "#ff5ab4", 7.0, size_y=2.8)
    r.data.volume_factor = 0.4
    r.data.volume_factor = 0.0


def _morning_lights(S, M, col, env):
    sun_dir = Vector((0.72, 0.6, -0.34)).normalized()   # light travels toward +X +Y, down: sun low at front-left
    sky_world(S.sc, "#5d8aa6", "#e6c6a0", "#5f5954", strength=0.8, warm_dir=(-sun_dir.x, -sun_dir.y, -sun_dir.z), warm="#ffcf8f")
    l = bpy.data.lights.new("Sun", "SUN")
    l.energy = 3.2
    l.color = C.srgb("#ffc27c")[:3]
    l.angle = math.radians(1.2)
    l.volume_factor = 1.0
    o = bpy.data.objects.new("Sun", l)
    S.sc.collection.objects.link(o)
    o.rotation_euler = sun_dir.to_track_quat("-Z", "Y").to_euler()
    env["sun"] = o
    # warm interior of her room (sun spill and a warm bounce) so the open window reads as the warm square
    hx = HER["w1x"]
    zf = floor_z(HER["floor"])
    a = C.area_light("HerRoomWarm", (hx + 0.2, 2.4, zf + 2.5), (hx, 0.6, zf + 0.9), 650.0, "#ffaa55", 1.6)
    a.data.volume_factor = 0.0
    b = C.area_light("HerRoomSunPatch", (hx - 0.1, 0.05, zf + 1.9), (hx + 0.6, 2.4, zf + 0.4), 70.0, "#ffd39a", 0.5, size_y=0.3)
    b.data.volume_factor = 0.0
    c2 = C.area_light("DeskRoomDay", (0.0, 2.0, zf + 2.5), (0.0, 0.5, zf + 0.8), 120.0, "#ffd8a8", 1.4)
    c2.data.volume_factor = 0.0
    env["warm_room"] = a


def _city(M, col, night):
    """Blocks behind (y 13..160) with window grids; seeded."""
    rnd = random.Random(42)
    wm = bpy.data.materials.new("city_blocks")
    wm.use_nodes = True
    nt = wm.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    add = N.new("ShaderNodeMath"); add.operation = "ADD"; L.new(sep.outputs[0], add.inputs[0]); L.new(sep.outputs[1], add.inputs[1])
    comb = N.new("ShaderNodeCombineXYZ"); L.new(add.outputs[0], comb.inputs[0]); L.new(sep.outputs[2], comb.inputs[1])
    br = N.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 3.0
    br.inputs["Row Height"].default_value = 3.0
    br.inputs["Mortar Size"].default_value = 0.8
    br.inputs["Color1"].default_value = (0, 0, 0, 1)
    br.inputs["Color2"].default_value = (1, 1, 1, 1)
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    L.new(comb.outputs[0], br.inputs["Vector"])
    gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.78
    L.new(br.outputs["Color"], gt.inputs[0])
    winmask = N.new("ShaderNodeMath"); winmask.operation = "LESS_THAN"; winmask.inputs[1].default_value = 0.5
    L.new(br.outputs["Fac"], winmask.inputs[0])
    lit = N.new("ShaderNodeMath"); lit.operation = "MULTIPLY"; L.new(gt.outputs[0], lit.inputs[0]); L.new(winmask.outputs[0], lit.inputs[1])
    base = N.new("ShaderNodeMix"); base.data_type = "RGBA"
    L.new(winmask.outputs[0], base.inputs["Factor"])
    base.inputs["A"].default_value = C.srgb("#5c5a55" if not night else "#1d1f22")
    base.inputs["B"].default_value = C.srgb("#3a4146" if not night else "#0d0f12")
    L.new(base.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.7
    if night:
        ec = N.new("ShaderNodeMix"); ec.data_type = "RGBA"
        L.new(br.outputs["Color"], ec.inputs["Factor"])
        ec.inputs["A"].default_value = C.srgb("#7fa0d8")
        ec.inputs["B"].default_value = C.srgb("#e6d6b8")
        L.new(ec.outputs["Result"], b.inputs["Emission Color"])
        em = N.new("ShaderNodeMath"); em.operation = "MULTIPLY"; em.inputs[1].default_value = 0.7
        L.new(lit.outputs[0], em.inputs[0]); L.new(em.outputs[0], b.inputs["Emission Strength"])
    roofm = C.mat("city_roof", "#3a3a38" if night else "#77736a", rough=0.8)
    mb = MB()
    for row in range(9):
        y = 16 + row * 13 + rnd.uniform(-2, 2)
        x = -90.0
        while x < 90:
            w = rnd.uniform(7, 16)
            d = rnd.uniform(8, 11)
            hgt = rnd.uniform(11, 20) + row * rnd.uniform(1.5, 4.0) * (1 if rnd.random() < 0.6 else 0.3)
            if rnd.random() < 0.06:
                hgt *= 2.2
            gap = (x < SIDE_X1 - 0.5 and x + w > SIDE_X0_FAR + 0.5) and y < 70     # keep the side street open
            target = MB() if gap else mb
            target.box((w - 0.3, d, hgt), (x + w / 2, y + d / 2, hgt / 2), wm)
            target.box((w - 0.2, d + 0.1, 0.3), (x + w / 2, y + d / 2, hgt + 0.15), roofm)
            if rnd.random() < 0.45:
                target.cyl(0.5, 1.2, (x + rnd.uniform(1, w - 1), y + rnd.uniform(1, d - 1), hgt + 1.0), M.tank, segs=12)
            if rnd.random() < 0.35:
                sw = rnd.uniform(3, w - 1)
                target.box((sw, d * 0.5, 2.3), (x + 0.5 + sw / 2, y + d * 0.6, hgt + 1.15), M.shed_roof if rnd.random() < 0.5 else M.shed)
            if gap:
                target.bm.free()
            x += w
    mb.obj("City", col)


def _steam(col):
    """Thin rising steam over the wet roofs (morning): low-density volume with noise, drifting up."""
    m = bpy.data.materials.new("steam")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    nt.nodes.remove(N["Principled BSDF"])
    v = N.new("ShaderNodeVolumePrincipled")
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.2, 1.2, 0.6)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 3
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    gr = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], gr.inputs[0])
    fall = N.new("ShaderNodeMapRange"); fall.inputs["From Min"].default_value = 0.0; fall.inputs["From Max"].default_value = 1.0
    fall.inputs["To Min"].default_value = 1.0; fall.inputs["To Max"].default_value = 0.0
    L.new(gr.outputs[2], fall.inputs["Value"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = 0.52; rr.inputs["From Max"].default_value = 0.75
    rr.inputs["To Min"].default_value = 0.0; rr.inputs["To Max"].default_value = 0.35
    L.new(nz.outputs["Fac"], rr.inputs["Value"])
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(rr.outputs["Result"], mu.inputs[0]); L.new(fall.outputs["Result"], mu.inputs[1])
    L.new(mu.outputs[0], v.inputs["Density"])
    v.inputs["Color"].default_value = (1.0, 0.95, 0.88, 1)
    v.inputs["Anisotropy"].default_value = 0.6
    L.new(v.outputs[0], N["Material Output"].inputs["Volume"])
    # drift upward: animate the mapping location (linear, seek-safe)
    for f, z in ((1, 0.0), (400, -2.4)):
        mp.inputs["Location"].default_value = (0, 0, z)
        mp.inputs["Location"].keyframe_insert("default_value", frame=f)
    act = nt.animation_data.action
    from anim import _fcurves
    for fc in _fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    for i, (x, y, z, sx, sy) in enumerate(((-1.0, 6.0, 16.0, 9.0, 8.0), (10.0, 6.0, 15.0, 7.0, 7.0), (-12.0, 6.0, 21.0, 6.0, 7.0))):
        o = K.box(f"Steam_{i}", (sx, sy, 2.4), (x, y, z + 1.3), m, col)
        o.visible_shadow = False


# ============================================================================ shared posing helpers (my shots)
def sit_down(arm, seat_top_z, lean=12.0, arms="desk"):
    """Seated pose for an MPFB rig: lowers the pelvis so the hips rest at seat_top_z (world), thighs forward,
    calves down, spine leaning toward a desk. Directions are in the character frame (forward = -Y)."""
    import anim as A
    from mathutils import Vector as V
    pb = arm.pose.bones["pelvis"]
    bpy.context.view_layer.update()           # flush pending action re-evaluation before resetting
    A.reset_pose(arm)
    hip_rest = (arm.matrix_world @ arm.data.bones["pelvis"].head_local).z
    dz = (seat_top_z + 0.09) - hip_rest
    pb.location = arm.data.bones["pelvis"].matrix_local.to_3x3().inverted() @ V((0, 0, dz))
    pose = {
        "thigh_l": ("dir", (0.1, -1, -0.2)), "calf_l": ("dir", (0.02, -0.15, -1)), "foot_l": ("dir", (0, -1, -0.45)),
        "thigh_r": ("dir", (-0.1, -1, -0.2)), "calf_r": ("dir", (-0.02, -0.12, -1)), "foot_r": ("dir", (0, -1, -0.45)),
        "spine_01": ("rot", (lean * 0.2, 0, 0)), "spine_02": ("rot", (lean * 0.45, 0, 0)), "spine_03": ("rot", (lean * 0.35, 0, 0)),
        "neck_01": ("rot", (8, 0, 0)), "head": ("rot", (14, 0, 0)),
    }
    if arms == "desk":
        pose.update({
            "upperarm_l": ("dir", (0.22, -0.75, -0.62)), "lowerarm_l": ("dir", (-0.5, -1, 0.02)),
            "upperarm_r": ("dir", (-0.22, -0.75, -0.62)), "lowerarm_r": ("dir", (0.42, -1, 0.04)),
            "hand_l": ("dir", (-0.45, -1, -0.1)), "hand_r": ("dir", (0.3, -1, -0.1)),
        })
    A.apply_pose(arm, pose)
    A.hand_shape(arm, "l", 0.35, thumb=0.3)
    A.hand_shape(arm, "r", 0.55, thumb=0.5)
    return pose


# ============================================================================ local rain (kit.rain uses the pre-5.x
# MeshLine socket name "End Location"; in Blender 5.2 it is "Offset". Same algorithm otherwise.)
def make_rain(name, bounds_min, bounds_max, count=6000, speed=9.0, length=0.35, color="#cfd8e6", strength=0.8,
         seed=3, col=None, wind=(0.4, 0.0), alpha=0.35, radius=0.0018):
    import bmesh as _bm
    mn, mx = Vector(bounds_min), Vector(bounds_max)
    size = mx - mn
    me = bpy.data.meshes.new(name)
    o = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(o)
    o.location = mn
    rnd = random.Random(seed)
    bm = _bm.new()
    for i in range(count):
        bm.verts.new((rnd.random() * size.x, rnd.random() * size.y, rnd.random() * size.z))
    bm.to_mesh(me)
    bm.free()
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
    wx = N.new("ShaderNodeMath"); wx.operation = "MULTIPLY_ADD"; wx.inputs[1].default_value = wind[0] / max(speed, 0.1)
    L.new(md.outputs[0], wx.inputs[0]); L.new(sep.outputs["X"], wx.inputs[2])
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(wx.outputs[0], comb.inputs["X"]); L.new(sep.outputs["Y"], comb.inputs["Y"]); L.new(md.outputs[0], comb.inputs["Z"])
    setp = N.new("GeometryNodeSetPosition")
    L.new(gi.outputs[0], setp.inputs["Geometry"]); L.new(comb.outputs[0], setp.inputs["Position"])
    line = N.new("GeometryNodeMeshLine"); line.mode = "END_POINTS"
    line.inputs["Count"].default_value = 2
    end = line.inputs.get("End Location") or line.inputs.get("Offset")
    end.default_value = (wind[0] / max(speed, 0.1) * length, 0, length)
    m2c = N.new("GeometryNodeMeshToCurve"); L.new(line.outputs[0], m2c.inputs[0])
    prof = N.new("GeometryNodeCurvePrimitiveCircle"); prof.inputs["Resolution"].default_value = 4; prof.inputs["Radius"].default_value = radius
    c2m = N.new("GeometryNodeCurveToMesh"); L.new(m2c.outputs[0], c2m.inputs["Curve"]); L.new(prof.outputs["Curve"], c2m.inputs["Profile Curve"])
    inst_ = N.new("GeometryNodeInstanceOnPoints")
    m2p = N.new("GeometryNodeMeshToPoints"); L.new(setp.outputs[0], m2p.inputs[0])
    L.new(m2p.outputs[0], inst_.inputs["Points"]); L.new(c2m.outputs[0], inst_.inputs["Instance"])
    sm = N.new("GeometryNodeSetMaterial")
    rm = bpy.data.materials.new(name + "_mat"); rm.use_nodes = True
    rb = rm.node_tree.nodes["Principled BSDF"]
    rb.inputs["Base Color"].default_value = C.srgb(color)
    rb.inputs["Emission Color"].default_value = C.srgb(color); rb.inputs["Emission Strength"].default_value = strength
    rb.inputs["Alpha"].default_value = alpha
    rb.inputs["Roughness"].default_value = 0.1
    rm.surface_render_method = "BLENDED"
    sm.inputs["Material"].default_value = rm
    real = N.new("GeometryNodeRealizeInstances")
    L.new(inst_.outputs[0], real.inputs[0]); L.new(real.outputs[0], sm.inputs["Geometry"])
    L.new(sm.outputs[0], go.inputs[0])
    mod.node_group = ng
    o.visible_shadow = False
    return o


# ============================================================================ mocap chaining helpers (my shots)
def world_dir_to_arm(arm, v):
    """World direction -> armature-space direction (for anim.apply_pose 'dir')."""
    return tuple(arm.matrix_world.to_3x3().inverted() @ Vector(v))


def pelvis_place(arm, world_pos, facing_world):
    """Pelvis bone at world_pos, facing facing_world (yaw about Z only)."""
    from mathutils import Quaternion
    pb = arm.pose.bones["pelvis"]
    bone = arm.data.bones["pelvis"]
    rest_face = arm.matrix_world.to_3x3() @ Vector((0, -1, 0))
    yaw = math.atan2(facing_world[1], facing_world[0]) - math.atan2(rest_face.y, rest_face.x)
    R = bone.matrix_local.to_quaternion()
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = R.inverted() @ Quaternion((0, 0, 1), yaw) @ R
    p_arm = arm.matrix_world.inverted() @ Vector(world_pos)
    pb.location = bone.matrix_local.to_3x3().inverted() @ (p_arm - bone.head_local)
    bpy.context.view_layer.update()


def shift_pelvis_keys(arm, f_from, delta_world, f_to=1e9):
    import anim as A
    bone = arm.data.bones["pelvis"]
    d = bone.matrix_local.to_3x3().inverted() @ (arm.matrix_world.to_3x3().inverted() @ Vector(delta_world))
    for fc in A._fcurves(arm.animation_data.action):
        if fc.data_path == 'pose.bones["pelvis"].location':
            for kp in fc.keyframe_points:
                if f_from - 0.01 <= kp.co.x <= f_to + 0.01:
                    kp.co.y += d[fc.array_index]
                    kp.handle_left.y += d[fc.array_index]
                    kp.handle_right.y += d[fc.array_index]
            fc.update()


def scale_keys(obj, f_from, f_to, pivot, factor):
    """Retime keys in [f_from, f_to] about pivot: new = pivot + (f - pivot) * factor (factor < 1 = faster)."""
    import anim as A
    for fc in A._fcurves(obj.animation_data.action):
        for kp in fc.keyframe_points:
            if f_from - 0.01 <= kp.co.x <= f_to + 0.01:
                for p in (kp.co, kp.handle_left, kp.handle_right):
                    p.x = pivot + (p.x - pivot) * factor
        fc.update()


def chain_clip(arm, clip, frame_at, src_from_s, src_dur_s, speed=1.0):
    """Bake a second CMU clip after earlier animation: world-space bake (same source orientation), retimed by
    speed, its pelvis shifted so it starts where the pose at frame_at-1 left off. Returns last frame."""
    import os
    import anim as A, retarget
    sc = bpy.context.scene
    sc.frame_set(int(frame_at) - 1)
    bpy.context.view_layer.update()
    p_hold = arm.matrix_world @ arm.pose.bones["pelvis"].head
    a = 1 + int(round(src_from_s * 24))
    n = int(round(src_dur_s * 24))
    retarget.retarget(arm, os.path.join(A.MOCAP_DIR, clip + ".bvh"), frame_offset=int(frame_at), src_range=(a, a + n))
    if speed != 1.0:
        scale_keys(arm, frame_at, frame_at + n, frame_at, 1.0 / speed)
    sc.frame_set(int(frame_at))
    bpy.context.view_layer.update()
    p_clip = arm.matrix_world @ arm.pose.bones["pelvis"].head
    shift_pelvis_keys(arm, frame_at, (p_hold.x - p_clip.x, p_hold.y - p_clip.y, 0.0))
    return frame_at + n / speed


def fix_mocap_hips(arm, f0, f1):
    """Workaround for lib/retarget.py with CMU clips: vertical bones (pelvis, spine, neck, head) get no rest-yaw
    matching, so when the source's rest facing differs from the MPFB rest facing the whole torso is yawed by a
    constant angle against the (direction-matched, correct) legs and arms: she walks one way while her hips and
    chest face 90 degrees off. Fix: measure the constant offset between the pelvis facing and the shoulder line,
    rotate the pelvis back by it on every frame, and re-solve thighs and clavicles so their armature-space
    rotations are unchanged. Keys the corrected bones. Returns the offset in degrees."""
    from mathutils import Matrix, Vector as V
    sc = bpy.context.scene
    pbs = arm.pose.bones

    def facing_from_left(v):
        return math.atan2(-v.x, v.y)          # facing = left x up, as an angle in the XY plane

    offs = []
    for f in range(int(f0), int(f1) + 1, 2):
        sc.frame_set(f)
        lp = pbs["pelvis"].matrix.to_3x3() @ (arm.data.bones["pelvis"].matrix_local.to_3x3().inverted() @ V((1, 0, 0)))
        ls = pbs["upperarm_l"].head - pbs["upperarm_r"].head
        d = facing_from_left(lp) - facing_from_left(ls)
        offs.append((math.cos(d), math.sin(d)))
    off = math.atan2(sum(o[1] for o in offs), sum(o[0] for o in offs))
    kids = {"thigh_l": "pelvis", "thigh_r": "pelvis", "clavicle_l": "spine_03", "clavicle_r": "spine_03"}
    prevq = {}
    Rz = Matrix.Rotation(-off, 3, "Z")
    for f in range(int(f0), int(f1) + 1):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        keep = {k: pbs[k].matrix.to_3x3().copy() for k in kids}
        P = pbs["pelvis"].matrix.copy()
        pbs["pelvis"].matrix = Matrix.Translation(P.translation) @ (Rz @ P.to_3x3()).to_4x4()
        bpy.context.view_layer.update()
        for k, par in kids.items():
            Cr = arm.data.bones[k].matrix_local.to_3x3()
            Pr = arm.data.bones[par].matrix_local.to_3x3()
            q = (Cr.inverted() @ Pr @ pbs[par].matrix.to_3x3().inverted() @ keep[k]).to_quaternion()
            pbs[k].rotation_mode = "QUATERNION"
            pbs[k].rotation_quaternion = q
            if k.startswith("clavicle"):
                bpy.context.view_layer.update()
        bpy.context.view_layer.update()
        for k in ["pelvis"] + list(kids):
            q = pbs[k].rotation_quaternion.copy()
            if k in prevq and q.dot(prevq[k]) < 0:
                q.negate()
                pbs[k].rotation_quaternion = q
            prevq[k] = q.copy()
            pbs[k].keyframe_insert("rotation_quaternion", frame=f)
            if k == "pelvis":
                pbs[k].keyframe_insert("location", frame=f)
    return math.degrees(off)


# ============================================================================ UNCLE HAI'S CORNER (revision 2)
# Plaza polygon (z top = ARC_Z): R3's east wall x = PLAZA_X0 on the west, the main-street curb y = -1.6 on the south,
# a diagonal curb on the east from (37.6, -1.6) to (33.4, 15.0); the side street runs north between it and R4.
PLAZA_POLY = [(PLAZA_X0, -1.6), (37.6, -1.6), (33.4, 15.0), (PLAZA_X0, 15.0)]
CORNER = {
    # world positions (z = plaza floor 0.15 unless noted). Character rot_deg as in S.char (0 = facing -Y).
    "lamp_base": Vector((33.95, 2.10, ARC_Z)),
    "lamp_head": Vector((33.52, 1.74, 4.72)),
    "hai": Vector((33.30, 1.15, ARC_Z)), "hai_rot": 45.0,          # playing toward the plaza / main street
    "hai_after": Vector((33.55, 1.20, ARC_Z)), "hai_after_rot": -90.0,   # after the stagger, facing her (-X)
    "stool": Vector((32.62, 1.55, ARC_Z)),                         # stool with the open case on it (his right)
    "kneel": Vector((32.72, 1.10, ARC_Z)), "kneel_rot": 90.0,       # her knees after the fall, facing +X (him)
    "puddle": Vector((33.08, 0.72, ARC_Z)),                        # the postcard lands face-up here
    "recorder_land": Vector((33.20, 1.52, ARC_Z)),
    "her_stand": Vector((32.55, 1.20, ARC_Z)),                     # where she stands up (N08/N09), facing +X
    "end_pillar": Vector((PLAZA_X0 - 0.3, 0.3, 0.0)),
    "arcade_y": 1.30,                                              # the line she runs along (arcade floor)
    "arcade_x0": 14.0, "arcade_x1": PLAZA_X0,
    "stair_head": Vector((19.4, 2.85, ARC_Z)),                     # the livehouse basement stair (top)
    "neon_shop": Vector((PLAZA_X0, 5.7, 3.0)),                     # buzzing sign over the shuttered shop
}


def ring_slots(n_extra=0):
    """Crowd ring around Uncle Hai: [(x, y, rot_deg facing him), ...]. The arcade side (west) stays open."""
    c = CORNER["hai"]
    out = []
    for ang, r in ((-100, 2.7), (-72, 2.9), (-44, 2.6), (-16, 2.9), (12, 2.7), (40, 3.0), (66, 2.6), (92, 2.9), (118, 2.5)):
        a = math.radians(ang)
        x, y = c.x + r * math.cos(a), c.y + r * math.sin(a)
        rot = math.degrees(math.atan2(c.y - y, c.x - x)) + 90.0      # face the centre (rot 0 faces -Y)
        out.append((x, y, rot))
    return out


def step_in_slots():
    """Three or four more listeners stepping in from the frame edges (N09): [(x0, y0, x1, y1, rot), ...]."""
    c = CORNER["hai"]
    out = []
    for ang, r0, r1 in ((-86, 5.0, 2.2), (-28, 5.4, 2.25), (26, 5.2, 2.25), (78, 5.0, 2.2)):
        a = math.radians(ang)
        x0, y0 = c.x + r0 * math.cos(a), c.y + r0 * math.sin(a)
        x1, y1 = c.x + r1 * math.cos(a), c.y + r1 * math.sin(a)
        rot = math.degrees(math.atan2(c.y - y1, c.x - x1)) + 90.0
        out.append((x0, y0, x1, y1, rot))
    return out


def _city_mat(name, night):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    add = N.new("ShaderNodeMath"); add.operation = "ADD"; L.new(sep.outputs[0], add.inputs[0]); L.new(sep.outputs[1], add.inputs[1])
    comb = N.new("ShaderNodeCombineXYZ"); L.new(add.outputs[0], comb.inputs[0]); L.new(sep.outputs[2], comb.inputs[1])
    br = N.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 3.0
    br.inputs["Row Height"].default_value = 3.0
    br.inputs["Mortar Size"].default_value = 0.8
    br.inputs["Color1"].default_value = (0, 0, 0, 1)
    br.inputs["Color2"].default_value = (1, 1, 1, 1)
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    L.new(comb.outputs[0], br.inputs["Vector"])
    win = N.new("ShaderNodeMath"); win.operation = "LESS_THAN"; win.inputs[1].default_value = 0.5
    L.new(br.outputs["Fac"], win.inputs[0])
    base = N.new("ShaderNodeMix"); base.data_type = "RGBA"; L.new(win.outputs[0], base.inputs["Factor"])
    base.inputs["A"].default_value = C.srgb("#5c5a55" if not night else "#24262a")
    base.inputs["B"].default_value = C.srgb("#3a4146" if not night else "#0d0f12")
    L.new(base.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.7
    if night:
        gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.8
        L.new(br.outputs["Color"], gt.inputs[0])
        lit = N.new("ShaderNodeMath"); lit.operation = "MULTIPLY"; L.new(gt.outputs[0], lit.inputs[0]); L.new(win.outputs[0], lit.inputs[1])
        b.inputs["Emission Color"].default_value = C.srgb("#d9c7a6")
        em = N.new("ShaderNodeMath"); em.operation = "MULTIPLY"; em.inputs[1].default_value = 0.22
        L.new(lit.outputs[0], em.inputs[0]); L.new(em.outputs[0], b.inputs["Emission Strength"])
    return m


def water_mat(name="puddle"):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = C.srgb("#1a1c1f")
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["Specular IOR Level"].default_value = 0.8
    b.inputs["Alpha"].default_value = 0.75
    m.surface_render_method = "BLENDED"
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 40.0
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.04
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def _rot_facade(name, u0, u1, z0, z1, holes, mat, col, origin, rot_z):
    """_facade built in local XZ (facing local -Y) then rotated about Z and moved to origin."""
    o = _facade(name, u0, u1, z0, z1, holes, mat, col, y=0.0)
    o.rotation_euler = (0, 0, rot_z)
    o.location = origin
    return o


def _corner(S, M, col, night):
    """The plaza, the corner building's east face, the side street, the streetlamp, puddles, wires, neon."""
    env = {}
    zf = ARC_Z
    # ---------------- ground: side street asphalt, plaza paving, curbs
    K.plane("SideStreet", (14.0, 90.0), ((PLAZA_X0 + SIDE_X1) / 2 + 2.0, 45.0, 0.0), M.street, col)
    pav = tile_mat("plaza_paving", "#7a7770", tile=0.4, wet=0.75 if night else 0.55, streak=0.0, grout=0.8, plane="xy",
                   rough=0.45, seed=41)
    _puddle_mask(pav, scale=0.55, level=0.6 if night else 0.66)
    bm = bmesh.new()
    top = [bm.verts.new((x, y, zf)) for x, y in PLAZA_POLY]
    bot = [bm.verts.new((x, y, 0.0)) for x, y in PLAZA_POLY]
    bm.faces.new(top)
    n = len(PLAZA_POLY)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    me = bpy.data.meshes.new("Plaza"); bm.normal_update(); bm.to_mesh(me); bm.free()
    me.materials.append(pav)
    pl = bpy.data.objects.new("Plaza", me); col.objects.link(pl)
    mb = MB()
    a, b_ = Vector(PLAZA_POLY[0]), Vector(PLAZA_POLY[1])
    mb.box((b_.x - a.x, 0.18, 0.16), ((a.x + b_.x) / 2, -1.6 + 0.09, 0.08), M.curb)
    c1, c2 = Vector(PLAZA_POLY[1]), Vector(PLAZA_POLY[2])
    d = c2 - c1
    ang = math.atan2(d.y, d.x)
    mb.box((d.length, 0.18, 0.16), ((c1.x + c2.x) / 2 - 0.08 * math.sin(ang) * -1, (c1.y + c2.y) / 2, 0.08), M.curb, rot=(0, 0, ang))
    # R4's curb on the side street (vertical) and the side street's continuation of the plaza line
    mb.box((0.18, 40.0, 0.16), (SIDE_X1 - 0.09, 20.0, 0.08), M.curb)
    mb.obj("PlazaCurbs", col)
    # puddles (mirror water): the postcard puddle + a few more catching the lamp and neon
    wm_ = water_mat()
    for i, (px, py, r, sx) in enumerate(((CORNER["puddle"].x, CORNER["puddle"].y, 0.3, 1.6),)):
        p = K.cyl(f"Puddle_{i}", r, 0.001, (px, py, zf + 0.0006), wm_, col, verts=28)
        p.scale = (sx, 1.0, 1.0)
        p.rotation_euler = (0, 0, 0.3 * i)
    env["puddle_objs"] = [o for o in col.objects if o.name.startswith("Puddle_")]

    # ---------------- the corner building's east face (R3, x = PLAZA_X0) and R4's west face (x = SIDE_X1)
    for nm in ("Side_R3_31.5", f"Side_R4_{SIDE_X1}"):
        o = bpy.data.objects.get(nm)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    r3_tile = bpy.data.materials.get("tile_R3") or M.parapet
    r4_tile = bpy.data.materials.get("tile_R4") or M.parapet
    units_A = bpy.data.objects.get("WinA_src")
    units_B = bpy.data.objects.get("WinB_src")
    room_src = bpy.data.objects.get("RoomCard_src")
    rnd = random.Random(91)
    if night:
        rms = [room_mat("cr_dark", "#1a1c1f"), room_mat("cr_tv", "#1c2030", "#4a72e0", 0.24, flicker=0.2, seed=9),
               room_mat("cr_warm", "#2b2620", "#ffb36b", 0.3), room_mat("cr_dark2", "#23262a")]
    else:
        rms = [room_mat("cr_day1", "#4a4a46"), room_mat("cr_day2", "#5a5852")]
    for (bname, x_face, rot, u_sign, tile, floors) in (("R3", PLAZA_X0, math.pi / 2, 1, r3_tile, 4), ("R4", SIDE_X1, -math.pi / 2, -1, r4_tile, 5)):
        top_z = FLOOR0 + (floors - 1) * FH
        holes, wins = [], []
        for f in range(2, floors + 1):
            zf_ = FLOOR0 + (f - 2) * FH
            for u in (2.2, 6.2, 10.0):
                kind = "B" if (u > 5 and f % 2 == 0) else "A"
                hw = 1.8 if kind == "B" else 1.2
                z0, z1 = (zf_ + 0.8, zf_ + 2.1) if kind == "B" else (zf_ + 0.9, zf_ + 2.0)
                holes.append((u - hw / 2, u + hw / 2, z0, z1))
                wins.append((kind, u, (z0 + z1) / 2, zf_, hw))
        if bname == "R3":
            org = Vector((x_face, 0.0, 0.0))
            fac = _rot_facade(f"Facade_{bname}_side", 0.0, 12.0, FLOOR0 - 0.2, top_z, holes, tile, col, org, rot)
        else:
            org = Vector((x_face, 12.0, 0.0))
            hol2 = [(12.0 - h[1], 12.0 - h[0], h[2], h[3]) for h in holes]
            fac = _rot_facade(f"Facade_{bname}_side", 0.0, 12.0, FLOOR0 - 0.2, top_z, hol2, tile, col, org, rot)
        for (kind, u, zc, zf_, hw) in wins:
            wy = u if bname == "R3" else u
            pos = Vector((x_face, wy, zc))
            src = units_A if kind == "A" else units_B
            if src:
                inst(src, f"SideWin_{bname}_{u:.0f}_{zc:.0f}", pos, rot=(0, 0, rot), col=col)
            if room_src:
                inst(room_src, f"SideRoom_{bname}_{u:.0f}_{zc:.0f}", (x_face - u_sign * 0.22, wy, zf_), rot=(0, 0, rot),
                     scale=(max(hw + 0.6, 2.2) / 2.2, 1, 1), col=col, mat=rms[rnd.randrange(len(rms))])
    # ground floor of R3's east face: two shuttered shops, tiled pilasters, the buzzing neon sign
    gf = tile_mat("corner_gf", "#6d6e6a", tile=0.1, wet=0.6 if night else 0.4, streak=0.3, grout=0.85, seed=51)
    mb = MB()
    mb.box((0.12, 12.0 - ARC_D, ARC_CEIL + 0.2), (PLAZA_X0 + 0.06, (ARC_D + 12.0) / 2, (ARC_CEIL + 0.2) / 2), gf)
    for (y0, y1) in ((3.95, 7.45), (8.05, 11.55)):
        mb.box((0.08, y1 - y0, ARC_CEIL - 0.75), (PLAZA_X0 + 0.14, (y0 + y1) / 2, zf + (ARC_CEIL - 0.75) / 2), M.shutter)
        mb.box((0.3, y1 - y0 + 0.2, 0.42), (PLAZA_X0 + 0.27, (y0 + y1) / 2, ARC_CEIL - 0.42), M.shutter_box)
    mb.box((0.35, 12.0 - ARC_D, 0.45), (PLAZA_X0 + 0.2, (ARC_D + 12.0) / 2, ARC_CEIL + 0.05), M.concrete)   # canopy band
    # R4 west face ground floor: shutters
    mb.box((0.12, 12.0, ARC_CEIL + 0.2), (SIDE_X1 - 0.06, 6.0, (ARC_CEIL + 0.2) / 2), gf)
    for (y0, y1) in ((4.2, 7.6), (8.2, 11.6)):
        mb.box((0.08, y1 - y0, ARC_CEIL - 0.75), (SIDE_X1 - 0.14, (y0 + y1) / 2, zf + (ARC_CEIL - 0.75) / 2), M.shutter)
    mb.obj("CornerGroundFloors", col)
    # the buzzing neon over shop 1 (illegible: two tubes and a disc), flicker = noise on its strength
    neon_m = sign_mat("CornerNeon_m", "#ff3fae", "#b0206e", 7.0 if night else 0.0, stripe=(0.42, 0.58, "#30e0d0"),
                      circle=(0.5, 0.3, "#ffe9f6"), haxis="y")
    nb = neon_m.node_tree.nodes["Principled BSDF"]
    if not night:
        for l in list(nb.inputs["Emission Color"].links):
            neon_m.node_tree.links.new(l.from_socket, nb.inputs["Base Color"])
    neon = K.box("CornerNeon", (0.16, 2.6, 0.7), (PLAZA_X0 + 0.42, 5.7, ARC_CEIL + 0.62), neon_m, col)
    if night:
        nb.inputs["Emission Strength"].keyframe_insert("default_value", frame=1)
        from anim import _fcurves
        for fc in _fcurves(neon_m.node_tree.animation_data.action):
            mod = fc.modifiers.new("NOISE"); mod.scale = 1.2; mod.strength = 3.0; mod.phase = 17.0
        nl = C.area_light("CornerNeon_L", (PLAZA_X0 + 0.6, 5.7, ARC_CEIL + 0.5), (34.0, 3.0, 0.2), 55.0, "#ff4fb4", 1.0, size_y=2.6)
        nl.data.volume_factor = 0.4
        env["neon_light"] = nl
    env["neon"] = neon
    # a drinks vending machine against R3 (cold practical) and a scooter or two parked in the plaza
    vm = K.box("Vending", (0.75, 1.0, 1.85), (PLAZA_X0 + 0.42, 12.6, zf + 0.925), C.mat("vending", "#b8bcc0", rough=0.4), col)
    vm.rotation_euler = (0, 0, 0)
    K.box("Vending_face", (0.02, 0.8, 1.2), (PLAZA_X0 + 0.80, 12.6, zf + 1.15), C.emissive("vending_glow", "#e8f4ff", 3.5 if night else 0.6), col)
    # ---------------- side street blocks (both sides), plain city facades
    cm = _city_mat("corner_blocks", night)
    mb = MB()
    br = random.Random(5)
    for (x0, x1, y0, y1) in ((22.0, 33.2, 15.5, 27.0), (22.0, 32.6, 27.5, 39.0), (22.0, 32.0, 39.5, 52.0),
                             (SIDE_X1, 52.0, 12.5, 24.0), (SIDE_X1 + 0.6, 52.0, 24.5, 36.0), (SIDE_X1 + 1.0, 52.0, 36.5, 50.0)):
        h = br.uniform(13.0, 22.0)
        mb.box((x1 - x0, y1 - y0, h), ((x0 + x1) / 2, (y0 + y1) / 2, h / 2), cm)
        mb.box((x1 - x0 + 0.1, y1 - y0 + 0.1, 0.3), ((x0 + x1) / 2, (y0 + y1) / 2, h + 0.15), C.mat("cb_roof", "#3a3a38", rough=0.8))
    mb.obj("SideStreetBlocks", col)
    # ---------------- the streetlamp
    pole_m = C.mat("lamp_pole", "#2d3134", rough=0.45, metal=0.6)
    lb, lh = CORNER["lamp_base"], CORNER["lamp_head"]
    mb = MB()
    mb.cyl(0.11, 0.35, (lb.x, lb.y, zf + 0.175), pole_m, segs=16)
    mb.cyl(0.07, 4.55, (lb.x, lb.y, zf + 0.5 + 2.27), pole_m, segs=14)
    mb.tube([(lb.x, lb.y, 4.6), (lb.x - 0.08, lb.y - 0.06, 4.86), (lb.x - 0.25, lb.y - 0.2, 4.95), (lh.x + 0.05, lh.y + 0.04, lh.z + 0.18)],
            0.035, pole_m, segs=8)
    mb.cyl(0.24, 0.14, (lh.x, lh.y, lh.z + 0.1), pole_m, segs=20, r2=0.08)
    mb.obj("StreetLamp", col)
    lens = K.cyl("StreetLamp_lens", 0.2, 0.05, (lh.x, lh.y, lh.z), C.emissive("lamp_lens", "#ffb55e", 30.0 if night else 0.0), col, verts=20)
    env["lamp_lens"] = lens
    if night:
        sp = C.spot_light("LampAmber", (lh.x, lh.y, lh.z - 0.05), (lh.x + 0.05, lh.y - 0.1, 0.0), 1400.0, "#ffa448",
                          angle=92, blend=0.65, radius=0.12)
        sp.data.volume_factor = 1.0
        halo = C.point_light("LampHalo", (lh.x, lh.y, lh.z - 0.15), 30.0, "#ffb060", 0.15)
        halo.data.volume_factor = 2.5
        env["lamp_lights"] = [sp, halo]
        # local denser air around the lamp: the amber halo in the rain
        hz = C.volume_haze(S.sc, density=0.035, color=(1.0, 0.86, 0.68), anisotropy=0.55, size=1, center=(lh.x, lh.y, lh.z - 1.3))
        hz.name = "LampHaze"
        hz.scale = (4.5, 4.5, 3.2)
        env["lamp_haze"] = hz
    # ---------------- utility pole and overhead wires (Taipei)
    upm = C.mat("util_pole", "#7a7872", rough=0.8)
    wire = C.mat("wire_black", "#0c0c0c", rough=0.6)
    up = Vector((37.25, -1.35, 0.0))
    mb = MB()
    mb.cyl(0.14, 9.5, (up.x, up.y, 4.75), upm, segs=12, r2=0.11)
    mb.box((1.3, 0.1, 0.1), (up.x, up.y, 8.9), upm)
    mb.box((0.45, 0.35, 0.7), (up.x + 0.25, up.y + 0.2, 7.4), C.mat("transformer", "#4f5a58", rough=0.5, metal=0.4))
    for k, (tx, ty, tz) in enumerate(((PLAZA_X0 + 0.05, 1.5, 6.4), (PLAZA_X0 + 0.05, 7.0, 7.2), (SIDE_X1 - 0.05, 9.0, 6.9),
                                       (24.0, -0.05, 7.0), (50.0, -0.05, 7.4))):
        sx, sy, sz = up.x + (-0.55 if k % 2 else 0.55), up.y, 8.85
        pts = []
        for i in range(17):
            t = i / 16.0
            pts.append((sx + (tx - sx) * t, sy + (ty - sy) * t, sz + (tz - sz) * t - 0.55 * math.sin(math.pi * t)))
        mb.tube(pts, 0.012, wire, segs=4)
    mb.obj("UtilityPole", col)
    env.update({k: (v.copy() if hasattr(v, "copy") else v) for k, v in CORNER.items()})
    env["ring"] = ring_slots()
    env["step_in"] = step_in_slots()
    return env


# ---------------------------------------------------------------- umbrellas and listeners
def umbrella(name, color="#141518", col=None, radius=0.5, clear=False):
    """Open umbrella: 8-panel canopy (shallow cone), shaft and hook handle. Origin at the canopy centre top;
    the shaft runs down 0.82 m along local -Z."""
    m = bpy.data.materials.get(f"umb_{color}_{clear}")
    if not m:
        m = C.mat(f"umb_{color}_{clear}", color, rough=0.35 if not clear else 0.08, alpha=0.45 if clear else 1.0, spec=0.6)
        if clear:
            m.surface_render_method = "BLENDED"
    shaft = bpy.data.materials.get("umb_shaft") or C.mat("umb_shaft", "#1a1a1a", rough=0.4, metal=0.5)
    mb = MB()
    mb.cyl(radius, 0.08, (0, 0, -0.17), m, segs=8, r2=radius * 0.66, smooth=False)
    mb.cyl(radius * 0.66, 0.1, (0, 0, -0.08), m, segs=8, r2=0.03, smooth=False)
    mb.cyl(0.006, 0.82, (0, 0, -0.41), shaft, segs=6)
    mb.tube([(0, 0, -0.82), (0, 0, -0.9), (0.03, 0, -0.93), (0.055, 0, -0.9)], 0.009, shaft, segs=6)
    return mb.obj(name, col)


UMB_COLORS = [("#141518", False), ("#1e2a3a", False), ("#dfe6ea", True), ("#2a1d1d", False), ("#141518", False),
              ("#3b3f2c", False), ("#dfe6ea", True), ("#1a1a1a", False)]


def listener(pool, name, loc, rot_deg, kind="stand", variant=0, umb=0, col=None):
    """A crowd silhouette with an open umbrella resting on the right shoulder. Returns (body, umbrella)."""
    import crowd
    src = pool[f"crowd_{kind}_{variant % 4}"]
    body = crowd.place(src, name, (loc[0], loc[1], loc[2] if len(loc) > 2 else ARC_Z), rot_deg, col=col)
    c, clear = UMB_COLORS[umb % len(UMB_COLORS)]
    u = umbrella(name + "_umb", c, col, radius=0.5, clear=clear)
    r = math.radians(rot_deg)
    fwd = Vector((math.sin(r), -math.cos(r), 0))
    right = Vector((fwd.y, -fwd.x, 0))               # character's right
    base = Vector((body.location.x, body.location.y, body.location.z))
    R = Matrix.Rotation(-0.2, 4, fwd) @ Matrix.Rotation(r, 4, "Z")
    u.matrix_world = Matrix.Translation(base + right * 0.05 - fwd * 0.04 + Vector((0, 0, 1.98))) @ R
    bpy.context.view_layer.update()
    u.parent = body
    u.matrix_parent_inverse = body.matrix_world.inverted()
    # silhouettes: darken this crowd's materials (never lit frontally)
    for m in body.data.materials:
        if m and m.use_nodes and not m.get("darkened"):
            bs = next((nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED"), None)
            if bs and not bs.inputs["Base Color"].is_linked:
                c_ = bs.inputs["Base Color"].default_value
                bs.inputs["Base Color"].default_value = (c_[0] * 0.18, c_[1] * 0.18, c_[2] * 0.2, 1)
                bs.inputs["Roughness"].default_value = 0.85
                if "Specular IOR Level" in bs.inputs:
                    bs.inputs["Specular IOR Level"].default_value = 0.15
            m["darkened"] = True
    return body, u


def crowd_pool():
    """Crowd silhouette meshes appended once per file: {'crowd_stand_0': obj, ...} (base names)."""
    import crowd
    pool = {}
    for o in bpy.data.objects:
        if o.name.startswith("crowd_") and o.get("pool_base"):
            pool[o["pool_base"]] = o
    if len(pool) >= 8:
        return pool
    got = crowd.append([f"crowd_{k}_{v}" for k in ("stand", "walk", "sit", "desk") for v in range(4)])
    for nm, o in got.items():
        base = nm.split(".")[0]
        o["pool_base"] = base
        pool[base] = o
    return pool


def corner_listeners(S, n=6, seed=3, slots=None, col=None, step_in=(), umb_offset=0):
    """Place n listeners on the ring (and optional step-ins [(slot_index, t_start, t_end)] from step_in_slots()).
    Returns list of bodies."""
    pool = crowd_pool()
    rnd = random.Random(seed)
    slots = slots if slots is not None else ring_slots()
    picks = rnd.sample(range(len(slots)), min(n, len(slots)))
    out = []
    for i, si in enumerate(picks):
        x, y, rot = slots[si]
        b, u = listener(pool, f"Listener_{si}", (x, y, ARC_Z), rot + rnd.uniform(-8, 8), "stand", rnd.randrange(4),
                        umb=i + umb_offset, col=col)
        out.append(b)
    ss = step_in_slots()
    for k, (si, ta, tb) in enumerate(step_in):
        x0, y0, x1, y1, rot = ss[si]
        b, u = listener(pool, f"StepIn_{si}", (x0, y0, ARC_Z), rot, "walk", (si + 1) % 4, umb=5 + k + umb_offset, col=col)
        for t, (x, y) in ((ta, (x0, y0)), (tb, (x1, y1))):
            b.location = (x, y, ARC_Z)
            b.keyframe_insert("location", frame=S.f(t))
        # a small bob on the arrival step
        from anim import set_interp
        set_interp(b, "BEZIER", "EASE_OUT")
        out.append(b)
    return out


def build_corner(S, state="night", rain=True, rain_count=5200, haze=True, city=True, **kw):
    """UNCLE HAI'S CORNER (revision 2). Builds the whole street (see build()) and returns its env with the corner
    anchors at top level and in env["corner"]:
      lamp_base, lamp_head (Vectors), hai (+ hai_rot deg: playing), hai_after (+ hai_after_rot: after the stagger),
      stool, kneel (+ kneel_rot), puddle (postcard), recorder_land, her_stand, end_pillar, arcade_y (her running
      line on the arcade floor, z = ARC_Z), arcade_x0/arcade_x1, stair_head, neon_shop,
      ring = [(x, y, rot_deg facing him)] listener slots, step_in = [(x0, y0, x1, y1, rot)] for listeners stepping in.
    Floors: plaza and arcade floor top z = ARC_Z (0.15); the street z = 0. Characters face -Y at rot 0.
    state: "night" (rain, the amber streetlamp with its halo, buzzing pink neon, wet reflections) or
           "morning" (after rain: lamp and neon off, wet paving, low gold sun, steam).
    Listeners: corner_listeners(S, n, seed, step_in=[(slot, t0, t1), ...]) (crowd silhouettes with umbrellas)."""
    night = state == "night"
    env = build(S, state=state, rain=False, city=city, haze=False, **kw)
    col = K.collection("Street")
    if night and rain:
        # rain only in the open (the plaza, the side street and the main street), never under the arcade
        make_rain("RainPlaza", (PLAZA_X0, -4.5, 0.0), (41.0, 12.0, 9.0), count=int(rain_count * 0.55), speed=9.5, length=0.32,
                  color="#c9d6e6", strength=0.02, seed=21, col=col, wind=(0.5, 0.0), alpha=0.2, radius=0.0011)
        make_rain("RainStreet", (12.0, -6.0, 0.0), (PLAZA_X0, -0.1, 9.0), count=int(rain_count * 0.45), speed=9.5, length=0.32,
                  color="#c9d6e6", strength=0.02, seed=22, col=col, wind=(0.5, 0.0), alpha=0.2, radius=0.0011)
        make_rain("EaveDripsCorner", (12.0, -0.2, 0.15), (PLAZA_X0, -0.08, 3.25), count=500, speed=7.5, length=0.2,
                  strength=0.02, alpha=0.2, radius=0.001, seed=23, wind=(0.0, 0.0))
    if haze:
        if night:
            hz = C.volume_haze(S.sc, density=0.01, color=(0.75, 0.82, 0.9), anisotropy=0.5, size=1, center=(30, 4, 6))
            hz.scale = (44, 34, 14)
        else:
            hz = C.volume_haze(S.sc, density=0.004, color=(1.0, 0.93, 0.84), anisotropy=0.6, size=1, center=(30, 20, 15))
            hz.scale = (80, 70, 32)
        hz.name = "CornerHaze"
    c = env["corner"]
    env.update(c)
    return env


# ============================================================================ Uncle Hai stand-in kit (until sets/hai_kit.py exists)
def hai_kit_available():
    try:
        import importlib.util
        return importlib.util.find_spec("hai_kit") is not None
    except Exception:
        return False


def hai_props_standin(col=None, postcard=True, pale=False, rec_on=True, lid_deg=105.0):
    """Stand-in props: bandoneon (root empty + two ends + bellows; set_bellows(L, frame)), wooden stool, open case
    (root at its floor centre, lid hinged at the back), cassette recorder with a red LED, postcard (in the lid).
    Returns a dict of objects. Everything is plain matte; the real kit will replace these."""
    out = {}
    black = C.mat("bando_black", "#121214", rough=0.35)
    pearl = C.mat("bando_pearl", "#e8e2d6", rough=0.25)
    bell = C.mat("bando_bellows", "#2a2226", rough=0.6)
    root = bpy.data.objects.new("Bando", None); root.empty_display_size = 0.1
    (col or bpy.context.scene.collection).objects.link(root)
    ends = []
    for side, sx in (("L", 1), ("R", -1)):
        mb = MB()
        mb.box((0.075, 0.17, 0.22), (0, 0, 0), black)
        for k in range(6):
            mb.cyl(0.007, 0.006, (sx * 0.04, -0.06 + 0.024 * (k % 3) * 2.5, -0.06 + 0.04 * (k // 3) * 2.5), pearl,
                   rot=(0, math.pi / 2, 0), segs=8)
        e = mb.obj(f"Bando_{side}", col)
        e.parent = root
        ends.append(e)
    mb = MB()
    mb.box((1.0, 0.16, 0.21), (0, 0, 0), bell)
    bel = mb.obj("Bando_bellows", col)
    bel.parent = root
    out.update(bando=root, bando_L=ends[0], bando_R=ends[1], bellows=bel)

    def set_bellows(L, frame=None):
        ends[0].location = (L / 2 + 0.0375, 0, 0)
        ends[1].location = (-L / 2 - 0.0375, 0, 0)
        bel.scale = (max(L, 0.02), 1, 1)
        if frame is not None:
            for o in ends:
                o.keyframe_insert("location", frame=frame)
            bel.keyframe_insert("scale", frame=frame)
    out["set_bellows"] = set_bellows
    set_bellows(0.18)
    # stool
    wood = K.wood("stool_wood", "#7a5536", "#4e3420", 5.0, 0.5)
    mb = MB()
    mb.box((0.32, 0.32, 0.035), (0, 0, 0.44), wood)
    for sx in (-0.13, 0.13):
        for sy in (-0.13, 0.13):
            mb.box((0.03, 0.03, 0.43), (sx, sy, 0.215), wood)
    mb.box((0.26, 0.02, 0.02), (0, 0.13, 0.15), wood); mb.box((0.26, 0.02, 0.02), (0, -0.13, 0.15), wood)
    out["stool"] = mb.obj("Stool", col)
    # case (open): origin at its floor centre; lid hinged along the back edge (+Y)
    case_m = C.mat("case_black", "#16130f", rough=0.5)
    lining = C.mat("case_lining", "#5a1218", rough=0.9)
    mb = MB()
    mb.box((0.46, 0.30, 0.02), (0, 0, 0.01), case_m)
    for sx in (-0.22, 0.22):
        mb.box((0.02, 0.30, 0.17), (sx, 0, 0.085), case_m)
    for sy in (-0.14, 0.14):
        mb.box((0.46, 0.02, 0.17), (0, sy, 0.085), case_m)
    mb.box((0.42, 0.26, 0.01), (0, 0, 0.025), lining)
    case = mb.obj("Case", col)
    lid_p = bpy.data.objects.new("Case_lidpivot", None); (col or bpy.context.scene.collection).objects.link(lid_p)
    lid_p.parent = case; lid_p.location = (0, 0.15, 0.17); lid_p.rotation_euler = (math.radians(lid_deg), 0, 0)
    mb = MB()
    mb.box((0.46, 0.30, 0.02), (0, -0.15, 0.0), case_m)
    mb.box((0.42, 0.26, 0.006), (0, -0.15, -0.012), lining)
    lid = mb.obj("Case_lid", col); lid.parent = lid_p
    out.update(case=case, lid_pivot=lid_p, lid=lid)
    if pale:
        pr = K.box("Case_pale", (0.15, 0.105, 0.002), (0, -0.15, -0.016), C.mat("pale_rect", "#c8b9a8", rough=0.9), col)
        pr.parent = lid
        out["pale"] = pr
    # recorder with red LED
    rec_m = C.mat("rec_body", "#2b2b2d", rough=0.45)
    mb = MB()
    mb.box((0.17, 0.11, 0.045), (0, 0, 0.0225), rec_m)
    mb.box((0.09, 0.05, 0.004), (0.02, -0.01, 0.046), C.mat("rec_window", "#0d0d0f", rough=0.1))
    rec = mb.obj("Recorder", col)
    led_m = C.emissive("rec_led", "#ff2a1a", 25.0 if rec_on else 0.0)
    led = K.sphere("Recorder_led", 0.005, (-0.065, -0.04, 0.047), led_m, col, seg=8)
    led.parent = rec
    out.update(recorder=rec, led=led, led_mat=led_m)
    if postcard:
        pm = bpy.data.materials.get("postcard_front") or _postcard_front_mat()
        pc = K.box("Postcard", (0.148, 0.105, 0.0008), (0, 0, 0), pm, col)
        out["postcard"] = pc
    return out


def _postcard_front_mat():
    """Stand-in front: a faded gold-and-red theatre-ish card with a white border (no text)."""
    m = bpy.data.materials.new("postcard_front")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    rr = N.new("ShaderNodeValToRGB")
    rr.color_ramp.elements[0].color = C.srgb("#7a1d1c"); rr.color_ramp.elements[1].color = C.srgb("#d9a650")
    rr.color_ramp.elements[1].position = 0.6
    L.new(sep.outputs[1], rr.inputs["Fac"])
    # white border
    bx = N.new("ShaderNodeMath"); bx.operation = "PINGPONG"; bx.inputs[1].default_value = 0.5
    L.new(sep.outputs[0], bx.inputs[0])
    by = N.new("ShaderNodeMath"); by.operation = "PINGPONG"; by.inputs[1].default_value = 0.5
    L.new(sep.outputs[1], by.inputs[0])
    mn = N.new("ShaderNodeMath"); mn.operation = "MINIMUM"; L.new(bx.outputs[0], mn.inputs[0]); L.new(by.outputs[0], mn.inputs[1])
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.06; L.new(mn.outputs[0], lt.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(lt.outputs[0], mx.inputs["Factor"])
    L.new(rr.outputs["Color"], mx.inputs["A"]); mx.inputs["B"].default_value = C.srgb("#efe7d6")
    L.new(mx.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    return m


def hai_play_pose(arm, kit, t_frames, S, bellows, turn=None, head=(0, 0, 0)):
    """Standing bandoneon pose for Uncle Hai: the bandoneon in front of his chest (attached to spine_03), hands on
    the ends via IK. bellows: [(t, L)] keyed; call once."""
    import anim as A
    sc = bpy.context.scene
    sc.frame_set(int(t_frames))
    bpy.context.view_layer.update()
    A.reset_pose(arm)
    A.apply_pose(arm, {"spine_02": ("rot", (6, 0, 0)), "spine_03": ("rot", (4, 0, 0)), "neck_01": ("rot", (6, 0, 0)),
                       "head": ("rot", (14 + head[0], head[1], head[2])),
                       "upperarm_l": ("dir", (0.35, -0.45, -0.8)), "lowerarm_l": ("dir", (-0.35, -1.0, 0.1)),
                       "upperarm_r": ("dir", (-0.35, -0.45, -0.8)), "lowerarm_r": ("dir", (0.35, -1.0, 0.1))})
    return arm



def _puddle_mask(m, scale=0.5, level=0.6):
    """Glossy puddle patches in a material: a world-space noise mask pulls roughness to ~0.03 and darkens a little."""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    geo = N.new("ShaderNodeNewGeometry")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 4.0
    L.new(geo.outputs["Position"], nz.inputs["Vector"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = level - 0.03; rr.inputs["From Max"].default_value = level + 0.03
    L.new(nz.outputs["Fac"], rr.inputs["Value"])
    old_r = b.inputs["Roughness"].links[0].from_socket if b.inputs["Roughness"].links else None
    mixr = N.new("ShaderNodeMix"); mixr.data_type = "FLOAT"
    L.new(rr.outputs["Result"], mixr.inputs["Factor"])
    if old_r:
        L.new(old_r, mixr.inputs["A"])
    else:
        mixr.inputs["A"].default_value = b.inputs["Roughness"].default_value
    mixr.inputs["B"].default_value = 0.03
    L.new(mixr.outputs["Result"], b.inputs["Roughness"])
    old_c = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
    if old_c:
        mixc = N.new("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.blend_type = "MULTIPLY"
        L.new(rr.outputs["Result"], mixc.inputs["Factor"])
        L.new(old_c, mixc.inputs["A"]); mixc.inputs["B"].default_value = (0.45, 0.45, 0.47, 1)
        L.new(mixc.outputs["Result"], b.inputs["Base Color"])


def hai_setup(S, kit, loc, rot_deg, chest_drop=0.17, chest_fwd=0.27):
    """Load Uncle Hai at loc/rot, strap the (stand-in) bandoneon to his chest (Child Of spine_03 at the first frame,
    using the pose keyed there) and put both hands on its ends with IK. Call AFTER keying his body poses.
    Returns the armature."""
    import anim as A
    from mathutils import Matrix as Mx
    sc = bpy.context.scene
    hai = bpy.data.objects.get("hai")
    sc.frame_set(S.first)
    bpy.context.view_layer.update()
    s3 = hai.matrix_world @ hai.pose.bones["spine_03"].tail
    Mb = hai.matrix_world @ hai.pose.bones["spine_03"].matrix
    fwd = (Mb.to_3x3() @ Vector((0, 0, 1))).normalized()
    fwd.z = 0
    fwd.normalize()
    left = Vector((-fwd.y, fwd.x, 0))
    yaw = math.atan2(left.y, left.x)
    bando = kit["bando"]
    bando.matrix_world = Mx.Translation(s3 + fwd * chest_fwd + Vector((0, 0, -chest_drop))) @ Mx.Rotation(yaw, 4, "Z")
    bpy.context.view_layer.update()
    A.attach(bando, hai, "spine_03", name="Strap")
    for side, end, sx in (("l", kit["bando_L"], 1), ("r", kit["bando_R"], -1)):
        tgt, con, cr, pole = A.ik_target(hai, side, name=f"HaiIK_{side}")
        tgt.parent = end
        tgt.matrix_parent_inverse = Mx.Identity(4)
        tgt.location = (sx * 0.035, -0.02, -0.02)
        pole.parent = hai
        pole.matrix_parent_inverse = Mx.Identity(4)
        pole.location = Vector((sx * 0.7, 0.4, 0.9))
        for f in (S.first, S.last):
            A.key_value(con, "influence", f, 1.0)
    return hai


def wet_look(arm, rough_k=0.45, dark_k=0.78):
    """Soaked: clothes and hair darker and glossier (materials local to this shot)."""
    done = set()
    for o in arm.children:
        if o.type != "MESH" or o.name.endswith(".body"):
            continue
        for m in o.data.materials:
            if not m or m.name in done or not m.use_nodes:
                continue
            done.add(m.name)
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not b:
                continue
            if not b.inputs["Roughness"].is_linked:
                b.inputs["Roughness"].default_value *= rough_k
            if not b.inputs["Base Color"].is_linked:
                c = b.inputs["Base Color"].default_value
                b.inputs["Base Color"].default_value = (c[0] * dark_k, c[1] * dark_k, c[2] * dark_k, 1)



def remove_keys(arm, fa, fb):
    """Delete all keyframes of arm's action in [fa, fb]."""
    import anim as A
    for fc in A._fcurves(arm.animation_data.action):
        if not (fc.data_path.startswith("pose.bones") and fc.data_path.endswith(("rotation_quaternion", "location"))):
            continue          # keep constraint influences, shape keys, etc.
        pts = [k for k in fc.keyframe_points if fa - 0.01 <= k.co.x <= fb + 0.01]
        for k in reversed(pts):
            fc.keyframe_points.remove(k)
        fc.update()


def chain_clip_dir(arm, clip, frame_at, src_from_s, src_dur_s, speed=1.0, heading_deg=None):
    """Like chain_clip, but also turns the baked motion so its travel points along heading_deg (0 = -Y, 90 = +X).
    Bakes once, measures the pelvis travel, re-bakes with retarget's heading. Returns the last frame (float)."""
    import os
    import anim as A, retarget
    sc = bpy.context.scene
    n = int(round(src_dur_s * 24))
    a = 1 + int(round(src_from_s * 24))
    path = os.path.join(A.MOCAP_DIR, clip + ".bvh")
    corr = 0.0
    for it in range(2 if heading_deg is not None else 1):
        sc.frame_set(int(frame_at) - 1)
        bpy.context.view_layer.update()
        p_hold = arm.matrix_world @ arm.pose.bones["pelvis"].head
        retarget.retarget(arm, path, frame_offset=int(frame_at), src_range=(a, a + n), heading=corr)
        if speed != 1.0:
            scale_keys(arm, frame_at, frame_at + n, frame_at, 1.0 / speed)
        sc.frame_set(int(frame_at))
        bpy.context.view_layer.update()
        p_clip = arm.matrix_world @ arm.pose.bones["pelvis"].head
        shift_pelvis_keys(arm, frame_at, (p_hold.x - p_clip.x, p_hold.y - p_clip.y, 0.0))
        if heading_deg is None or it == 1:
            break
        f_end = frame_at + n / speed
        sc.frame_set(int(frame_at)); bpy.context.view_layer.update()
        q0 = arm.matrix_world @ arm.pose.bones["pelvis"].head
        sc.frame_set(int(f_end)); bpy.context.view_layer.update()
        q1 = arm.matrix_world @ arm.pose.bones["pelvis"].head
        travel = math.atan2(q1.y - q0.y, q1.x - q0.x)
        want = math.radians(heading_deg) - math.pi / 2
        corr = want - travel
        remove_keys(arm, frame_at, frame_at + n / speed + 1)
    A.set_interp(arm, "LINEAR")
    return frame_at + n / speed


def ramp_pelvis_keys(arm, f_start, f_len, delta_world):
    """Add delta_world * smoothstep((f - f_start) / f_len) to every pelvis location key at f >= f_start (works on
    fractional retimed keys too)."""
    import anim as A
    bone = arm.data.bones["pelvis"]
    d = bone.matrix_local.to_3x3().inverted() @ (arm.matrix_world.to_3x3().inverted() @ Vector(delta_world))
    for fc in A._fcurves(arm.animation_data.action):
        if fc.data_path == 'pose.bones["pelvis"].location':
            for kp in fc.keyframe_points:
                if kp.co.x >= f_start - 0.01:
                    u = min(1.0, max(0.0, (kp.co.x - f_start) / f_len))
                    u = u * u * (3 - 2 * u)
                    for p in (kp.co, kp.handle_left, kp.handle_right):
                        p.y += d[fc.array_index] * u
            fc.update()


# ============================================================================ in-shot state switches (N12, N13)
def _key_const(owner, path, frame_vals, index=-1):
    import anim as A
    for f, v in frame_vals:
        if index >= 0:
            getattr(owner, path)[index] = v
            owner.keyframe_insert(path, index=index, frame=f)
        else:
            setattr(owner, path, v) if not hasattr(owner, "default_value") else None
            owner.keyframe_insert(path, frame=f)


def _const_interp(id_):
    import anim as A
    ad = id_.animation_data
    if ad and ad.action:
        for fc in A._fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def _emission_gates():
    """Insert a keyable multiply ('StateGate') in front of every emission strength in the file. Returns
    [(material, gate_value_socket, is_sign)]."""
    out = []
    for m in bpy.data.materials:
        if not m.use_nodes or m.get("state_gated"):
            continue
        nt = m.node_tree
        targets = []
        for n in nt.nodes:
            if n.type == "BSDF_PRINCIPLED" and "Emission Strength" in n.inputs:
                s = n.inputs["Emission Strength"]
                if s.is_linked or s.default_value > 0.0:
                    targets.append(s)
            elif n.type == "EMISSION":
                targets.append(n.inputs["Strength"])
        if not targets:
            continue
        g = nt.nodes.new("ShaderNodeValue"); g.name = "StateGate"; g.outputs[0].default_value = 1.0
        for s in targets:
            mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
            if s.is_linked:
                src = s.links[0].from_socket
                nt.links.new(src, mul.inputs[0])
            else:
                mul.inputs[0].default_value = s.default_value
            nt.links.new(g.outputs[0], mul.inputs[1])
            nt.links.new(mul.outputs[0], s)
        m["state_gated"] = True
        is_sign = any(k in m.name for k in ("sign", "Sign", "Neon", "neon", "Board", "Lightbox", "Blade", "LH_sign", "Billboard"))
        out.append((m, g.outputs[0], is_sign))
    return out


def kill_state(S, frame, keep_sign_level=None):
    """Everything lit in the current state goes dark from `frame` on (constant keys): lights, emission, rain,
    haze. Sign materials can stay at keep_sign_level (e.g. 0.25 for 'neon just coming on')."""
    import anim as A
    lights = [o for o in bpy.data.objects if o.type == "LIGHT" and not o.get("state_layer")]
    for o in lights:
        e = o.data.energy
        for f, v in ((frame - 1, e), (frame, 0.0)):
            o.data.energy = v
            o.data.keyframe_insert("energy", frame=f)
        o.data.energy = e
        _const_interp(o.data)
    for m, sock, is_sign in _emission_gates():
        lvl = keep_sign_level if (is_sign and keep_sign_level is not None) else 0.0
        for f, v in ((frame - 1, 1.0), (frame, lvl)):
            sock.default_value = v
            sock.keyframe_insert("default_value", frame=f)
        _const_interp(m.node_tree)
    for o in bpy.data.objects:
        if o.name.startswith(("Rain", "Eave", "Haze", "CornerHaze", "LampHaze", "Steam")) and not o.get("state_layer"):
            for f, v in ((frame - 1, o.hide_render), (frame, True)):
                o.hide_render = v
                o.keyframe_insert("hide_render", frame=f)
            o.hide_render = False
            _const_interp(o)


def _layer_light(o, f_on, f_off=None):
    e = o.data.energy
    keys = [(f_on - 1, 0.0), (f_on, e)] if f_on > -1e8 else [(0, e)]
    if f_off is not None:
        keys += [(f_off - 1, e), (f_off, 0.0)]
    for f, v in keys:
        o.data.energy = v
        o.data.keyframe_insert("energy", frame=f)
    o.data.energy = e
    o["state_layer"] = True
    _const_interp(o.data)
    return o


def world_mix(S, layers):
    """World made of several gradient skies, each visible over a frame range: layers = [(f_on, f_off, zenith,
    horizon, ground, strength, warm_dir, warm), ...] (f_off None = to the end)."""
    w = bpy.data.worlds.new("StateSky")
    S.sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    N, L = nt.nodes, nt.links
    out = N["World Output"]
    bg0 = N["Background"]
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1.0; mr.inputs["From Max"].default_value = 1.0
    L.new(sep.outputs[2], mr.inputs["Value"])
    col_sum = None
    for i, (f_on, f_off, zen, hor, gro, stren, wdir, wcol) in enumerate(layers):
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = C.srgb(gro)
        ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = C.srgb(zen)
        e = ramp.color_ramp.elements.new(0.5); e.color = C.srgb(hor)
        e2 = ramp.color_ramp.elements.new(0.49); e2.color = C.srgb(gro)
        L.new(mr.outputs["Result"], ramp.inputs["Fac"])
        col = ramp.outputs["Color"]
        if wdir is not None:
            d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"
            L.new(tc.outputs["Generated"], d.inputs[0]); d.inputs[1].default_value = Vector(wdir).normalized()
            cl = N.new("ShaderNodeMath"); cl.operation = "MAXIMUM"; cl.inputs[1].default_value = 0.0
            p = N.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 6.0
            L.new(d.outputs["Value"], cl.inputs[0]); L.new(cl.outputs[0], p.inputs[0])
            mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "ADD"
            L.new(p.outputs[0], mx.inputs["Factor"]); L.new(col, mx.inputs["A"]); mx.inputs["B"].default_value = C.srgb(wcol)
            col = mx.outputs["Result"]
        g = N.new("ShaderNodeValue")
        keys = [(f_on - 1, 0.0), (f_on, stren)] if f_on > -1e8 else [(0, stren)]
        if f_off is not None:
            keys += [(f_off - 1, stren), (f_off, 0.0)]
        for f, v in keys:
            g.outputs[0].default_value = v
            g.outputs[0].keyframe_insert("default_value", frame=f)
        mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
        L.new(col, mul.inputs["A"])
        cmb = N.new("ShaderNodeCombineColor"); L.new(g.outputs[0], cmb.inputs[0]); L.new(g.outputs[0], cmb.inputs[1]); L.new(g.outputs[0], cmb.inputs[2])
        L.new(cmb.outputs[0], mul.inputs["B"])
        if col_sum is None:
            col_sum = mul.outputs["Result"]
        else:
            add = N.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "ADD"; add.inputs["Factor"].default_value = 1.0
            L.new(col_sum, add.inputs["A"]); L.new(mul.outputs["Result"], add.inputs["B"])
            col_sum = add.outputs["Result"]
    L.new(col_sum, bg0.inputs["Color"])
    bg0.inputs["Strength"].default_value = 1.0
    _const_interp(nt)
    return w


def layer_morning_grey(S, f_on, f_off=None):
    """Flat morning grey after rain: soft overcast skylight from the open street, no sun, no neon."""
    sky = C.area_light("Grey_Sky", (28.0, -14.0, 22.0), (28.0, 1.5, 0.0), 11000.0, "#cfd8e0", 30.0, size_y=14.0)
    sky.data.volume_factor = 0.0
    bounce = C.area_light("Grey_Street", (28.0, -3.5, 0.6), (28.0, 2.5, 1.6), 380.0, "#b9c2c6", 12.0, size_y=1.2)
    bounce.data.volume_factor = 0.0
    arc = C.area_light("Grey_ArcadeFill", (28.0, 1.8, 3.2), (28.0, 1.8, 0.0), 90.0, "#d7dde0", 10.0, size_y=2.4)
    arc.data.volume_factor = 0.0
    for o in (sky, bounce, arc):
        _layer_light(o, f_on, f_off)
    return [sky, bounce, arc]


def layer_evening_gold(S, f_on, f_off=None):
    """Evening gold raking under the arcade from the open plaza side (+X, -Y), warm sky; a little dust."""
    sun_dir = Vector((-0.66, 0.66, -0.36)).normalized()
    l = bpy.data.lights.new("Gold_Sun", "SUN")
    l.energy = 4.6
    l.color = C.srgb("#ffb066")[:3]
    l.angle = math.radians(1.0)
    l.volume_factor = 1.0
    o = bpy.data.objects.new("Gold_Sun", l)
    S.sc.collection.objects.link(o)
    o.rotation_euler = sun_dir.to_track_quat("-Z", "Y").to_euler()
    fill = C.area_light("Gold_SkyFill", (28.0, -14.0, 18.0), (28.0, 1.5, 0.0), 6000.0, "#8fa0c0", 30.0, size_y=14.0)
    fill.data.volume_factor = 0.0
    bounce = C.area_light("Gold_Bounce", (29.0, -2.5, 0.4), (28.5, 1.6, 1.4), 500.0, "#ffb47a", 8.0, size_y=1.0)
    bounce.data.volume_factor = 0.0
    for ob in (o, fill, bounce):
        _layer_light(ob, f_on, f_off)
    dst = K.dust("Gold_Dust", (25.0, -0.5, 0.2), (32.0, 3.4, 3.2), count=420, size=0.0018, color="#ffe2b0", strength=1.2, seed=8)
    for f, v in ((f_on - 1, True), (f_on, False)):
        dst.hide_render = v
        dst.keyframe_insert("hide_render", frame=f)
    dst["state_layer"] = True
    _const_interp(dst)
    hz = C.volume_haze(S.sc, density=0.006, color=(1.0, 0.86, 0.7), anisotropy=0.6, size=1, center=(28, 1, 4))
    hz.scale = (30, 24, 10)
    hz.name = "GoldHaze"
    hz["state_layer"] = True
    for f, v in ((f_on - 1, True), (f_on, False)):
        hz.hide_render = v
        hz.keyframe_insert("hide_render", frame=f)
    _const_interp(hz)
    return [o, fill, bounce]


def occlusion_frames(S, cam, arm, frames, blocker_prefixes):
    """For each frame: fraction of her sample points (bones) hidden behind objects whose name starts with one of
    blocker_prefixes, seen from cam. Returns {frame: fraction}."""
    sc = S.sc
    pts_b = ["head", "neck_01", "spine_03", "spine_01", "pelvis", "hand_l", "hand_r", "lowerarm_l", "lowerarm_r",
             "calf_l", "calf_r", "foot_l", "foot_r", "upperarm_l", "upperarm_r", "thigh_l", "thigh_r"]
    out = {}
    for f in frames:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        cpos = cam.matrix_world.translation
        rgt = (cam.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        pts = []
        for b in pts_b:
            for tail in (False, True):
                pts.append(C.bone_world(arm, b, tail=tail))
        # the silhouette edges: points beside the torso, hips, skirt hem and head (clothes and hair reach out there)
        for b, w in (("spine_03", 0.2), ("spine_01", 0.19), ("pelvis", 0.22), ("head", 0.11), ("calf_l", 0.2), ("calf_r", 0.2)):
            c = C.bone_world(arm, b)
            pts += [c + rgt * w, c - rgt * w]
        pts.append(C.bone_world(arm, "head", tail=True) + Vector((0, 0, 0.06)))
        hidden = 0
        for p in pts:
            d = p - cpos
            hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, cpos, d.normalized(), distance=d.length - 0.02)
            if hit and ob is not None and ob.name.startswith(tuple(blocker_prefixes)):
                hidden += 1
        out[f] = hidden / len(pts)
    return out


# ============================================================================ the transformation walk (N12, N13)
WALK_Y = 1.0                    # her feet line on the arcade floor (just inside the pillars)
WIPE_T = 149.12                 # N12: the end pillar fully covers her
WIPE_PILLAR = Vector((PLAZA_X0 - 0.3, 0.3, 0.0))
VIEW_A = math.radians(50.0)     # both shots look along F_AX (into the arcade, toward +X +Y)
F_AX = Vector((math.sin(VIEW_A), math.cos(VIEW_A), 0.0))
WALK_V = 1.2                    # m/s
STOP_T = 151.5


def wipe_x():
    """Her pelvis x when the ray from N12's camera through the wipe pillar's centre crosses her walking line."""
    return WIPE_PILLAR.x + (WALK_Y - WIPE_PILLAR.y) * (F_AX.x / F_AX.y)


WARP = (0.30, 0.36, 0.3)        # seconds before / after WIPE_T that are compressed, and the compression factor


def warp_keys(obj, f_a, f_b, f_c, c):
    """Time-warp an object's keys: keys in [f_a, f_b] scale about f_c by c; keys before f_a shift later by
    (1-c)(f_c-f_a); keys after f_b shift earlier by (1-c)(f_b-f_c). Continuous, keeps f_c fixed."""
    import anim as A
    def m(x):
        if x < f_a:
            return x + (1 - c) * (f_c - f_a)
        if x > f_b:
            return x - (1 - c) * (f_b - f_c)
        return f_c + (x - f_c) * c
    for fc in A._fcurves(obj.animation_data.action):
        for kp in fc.keyframe_points:
            x0 = kp.co.x
            kp.co.x = m(x0)
            kp.handle_left.x = kp.co.x + (kp.handle_left.x - x0) * (c if f_a <= x0 <= f_b else 1.0)
            kp.handle_right.x = kp.co.x + (kp.handle_right.x - x0) * (c if f_a <= x0 <= f_b else 1.0)
        fc.update()


def transform_walk(S, arm, with_stop=True):
    """Bake the same walk on any of her rigs: 82_08 walk heading -X along WALK_Y at WALK_V m/s, her pelvis at
    wipe_x() on WIPE_T; then (with_stop) she stops on STOP_T and turns her back to N13's lens (facing F_AX) by
    ~152.2 (about 90 % of the turn on the 152.14 cut). Returns dict(stop_feet=Vector, final_heading_deg)."""
    import anim as A
    sc = S.sc
    F = S.fi
    G = ARC_Z
    t_a = 147.15                 # fixed song time for both shots, so the walk phase matches across the N12/N13 cut
    fa = F(t_a)
    src0, srcd = 9.6, 4.5
    A.mocap(arm, "82_08", fa, src_from_s=src0, src_dur_s=srcd, place=(36.0, WALK_Y), heading_deg=270.0)
    arm.location.z = G
    n = int(round(srcd * 24))
    bpy.context.view_layer.update()
    sc.frame_set(fa); p0 = arm.matrix_world @ arm.pose.bones["pelvis"].head
    sc.frame_set(fa + n); p1 = arm.matrix_world @ arm.pose.bones["pelvis"].head
    v0 = (p1 - p0).xy.length / srcd
    k = WALK_V / v0                       # >1 faster
    scale_keys(arm, fa, fa + n, fa, 1.0 / k)
    bpy.context.view_layer.update()
    sc.frame_set(F(WIPE_T)); bpy.context.view_layer.update()
    pw = arm.matrix_world @ arm.pose.bones["pelvis"].head
    arm.location.x += wipe_x() - pw.x
    arm.location.y += WALK_Y - pw.y
    bpy.context.view_layer.update()
    # the pillar wipe: compress the part of the walk where she is (almost) fully behind the pillar, about WIPE_T,
    # so the full occlusion lasts ~3-4 frames instead of ~12 (unseen speed-up; the visible walk is unchanged)
    warp_keys(arm, F(WIPE_T - WARP[0]), F(WIPE_T + WARP[1]), F(WIPE_T), WARP[2])
    bpy.context.view_layer.update()
    out = {"speed_k": k}
    # keep her eyes ahead (slightly toward the lens side) instead of the clip's head turns
    look = bpy.data.objects.new(f"LookAhead_{arm.name}", None); S.sc.collection.objects.link(look)
    for t in [147.4 + 0.25 * i for i in range(23)]:
        sc.frame_set(F(t)); bpy.context.view_layer.update()
        pp = arm.matrix_world @ arm.pose.bones["pelvis"].head
        look.location = Vector((pp.x - 3.0, pp.y - 0.9, G + 1.45))
        look.keyframe_insert("location", frame=F(t))
    A.set_interp(look, "BEZIER", "AUTO")
    for b_, infl in (("head", 0.75), ("neck_01", 0.35)):
        dt = arm.pose.bones[b_].constraints.new("DAMPED_TRACK")
        dt.target = look
        dt.track_axis = "TRACK_Z"
        dt.influence = infl
        if with_stop:
            for t, v in ((STOP_T - 0.2, infl), (STOP_T + 0.1, 0.0)):
                dt.influence = v
                dt.keyframe_insert("influence", frame=F(t))
    if not with_stop:
        return out
    # the stop and the turn (pose-to-pose on top of the held last walk frame)
    f_stop0 = F(STOP_T - 0.25)
    for fc in A._fcurves(arm.animation_data.action):
        pts = [kp for kp in fc.keyframe_points if kp.co.x > f_stop0 + 0.01]
        for kp in reversed(pts):
            fc.keyframe_points.remove(kp)
        fc.update()
    sc.frame_set(f_stop0); bpy.context.view_layer.update()
    ps = arm.matrix_world @ arm.pose.bones["pelvis"].head
    hip_h = (arm.matrix_world @ arm.data.bones["pelvis"].head_local).z - 0.012
    stop = Vector((ps.x - 0.28, WALK_Y, hip_h))
    a_end = math.degrees(math.atan2(F_AX.y, F_AX.x))

    def stand(t, yaw_deg, head=(0, 0, 0), spine_x=0.0, weight=0.0, arms_k=1.0):
        sc.frame_set(F(t)); bpy.context.view_layer.update()
        A.reset_pose(arm)
        face = Vector((math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg)), 0))
        rgt = Vector((face.y, -face.x, 0))
        pelvis_place(arm, stop + rgt * (0.03 * weight), face)
        down = Vector((0, 0, -1))
        W = lambda v: world_dir_to_arm(arm, v)
        pose = {
            "thigh_l": ("dir", W(down + face * 0.02 - rgt * 0.06)), "calf_l": ("dir", W(down - rgt * 0.03)),
            "foot_l": ("dir", W(face + down * 0.45 - rgt * 0.12)),
            "thigh_r": ("dir", W(down - face * 0.02 + rgt * 0.06)), "calf_r": ("dir", W(down + rgt * 0.03)),
            "foot_r": ("dir", W(face + down * 0.45 + rgt * 0.12)),
            "spine_01": ("rot", (spine_x * 0.3, 0, 0)), "spine_02": ("rot", (spine_x * 0.4, 0, 0)), "spine_03": ("rot", (spine_x * 0.3, 0, 0)),
            "neck_01": ("rot", (head[0] * 0.4, head[1] * 0.4, head[2] * 0.4)), "head": ("rot", (head[0] * 0.6, head[1] * 0.6, head[2] * 0.6)),
            "upperarm_l": ("dir", W(down - rgt * 0.18 * arms_k)), "lowerarm_l": ("dir", W(down - rgt * 0.1 + face * 0.12)),
            "upperarm_r": ("dir", W(down + rgt * 0.18 * arms_k)), "lowerarm_r": ("dir", W(down + rgt * 0.1 + face * 0.12)),
        }
        A.apply_pose(arm, pose)
        A.hand_shape(arm, "l", 0.3, thumb=0.25); A.hand_shape(arm, "r", 0.3, thumb=0.25)
        A.key_pose(arm, F(t))

    stand(STOP_T, 180.0, head=(2, 0, 0), weight=0.5)
    stand(STOP_T + 0.12, 180.0, head=(0, -6, 0))
    stand(151.8, 140.0, head=(-2, -18, 0), weight=-0.5)          # turning to her right, head leads
    stand(152.0, 96.0, head=(-3, -14, 0))
    stand(152.2, a_end + 4.0, head=(-4, -3, 0), weight=0.3)
    stand(S.t1 + 0.5, a_end, head=(-5, 0, 0), spine_x=-2.0)
    A.set_interp(arm, "BEZIER", "EASE_IN_OUT")
    sc.frame_set(F(S.t1 + 0.5)); bpy.context.view_layer.update()
    feet = (arm.matrix_world @ arm.pose.bones["foot_l"].head + arm.matrix_world @ arm.pose.bones["foot_r"].head) / 2
    out.update(stop_feet=Vector((feet.x, feet.y, G)), stop_pelvis=stop, final_heading_deg=a_end)
    return out


def rhyme_a_camera(feet, heading_deg):
    """N14's rhyme-A camera (lead's numbers) relative to her feet and her heading: 2.289 m straight behind her,
    0.022 m to her left, 1.30 m up; aim 1.521 m ahead, 0.015 m left, 1.05 m up; 35 mm."""
    h = math.radians(heading_deg)
    fwd = Vector((math.cos(h), math.sin(h), 0))
    left = Vector((-fwd.y, fwd.x, 0))
    cam = feet - fwd * 2.289 + left * 0.022 + Vector((0, 0, 1.30))
    aim = feet + fwd * 1.521 + left * 0.015 + Vector((0, 0, 1.05))
    return cam, aim
