"""Grey-box previs kit for video-reference takes (MAGI-2 and similar), with one worked take.

    blender -b -P previs_kit.py -- demo [--still 0.9] [--out DIR]

Copy this file into the project, keep the helpers, and add one take_<name>() per take to TAKES.
It renders DIR/<take>/f####.png (default DIR ./work/previs) with Workbench: flat solid colours,
no outlines, nothing burned in, 1920x1080, 25 fps, exactly the take's length. Then:

    ffmpeg -framerate 25 -i DIR/<take>/f%04d.png -c:v libx264 -crf 18 -pix_fmt yuv420p <take>.mp4

Render a few --still frames and look at them before the full take: the model follows the framing
literally. Proxies give position, facing and timing only; one flat colour per character; giants
neutral grey at true scale; hard cuts are a change of camera at the time the prompt lists. Every
transform is a pure function of time (no keyframes, no physics), so a take is corrected by editing
numbers. World: X to screen right, Y away from the camera, Z up. Metres. Tested on Blender 5.2.
"""
import bpy, sys, math, os
from mathutils import Vector

FPS = 25
ROOT = os.getcwd()

WHITE = (0.78, 0.86, 0.95)     # SORA: off-white with a blue cast (no pure white fields)
BLACK = (0.03, 0.035, 0.045)   # JIN
CYAN = (0.15, 0.75, 1.0)       # the ring, the gauntlet lens
GREY = (0.42, 0.44, 0.47)      # giants
DARK = (0.16, 0.17, 0.19)      # chains, towers
GROUND = (0.10, 0.11, 0.125)
YELLOW = (0.95, 0.8, 0.15)
SKY = (0.075, 0.085, 0.105)


def lerp(a, b, u):
    return a + (b - a) * u


def clamp01(u):
    return max(0.0, min(1.0, u))


def smooth(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


def mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    return m


def prim(kind, name, material, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), **kw):
    getattr(bpy.ops.mesh, 'primitive_' + kind + '_add')(**kw)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(material)
    if kind in ('uv_sphere', 'cylinder', 'cone', 'torus'):
        for p in o.data.polygons:
            p.use_smooth = True
    o.location, o.rotation_euler, o.scale = loc, rot, scale
    if parent:
        o.parent = parent
    return o


def empty(name):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    return e


def hero(name, colour, lens=False):
    """A capsule body and a ball head, 1.7 m tall, origin at the feet. JIN carries a cyan ball on
    the right forearm as his one identifying prop."""
    root = empty(name)
    m = mat(name, colour)
    prim('cylinder', name + '_body', m, root, loc=(0, 0, 0.82), radius=0.27, depth=1.15, vertices=24)
    prim('uv_sphere', name + '_hip', m, root, loc=(0, 0, 0.25), radius=0.27, segments=24, ring_count=12)
    prim('uv_sphere', name + '_head', m, root, loc=(0, 0, 1.56), radius=0.21, segments=24, ring_count=12)
    if lens:
        prim('uv_sphere', name + '_lens', mat(name + '_lens', CYAN), root, loc=(0.42, 0.05, 1.05),
             radius=0.17, segments=16, ring_count=8)
    return root


def ring(name='ring', r=0.22):
    root = empty(name)
    prim('torus', name + '_t', mat(name, CYAN), root, major_radius=r, minor_radius=r * 0.16,
         major_segments=32, minor_segments=8)
    return root


def cyclops(name='cyclops', h=100.0):
    """Thin robed tower with a ball head; a yellow disc marks where the eye looks (-X)."""
    root = empty(name)
    m = mat(name, GREY)
    prim('cone', name + '_robe', m, root, loc=(0, 0, h * 0.41), radius1=h * 0.13, radius2=h * 0.055,
         depth=h * 0.82, vertices=32)
    prim('uv_sphere', name + '_head', m, root, loc=(0, 0, h * 0.91), radius=h * 0.105, segments=32,
         ring_count=16)
    prim('cylinder', name + '_iris', mat(name + '_iris', YELLOW), root, loc=(-h * 0.1, 0, h * 0.91),
         rot=(0, math.pi / 2, 0), radius=h * 0.05, depth=h * 0.02, vertices=32)
    return root


def beam(name, a, b, width, material):
    """A box from point a to point b: a chain, a ledge."""
    a, b = Vector(a), Vector(b)
    d = b - a
    o = prim('cube', name, material, loc=(a + b) / 2, size=1.0)
    o.scale = (d.length, width, width)
    o.rotation_euler = d.to_track_quat('X', 'Z').to_euler()
    return o


def towers(material, seed=7, n=26, xr=(-120, 260), yr=(60, 260), hr=(18, 70)):
    """A few box towers behind the action for parallax; seeded so every render is the same."""
    s = seed
    out = []
    for i in range(n):
        s = (s * 1103515245 + 12345) & 0x7fffffff; x = lerp(xr[0], xr[1], s / 0x7fffffff)
        s = (s * 1103515245 + 12345) & 0x7fffffff; y = lerp(yr[0], yr[1], s / 0x7fffffff)
        s = (s * 1103515245 + 12345) & 0x7fffffff; h = lerp(hr[0], hr[1], s / 0x7fffffff)
        s = (s * 1103515245 + 12345) & 0x7fffffff; w = lerp(10, 22, s / 0x7fffffff)
        out.append(prim('cube', f'tower{i}', material, loc=(x, y, h / 2), scale=(w, w, h), size=1.0))
    return out


def camera(name='cam'):
    data = bpy.data.cameras.new(name)
    data.sensor_width = 36
    data.clip_start, data.clip_end = 0.05, 4000
    o = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def aim(cam, pos, target, lens, roll=0.0):
    pos, target = Vector(pos), Vector(target)
    cam.location = pos
    q = (target - pos).to_track_quat('-Z', 'Y')
    e = q.to_euler()
    cam.rotation_euler = e
    if roll:
        cam.rotation_euler.rotate_axis('Z', roll)
    cam.data.lens = lens


def face(obj, direction):
    """Turn a proxy to face a horizontal direction (its front is +X)."""
    d = Vector(direction)
    obj.rotation_euler = (0, 0, math.atan2(d.y, d.x))


def setup(seconds):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, int(round(seconds * FPS))
    sh = sc.display.shading
    sh.light, sh.color_type = 'STUDIO', 'MATERIAL'
    sh.show_shadows = sh.show_cavity = sh.show_object_outline = False
    sh.show_specular_highlight = False
    sc.display.render_aa = '8'
    world = bpy.data.worlds.new('w')
    world.color = SKY
    sc.world = world
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    return sc


# ---------------------------------------------------------------- takes

def take_demo():
    """4.0 s. Shot A 0-1.80: both heroes run up a falling chain toward CYCLOPS, side tracking.
    Shot B 1.80-4.00: SORA leaps at the giant eye, the ring ahead of her; camera chases from behind;
    last 0.7 s is a near-hold on the eye."""
    seconds, cut = 4.0, 1.80
    setup(seconds)
    dark = mat('dark', DARK)
    prim('plane', 'ground', mat('ground', GROUND), size=3000)
    towers(dark, n=30, xr=(-160, 320), yr=(70, 300))
    giant = cyclops(h=100.0)
    giant.location = (175, 46, 0)
    eye = Vector((175 - 10.5, 46, 91))                     # the front of the eyeball
    c0, c1 = Vector((-40, 6, 26)), Vector((150, 40, 80))   # the chain, rising to the right
    beam('chain', c0, c1, 3.2, dark)
    along = (c1 - c0).normalized()
    up = Vector((0, 0, 1))
    side = along.cross(up).normalized()                     # towards the camera side of the chain (-Y)
    top = lambda s: lerp(c0, c1, s) + up * 1.75             # a point on the chain's upper face
    sora, jin, rg = hero('SORA', WHITE), hero('JIN', BLACK, lens=True), ring()
    cam = camera()

    def at(t):
        if t < cut:
            u = t / cut
            ps, pj = top(lerp(0.30, 0.52, u)), top(lerp(0.291, 0.511, u))
            for o, p in ((sora, ps), (jin, pj)):
                o.location = p
                face(o, along)
                o.rotation_euler.y = 0.30                      # leaning into the run
            jin.location = pj + side * 1.1                     # JIN on the camera side, a step behind
            sora.location = ps - side * 0.5
            rg.location = ps + along * 1.2 + up * 1.5
            rg.rotation_euler = (0, math.pi / 2, 0)
            rg.scale = (1, 1, 1)
            mid = (ps + pj) / 2
            # rear three-quarter tracking: the heroes run away from the lens up the chain to the giant
            # long lens from well behind, so the giant looms over them
            cp = mid - along * 21 + side * 4.5 + up * 0.2
            look = (mid + up * 0.9 - cp).normalized() + (eye - cp).normalized()   # between them and the eye
            aim(cam, cp, cp + look * 50, 50, roll=math.radians(5))
        else:
            u = (t - cut) / (seconds - cut)
            v = smooth(min(1.0, u / 0.68))                     # she arrives at 68%, then a near-hold
            start = top(0.86)
            ps = lerp(start, eye + Vector((-13, 0, 1.5)), v) + up * (9.0 * math.sin(math.pi * v) * 0.6)
            sora.location = ps
            d = (eye - ps)
            face(sora, d)
            sora.rotation_euler.y = 0.9 * math.sin(math.pi * clamp01(v)) + 0.2
            jin.location = (0, -500, -50)                       # out of this shot
            rg.location = ps + d.normalized() * lerp(1.6, 4.5, v) + up * 0.9
            rg.rotation_euler = (0, math.pi / 2, math.atan2(d.y, d.x))
            k = lerp(1.0, 9.0, v)
            rg.scale = (k, k, k)
            back = -d.normalized()
            aim(cam, ps + back * lerp(7.5, 5.0, v) + up * lerp(2.6, 1.8, v) + Vector((0, -2.4, 0)),
                lerp(ps + up * 1.0, eye, 0.55), lerp(22, 30, v), roll=math.radians(lerp(-7, 0, v)))
    return seconds, at



TAKES = {'demo': take_demo}



def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if not argv or argv[0] not in TAKES:
        sys.exit('usage: blender -b -P previs_kit.py -- <take> [--still SECONDS] [--out DIR]; takes: ' + ', '.join(TAKES))
    name = argv[0]
    seconds, at = TAKES[name]()
    sc = bpy.context.scene
    base = argv[argv.index('--out') + 1] if '--out' in argv else os.path.join(ROOT, 'work', 'previs')
    out = os.path.join(base, name)
    os.makedirs(out, exist_ok=True)
    frames = range(1, sc.frame_end + 1)
    if '--still' in argv:
        frames = [int(round(float(argv[argv.index('--still') + 1]) * FPS)) + 1]
    for f in frames:
        at((f - 1) / FPS)
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f'f{f:04d}.png')
        bpy.ops.render.render(write_still=True)
    print('previs', name, seconds, 's', len(list(frames)), 'frames ->', out)


main()
