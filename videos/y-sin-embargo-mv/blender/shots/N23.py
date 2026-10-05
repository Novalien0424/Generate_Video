"""N23 171.13-172.59  TOP-DOWN: directly overhead on the glossy black stage, 35 mm, static: she stands in a gold circle
of light, arms open, her reflection beneath her; the dead white circle of N01 answered in gold."""
import bpy, math
from mathutils import Vector
import common as C, anim as A
import grand as G, grandkit as GK


def build(S):
    env = G.build(S, house_lit=0.3, with_house=False)
    sz = env["stage_z"]
    hy = GK.at_mark(S, env)
    GK.pose_key(hy, S, S.t0 - 0.5, GK.ARMS_OPEN, {"l": (0.05, 0.7, 0), "r": (0.05, 0.7, 0)})
    GK.pose_key(hy, S, S.t1 + 0.5, dict(GK.ARMS_OPEN, head=("rot", (-20, 0, 0))), {"l": (0.05, 0.7, 0), "r": (0.05, 0.7, 0)})
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="full")
    rig = env["rig"]
    G.lights_level(rig, 1, 0.35)
    # the gold circle: a tight hard spot straight down onto the mark
    circ = C.spot_light("GoldCircle", (0, 0.02, sz + 7.6), (0, 0, sz), 9000, "#ffc66a", 18, 0.08, 0.02)   # below the valance
    circ.data.volume_factor = 0.15
    S.camera(lens=50, loc=(0.0, -0.01, sz + 8.5), target=(0, 0, sz), fstop=8.0, focus=(0, 0, sz + 1.4))
    S.cam.constraints[0].up_axis = "UP_Y"
    S.cam_key(S.t0 - 0.5, loc=(0.0, -0.01, sz + 8.5))
    S.cam_key(S.t1 + 0.5, loc=(0.0, -0.01, sz + 8.2))
