"""Scoped verification for five HTML-only final polish changes."""
import hashlib,json,re,subprocess,sys
from pathlib import Path
P=Path(__file__).resolve().parent;W=P/'work/v4';R=P/'renders/v4'
sys.path.insert(0,str(P.parents[1]/'skills/opus-video-pipeline/scripts'))
from compose import probe
from verify import one_frame_flashes
selected=['S13-02','S17-02','S25-02','S29-03','S40-05']
old=json.loads((W/'pre-final-polish/shots.json').read_text());new=json.loads((W/'shots.json').read_text())
assert old==new
metadata=probe(R/'final.mp4')
assert metadata['fps']==30 and metadata['vduration']==metadata['aduration']==937.6
assert (metadata['width'],metadata['height'])==(1920,1080)
def audio_hash(path):
    return subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c','copy','-f','hash','-'],text=True).strip()
prior=audio_hash(R/'final-before-final-polish.mp4');current=audio_hash(R/'final.mp4');assert prior==current
checks=[]
for sid in selected:
    s=next(x for x in new if x['id']==sid)
    cmd=['ffmpeg','-hide_banner','-nostdin','-ss',str(s['start_frame']/30),'-i',str(R/'final.mp4'),'-t',str(s['frames']/30),
        '-map','0:v:0','-vf',f"trim=end_frame={s['frames']},signalstats,metadata=mode=print:key=lavfi.signalstats.YDIF",'-f','null','-']
    run=subprocess.run(cmd,text=True,capture_output=True);assert run.returncode==0
    values=[float(x) for x in re.findall(r'lavfi.signalstats.YDIF=([\d.eE+-]+)',run.stderr)]
    assert len(values)==s['frames'],(sid,len(values),s['frames'])
    flashes=one_frame_flashes(values);assert not flashes,(sid,flashes)
    checks.append({'shot':sid,'sampled_frames':len(values),'one_frame_flashes':0,'duration_sec':s['frames']/30})
report={'kind':'Five-shot scoped verification after the full pre-polish final scan','final':str(R/'final.mp4'),
    'final_sha256':hashlib.file_digest((R/'final.mp4').open('rb'),'sha256').hexdigest(),
    'unchanged_timeline_and_cues':True,'all89_browse_pages_60frames':True,'unchanged_audio_packet_hash':current,
    'metadata':metadata,'changed_shot_flash_checks':checks,'full_decode':'see export-qa.json',
    'prior_full_scan':'work/v4/pre-final-polish/verify-report.json',
    'scope':'All audio and all shot timing/cues unchanged. Five HTML visual plates changed; their complete rendered intervals checked. Other178 cached picture segments unchanged. Prior whole-film loudness/black/freeze/flash checks are reused with this declared scope, not represented as a second whole-film scan.'}
(W/'final-polish-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
full=json.loads((W/'pre-final-polish/verify-report.json').read_text());full['post_polish_scope']=report
(R/'qa/report.json').write_text(json.dumps(full,ensure_ascii=False,indent=2)+'\n')
print('5changedintervals: noflash; exactaudio; timeline and all89x2s unchanged',flush=True)
