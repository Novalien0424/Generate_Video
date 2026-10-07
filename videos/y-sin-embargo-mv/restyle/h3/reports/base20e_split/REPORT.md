# H3 night report: base20e_split

| Shot | frames | total min | enc s | ctl s | samp s | dec s | peak mem GB | peak swap GB | GPU mean % | CPU mean % | her id median/p10 | Hai id median/p10 | flicker | 17f jump |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N05 | 0/107 | run failed: see runs/N05_base20e_split.json |
| N08 | 56/56 | 49.7 | 66.3 | 214.3 | 2639.0 | 46.0 | 26.0 | 16.41 | 94.42 | 6.78 | 0.665/0.559 | -/- | 6.78 | 0.45 |

Segment preview failed: Command '['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-start_number', '1', '-i', '/Users/novalien0424/ComfyUI-H3/output/h3/N05_base20e_split/f_%05d_.png', '-vf', "select='between(n\\,8\\,98)',setpts=N/24/TB", '-frames:v', '91', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/restyle/h3/reports/base20e_split/tmp/N05.mp4']' returned non-zero exit status 254.
