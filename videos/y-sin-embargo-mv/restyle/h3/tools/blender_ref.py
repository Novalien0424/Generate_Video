"""Blender reference frames for the audit videos and sheets.

The 1080p PNG renders (renders/shots/<ID>/f_*.png) were removed after delivery (2026-10-08). The same frames are
on Drive as ai_shots/<ID>/<ID>_handles.mp4 (crf 12): clip frame i = f_<first + i>.png, with first/last per shot
in renders/meta/blender_frames.json. Local PNGs win when a shot is re-rendered.
"""
import json
import subprocess
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

PROJ = Path(__file__).resolve().parents[3]
DRIVE_SHOTS = (Path.home() / "Library/CloudStorage/GoogleDrive-novalien@gmail.com/我的雲端硬碟/AI_Stuff/AI_Video"
               / "Y_sin_embargo_MV_動畫音樂影片/ai_shots")
W, H = 864, 486  # decode size: both audits shrink the tile further


@lru_cache(maxsize=2)
def _clip(sid):
    rng = json.loads((PROJ / "renders/meta/blender_frames.json").read_text()).get(sid)
    clip = DRIVE_SHOTS / sid / f"{sid}_handles.mp4"
    if not rng or not clip.exists():
        return None, []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(clip), "-vf", f"scale={W}:{H}", "-f", "rawvideo",
                          "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return rng[0], list(np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3))


def frame(sid, want):
    """BGR image of Blender frame number `want` (nearest one rendered), or None when there is none."""
    pngs = sorted((PROJ / f"renders/shots/{sid}").glob("f_*.png"))
    if pngs:
        return cv2.imread(str(min(pngs, key=lambda x: abs(int(x.stem[2:]) - want))))
    first, frames = _clip(sid)
    if not frames:
        return None
    return frames[min(max(want - first, 0), len(frames) - 1)]
