import bpy, sys, math, os
sys.path.insert(0, "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender/lib")
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.assetservice import AssetService
import common as C, chars as CH
out = sys.argv[sys.argv.index("--")+1]; cands = sys.argv[sys.argv.index("--")+2].split(",")
sc = C.new_scene(); C.render_setup(sc, "final", (900, 600)); sc.eevee.taa_render_samples = 16
spec = CH.SPECS["hy26"]
hi = HumanService._create_default_human_info_dict()
ph = dict(spec["pheno"]); race = ph.pop("race"); hi["phenotype"].update(ph); hi["phenotype"]["race"] = race
hi.update({"eyes": "high-poly.mhclo", "hair": "elv_50supdo1.mhclo"}); hi["skin_mhmat"]="young_asian_female.mhmat"; hi["skin_material_type"]="ENHANCED_SSS"
st = HumanService.get_default_deserialization_settings(); st["subdiv_levels"]=1
body = HumanService.deserialize_from_dict(hi, st)
C.world(sc, (0.05,0.05,0.06), 1)
C.area_light("K", (-2,-3,3), (0,0,1.1), 600, "#ffffff", 2)
C.area_light("B", (1.5,3,3), (0,0,1.2), 500, "#ffffff", 2)
for c in cands:
    p = AssetService.find_asset_absolute_path(c + ".mhclo", asset_subdir="clothes")
    HumanService.add_mhclo_asset(p, body, asset_type="Clothes", subdiv_levels=1, material_type="MAKESKIN")
    objs = [o for o in bpy.data.objects if o.type=="MESH" and c in o.name]
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(C.mat("red", "#640410", 0.55))
    for k,(loc,tgt) in enumerate((((0,-4.0,1.0),(0,0,0.9)), ((0.3,3.2,1.35),(0,0,1.1)))):
        cam = C.camera(lens=35, loc=loc, target=tgt)
        sc.render.filepath = f"{out}_{c}_{k}.png"; bpy.ops.render.render(write_still=True)
    for o in objs: bpy.data.objects.remove(o)
