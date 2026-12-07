#!/usr/bin/env python3
"""Look at a downloaded take before deciding to keep it.

    python3 look_at_take.py TAKE.mp4 [--cols 6] [--rows 3] [--out DIR]

Writes DIR/<name>.jpg (a contact sheet of evenly spaced frames; default DIR is ./work/inspect)
and prints the frame count, the hard cuts (frame and second) and the mean change between
consecutive frames, where 0 is a frozen frame and alternating high/low values are drawings held
on twos. Needs ffmpeg on PATH; nothing else.
"""
import argparse, os, shutil, subprocess, sys

W, H = 160, 90          # analysis size: enough to see cuts, small enough to diff in pure Python
CUT_ABS = 28            # a cut changes the picture by more than this mean grey level (0-255)...
CUT_REL = 3             # ...and by more than three times the take's median change


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('src'); ap.add_argument('--cols', type=int, default=6)
    ap.add_argument('--rows', type=int, default=3); ap.add_argument('--out', default='work/inspect')
    a = ap.parse_args()
    if not shutil.which('ffmpeg'):
        sys.exit('ffmpeg is not on PATH: install it (brew install ffmpeg) and run again')
    if not os.path.isfile(a.src):
        sys.exit(f'no such file: {a.src}')
    fps_txt = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate',
                              '-of', 'csv=p=0', a.src], capture_output=True, text=True).stdout.strip() or '25/1'
    num, _, den = fps_txt.partition('/')
    fps = float(num) / float(den or 1)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.src, '-vf', f'scale={W}:{H},format=gray', '-f', 'rawvideo', '-'],
                         capture_output=True).stdout
    n = len(raw) // (W * H)
    if n < 2:
        sys.exit(f'{a.src}: ffmpeg decoded {n} frames; the file is not a readable video')
    d = [sum(abs(x - y) for x, y in zip(raw[(i - 1) * W * H:i * W * H], raw[i * W * H:(i + 1) * W * H])) / (W * H)
         for i in range(1, n)]
    median = sorted(d)[len(d) // 2]
    cuts = [i + 1 for i, x in enumerate(d) if x > CUT_ABS and x > CUT_REL * (median + 1)]
    name = os.path.splitext(os.path.basename(a.src))[0]
    print(f'{name}: {n} frames at {fps:g} fps = {n / fps:.2f} s')
    print('cuts at frames', cuts, '=', [round(c / fps, 2) for c in cuts], 's  (impact frames and smears also show up here)')
    print('change per frame:', ' '.join(f'{x:.0f}' for x in d))
    frozen = sum(1 for x in d if x < 0.5)
    print(f'frozen frames: {frozen} of {n - 1}')
    os.makedirs(a.out, exist_ok=True)
    cells = a.cols * a.rows
    step = max(1, n // cells)
    sel = '+'.join(f'eq(n,{min(n - 1, i * step + step // 2)})' for i in range(cells))
    sheet = os.path.join(a.out, name + '.jpg')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', a.src, '-vf', f"select='{sel}',scale=640:-1,tile={a.cols}x{a.rows}",
                    '-frames:v', '1', '-q:v', '4', sheet], check=True)
    print(f'sheet: {sheet} (every {step} frames from frame {step // 2}); Read it')


main()
