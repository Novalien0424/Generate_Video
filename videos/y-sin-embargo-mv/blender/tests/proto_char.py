import bpy, sys, math, os
from mathutils import Vector
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.faceservice import FaceService

OUT = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def human(name, pheno, targets, parts, clothes, skin, rig="default", x=0.0):
    hi = HumanService._create_default_human_info_dict()
    hi["name"] = name
    hi["phenotype"].update({k:v for k,v in pheno.items() if k!="race"})
    if "race" in pheno: hi["phenotype"]["race"] = pheno["race"]
    hi["targets"] = [{"target": t, "value": v} for t,v in targets.items()]
    hi.update(parts)
    hi["clothes"] = clothes
    hi["skin_mhmat"] = skin
    hi["skin_material_type"] = "ENHANCED_SSS"
    hi["rig"] = rig
    st = HumanService.get_default_deserialization_settings()
    st["subdiv_levels"] = 1
    bm = HumanService.deserialize_from_dict(hi, st)
    root = bm.parent if bm.parent else bm
    root.location.x = x
    return bm

girl = human("Girl",
  {"gender":0.0,"age":0.47,"muscle":0.45,"weight":0.42,"proportions":0.8,"height":0.45,"cupsize":0.45,"firmness":0.6,
   "race":{"caucasian":0.7,"african":0.1,"asian":0.2}},
  {"l-eye-scale-incr":0.55,"r-eye-scale-incr":0.55,"nose-scale-horiz-decr":0.25,"nose-scale-vert-decr":0.2,
   "chin-width-decr":0.2,"head-oval":0.5,"mouth-upperlip-volume-incr":0.2,"mouth-lowerlip-volume-incr":0.3},
  {"eyes":"high-poly.mhclo","eyebrows":"eyebrow010.mhclo","eyelashes":"eyelashes02.mhclo","teeth":"teeth_base.mhclo","tongue":"tongue01.mhclo","hair":"ponytail01.mhclo"},
  ["female_elegantsuit01.mhclo","shoes06.mhclo"], "young_caucasian_female.mhmat", x=-0.45)

old = human("OldMan",
  {"gender":1.0,"age":0.87,"muscle":0.4,"weight":0.55,"proportions":0.6,"height":0.5,
   "race":{"caucasian":0.85,"african":0.05,"asian":0.1}},
  {"nose-scale-vert-incr":0.2,"nose-hump-incr":0.3,"l-eye-scale-incr":0.2,"r-eye-scale-incr":0.2},
  {"eyes":"high-poly.mhclo","eyebrows":"eyebrow001.mhclo","eyelashes":"eyelashes01.mhclo","teeth":"teeth_base.mhclo","tongue":"tongue01.mhclo","hair":"short02.mhclo"},
  ["male_elegantsuit01.mhclo","fedora01.mhclo","shoes01.mhclo"], "old_caucasian_male.mhmat", x=0.45)

print("OBJECTS:", [ (o.name,o.type) for o in bpy.data.objects])
# camera + lights
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.lens = 50
cam.location = (0, -4.2, 1.2); cam.rotation_euler = (math.radians(88), 0, 0)
def light(n, kind, loc, energy, color=(1,1,1), size=1.0):
    l = bpy.data.objects.new(n, bpy.data.lights.new(n, kind)); sc.collection.objects.link(l)
    l.location = loc; l.data.energy = energy; l.data.color = color
    if kind=="AREA": l.data.size = size
    d = Vector((0,0,1.3)) - Vector(loc); l.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
    return l
light("Key","AREA",(-2.5,-3,2.6),900,(1,0.88,0.75),2)
light("Fill","AREA",(3,-2.5,1.5),250,(0.7,0.8,1),3)
light("Rim","AREA",(0,2.5,2.8),700,(1,0.7,0.5),1.5)
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.02,0.02,0.03,1)
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.view_settings.view_transform = "AgX"
sc.render.filepath = OUT + "_full.png"
bpy.ops.render.render(write_still=True)
# face close-ups
for tgt, nm in ((girl,"girl"),(old,"old")):
    root = tgt.parent if tgt.parent else tgt
    hx = root.location.x
    cam.data.lens = 85
    z = 1.58 if nm=="girl" else 1.66
    cam.location = (hx, -1.35, z); cam.rotation_euler = (math.radians(90), 0, 0)
    sc.render.filepath = OUT + f"_{nm}_face.png"
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + ".blend")
