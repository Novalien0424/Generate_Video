import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import bpy


output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 30
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(output / "frame_")
bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.18)
ring = bpy.context.object
material = bpy.data.materials.new("Turquoise")
if material.node_tree is None:
    material.use_nodes = True
material.diffuse_color = (0.12, 0.8, 0.65, 1)
material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.8, 0.65, 1)
ring.data.materials.append(material)
bpy.ops.object.shade_smooth()
ring.rotation_euler = (0.3, 0, 0)
ring.keyframe_insert(data_path="rotation_euler", frame=1)
ring.rotation_euler = (0.3, math.pi, math.pi / 2)
ring.keyframe_insert(data_path="rotation_euler", frame=30)
bpy.ops.object.camera_add(location=(0, -6.5, 3.9), rotation=(math.radians(59), 0, 0))
scene.camera = bpy.context.object
bpy.ops.object.light_add(type="AREA", location=(0, -2, 4))
bpy.context.object.data.energy = 500
bpy.context.object.data.shape = "DISK"
bpy.context.object.data.size = 5
scene.world = bpy.data.worlds.new("Background")
if scene.world.node_tree is None:
    scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.04, 0.06, 0.09, 1)
bpy.ops.render.render(animation=True)
