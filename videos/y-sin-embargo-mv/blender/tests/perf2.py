import bpy, time
sc = bpy.context.scene; ee = sc.eevee
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
ee.taa_render_samples = 32
sc.frame_start, sc.frame_end = 1, 12
sc.render.filepath = "/tmp/claude-501/perfanim_"
import bpy
times=[]
def pre(s, *a): times.append(time.time())
bpy.app.handlers.render_pre.append(pre)
t=time.time(); bpy.ops.render.render(animation=True); T=time.time()-t
d=[times[i+1]-times[i] for i in range(len(times)-1)]
print("PERF anim total %.1f per-frame %s" % (T, ["%.1f"%x for x in d]))
