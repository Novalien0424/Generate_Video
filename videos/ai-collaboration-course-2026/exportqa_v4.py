"""Check final delivery derivatives, including their actual audio and decoded pixels."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image

P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]/'skills/opus-video-pipeline/scripts'))
from compose import probe, detect_offset
from verify import loudness
W=P/'work/v4';R=P/'renders/v4';Q=R/'qa/export';Q.mkdir(exist_ok=True,parents=True)
scenes=json.loads((W/'scenes.json').read_text())
preview_end=next(s['span_end'] for s in scenes['scenes'] if s['id']=='S03')
report={'variants':[],'frame_comparisons':[],'remote_playback_checked':False}
def audio_hash(path):
    return subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c','copy','-f','hash','-'],text=True).strip()
master_audio_hash=audio_hash(R/'final.mp4')
for name,duration in [('final.mp4',scenes['duration_sec']),('final-drive.mp4',scenes['duration_sec']),('first-version-preview.mp4',preview_end)]:
    path=R/name;metadata=probe(path)
    assert (metadata['width'],metadata['height'],metadata['vcodec'],metadata['pix_fmt'])==(1920,1080,'h264','yuv420p')
    assert metadata['fps']==30
    assert abs(metadata['vduration']-duration)<.04 and abs(metadata['aduration']-duration)<.06
    check=subprocess.run(['ffmpeg','-v','error','-nostdin','-threads','2','-i',str(path),'-map','0:v:0','-map','0:a:0','-f','null','-'],capture_output=True,text=True)
    (Q/f'{path.stem}-decode.log').write_text(check.stderr)
    assert check.returncode==0 and not check.stderr.strip(),name
    row={'file':name,'bytes':path.stat().st_size,'probe':metadata,'full_decode':'pass, empty error log'}
    if name=='final-drive.mp4':
        row['audio_packet_hash']=audio_hash(path)
        assert row['audio_packet_hash']==master_audio_hash
        row['audio_packets_identical_to_master']=True
    if name!='final.mp4':
        sync=detect_offset(path,W/'narration.wav');level=loudness(path)
        assert sync['confident'] and abs(sync['lag_sec'])<=1/30,(name,sync)
        assert -15<=level['lufs']<=-13 and level['tp']<=-1.2,(name,level)
        row.update(audio_sync=sync,audio_loudness=level)
    report['variants'].append(row)
shots=json.loads((W/'shots.json').read_text())
for sid in ['S01-01','S02-01','B01P08-01','S07-03','B04P08-01','B06P07-01','S35-01','B07P10-01']:
    shot=next(s for s in shots if s['id']==sid);t=(shot['start_frame']+shot['frames']//2)/30
    pair=[]
    for name in ['final','final-drive']:
        path=Q/f'{sid}-{name}.png'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(R/f'{name}.mp4'),'-frames:v','1',str(path)],check=True)
        pair.append(Image.open(path).convert('RGB'))
    error=float(np.abs(np.asarray(pair[0],dtype=np.float32)-np.asarray(pair[1],dtype=np.float32)).mean())
    assert error<2.5,(sid,error)
    report['frame_comparisons'].append({'shot':sid,'seconds':t,'mae':error,'pass':True})
    canvas=Image.new('RGB',(960,1080),'white')
    for i,img in enumerate(pair):canvas.paste(img.resize((960,540)),(0,i*540))
    canvas.save(Q/f'{sid}-comparison.jpg',quality=93)
subprocess.run(['ffmpeg','-v','error','-y','-ss','65','-i',str(R/'first-version-preview.mp4'),'-frames:v','1',str(Q/'preview-65s.png')],check=True)
(W/'export-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('All3 deliveries decode;2 derivative audio checks;8 Drive frame comparisons passed',flush=True)
