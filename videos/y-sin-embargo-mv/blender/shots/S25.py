"""S25 94.78-99.43 livehouse. RHYME C (cold): medium wide from the stage's side-front, 35 mm, static. She sings
on, staring at the back of the room; her right hand leaves the mic stand and gathers the skirt into a fist; the
spot's iris tightens one step at 97.36. (The body contradicts the voice.)"""
import bpy, math
from mathutils import Vector
import common as C, anim as A, rhymes as R
import livehouse as SET


def build(S):
    env = SET.build(S, state="show")
    stand = SET.mic(S, env["col"])
    hy = SET.her_at_mic(S, env, stand)
    SET.key_spot(S, env["spot"], fist=env.get("fist_pt"))
    cam, aim, lens = R.C_mark(SET.MARK, SET.STAGE_Z)
    S.camera(lens=lens, loc=cam, target=aim, fstop=4.0, focus=(0.0, -0.1, 1.4))
    SET.catchlight("S25_Catch", cam, (0, -0.1, SET.STAGE_Z + 1.43), energy=4.0, size=0.4)
