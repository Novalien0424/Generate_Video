"""The three rhyming camera set-ups shared by the livehouse (Taipei) and the grand theatre (Buenos Aires).
STAGE CONVENTION (both stages): the centre mark is at (0, 0, stage_z). The house/audience is toward -Y.
Upstage is +Y. Her entrance wing is at -X (stage right as the audience sees it is +X; we don't use it).
She walks from the wing toward +X, so her goal is SCREEN RIGHT in every audience-side or wing shot.
All functions return (camera_location, aim_target, lens) for S.camera()/S.cam_key().

A  wing-from-behind (S21, S37, S38 first frame). As used by the livehouse (the reference): A_wing(pos) with
   her FEET 1.10 m ahead of pos in +X and rot_deg=66 (turned 24 deg toward the house), head turned 16 deg
   toward the light; the camera sits behind her LEFT shoulder (upstage side); the lit circle lands lower-left
   of her, her silhouette centre-right. Relative to her feet: cam = feet + (-2.25, +0.42, +1.30),
   aim = feet + (+1.50, -0.25, +1.05), 35 mm (with eye_z = stage + 1.24).
B  first-breath close-up: S23 = profile from her right side, cold, 85 mm; S39 = frontal, warm, 50 mm.
C  centre-mark medium wide: S25 cold (fist in skirt) vs S41 warm (hand given). 35 mm from the house side,
   3/4 angle from house left.
"""
from mathutils import Vector


def A_wing(pos, eye_z, stage_z=0.0):
    p = Vector(pos)
    cam = Vector((p.x - 1.15, p.y + 0.42, eye_z + 0.06))
    aim = Vector((p.x + 2.6, p.y - 0.25, stage_z + 1.05))
    return cam, aim, 35


def B_profile(head, cold=True):
    """S23: her right-side profile (she faces -Y, so her right is -X)."""
    h = Vector(head)
    return Vector((h.x - 0.95, h.y - 0.18, h.z + 0.02)), Vector((h.x, h.y - 0.05, h.z - 0.02)), 85


def B_front(head):
    """S39: frontal, slightly off-axis to clear the mic, at her eye height."""
    h = Vector(head)
    return Vector((h.x + 0.32, h.y - 1.65, h.z + 0.01)), Vector((h.x, h.y, h.z - 0.03)), 50


def C_mark(mark, stage_z=0.0):
    m = Vector(mark)
    return Vector((m.x - 2.2, m.y - 3.6, stage_z + 1.45)), Vector((m.x, m.y, stage_z + 1.05)), 35
