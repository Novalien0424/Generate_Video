"""Scoped regression checks for the Copilot UI revision, no re-synthesis."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

from bs4 import BeautifulSoup
from PIL import Image, ImageDraw
import numpy as np

P=Path(__file__).resolve().parent
W=P/'work/v3'
R=P/'renders/v3'


def read(path):
    return json.loads(path.read_text())


def norm(text):
    return re.sub(r'\s+','',text.replace('**',''))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def content():
    old=read(P/'work/v2/shots.json');new=read(W/'shots.json')
    scenes=read(W/'scenes.json')['scenes']
    sources={f"{s['id']}:{i}":d['text'] for s in scenes for i,d in enumerate(s['dialogues'])}
    inspected=set();changed=[];unchanged=[]
    layouts={a['id']:a for a in read(W/'shots-layout-qa.json')}
    for a,b in zip(old,new,strict=True):
        assert all(a[k]==b[k] for k in ['id','start_frame','end_frame','frames','text'] if k in a)
        if a['kind']!='chat':
            assert a==b
            for suffix in ['.png','-base.png','-motion.json']:
                assert sha(P/f"work/v2/plates/{a['id']}{suffix}")==sha(W/f"plates/{a['id']}{suffix}")
            unchanged.append(a['id'])
            continue
        soup=BeautifulSoup((W/f"plates/{b['id']}.html").read_text(),'html.parser')
        message=soup.select_one('[data-current="true"] .message-text').get_text()
        assert norm(message)==norm(sources[b['ui_source']]),b['id']
        assert norm(b['text']) in norm(message)
        assert not soup.select('.rail,.caption-zone,.dialogue')
        assert '非公司帳號實錄' in soup.get_text()
        q=layouts[b['id']]
        assert not q['errors'] and q['ui']['focusVisible'] and q['ui']['bodyPx']=='16px'
        assert q['ui']['currentHeight']<=q['ui']['viewportHeight'],b['id']
        inspected.add(b['ui_source']);changed.append(b['id'])
    assert inspected==set(sources)
    for name in ['scenes.json','captions.json','captions.ffconcat']:
        assert sha(W/name)==sha(P/'work/v2'/name)
    fonts=read(W/'font-qa.json')['fonts']
    assert {f['familyName'] for f in fonts}=={'Segoe UI','PingFang TC'}
    report={'pass':True,'changed_chat_shots':len(changed),'all_original_dialogues_exact':len(inspected),
            'unchanged_other_shots':len(unchanged),'timing_captions_identical':True,
            'output_message_px':20,'layout_errors':0,'actual_fonts':fonts,'all_current_messages_fit':True,
            'declared_reading_holds':'Original multi-page slots now hold one complete message; no artificial typing or new speech.'}
    (W/'ui-content-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False))


def frames():
    shots=[s for s in read(W/'shots.json') if s['kind']=='chat']
    captions=read(W/'captions.json')
    print(type(captions).__name__)
    folder=R/'qa/final-ui';folder.mkdir(parents=True,exist_ok=True)
    rows=[]
    for shot in shots:
        # Midpoint away from cuts; compare UI pixels, before subtitle region.
        t=(shot['start_frame']+shot['end_frame'])/60
        target=folder/f"{shot['id']}.png"
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.6f}','-i',str(R/'final.mp4'),'-frames:v','1',str(target)],check=True)
        actual=np.array(Image.open(target).convert('RGB'),dtype=float)[:930]
        expected=np.array(Image.open(W/f"plates/{shot['id']}.png").convert('RGB'),dtype=float)[:930]
        mae=float(np.abs(actual-expected).mean())
        assert mae<4,(shot['id'],mae)
        rows.append({'id':shot['id'],'time':t,'mae_rgb':mae})
    for offset in range(0,len(rows),12):
        group=rows[offset:offset+12];sheet=Image.new('RGB',(1920,4*300),'#e9edf0');draw=ImageDraw.Draw(sheet)
        for i,row in enumerate(group):
            x=i%3*640;y=i//3*300
            im=Image.open(folder/f"{row['id']}.png");im.thumbnail((640,270));sheet.paste(im,(x,y+25));draw.text((x+10,y+5),f"{row['id']} @ {row['time']:.2f}s",fill='#183747')
        sheet.save(folder/f'contact-{offset//12+1}.jpg')
    report={'pass':True,'actual_final_chat_frames':len(rows),'max_mae':max(r['mae_rgb'] for r in rows),'frames':rows}
    (W/'ui-final-frame-qa.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='frames'}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['content','frames']);args=parser.parse_args()
    globals()[args.stage]()
