import bpy, sys, math
sys.path.insert(0, "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/blender/lib")
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
import retarget
OUT = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24
hi = HumanService._create_default_human_info_dict()
hi["name"]="Girl"; hi["phenotype"].update({"gender":0.0,"age":0.47,"weight":0.42,"proportions":0.8})
hi.update({"eyes":"high-poly.mhclo","hair":"ponytail01.mhclo"}); hi["clothes"]=["female_casualsuit01.mhclo"]; hi["rig"]="game_engine"
hi["skin_mhmat"]="young_caucasian_female.mhmat"; hi["skin_material_type"]="ENHANCED_SSS"
st = HumanService.get_default_deserialization_settings(); st["subdiv_levels"]=0
bm = HumanService.deserialize_from_dict(hi, st); arm = bm.parent
print("ARM", arm.name, arm.type)
a,b = retarget.retarget(arm, "/Users/novalien0424/Projects/Generate_Video/assets/mocap/cmu/104_36__slowwalk8__120fps.bvh", frame_offset=1)
print("RANGE", a, b)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.lens=28; cam.location=(6.5,-6.5,1.6); cam.rotation_euler=(math.radians(85),0,math.radians(45))
l = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun","SUN")); sc.collection.objects.link(l); l.rotation_euler=(0.8,0.2,0.5); l.data.energy=3
bpy.ops.mesh.primitive_plane_add(size=30)
w = bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.3,0.32,0.36,1)
sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 640, 360
n=8
for i in range(n):
    f = int(a + (b-a)*i/(n-1)); sc.frame_set(f)
    # follow the pelvis
    p = arm.matrix_world @ arm.pose.bones["pelvis"].head
    cam.location=(p.x+5.0,p.y-5.0,1.4); 
    sc.render.filepath=f"{OUT}_{i}.png"; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT+".blend")
