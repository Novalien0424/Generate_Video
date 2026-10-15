# H3 night report: base20e_end1

| Shot | frames | total min | enc s | ctl s | samp s | dec s | peak mem GB | peak swap GB | GPU mean % | CPU mean % | her id median/p10 | Hai id median/p10 | flicker | 17f jump |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N05 | 0/107 | run failed: see runs/N05_base20e_end1.json |
| N08 | 56/56 | 54.2 | 61.4 | 214.1 | 2912.1 | 46.1 | 25.0 | 15.05 | 95.33 | 11.98 | 0.587/0.421 | -/- | 6.43 | 0.45 |

Segment preview failed: Command '['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-start_number', '1', '-i', '/Users/novalien0424/ComfyUI-H3/output/h3/N05_base20e_end1/f_%05d_.png', '-vf', "select='between(n\\,8\\,98)',setpts=N/24/TB", '-frames:v', '91', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/restyle/h3/reports/base20e_end1/tmp/N05.mp4']' returned non-zero exit status 254.
