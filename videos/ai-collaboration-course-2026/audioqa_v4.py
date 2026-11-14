"""Local, resumable content/signal checks. Explicitly not perceptual listening."""
import hashlib
import argparse
import json
import subprocess
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

P=Path(__file__).resolve().parent
W=P/'work/v4'
parser=argparse.ArgumentParser();parser.add_argument('--excerpts',action='store_true');args=parser.parse_args()
dest=W/('browse-excerpts-asr.json' if args.excerpts else 'audio-asr.json')
records=json.loads(dest.read_text())['takes'] if dest.exists() else []
model=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=6,num_workers=1,local_files_only=True)
items=([{'id':s['id'],'clean_text':s['text']} for s in json.loads((W/'sequence.json').read_text()) if s['type']=='browse']
       if args.excerpts else json.loads((W/'elevenlabs/main-plan.json').read_text())['requests'])
overrides=json.loads((W/'take-overrides.json').read_text()) if (W/'take-overrides.json').exists() else {}
for item in items:
    name=item['id'];source=W/(f'vo/{name}.wav' if args.excerpts else f'elevenlabs/takes/{name}.mp3');sha=hashlib.sha256(source.read_bytes()).hexdigest()
    if name in overrides:
        source=P/overrides[name]['folder']/f'{name}.mp3';sha=hashlib.sha256(source.read_bytes()).hexdigest()
        item={**item,'clean_text':json.loads(source.with_suffix('.alignment.json').read_text())['clean_text']}
    if any(r['id']==name and r['sha256']==sha for r in records):continue
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(source),'-ac','1','-ar','16000','-f','f32le','-'])
    a=np.frombuffer(raw,dtype=np.float32)
    segments,info=model.transcribe(a,language='zh',beam_size=3,vad_filter=True,condition_on_previous_text=False,temperature=0)
    segments=[{'start':s.start,'end':s.end,'text':s.text,'logprob':s.avg_logprob,'no_speech':s.no_speech_prob} for s in segments]
    record={'id':name,'sha256':sha,'seconds':len(a)/16000,'expected':item['clean_text'],
            'asr':''.join(s['text'] for s in segments),'segments':segments,
            'peak':float(np.max(np.abs(a))),'clipped_samples':int(np.count_nonzero(np.abs(a)>=1)),
            'rms_dbfs':float(20*np.log10(max(1e-9,np.sqrt(np.mean(a*a))))) }
    if args.excerpts:record['last_30ms_rms_dbfs']=float(20*np.log10(max(1e-9,np.sqrt(np.mean(a[-480:]*a[-480:])))))
    records=[r for r in records if r['id']!=name]+[record]
    temp=dest.with_suffix('.pending');temp.write_text(json.dumps({'model':'local cached faster-whisper large-v3 int8','not_perceptual_listening':True,'takes':records},ensure_ascii=False,indent=2));temp.replace(dest)
    print(name,round(record['seconds'],2),record['asr'],flush=True)
print('Completed',len(records),'takes; content/signal evidence only',flush=True)
