"""Shot framework. A shot module (blender/shots/Sxx.py) defines build(S) and receives a ShotCtx `S`.

Timing: everything is authored in SONG SECONDS. S.f(t) converts song seconds to this shot's local
frame. Every shot is rendered with HANDLES (12 frames) before and after its cut points so the editor
can dissolve or slip a cut; keep action alive through the handles (don't freeze, don't end a move
exactly on the cut). The cut range is frames S.cut_first..S.cut_last.
"""
import bpy, os, sys, math, json
from mathutils import Vector, Euler, Quaternion

sys.path.insert(0, os.path.dirname(__file__))
import common as C
import anim as A

HANDLES = 12


class ShotCtx:
    def __init__(self, sid, quality="final"):
        self.sid = sid
        self.spec = C.SHOT[sid]
        self.quality = quality
        self.H = HANDLES
        a, b = C.song_frame(self.spec["start"]), C.song_frame(self.spec["end"])
        self.g0 = a                      # global frame of the cut-in
        self.n = b - a                   # frames inside the cut
        self.cut_first = 1 + self.H
        self.cut_last = self.H + self.n
        self.first, self.last = 1, self.n + 2 * self.H
        self.sc = C.new_scene(sid)
        C.render_setup(self.sc, quality)
        self.sc.frame_start, self.sc.frame_end = self.first, self.last
        self.chars = {}
        self.cam = None

    # ---- time
    @property
    def t0(self):
        return self.spec["start"]

    @property
    def t1(self):
        return self.spec["end"]

    def f(self, t):
        """song seconds -> local frame (float)."""
        return t * C.FPS - self.g0 + 1 + self.H

    def t(self, f):
        return (f - 1 - self.H + self.g0) / C.FPS

    def fi(self, t):
        return int(round(self.f(t)))

    # ---- content
    def char(self, cid, name=None, loc=(0, 0, 0), rot_deg=0.0):
        arm, body, objs = C.load_char(cid, name or cid, location=loc, rot_z=math.radians(rot_deg))
        A.reset_pose(arm)
        self.chars[name or cid] = arm
        return arm

    def camera(self, lens=35, loc=(0, -5, 1.6), target=(0, 0, 1.4), fstop=None, focus=None, name="Cam"):
        tgt = bpy.data.objects.new(name + "_aim", None)
        self.sc.collection.objects.link(tgt)
        tgt.location = target
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.sensor_width = 36
        cd.clip_start = 0.05
        cd.clip_end = 400
        cam = bpy.data.objects.new(name, cd)
        self.sc.collection.objects.link(cam)
        cam.location = loc
        con = cam.constraints.new("TRACK_TO")
        con.target = tgt
        con.track_axis = "TRACK_NEGATIVE_Z"
        con.up_axis = "UP_Y"
        if fstop:
            cd.dof.use_dof = True
            cd.dof.aperture_fstop = fstop
            if focus is not None:
                if isinstance(focus, (tuple, list, Vector)):
                    fe = bpy.data.objects.new(name + "_focus", None)
                    self.sc.collection.objects.link(fe)
                    fe.location = focus
                    focus = fe
                cd.dof.focus_object = focus
        self.sc.camera = cam
        self.cam, self.cam_aim = cam, tgt
        return cam

    def cam_key(self, t, loc=None, target=None, lens=None, roll=None, ease="EASE_IN_OUT"):
        """Key camera position / aim / focal length at song time t (seconds)."""
        f = self.f(t)
        if loc is not None:
            self.cam.location = loc
            self.cam.keyframe_insert("location", frame=f)
        if target is not None:
            self.cam_aim.location = target
            self.cam_aim.keyframe_insert("location", frame=f)
        if lens is not None:
            self.cam.data.lens = lens
            self.cam.data.keyframe_insert("lens", frame=f)
        if roll is not None:
            self.cam.rotation_euler = (0, 0, 0)
            # roll via a child-of-free approach: constraint TRACK_TO ignores rotation; use the aim's up
        for ob in (self.cam, self.cam_aim, self.cam.data):
            A.set_interp(ob, "BEZIER", ease)

    def handheld(self, amp=0.006, rot_amp=0.0, freq=0.35, seed=7):
        """Gentle handheld drift: noise modifiers on camera + aim location (seek-safe, deterministic)."""
        for ob, s in ((self.cam, seed), (self.cam_aim, seed + 11)):
            if not ob.animation_data or not ob.animation_data.action:
                ob.keyframe_insert("location", frame=self.first)
            for fc in A._fcurves(ob.animation_data.action):
                if fc.data_path == "location":
                    m = fc.modifiers.new("NOISE")
                    m.scale = 24 / freq / 4
                    m.strength = amp * (1.0 if ob is self.cam else 1.6)
                    m.phase = s + fc.array_index * 13.7
                    m.blend_in = 0

    def keep_face_bright(self, arm, energy=8.0, color="#ffffff", dist=0.9, side=-0.4):
        """A soft fill that only lights this character's face (restyle hygiene: faces readable)."""
        head = C.bone_world(arm, "head")
        l = C.area_light(f"FaceFill_{arm.name}", (head.x + side, head.y - dist, head.z + 0.1),
                         (head.x, head.y, head.z + 0.05), energy, color, 0.6)
        return l

    # ---- output
    def set_quality(self):
        C.render_setup(self.sc, self.quality)

    def save(self):
        out = os.path.join(C.ROOT, "shots", f"{self.sid}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=out)
        return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    sid = argv[0]
    mode = "stills"
    times = None
    frames = None
    for i, a in enumerate(argv):
        if a == "--mode":
            mode = argv[i + 1]
        if a == "--times":
            times = [float(x) for x in argv[i + 1].split(",")]
        if a == "--frames":
            frames = [int(x) for x in argv[i + 1].split("-")]
    quality = "final" if mode == "final" else "preview"
    S = ShotCtx(sid, quality)
    sys.path.insert(0, os.path.join(C.ROOT, "shots"))
    sys.path.insert(0, os.path.join(C.ROOT, "sets"))
    import importlib
    mod = importlib.import_module(sid)
    mod.build(S)
    for ob in bpy.data.objects:
        if ob.type == "ARMATURE":
            A.fix_quat_continuity(ob)
    sc = S.sc
    if mode != "final":
        sc.eevee.taa_render_samples = 16
        sc.render.resolution_percentage = 50
    S.save()
    if mode == "stills":
        ts = times or [S.t0 + (S.t1 - S.t0) * k for k in (0.05, 0.5, 0.95)]
        os.makedirs(os.path.join(C.PROJ, "renders", "stills"), exist_ok=True)
        for k, t in enumerate(ts):
            sc.frame_set(int(round(S.f(t))))
            sc.render.filepath = os.path.join(C.PROJ, "renders", "stills", f"{sid}_{k}_{t:07.2f}.png")
            bpy.ops.render.render(write_still=True)
    else:
        sub = "shots" if mode == "final" else "preview"
        outdir = os.path.join(C.PROJ, "renders", sub, sid)
        os.makedirs(outdir, exist_ok=True)
        sc.render.filepath = os.path.join(outdir, "f_")
        if frames:
            sc.frame_start, sc.frame_end = frames
        bpy.ops.render.render(animation=True)
    meta = {"sid": sid, "g0": S.g0, "n": S.n, "handles": S.H, "first": S.first, "last": S.last,
            "cut_first": S.cut_first, "cut_last": S.cut_last}
    os.makedirs(os.path.join(C.PROJ, "renders", "meta"), exist_ok=True)
    json.dump(meta, open(os.path.join(C.PROJ, "renders", "meta", f"{sid}.json"), "w"))
    print("SHOT_DONE", json.dumps(meta))


if __name__ == "__main__":
    main()
