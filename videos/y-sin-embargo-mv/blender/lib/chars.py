"""Build the film's characters with MPFB and save each to blender/chars/<id>.blend.

Run: blender -b -P lib/chars.py -- <id|all>
Each file holds one collection named <id> with the armature (game_engine rig),
the body (ARKit face-unit shape keys loaded and interpolated to eyebrows,
eyelashes, eyes, teeth) and the clothes, recoloured to plain matte fabrics.
"""
import bpy, sys, os, math
from mathutils import Vector

ROOT = "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender"
sys.path.insert(0, os.path.join(ROOT, "lib"))
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.faceservice import FaceService

BROWN_EYES = {"IrisMajorColor": (0.055, 0.028, 0.014, 1.0), "IrisMinorColor": (0.018, 0.010, 0.006, 1.0)}

def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)

# ---------------------------------------------------------------- character specs
ASIAN = {"asian": 0.92, "caucasian": 0.06, "african": 0.02}
GIRL_FACE = {
    "l-eye-scale-incr": 0.45, "r-eye-scale-incr": 0.45,
    "l-eye-corner2-down": 0.35, "r-eye-corner2-down": 0.35,
    "l-eye-height2-incr": 0.25, "r-eye-height2-incr": 0.25,
    "nose-scale-horiz-decr": 0.15, "nose-scale-vert-decr": 0.25, "nose-point-width-decr": 0.3,
    "chin-width-decr": 0.25, "chin-height-decr": 0.15, "head-oval": 0.6, "head-round": 0.25,
    "mouth-lowerlip-volume-incr": 0.45, "mouth-upperlip-volume-incr": 0.15, "mouth-scale-horiz-decr": 0.1,
    "l-cheek-volume-incr": 0.2, "r-cheek-volume-incr": 0.2,
}
SPECS = {
    "hy17": {
        "label": "Hsiao-yun 17",
        "pheno": {"gender": 0.0, "age": 0.36, "muscle": 0.4, "weight": 0.38, "proportions": 0.85, "height": 0.625,
                  "cupsize": 0.4, "firmness": 0.6, "race": ASIAN},
        "targets": GIRL_FACE,
        "parts": {"eyes": "high-poly.mhclo", "eyebrows": "eyebrow009.mhclo", "eyelashes": "eyelashes02.mhclo",
                  "teeth": "teeth_base.mhclo", "tongue": "tongue01.mhclo", "hair": "ponytail01.mhclo"},
        "clothes": ["female_elegantsuit01.mhclo", "shoes04.mhclo"],
        "skin": "young_asian_female.mhmat",
        "colors": {"female_elegantsuit01": ("blouse_skirt",), "shoes04": "#141414", "eyebrow009": "black",
                   "hair": "black"},
        "mole": True,
    },
    "hy26": {
        "label": "Hsiao-yun 26",
        "pheno": {"gender": 0.0, "age": 0.51, "muscle": 0.42, "weight": 0.4, "proportions": 0.9, "height": 0.502,
                  "cupsize": 0.45, "firmness": 0.6, "race": ASIAN},
        "targets": dict(GIRL_FACE, **{"chin-height-decr": 0.05, "l-cheek-volume-incr": 0.1, "r-cheek-volume-incr": 0.1}),
        "parts": {"eyes": "high-poly.mhclo", "eyebrows": "eyebrow009.mhclo", "eyelashes": "eyelashes03.mhclo",
                  "teeth": "teeth_base.mhclo", "tongue": "tongue01.mhclo", "hair": "elv_50supdo1.mhclo"},
        "clothes": ["dress_camisole_full_skirt.mhclo", "flats_ballet.mhclo"],
        "skin": "young_asian_female.mhmat",
        "colors": {"dress_camisole_full_skirt": "dress:#640410", "flats_ballet": "#0b0a0b", "hair": "black", "eyebrow009": "black"},
        "mole": True,
    },
    "hy17club": {
        "label": "Hsiao-yun 17, club look (green keyhole dress, hair down)",
        "pheno": {"gender": 0.0, "age": 0.36, "muscle": 0.4, "weight": 0.38, "proportions": 0.85, "height": 0.625,
                  "cupsize": 0.4, "firmness": 0.6, "race": ASIAN},
        "targets": GIRL_FACE,
        "parts": {"eyes": "high-poly.mhclo", "eyebrows": "eyebrow009.mhclo", "eyelashes": "eyelashes02.mhclo",
                  "teeth": "teeth_base.mhclo", "tongue": "tongue01.mhclo", "hair": "culturalibre_hair_01.mhclo"},
        "clothes": ["dress_keyhole_neck.mhclo", "flats_ballet.mhclo"],
        "skin": "young_asian_female.mhmat",
        "colors": {"dress_keyhole_neck": "dress:#1f4a3a", "flats_ballet": "#0d0d0e", "hair": "black", "eyebrow009": "black"},
        "mole": True,
    },
    "hy20": {
        "label": "Hsiao-yun 20, practice years (cream fisherman sweater, long dark skirt, bob)",
        "pheno": {"gender": 0.0, "age": 0.44, "muscle": 0.4, "weight": 0.39, "proportions": 0.88, "height": 0.56,
                  "cupsize": 0.42, "firmness": 0.6, "race": ASIAN},
        "targets": GIRL_FACE,
        "parts": {"eyes": "high-poly.mhclo", "eyebrows": "eyebrow009.mhclo", "eyelashes": "eyelashes02.mhclo",
                  "teeth": "teeth_base.mhclo", "tongue": "tongue01.mhclo", "hair": "bob02.mhclo"},
        "clothes": ["sweater_fisherman.mhclo", "skirt_full_long.mhclo", "flats_ballet.mhclo"],
        "inflate": {"sweater_fisherman": 0.007},
        "skin": "young_asian_female.mhmat",
        "colors": {"sweater_fisherman": "knit:#d9cfbd", "skirt_full_long": "dress:#22232a", "flats_ballet": "#141414",
                   "hair": "black", "eyebrow009": "black"},
        "mole": True,
    },
    "hy23": {
        "label": "Hsiao-yun 23 (black fitted knee-length dress, long hair down)",
        "pheno": {"gender": 0.0, "age": 0.48, "muscle": 0.41, "weight": 0.4, "proportions": 0.9, "height": 0.52,
                  "cupsize": 0.44, "firmness": 0.6, "race": ASIAN},
        "targets": GIRL_FACE,
        "parts": {"eyes": "high-poly.mhclo", "eyebrows": "eyebrow009.mhclo", "eyelashes": "eyelashes03.mhclo",
                  "teeth": "teeth_base.mhclo", "tongue": "tongue01.mhclo", "hair": "culturalibre_hair_01.mhclo"},
        "clothes": ["dress_shift.mhclo", "flats_ballet.mhclo"],
        "skin": "young_asian_female.mhmat",
        "colors": {"dress_shift": "dress:#111114", "flats_ballet": "#0b0b0c", "hair": "black", "eyebrow009": "black"},
        "mole": True,
    },
    "hai": {
        "label": "Uncle Hai",
        "pheno": {"gender": 1.0, "age": 0.95, "muscle": 0.25, "weight": 0.22, "proportions": 0.5, "height": 0.368,
                  "race": {"asian": 0.9, "caucasian": 0.05, "african": 0.05}},
        "targets": {"l-eye-eyefold-down": 0.5, "r-eye-eyefold-down": 0.5, "l-eye-bag-incr": 0.4, "r-eye-bag-incr": 0.4,
                    "head-age-incr": 0.6, "nose-scale-vert-incr": 0.1, "mouth-angles-down": 0.2,
                    "l-cheek-bones-incr": 0.35, "r-cheek-bones-incr": 0.35},
        "parts": {"eyes": "high-poly.mhclo", "eyebrows": "eyebrow001.mhclo", "eyelashes": "eyelashes01.mhclo",
                  "teeth": "teeth_base.mhclo", "tongue": "tongue01.mhclo", "hair": "short04.mhclo"},
        "clothes": ["elvs_mens_sweatersuitset1.mhclo", "scarf.mhclo", "shoes03.mhclo"],
        "skin": "old_asian_male.mhmat",
        "colors": {"elvs_mens_sweatersuitset1": ("vest_shirt_trousers",), "scarf": "#5a0b10", "shoes03": "#101010",
                   "hair": "white", "eyebrow001": "grey", "scruffy_beard": "tint:white"},
    },
    "mother": {
        "label": "Mrs. Lin",
        "pheno": {"gender": 0.0, "age": 0.71, "muscle": 0.4, "weight": 0.48, "proportions": 0.5, "height": 0.441,
                  "cupsize": 0.45, "firmness": 0.35, "race": ASIAN},
        "targets": {"l-eye-scale-incr": 0.2, "r-eye-scale-incr": 0.2, "head-round": 0.4, "mouth-angles-down": 0.15,
                    "l-eye-bag-incr": 0.3, "r-eye-bag-incr": 0.3},
        "parts": {"eyes": "high-poly.mhclo", "eyebrows": "eyebrow010.mhclo", "eyelashes": "eyelashes01.mhclo",
                  "teeth": "teeth_base.mhclo", "tongue": "tongue01.mhclo", "hair": "culturalibre_hair_02.mhclo"},
        "clothes": ["female_casualsuit01.mhclo", "f_cardigan_long_open_front.mhclo", "elvs_lady_apron1.mhclo", "shoes01.mhclo"],
        "skin": "middleage_asian_female.mhmat",
        "colors": {"female_casualsuit01": "#3a3d44", "f_cardigan_long_open_front": "#6d6a66",
                   "elvs_lady_apron1": "#8fb0c8", "shoes01": "#4a3a30", "hair": "black", "eyebrow010": "black"},
    },
    "father": {
        "label": "Mr. Lin",
        "pheno": {"gender": 1.0, "age": 0.72, "muscle": 0.45, "weight": 0.68, "proportions": 0.45, "height": 0.477,
                  "race": ASIAN},
        "targets": {"head-round": 0.35, "head-fat-incr": 0.3, "neck-double-incr": 0.2, "l-eye-bag-incr": 0.35, "r-eye-bag-incr": 0.35},
        "parts": {"eyes": "high-poly.mhclo", "eyebrows": "eyebrow001.mhclo", "eyelashes": "eyelashes01.mhclo",
                  "teeth": "teeth_base.mhclo", "tongue": "tongue01.mhclo", "hair": "short02.mhclo"},
        "clothes": ["male_casualsuit03.mhclo", "shoes01.mhclo"],
        "skin": "middleage_asian_male.mhmat",
        "colors": {"male_casualsuit03": ("olive_shirt_trousers",), "shoes01": "#2b231d", "hair": "black", "eyebrow001": "black"},
    },
}

# ---------------------------------------------------------------- materials
def fabric_material(name, color, rough=0.82, sheen=0.1, normal_img=None, weave=0.0, weave_scale=900.0):
    """Plain matte fabric. normal_img: the garment's own fold normal map (keeps folds/seams readable);
    weave > 0 adds a fine cotton-weave bump so tight light garments never read as skin."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(color) if isinstance(color, str) else color
    b.inputs["Roughness"].default_value = rough
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = sheen
    normal_out = None
    if normal_img is not None:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = normal_img
        t.image.colorspace_settings.name = "Non-Color"
        n = nt.nodes.new("ShaderNodeNormalMap"); n.inputs["Strength"].default_value = 1.0
        nt.links.new(t.outputs["Color"], n.inputs["Color"])
        normal_out = n.outputs["Normal"]
    if weave > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "DIAGONAL"
        w.inputs["Scale"].default_value = weave_scale; w.inputs["Distortion"].default_value = 0.5
        nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = weave
        bump.inputs["Distance"].default_value = 0.0005
        nt.links.new(w.outputs["Fac"], bump.inputs["Height"])
        if normal_out is not None:
            nt.links.new(normal_out, bump.inputs["Normal"])
        normal_out = bump.outputs["Normal"]
    if normal_out is not None:
        nt.links.new(normal_out, b.inputs["Normal"])
    return m


def _find_image(mat, kind):
    if not mat or not mat.use_nodes:
        return None
    for n in mat.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image:
            nm = (n.image.name + " " + n.label + " " + n.name).lower()
            if kind == "normal" and "normal" in nm:
                return n.image
            if kind == "diffuse" and not any(k in nm for k in ("normal", "bump", "spec", "rough", "ao", "disp")):
                return n.image
    return None


def textured_tint_material(name, src_mat, tint, rough=0.55, alpha=True, keep_luma=0.75):
    """Hair/eyebrow cards: keep the texture's alpha and some of its luminance, tint the colour."""
    img = _find_image(src_mat, "diffuse")
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    col = srgb(tint)
    if img is None:
        b.inputs["Base Color"].default_value = col
        return m
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(t.outputs["Color"], bw.inputs["Color"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 1.0 - keep_luma
    mr.inputs["To Max"].default_value = 1.0 + keep_luma * 0.6
    nt.links.new(bw.outputs["Val"], mr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    mul.inputs[6].default_value = col
    nt.links.new(mr.outputs["Result"], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    if alpha:
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        m.surface_render_method = "DITHERED"
    if "Coat Weight" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.6
    return m


def tint_existing(mat, value=0.25, sat=0.4, hue=0.5, mult=None, lerp=0.0):
    """Recolour an MPFB textured material in place: HSV + optional multiply between every image
    texture's Color output and its consumers (keeps the asset's alpha and shading intact)."""
    if not mat or not mat.use_nodes:
        return
    nt = mat.node_tree
    for tex in [n for n in nt.nodes if n.type == "TEX_IMAGE"]:
        nm = (tex.image.name if tex.image else "").lower()
        if any(k in nm for k in ("normal", "bump", "spec", "rough", "_ao", "disp")):
            continue
        outs = [l for l in nt.links if l.from_node == tex and l.from_socket.name == "Color"]
        if not outs:
            continue
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Hue"].default_value = hue
        hsv.inputs["Saturation"].default_value = sat
        hsv.inputs["Value"].default_value = value
        nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])
        src = hsv.outputs["Color"]
        if mult:
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
            mx.blend_type = "MIX" if lerp else "MULTIPLY"
            mx.inputs["Factor"].default_value = lerp if lerp else 1.0
            mx.inputs[7].default_value = srgb(mult)
            nt.links.new(src, mx.inputs[6]); src = mx.outputs[2]
        for l in outs:
            nt.links.new(src, l.to_socket)
    for n in nt.nodes:   # MakeSkin "diffuseIntensity" mixes a flat light colour in; make the texture win
        if n.type == "MIX_RGB" and n.name.startswith("diffuseIntensity"):
            n.inputs["Fac"].default_value = 1.0


HAIR_TINT = {  # value, saturation, colour, lerp (0 = multiply)
    "black": (0.32, 0.25, "#3a3a44", 0.0),
    "darkbrown": (0.5, 0.6, "#5a4a42", 0.0),
    "white": (1.2, 0.0, "#cfcbc4", 0.72),
    "grey": (1.0, 0.0, "#8e8a85", 0.6),
    "salt": (0.9, 0.05, "#77736e", 0.45),
}


# Multi-zone garments: assign colours by material slot order or by height on the body.
ZONED = {
    "blouse_skirt": [("#e8edf3", 0.9, "top"), ("#1b2436", 0.8, "bottom")],
    "vest_shirt_trousers": [("#e6e2da", 0.8, "shirt"), ("#585a5c", 0.9, "vest"), ("#4a4c50", 0.85, "bottom")],
    "olive_shirt_trousers": [("#5b5f3e", 0.8, "top"), ("#2f3033", 0.85, "bottom"), -0.13],
}


def zone_split(obj, zones, waist_z):
    """Give a garment two (or three) plain materials split at the waist height."""
    if isinstance(zones[-1], float):
        waist_z += zones[-1]; zones = zones[:-1]
    nimg = _find_image(obj.active_material, "normal")
    mats = [fabric_material(f"{obj.name}_{z[2]}", z[0], z[1], sheen=0.25 if z[2] in ("top", "shirt") else 0.1,
                            normal_img=nimg, weave=0.35 if z[2] in ("top", "shirt") else 0.15) for z in zones]
    obj.data.materials.clear()
    for m in mats:
        obj.data.materials.append(m)
    mw = obj.matrix_world
    for p in obj.data.polygons:
        z = (mw @ p.center).z
        if len(mats) == 2:
            x = abs((mw @ p.center).x)
            p.material_index = 1 if (z < waist_z and x < 0.21) else 0
        else:
            # shirt shows at collar/cuffs only roughly: top band above chest and below wrists -> shirt
            if z < waist_z - 0.02:
                p.material_index = 2
            else:
                p.material_index = 1
    return mats


def recolor(char_objs, spec, waist_z):
    for o in char_objs:
        if o.type != "MESH":
            continue
        key = o.name.split(".", 1)[-1]
        c = spec["colors"].get(key)
        is_hair = o.name.endswith(spec["parts"]["hair"].replace(".mhclo", "")) or key == spec["parts"]["hair"].replace(".mhclo", "")
        if is_hair:
            v, sat, mult, lerp = HAIR_TINT[spec["colors"]["hair"]]
            for sl in o.material_slots:
                tint_existing(sl.material, value=v, sat=sat, mult=mult, lerp=lerp)
            continue
        if key.startswith("eyebrow") and c:
            brow = {"black": "#17120f", "grey": "#8e8984", "white": "#c9c5bf"}.get(c, "#17120f")
            img = _find_image(o.active_material, "diffuse")
            m = bpy.data.materials.new(o.name + "_brow")
            m.use_nodes = True
            nt = m.node_tree; b = nt.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = srgb(brow)
            b.inputs["Roughness"].default_value = 0.85
            b.inputs["Specular IOR Level"].default_value = 0.05
            if img is not None:
                t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
                mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.use_clamp = True
                mul.inputs[1].default_value = 1.9
                nt.links.new(t.outputs["Alpha"], mul.inputs[0])
                nt.links.new(mul.outputs[0], b.inputs["Alpha"])
                m.surface_render_method = "DITHERED"
            o.data.materials.clear(); o.data.materials.append(m)
            continue
        if c is None:
            continue
        if isinstance(c, str) and c.startswith("knit:"):
            nimg = _find_image(o.active_material, "normal")
            m = fabric_material(f"{o.name}_knit", c[5:], rough=0.95, sheen=0.4, normal_img=nimg, weave=0.6, weave_scale=260.0)
            o.data.materials.clear(); o.data.materials.append(m)
            continue
        if isinstance(c, str) and c.startswith("dress:"):
            nimg = _find_image(o.active_material, "normal")
            m = fabric_material(f"{o.name}_fabric", c[6:], rough=0.74, sheen=0.22, normal_img=nimg, weave=0.12, weave_scale=1400.0)
            o.data.materials.clear(); o.data.materials.append(m)
            continue
        if isinstance(c, str) and c.startswith("tint:"):
            v, sat, mult, lerp = HAIR_TINT[c[5:]]
            for sl in o.material_slots:
                tint_existing(sl.material, value=v, sat=sat, mult=mult, lerp=lerp)
            continue
        if isinstance(c, tuple):
            zone_split(o, ZONED[c[0]], waist_z)
        else:
            nimg = _find_image(o.active_material, "normal")
            m = fabric_material(f"{o.name}_fabric", c, normal_img=nimg)
            o.data.materials.clear(); o.data.materials.append(m)


def add_mole(arm, body):
    """A tiny dark mole below the left eye, parented to the head bone."""
    head = arm.data.bones["head"]
    # find the skin surface point: left cheek below the eye (character's left = +X in MPFB)
    mw = body.matrix_world
    best, bestd = None, 1e9
    hz = (arm.matrix_world @ head.head_local).z
    target = Vector((0.035, -0.09, hz + 0.085))
    for v in body.data.vertices:
        p = mw @ v.co
        d = (p - target).length
        if d < bestd:
            best, bestd = p, d
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0016, location=best, segments=12, ring_count=8)
    mole = bpy.context.active_object
    mole.name = arm.name + ".mole"
    mole.scale = (1, 0.45, 1)
    mat = bpy.data.materials.new("mole"); mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.03, 0.018, 0.014, 1)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
    mole.data.materials.append(mat)
    mole.parent = arm
    mole.parent_type = "BONE"
    mole.parent_bone = "head"
    mole.matrix_parent_inverse = (arm.matrix_world @ arm.data.bones["head"].matrix_local @
                                  __import__("mathutils").Matrix.Translation((0, head.length, 0))).inverted()
    return mole


EYE_TEX = os.path.join(ROOT, "textures", "eye_dark_brown.png")


def fix_eyes(objs):
    """Replace MPFB's refractive eye shader (renders black in EEVEE). The high-poly eye asset has two islands
    per eye: the eyeball (textured iris/sclera) and a slightly larger front shell (cornea). The textured
    material goes on the eyeball; the cornea becomes a clear glossy shell that only adds the wet highlight."""
    import bmesh
    for o in objs:
        if not (o.type == "MESH" and o.name.endswith("high-poly")):
            continue
        m = bpy.data.materials.new(o.name + "_eye")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(EYE_TEX, check_existing=True)
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Value"].default_value = 1.0
        hsv.inputs["Saturation"].default_value = 1.0
        nt.links.new(t.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.35
        b.inputs["Specular IOR Level"].default_value = 0.5
        b.inputs["Coat Weight"].default_value = 1.0
        b.inputs["Coat Roughness"].default_value = 0.04
        cor = bpy.data.materials.new(o.name + "_cornea")
        cor.use_nodes = True
        cb = cor.node_tree.nodes["Principled BSDF"]
        cb.inputs["Base Color"].default_value = (1, 1, 1, 1)
        cb.inputs["Roughness"].default_value = 0.02
        cb.inputs["Alpha"].default_value = 0.0
        cb.inputs["Specular IOR Level"].default_value = 1.0
        cor.surface_render_method = "BLENDED"
        o.data.materials.clear(); o.data.materials.append(m); o.data.materials.append(cor)
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        seen, islands = set(), []
        for v in bm.verts:
            if v.index in seen:
                continue
            stack, comp = [v], []
            while stack:
                x = stack.pop()
                if x.index in seen:
                    continue
                seen.add(x.index); comp.append(x.index)
                for ed in x.link_edges:
                    stack.append(ed.other_vert(x))
            islands.append(set(comp))
        # per eye: the island reaching furthest forward (min y) is the cornea
        by_side = {}
        for isl in islands:
            xs = sum(bm.verts[i].co.x for i in isl) / len(isl)
            miny = min(bm.verts[i].co.y for i in isl)
            by_side.setdefault(xs > 0, []).append((miny, isl))
        cornea = set()
        for side, lst in by_side.items():
            lst.sort(key=lambda a: a[0])
            if len(lst) > 1:
                cornea |= lst[0][1]
        for f in bm.faces:
            f.material_index = 1 if all(v.index in cornea for v in f.verts) else 0
        bm.to_mesh(o.data); bm.free()


def lighten_hair(objs, spec):
    hair_key = spec["parts"]["hair"].replace(".mhclo", "")
    for o in objs:
        if o.type == "MESH" and len(o.data.vertices) > 60000:
            for md in o.modifiers:
                if md.type == "SUBSURF":
                    md.levels = 0; md.render_levels = 0


def build(cid):
    spec = SPECS[cid]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    hi = HumanService._create_default_human_info_dict()
    hi["name"] = cid
    ph = dict(spec["pheno"]); race = ph.pop("race")
    hi["phenotype"].update(ph); hi["phenotype"]["race"] = race
    hi["targets"] = [{"target": t, "value": v} for t, v in spec["targets"].items()]
    hi.update(spec["parts"])
    hi["clothes"] = spec["clothes"]
    hi["skin_mhmat"] = spec["skin"]
    hi["skin_material_type"] = "ENHANCED_SSS"
    hi["eyes_material_type"] = "PROCEDURAL_EYES"
    hi["eyes_material_settings"] = BROWN_EYES
    hi["rig"] = "game_engine"
    st = HumanService.get_default_deserialization_settings()
    st["subdiv_levels"] = 1
    body = HumanService.deserialize_from_dict(hi, st)
    arm = body.parent
    # ARKit face units on the body, then copied to every child mesh (brows, lashes, eyes, teeth)
    FaceService.load_targets(body, load_microsoft_visemes=False, load_arkit_faceunits=True)
    FaceService.interpolate_targets(body)
    objs = [arm] + [o for o in bpy.data.objects if o.parent == arm]
    waist_z = (arm.matrix_world @ arm.data.bones["spine_01"].head_local).z + 0.06
    recolor(objs, spec, waist_z)
    fix_eyes(objs)
    lighten_hair(objs, spec)
    for key, amount in spec.get("inflate", {}).items():
        for o in objs:
            if o.type == "MESH" and o.name.endswith(key):
                d = o.modifiers.new("Inflate", "DISPLACE"); d.strength = amount; d.mid_level = 0.0
                while o.modifiers.find("Inflate") > 0:
                    bpy.ops.object.modifier_move_up({"object": o}, modifier="Inflate") if False else o.modifiers.move(o.modifiers.find("Inflate"), 0)
    if spec.get("mole"):
        add_mole(arm, body)
    # one collection named after the character
    col = bpy.data.collections.new(cid)
    bpy.context.scene.collection.children.link(col)
    for o in list(bpy.data.objects):
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
    arm["char_id"] = cid
    body["char_body"] = True
    os.makedirs(os.path.join(ROOT, "chars"), exist_ok=True)
    out = os.path.join(ROOT, "chars", f"{cid}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("SAVED", out, "shape keys:", len(body.data.shape_keys.key_blocks) if body.data.shape_keys else 0)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    ids = list(SPECS) if args[0] == "all" else args
    for cid in ids:
        build(cid)
