import csv, math, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
sh = list(csv.DictReader(open('/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv/deliverables/ai_shots/SHOTS.csv')))
fr = {}
for line in open(os.path.join(HERE, 'sources', 'shot_frames.csv')):
    p = line.strip().split(',')
    fr[p[0]] = (int(p[4]), int(p[5]))
shots = []
for r in sh:
    f, fh = fr[r['id']]
    shots.append(dict(id=r['id'], loc=r['location'], d=f / 24, dh=fh / 24, f=f, fh=fh, start=float(r['start_s'])))
shots.sort(key=lambda s: s['start'])
D = sum(s['d'] for s in shots)
DH = sum(s['dh'] for s in shots)
print(f"shots={len(shots)} total={D:.2f}s handles_total={DH:.2f}s")
hist = {}
for s in shots:
    b = '<1.8' if s['d'] < 1.8 else '1.8-3' if s['d'] < 3 else '3-4' if s['d'] < 4 else '4-5' if s['d'] < 5 else '5-6' if s['d'] < 6 else '6-9'
    hist[b] = hist.get(b, 0) + 1
print('histogram', hist, 'shots<5s', sum(1 for s in shots if s['d'] < 5), 'shots<4s', sum(1 for s in shots if s['d'] < 4))

# ---------- Seedance 2.5 reference-to-video (fal global endpoint), video refs => x0.6, billed on input+output seconds
SD = {'480p': (864, 496, 0.0214), '720p': (1280, 720, 0.0214), '1080p': (1920, 1080, 0.0234)}


def sd_cost(in_s, out_s, res):
    W, H, rate = SD[res]
    tok = H * W * (in_s + out_s) * 24 / 1024
    return tok * rate / 1000 * 0.6


res_sd = {}
for res in ['480p', '720p', '1080p']:
    a = sum(sd_cost(s['dh'], s['dh'], res) for s in shots)
    b = sum(sd_cost(s['dh'], max(4, s['dh']), res) for s in shots)
    c = sd_cost(D, D, res)
    res_sd[res] = (a, b, c)
    print(f"Seedance2.5 {res}: per-shot handles out=in ${a:.2f} | per-shot out>=4s ${b:.2f} | contiguous segments in=out=film ${c:.2f}")
print("Seedance $/ (in+out) second with video ref: 480p %.4f 720p %.4f 1080p %.4f" % (sd_cost(1, 0, '480p'), sd_cost(1, 0, '720p'), sd_cost(1, 0, '1080p')))
print(f"Seedance draft 480p + complete 1080p (per shot, out>=4s): ${res_sd['480p'][1] + res_sd['1080p'][1]:.2f}")


# ---------- H3 Max 3d-to-video
def lat(sec):
    # latent frames fitted to fal's published reference-video table (2 s->12, 5 s->32, 10 s->67, 15 s->102 at 24 fps);
    # values between 2 and 5 s are linear interpolation (approximation, unverified)
    if sec <= 2:
        return 12
    if sec < 5:
        return 12 + (sec - 2) * (20 / 3)
    return 7 * sec - 3


def h3_shot(sec, res, nimg):
    rate = {'480P': 0.05, '768P': 0.08, '1080P': 0.16}[res]
    vt = lat(sec) * (390 if res == '480P' else 1008)
    tok = vt + nimg * 1824  # 16:9 reference image = 1,824 tokens
    return rate * max(5, math.ceil(sec)), max(0, tok - 4096) * 0.02 / 1000


groups = []
cur = []
for s in shots:
    if cur and (cur[-1]['loc'] != s['loc'] or sum(x['d'] for x in cur) + s['d'] > 15):
        groups.append(cur)
        cur = []
    cur.append(s)
groups.append(cur)
print('H3 batched requests (consecutive, same location, <=15 s):', len(groups))
billed = sum(max(5, math.ceil(s['d'])) for s in shots)
print('H3 billed seconds (per-shot 5 s minimum, rounded up):', billed)
for res in ['480P', '768P', '1080P']:
    for nimg in [0, 3, 6]:
        gen = sum(h3_shot(s['d'], res, nimg)[0] for s in shots)
        tk = sum(h3_shot(s['d'], res, nimg)[1] for s in shots)
        print(f"H3 3d2v {res} own refs={nimg}: video ${gen:.2f} + tokens ${tk:.2f} + $0.50 fee: per-shot ${gen + tk + 0.5 * len(shots):.2f} | batched ${gen + tk + 0.5 * len(groups):.2f}")

# ---------- H3 recast windows (5-30 s of consecutive shots)
wins = []
cur = []
for s in shots:
    if cur and sum(x['d'] for x in cur) + s['d'] > 30:
        wins.append(cur)
        cur = []
    cur.append(s)
wins.append(cur)
wd = [sum(x['d'] for x in w) for w in wins]
print('recast windows', len(wins), [round(x, 2) for x in wd])
print(f"H3 recast 1080p ${sum(max(5, x) for x in wd) * 0.45:.2f} | 768p ${sum(max(5, x) for x in wd) * 0.30:.2f}")


# ---------- LTX render-to-real ($0.0024075 per output megapixel W*H*frames, rounded up per request)
def ltx(frames, W, H, refine=False):
    mp = math.ceil(W * H * frames * (4 if refine else 1) / 1e6)
    return mp * 0.0024075


l720 = sum(ltx(s['f'], 1280, 720) if s['d'] <= 6 else ltx(s['f'], 848, 480) for s in shots)
l480 = sum(ltx(s['f'], 848, 480) for s in shots)
l720r = sum(ltx(s['f'], 1280, 720, True) if s['d'] <= 6 else ltx(s['f'], 848, 480, True) for s in shots)
print(f"LTX render-to-real 720p (shots>6 s at 480p) ${l720:.2f} | 480p ${l480:.2f} | 720p + detail_refine ${l720r:.2f}")

k = sum(max(3, s['dh']) for s in shots)
print(f"Kling O3 pro v2v edit $0.168/s, input>=3 s: ${k * 0.168:.2f} (billed {k:.1f}s) | O3 4k edit $0.42/s ${k * 0.42:.2f}")
w = sum(max(2, s['dh']) for s in shots)
print(f"Wan 2.7 edit-video 1080p $0.15/s (input>=2 s): ${w * 0.15:.2f} | 720p ${w * 0.10:.2f}")
hh = sum(max(3, s['dh']) for s in shots)
print(f"Happy Horse video-edit 1080p $0.56/s ${hh * 0.56:.2f} | 720p $0.28/s ${hh * 0.28:.2f} (billed {hh:.1f}s)")
print(f"Gemini Omni Flash 1.1 edit 1080p $0.15/s ${DH * 0.15:.2f} | 720p ${DH * 0.10:.2f}")
lu = sum(2.16 if s['dh'] <= 5 else 4.32 for s in shots)
lu7 = sum(1.08 if s['dh'] <= 5 else 2.16 for s in shots)
print(f"Luma Ray3.2 v2v 1080p ${lu:.2f} | 720p ${lu7:.2f}")
print(f"id-v2v 720p $0.20/s ${DH * 0.20:.2f}")
print(f"FLUX-3 edit-video $0.03/s ${DH * 0.03:.2f} | Lucy restyle $0.01/s ${DH * 0.01:.2f}")
json.dump(dict(groups=[[s['id'] for s in g] for g in groups], windows=[[s['id'] for s in w] for w in wins]), open(os.path.join(HERE, 'sources', 'h3_groups_recast_windows.json'), 'w'))
print('\nShort-shot effects (single shot, 3 refs for H3, handles +0.5 s for Seedance):')
for d in [1.46, 2.0, 3.0, 4.0, 5.0, 8.66]:
    dh = d + 0.5
    h = sum(h3_shot(d, '1080P', 3)) + 0.5
    print(f" {d}s: Seedance1080 out=in ${sd_cost(dh, dh, '1080p'):.2f}, out>=4 ${sd_cost(dh, max(4, dh), '1080p'):.2f} | H3 1080P ${h:.2f} (billed {max(5, math.ceil(d))}s) => per screen-second H3 ${h / d:.2f}, Seedance ${sd_cost(dh, dh, '1080p') / d:.2f}")
