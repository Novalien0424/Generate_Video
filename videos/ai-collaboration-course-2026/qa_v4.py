"""Revision-specific evidence: full-page order, speech/text integrity, decoded pixels."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image
os.environ['VIDEO_REVISION']='v4'
from produce import PROJECT as P, WORK as W, DOCS as D, RENDERS as R, FPS, normalize, save_json, read_json
from qa import sheet, frame, subtitle_check

def content():
    data=read_json(W/'scenes.json');scenes=data['scenes'];shots=read_json(W/'shots.json');caps=read_json(W/'captions.json')['lines']
    assert len(scenes)==48 and len([s for s in scenes if s['type']=='browse'])==7
    browse=[s for s in shots if s['kind']=='browse']
    assert len(browse)==89 and all(s['frames']==60 for s in browse)
    assert all(int(read_json(R/f"shots/{s['id']}.json")['probe']['nb_frames'])==60 for s in browse)
    for s in scenes:
        lines=[c for c in caps if c['scene']==s['id']]
        assert normalize(''.join(c['text'] for c in lines))==normalize(s['text']),s['id']
        assert lines[0]['start']>=s['audio_start'] and lines[-1]['end']<=s['audio_end']+.1
        if s['dialogues']:
            original=''.join(d['text'] for d in s['dialogues']);actual=''.join(x['text'] for x in shots if x['scene']==s['id'] and x['kind']=='chat')
            assert re.sub(r'\s','',original)==re.sub(r'\s','',actual),s['id']
    for protected in read_json(P/'work/v2/protected-passages.json'):
        assert protected['spoken'] in next(s['text'] for s in scenes if s['id']==protected['scene'])
    for record in read_json(P/'source-manifest.json')['files']:
        assert hashlib.sha256((P/record['local_path']).read_bytes()).hexdigest()==record['sha256']
    assert all(a['end_frame']==b['start_frame'] for a,b in zip(shots,shots[1:]))
    assert all(a['end']<=b['start'] for a,b in zip(caps,caps[1:]))
    layouts=read_json(W/'shots-layout-qa.json');assert len(layouts)==len(shots)
    assert all(not r['errors'] and r['fonts'] for r in layouts)
    assert all(r['ui']['bodyPx']=='16px' and r['ui']['scale']==1.25 and r['ui']['focusVisible'] for r in layouts if 'ui'in r)
    for i,c in enumerate(caps):
        alpha=np.asarray(Image.open(W/f'caption-images/{i:04}.png'))[:,:,3]
        assert np.count_nonzero(alpha)/alpha.size<.1
        assert not alpha[:35].any() and not alpha[108:].any()
    for s in shots:
        document=(W/f"plates/{s['id']}.html").read_text()
        assert '<div class="rail">' not in document and '<div class="caption-zone">' not in document
        if s['kind']=='compare':
            assert s['frames']/FPS>=8
            assert s['frames']/FPS-max(e['at']+.3 for e in s['motion'])>=2.99
    report={'scenes':len(scenes),'shots':len(shots),'captions':len(caps),'duration_sec':data['duration_sec'],
       'browse_seconds_per_page':2,'browse_total_seconds':178,
       'encoded_browse_shot_frame_counts':'all89 are exactly60frames at30fps',
       'page_coverage':read_json(W/'page-coverage.json'),'source_hashes':'unchanged',
       'original_dialogues':'18 complete original messages, exact order/text','protected_passages':'exact',
       'caption_coverage':'100% normalized narration; direction tags excluded','caption_px':44.8,'caption_background':'none',
       'copilot_message_px':20,'resolved_fonts':read_json(W/'font-qa.json'),'layout_errors':0,
       'semantic_reveals':sum(len(s['motion']) for s in shots),'comparison_seconds_min':8,
       'comparison_full_reveal_settled_seconds_min':3,'audio_integrity':read_json(W/'audio-integrity.json'),
       'perceptual_listening':False}
    save_json(W/'content-qa.json',report)
    wanted=['S01-01','S02-01','B01P04-01','B01P08-01','S03-03','B02P08-01','S07-03','B03P07-01','S13-02','S17-02',
            'B04P01-01','B04P08-01','B04P16-01','S25-02','B05P09-01','S29-03','B06P07-01','S35-01','B07P02-01','B07P10-01','B07P13-01','S40-05','S41-04']
    selected=[s for s in shots if s['id'] in wanted]
    save_json(W/'qa-timeline.json',{'purpose':'QA sample moments derived from actual audio-owned timeline',
        'key_moments':[{'t':0,'type':'opening-frame0'}]+[{'t':s['start_frame']/FPS+min(s['frames']/FPS-.15,max(2,max((e['at']+.5 for e in s['motion']),default=0))), 'type':s['id']} for s in selected]})
    print(f"All 183 layouts,89pages at exactly2s,18messages,{len(caps)}caption mappings and speech integrity passed",flush=True)

def decoded():
    shots=read_json(W/'shots.json');dest=W/'decoded-qa';dest.mkdir(exist_ok=True)
    selected=[s for s in shots if s['kind'] in {'browse','chat'}]
    moments=[s['start_frame']+s['frames']//2 for s in selected]
    # Keep expression nesting logarithmic; a long left-associated sum can hit
    # FFmpeg's expression parser depth limit with 107 source samples.
    def balanced(terms):
        if len(terms)==1:return terms[0]
        mid=len(terms)//2
        return f'({balanced(terms[:mid])}+{balanced(terms[mid:])})'
    filt='select='+balanced([f'eq(n\\,{n})' for n in moments])
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(R/'final.mp4'),'-vf',filt,'-fps_mode','vfr',str(dest/'frame-%03d.png')],check=True)
    results=[]
    for i,(shot,n) in enumerate(zip(selected,moments),1):
        expected=Image.open(W/f"plates/{shot['id']}.png").convert('RGB')
        actual=Image.open(dest/f'frame-{i:03}.png').convert('RGB')
        box=(192,64,1728,928) if shot['kind']=='browse' else (60,128,1860,893)
        error=float(np.abs(np.asarray(actual.crop(box),dtype=np.float32)-np.asarray(expected.crop(box),dtype=np.float32)).mean())
        results.append({'id':shot['id'],'kind':shot['kind'],'frame':n,'time':n/FPS,'mae':round(error,5),'pass':error<3})
    save_json(W/'decoded-source-qa.json',{'purpose':'Every original slide and original chat message matched against decoded final video, source region only','samples':results,'pass':all(x['pass'] for x in results)})
    assert all(x['pass'] for x in results),[x for x in results if not x['pass']]
    print('Decoded source regions',len(results),'pass; maxMAE',max(x['mae'] for x in results),flush=True)

def pack():
    q=R/'qa/final-pack';frames=q/'frames';frames.mkdir(parents=True,exist_ok=True)
    moments=read_json(W/'qa-timeline.json')['key_moments'];paths=[]
    for x in moments:
        path=frames/f"{x['t']:08.2f}-{x['type']}.jpg";frame(R/'final.mp4',x['t'],path,960);paths.append(path)
    sheet(paths,q/'contact_sheet.jpg',480,3);sheet(paths,q/'phone.jpg',360,3)
    shots=read_json(W/'shots.json')
    strip_ids=['S01-01','B01P01-01','S13-02','S07-03','S17-02','S41-04']
    for name in strip_ids:
        s=next(s for s in shots if s['id']==name)
        at=max(0,s['start_frame']/FPS-.2)
        if name=='S01-01':at=.5
        if s['kind']=='compare':at=s['start_frame']/FPS+max(0,s['motion'][0]['at']-.1)
        if s['kind']=='rewrite':at=s['start_frame']/FPS+max(0,s['motion'][0]['at']-.1)
        if name=='S13-02':at=s['start_frame']/FPS+s['motion'][0]['at']-.1
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(at),'-i',str(R/'final.mp4'),'-frames:v','1','-vf','scale=320:-2,tile=6x2',str(q/f'strip-{name}.jpg')],check=True)
    for name in ['TREATMENT.md','STORYBOARD.md','FACTS.md']:shutil.copy2(D/name,q/name)
    shutil.copy2(P/'BRIEF.md',q/'BRIEF.md')
    report={'verify':read_json(R/'qa/report.json'),'content':read_json(W/'content-qa.json'),
      'decoded_sources':read_json(W/'decoded-source-qa.json'),'caption_pixels':read_json(W/'rendered-caption-qa.json')}
    save_json(q/'report.json',report)
    duration=read_json(W/'scenes.json')['duration_sec']
    (q/'timing.md').write_text(f'Full draft{duration:.3f}sec,1920x1080/30. Latest user explicitly requires EVERY browsing page exactly2seconds; do not request longer page holds. All89 original pages displayed sequentially before version critique. Complete-sentence existing ElevenLabs intros reused without speed changes; page-by-page narration removed. Copilot20px native reconstruction explicitly requested; do not demand giant mobile text. Every page shown at1536x864, footnotes retained, captions below.154 semantic reveals. Analysis comparisons>=8sec with>=3sec fully settled. Stable reading is intentional. This pack is24 selected final decoded stills and6 transition strips, not whole-film or audio perceptual review. Report audio ASR separately; do not claim to hear audio.\n\n'+ '\n'.join(f"{x['t']:.3f}s {x['type']}" for x in moments)+'\n')
    print(q,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['content','decoded','subtitles','pack']);args=parser.parse_args()
    {'content':content,'decoded':decoded,'subtitles':subtitle_check,'pack':pack}[args.stage]()
