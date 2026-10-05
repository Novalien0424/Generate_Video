import bpy, sys, math, os
sys.path.insert(0, "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender/lib")
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.assetservice import AssetService
import common as C
gender = sys.argv[sys.argv.index("--")+1]; out = sys.argv[sys.argv.index("--")+2]; cands = sys.argv[sys.argv.index("--")+3].split(",")
sc = C.new_scene(); C.render_setup(sc, "final", (480, 480)); sc.eevee.taa_render_samples = 24
C.world(sc, (0.03, 0.03, 0.04), 1.0)
hi = HumanService._create_default_human_info_dict()
hi["phenotype"].update({"gender": gender=="m" and 1.0 or 0.0, "age": 0.6})
hi["phenotype"]["race"] = {"asian": 0.92, "caucasian": 0.06, "african": 0.02}
hi.update({"eyes": "high-poly.mhclo", "eyebrows": "eyebrow009.mhclo"}); hi["skin_mhmat"]="young_asian_female.mhmat"; hi["skin_material_type"]="ENHANCED_SSS"
st = HumanService.get_default_deserialization_settings(); st["subdiv_levels"]=1
body = HumanService.deserialize_from_dict(hi, st)
hz = max((body.matrix_world @ v.co).z for v in body.data.vertices) - 0.12
C.area_light("Key", (-1.2, -1.6, hz + 0.6), (0, 0, hz), 160, "#ffe8d0", 1.0)
C.area_light("Fill", (1.5, -1.2, hz), (0, 0, hz), 50, "#d0dcff", 1.5)
C.area_light("Rim", (0.5, 1.5, hz + 0.6), (0, 0, hz), 160, "#ffffff", 0.8)
cam = C.camera(lens=50, loc=(0.35, -1.25, hz + 0.0), target=(0, 0, hz - 0.06))
for c in cands:
    p = AssetService.find_asset_absolute_path(c + ".mhclo", asset_subdir="hair")
    if not p: print("MISSING", c); continue
    HumanService.add_mhclo_asset(p, body, asset_type="hair", subdiv_levels=1, material_type="MAKESKIN")
    hair = [o for o in bpy.data.objects if o.type=="MESH" and o is not body and c.split('/')[-1] in o.name]
    sc.render.filepath = f"{out}_{c}.png"; bpy.ops.render.render(write_still=True)
    for h in hair: bpy.data.objects.remove(h, do_unlink=True)
