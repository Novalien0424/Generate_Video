import bpy, time, sys
sc = bpy.context.scene; ee = sc.eevee
cam = sc.camera
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
def run(label, **kw):
    for k,v in kw.items(): setattr(ee, k, v)
    sc.render.filepath = f"/tmp/claude-501/perf_{label}.png"
    t=time.time(); bpy.ops.render.render(write_still=True); print(f"PERF {label}: {time.time()-t:.1f}s")
print("settings", ee.taa_render_samples, ee.use_raytracing, getattr(ee,'use_shadows',None), ee.shadow_ray_count, ee.shadow_step_count, getattr(ee,'use_fast_gi',None))
run("base64")
run("s32", taa_render_samples=32)
run("s32_noRT", taa_render_samples=32, use_raytracing=False)
run("s16_noRT", taa_render_samples=16, use_raytracing=False)
run("s32_noRT_sh1", taa_render_samples=32, use_raytracing=False, shadow_ray_count=1, shadow_step_count=4)
