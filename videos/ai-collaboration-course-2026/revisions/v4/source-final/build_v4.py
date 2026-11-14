"""ElevenLabs-owned clock -> complete deck browsing + native-scale Copilot.

No synthesis in this builder. Inserted silence is reversible and speech PCM is
verified unchanged. Every original slide precedes selective discussion.
"""
import argparse
import copy
import hashlib
import html
import json
import math
import os
import re
import subprocess
import wave
from pathlib import Path

os.environ['VIDEO_REVISION']='v4'
from produce import PROJECT as P, WORK as W, DOCS as D, FPS, normalize, caption_chunks, timestamp, save_json, read_json
import visuals
import motion_v2 as motion
import ui_v3

RATE=48000
TAKES=W/'elevenlabs/takes'
NEW_CUES={
    12:[None,'管理室','公司主管','我的原話'],
    13:[None,'AI 可能'],18:[None,'要對照','再確認'],
    23:[None,'各階段'],24:[None,'最後才'],
    26:[None,'封面之後'],32:[None],36:[None,'看標題','加入 Agenda'],
    39:[None,'理由','做法','再從成效'],41:[None,'回頭看','是背景不夠','AI 可以協助'],
}

def plan_for(scene):
    shots=motion.revise_plan(scene,visuals.plan_for(scene))
    if scene['number']==18:
        shots=[visuals.diagram('查核中的工作方向', ['監測資料','實際使用','調整條件','成果量測'],
                    '此時仍在查核與修訂；第四版成品接在文字整理之後。'),
               visuals.diagram('先找出需要查證的運轉情形', ['太早開','太晚關','設定未恢復'],
                    '對照設備紀錄與實際使用需求。'),
               visuals.diagram('確認現場條件，再安排調整', ['設備介面','操作權限','前後量測'],
                    '公開資料提供方向，本棟成效仍須量測。')]
    for shot,cue in zip(shots,NEW_CUES.get(scene['number'],[s.get('cue') for s in shots])):
        shot['cue']=cue
    # The native UI shows an entire original message. Duplicate old giant-card
    # pagination is unnecessary; retain each message once, with prior context.
    result=[];seen=set()
    for shot in shots:
        if shot['kind']=='chat':
            matches=[i for i,d in enumerate(scene['dialogues']) if ui_v3.normalized(shot['text']) in ui_v3.normalized(d['text'])]
            assert len(matches)==1,(scene['id'],matches)
            index=matches[0]
            if index in seen:continue
            seen.add(index);shot['text']=scene['dialogues'][index]['text'];shot['ui_source']=f"{scene['id']}:{index}"
            shot['part']=f'{index+1}/{len(scene["dialogues"])}'
        result.append(shot)
    return result

def floor_seconds(shot):
    if shot['kind']=='chat':return max(6,min(22,len(normalize(shot['text']))/16))
    if shot['kind']=='compare':return 8
    if shot['kind']=='rewrite':return 7.5
    if shot['kind'] in {'slide','grid'}:return 5
    return 4.5

def decode_take(take):
    overrides=read_json(W/'take-overrides.json') if (W/'take-overrides.json').exists() else {}
    folder_in=P/overrides[take]['folder'] if take in overrides else TAKES
    folder=W/'vo-source';folder.mkdir(exist_ok=True)
    suffix='-'+hashlib.sha256((folder_in/f'{take}.mp3').read_bytes()).hexdigest()[:10] if take in overrides else ''
    path=folder/f'{take}{suffix}.wav'
    if not path.exists():
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(folder_in/f'{take}.mp3'),'-ac','1','-ar',str(RATE),'-c:a','pcm_s16le',str(path)],check=True)
    with wave.open(str(path)) as f:
        assert f.getparams()[:3]==(1,2,RATE)
        pcm=f.readframes(f.getnframes())
    record=read_json(folder_in/f'{take}.alignment.json');a=record['alignment'];clean=record['clean_text']
    raw=''.join(a['characters']);offset=raw.find(clean)
    assert offset>=0 and raw[offset:offset+len(clean)]==clean,(take,'clean alignment differs')
    assert not re.sub(r'\[[^]]*\]|\s','',raw[:offset]),(take,'unexpected prefix')
    duration=len(pcm)/2/RATE
    times=[(min(duration,max(0,a['character_start_times_seconds'][i])),
            min(duration,max(0,a['character_end_times_seconds'][i]))) for i in range(offset,offset+len(clean))]
    assert len(times)==len(clean)
    assert all(s<=e for s,e in times),(take,'inverted alignment')
    return pcm,clean,times

def normalized_indices(text):
    return [i for i,c in enumerate(text) for _ in normalize(c)]

def char_index(text,phrase):
    position=normalize(text).find(normalize(phrase)) if phrase else -1
    return normalized_indices(text)[position] if position>=0 else None

def write_wav(path,pcm):
    path.parent.mkdir(exist_ok=True,parents=True)
    with wave.open(str(path),'wb') as f:
        f.setparams((1,2,RATE,0,'NONE','not compressed'));f.writeframes(pcm)

def timing():
    units=read_json(W/'sequence.json');content={s['id']:s for s in read_json(W/'content.json')}
    all_takes={u['take'] for u in units}
    ledger=read_json(TAKES/'ledger.json');assert all(ledger['entries'].get(x,{}).get('status')=='complete' for x in all_takes)
    overrides=read_json(W/'take-overrides.json') if (W/'take-overrides.json').exists() else {}
    for take,choice in overrides.items():assert read_json(P/choice['folder']/'ledger.json')['entries'][take]['status']=='complete'
    source={take:decode_take(take) for take in sorted(all_takes)}
    # Keep a complete-sentence prefix of each existing browsing take. The
    # original paid response remains intact; excerpt sample identity is recorded.
    excerpts=[]
    for unit in units:
        if unit['type']!='browse':continue
        take=unit['take'];pcm,text,times=source[take];clean=unit['text'];assert text.startswith(clean)
        last=len(clean)-1
        while last>=0 and not normalize(text[last]):last-=1
        nxt=len(clean)
        while nxt<len(text) and not normalize(text[nxt]):nxt+=1
        end=(times[last][1]+times[nxt][0])/2 if nxt<len(text) else len(pcm)/2/RATE
        sample=round(end*RATE);selected=pcm[:sample*2]
        source[take]=(selected,clean,[(min(s,end),min(e,end)) for s,e in times[:len(clean)]])
        excerpts.append({'take':take,'source_start_sample':0,'source_end_sample':sample,'source_total_samples':len(pcm)//2,
                         'selected_text':clean,'selected_pcm_sha256':hashlib.sha256(selected).hexdigest(),
                         'exact_source_excerpt':True,'time_stretch':False})
    cuts={};reassembly=[]
    for take in sorted(all_takes):
        group=[u for u in units if u['take']==take];pcm,text,times=source[take]
        boundaries=[0]
        for unit in group[1:]:
            i=unit['char_start'];prev=i-1
            while prev>=0 and not normalize(text[prev]):prev-=1
            nxt=i
            while nxt<len(text) and not normalize(text[nxt]):nxt+=1
            cut=round((times[prev][1]+times[nxt][0])/2*RATE)
            boundaries.append(max(boundaries[-1],min(len(pcm)//2,cut)))
        boundaries.append(len(pcm)//2)
        portions=[]
        for unit,left,right in zip(group,boundaries,boundaries[1:]):
            portion=pcm[left*2:right*2];portions.append(portion)
            t=[(max(0,s-left/RATE),min((right-left)/RATE,max(0,e-left/RATE))) for s,e in times[unit['char_start']:unit['char_end']]]
            cuts[unit['id']]=(portion,t)
        assert b''.join(portions)==pcm
        reassembly.append({'take':take,'exact_pcm_reassembly':True,'sha256':hashlib.sha256(pcm).hexdigest()})
    scenes=[];captions=[];master=bytearray();pause_records=[]
    for unit in units:
        scene=copy.deepcopy(content[unit['id']]) if unit['type']=='lesson' else {**unit,'number':0,'dialogues':[]}
        scene.update(type=unit['type'],take=unit['take'])
        pcm,times=cuts[unit['id']];original=pcm;times=list(times)
        lead=8/FPS
        span_start=len(master)/2/RATE
        if unit['type']=='lesson':
            plans=plan_for(scene);floors=[math.ceil(floor_seconds(s)*FPS) for s in plans]
            anchors=[(0,None)]
            for i,shot in enumerate(plans):
                if not i:continue
                c=char_index(scene['text'],shot.get('cue'))
                if c is not None:anchors.append((i,c))
            anchors.append((len(plans),None))
            previous_start=0.;previous_i=0;insertions=[];bounds={0:0}
            # Resolve voice anchors before assigning unanchored intermediate shots.
            for right_i,c in anchors[1:]:
                target=lead+times[c][0] if c is not None else lead+len(pcm)/2/RATE+0.6
                needed=sum(floors[previous_i:right_i])/FPS
                missing=max(0,previous_start+needed-target)
                if c is not None and missing>0:
                    prev=c-1
                    while prev>=0 and not normalize(scene['text'][prev]):prev-=1
                    at=(times[prev][1]+times[c][0])/2 if prev>=0 else times[c][0]
                    at=min(at,times[c][0]);sample=round(at*RATE);gap=math.ceil(missing*FPS)/FPS;ns=round(gap*RATE)
                    pcm=pcm[:sample*2]+bytes(ns*2)+pcm[sample*2:]
                    times=[(s+(gap if s>=at-1e-6 else 0),e+(gap if e>at+1e-6 else 0)) for s,e in times]
                    insertions.append({'sample_at_insert_time':sample,'samples':ns,'before':scene['text'][c:c+14]})
                    target=lead+times[c][0]
                elif c is None:target+=missing
                boundary=round(target*FPS)
                boundary=max(boundary,bounds[previous_i]+sum(floors[previous_i:right_i]))
                total=boundary-bounds[previous_i];spare=total-sum(floors[previous_i:right_i])
                weights=[max(1,len(normalize(s.get('text','')))/80) for s in plans[previous_i:right_i]]
                for j in range(previous_i+1,right_i):
                    bounds[j]=bounds[previous_i]+sum(floors[previous_i:j])+round(spare*sum(weights[:j-previous_i])/sum(weights))
                bounds[right_i]=boundary;previous_start=boundary/FPS;previous_i=right_i
            # Removing only the declared insertions recovers every source sample.
            recovered=pcm
            for edit in reversed(insertions):
                k=edit['sample_at_insert_time']*2;recovered=recovered[:k]+recovered[k+edit['samples']*2:]
            assert recovered==original,scene['id']
            scene['local_shot_boundaries']=bounds;scene['pause_edits']=insertions
            span_frames=bounds[len(plans)]
            pause_records.append({'scene':scene['id'],'speech_pcm_preserved':True,'insertions':insertions})
        else:
            span_frames=unit['page_count']*2*FPS
            assert lead+len(pcm)/2/RATE+.3<=span_frames/FPS,(unit['id'],'intro exceeds fixed browsing span')
        span_frames=max(span_frames,math.ceil((lead+len(pcm)/2/RATE+0.3)*FPS))
        if unit['id'] in overrides and 'span_frames' in overrides[unit['id']]:
            pinned=overrides[unit['id']]['span_frames']
            assert pinned/FPS>=lead+len(pcm)/2/RATE+.1,(unit['id'],'retake needs a new span; do not stretch or truncate')
            span_frames=pinned
        if unit['type']=='lesson':scene['local_shot_boundaries'][len(plans)]=span_frames
        scene['timeline_start']=scene['span_start']=span_start
        scene['audio_start']=span_start+lead;scene['audio_end']=scene['audio_start']+len(pcm)/2/RATE
        scene['speech_sec']=len(pcm)/2/RATE;scene['span_sec']=span_frames/FPS
        scene['span_end']=span_start+scene['span_sec'];scene['start_frame']=round(span_start*FPS);scene['end_frame']=scene['start_frame']+span_frames
        tail=span_frames*1600-round(lead*RATE)-len(pcm)//2;assert tail>=0
        scene['reading_hold_sec']=tail/RATE
        master.extend(bytes(round(lead*RATE)*2));master.extend(pcm);master.extend(bytes(tail*2))
        write_wav(W/'vo'/f"{scene['id']}.wav",pcm)
        # Compatibility adapter: one measured provider character per word entry.
        words=[];normtimes=[]
        for character,(start,end) in zip(scene['text'],times):
            if normalize(character):
                assert start<=end,(scene['id'],character,start,end)
                words.append({'text':character,'offset':round(start*1e7),'duration':round((end-start)*1e7)})
                normtimes.extend([(start,end)]*len(normalize(character)))
        scene['timed_words']=words
        save_json(W/'vo'/f"{scene['id']}.json",{'provider':'elevenlabs','model':'eleven_v4','words':words,'text':scene['text']})
        position=0
        for chunk in caption_chunks(scene['text']):
            count=len(normalize(chunk))
            if not count:continue
            start=scene['audio_start']+normtimes[position][0];end=min(scene['audio_end']+0.05,scene['audio_start']+normtimes[position+count-1][1]+0.09)
            captions.append({'scene':scene['id'],'text':chunk,'start':start,'end':end})
            position+=count
        assert position==len(normtimes)==len(normalize(scene['text']))
        scenes.append(scene)
    write_wav(W/'narration.wav',master)
    for i,c in enumerate(captions):
        if i+1<len(captions):c['end']=min(c['end'],captions[i+1]['start'])
        c['start_frame']=round(c['start']*FPS);c['end_frame']=max(c['start_frame']+1,round(c['end']*FPS))
    duration=len(master)/2/RATE
    save_json(W/'scenes.json',{'schema':'opus-video-pipeline/scenes@1','engine':'elevenlabs','model':'eleven_v4','voice':'Yu - Taiwan Mandarin','lang':'zh-TW','duration_sec':duration,'scenes':scenes})
    save_json(W/'captions.json',{'source':'elevenlabs-character-alignment; tags excluded; measured silence edits','lines':captions})
    save_json(W/'audio-integrity.json',{'source_take_reassembly':reassembly,'browse_excerpts':excerpts,'lesson_pause_reversal':pause_records,'time_stretch':False,'all_clean_text_aligned':True,'master_samples':len(master)//2})
    (D/'SUBTITLES.srt').write_text('\n'.join(f"{i}\n{timestamp(c['start'])} --> {timestamp(c['end'])}\n{c['text']}\n" for i,c in enumerate(captions,1)))
    chapters=[];seen=set()
    for s in scenes:
        if s['chapter'] not in seen:chapters.append(f"{timestamp(s['span_start'],'.').split('.')[0]}  {s['chapter']}");seen.add(s['chapter'])
        if s['type']=='browse':chapters.append(f"{timestamp(s['span_start'],'.').split('.')[0]}    V{s['version']} 完整翻閱（每頁 2 秒）")
    (D/'CHAPTERS.txt').write_text('\n'.join(chapters)+'\n')
    print(f'Audio first: {duration:.3f}s, {len(scenes)} sections, {len(captions)} captions; all source speech PCM preserved',flush=True)

def browse_html(shot):
    font=(P/'input/delta-work-skill/assets/fonts/NotoSansTC-Regular.otf').as_uri()
    bold=(P/'input/references/NotoSansCJKtc-Bold.otf').as_uri()
    image=visuals.slide_path(shot['version'],shot['page']).as_uri()
    return f'''<!doctype html><html lang="zh-Hant-TW"><meta charset="utf-8"><style>
    @font-face{{font-family:DeltaTC;src:url('{font}');font-weight:400}}
    @font-face{{font-family:DeltaTC;src:url('{bold}');font-weight:700}}
    *{{box-sizing:border-box}}html,body{{width:1920px;height:1080px;margin:0;overflow:hidden}}
    body{{background:#fff;color:#183747;font-family:DeltaTC,Arial,sans-serif}}
    .stage{{position:absolute;left:0;top:57px;width:1920px;height:880px;background:#edf2f5}}
    .original-slide{{position:absolute;left:192px;top:64px;width:1536px;height:864px;object-fit:contain;box-shadow:0 2px 14px #18374718}}
    .label{{position:absolute;top:14px;left:192px;font-size:24px;line-height:32px}}
    .label b{{color:#0075bd;font-weight:700}}.mode{{margin-left:22px;color:#526b78;font-size:20px}}
    .page{{position:absolute;right:192px;top:14px;font:24px/32px Arial,DeltaTC;color:#0075bd}}
    </style><body><div class="stage"></div><img data-fit="source-slide" class="original-slide" src="{image}">
    <div class="label"><b>V{shot['version']}</b><span class="mode">完整翻閱</span></div><div class="page">{shot['page']:02} / {shot['page_count']:02}</div></body></html>'''

def opening_html(shot):
    doc=visuals.render_html(shot)
    # Actual case artifacts make the opening specific to this seven-version film.
    start=doc.index('<div class="cover ');end=doc.index('<div class="brandline">',start)
    first=visuals.slide_path(1,1).as_uri();last=visuals.slide_path(7,1).as_uri()
    panel=f'''<div class="case-opening"><div class="case-kicker">AI 協作思考 · 台達全員課程</div>
    <div class="case-question">你也用 AI<br>做投影片嗎？</div><div class="case-sub">從一句要求，到能開會的提案</div>
    <div class="case-path">先看完整份，再一起判斷。<small>7 個版本 · 89 頁完整示範</small></div>
    <div class="case-original"><span>V1</span><img src="{first}"></div><div class="case-final"><span>V7</span><img src="{last}"></div></div>'''
    css='''<style>.case-opening{position:absolute;inset:0;background:linear-gradient(110deg,#fff 49%,#eef7fb 49%)}
    .case-kicker{position:absolute;left:88px;top:230px;font-size:27px;letter-spacing:2px;color:#526b78}
    .case-question{position:absolute;left:88px;top:300px;font-size:86px;font-weight:700;line-height:1.22;color:#183747}
    .case-sub{position:absolute;left:88px;top:545px;font-size:34px;color:#0075bd}
    .case-path{position:absolute;left:88px;top:659px;padding-left:24px;border-left:8px solid #b9eb5f;font-size:33px;line-height:1.6;color:#183747}
    .case-path small{display:block;font-size:25px;color:#526b78;margin-top:8px}
    .case-original,.case-final{position:absolute;width:700px;box-shadow:0 15px 45px #18374720;background:white;border:1px solid #d7e5ec}
    .case-original{left:1000px;top:210px}.case-final{left:1120px;top:470px}
    .case-original img,.case-final img{display:block;width:700px;height:393.75px;object-fit:contain}
    .case-original span,.case-final span{position:absolute;left:-57px;top:0;background:#0075bd;color:white;font:bold 25px/44px Arial;width:57px;text-align:center}
    .case-final{left:1063px;width:757px;background:transparent;box-shadow:none;border:0}
    .case-final img{margin-left:57px;outline:5px solid white;box-shadow:0 15px 45px #18374720}
    .case-final span{left:0;background:#0075bd}
    </style>'''
    return doc[:start]+panel+doc[end:].replace('</body>',css+'</body>')

def schedule_html(shot):
    # Keep full-slide thumbnails and enlarge only the corresponding source
    # period columns; never reconstruct source text or alter the originals.
    doc=visuals.render_html(shot)
    rows=[]
    for version,page,y,height,title in [(1,10,482,710,'一年（V1）'),(2,8,466,700,'三個月（V2）')]:
        source=visuals.slide_path(version,page).as_uri()
        rows.append(f'''<div><div class="label">{title}</div><div class="schedule-detail">
          <div class="schedule-overview"><img src="{source}"><p>V{version} 第 {page} 頁原頁<br><span>時程欄位放大 →</span></p></div>
          <div class="schedule-crop"><img src="{source}" style="width:1612.8px;height:907.2px;left:-94.5px;top:-{y*.63}px"></div>
          </div></div>''')
    start=doc.index('<main class="content"');end=doc.index('</main>',start)+len('</main>')
    body='<main class="content" data-fit="content"><div class="compare schedule">'+''.join(rows)+'</div><div class="comparison-note">V2 為目標排程；實際範圍仍須確認現場、供貨與施工條件。</div></main>'
    css='''<style>.compare.schedule{padding-top:0}.compare.schedule .label{font-size:52px;margin-bottom:14px}
    .schedule-detail{display:flex;gap:30px;height:449px;align-items:flex-start}
    .compare .schedule-overview img{width:390px;height:219.375px;margin-top:44px;object-fit:contain}
    .schedule-overview p{font-size:27px;line-height:1.6;color:#526b78;margin-top:26px}.schedule-overview span{color:#0075bd}
    .schedule-crop{position:relative;width:307px;height:448px;overflow:hidden;border:1px solid #d0ded8;background:#f5f3e9}
    .compare .schedule-crop img{position:absolute;max-width:none;object-fit:fill;border:0}
    .comparison-note{font-size:29px;margin-top:23px;line-height:1.5}</style>'''
    return doc[:start]+body+doc[end:].replace('</body>',css+'</body>')

def shots():
    data=read_json(W/'scenes.json');scenes=data['scenes'];chapters=list(dict.fromkeys(s['chapter'] for s in scenes))
    records=[];source_map={}
    for s in scenes:
        for i,d in enumerate(s['dialogues']):
            records.append({**d,'source':f"{s['id']}:{i}"});source_map[records[-1]['source']]=list(records)
    folder=W/'plates';folder.mkdir(exist_ok=True);out=[]
    counts={s['version']:s['page_count'] for s in scenes if s['type']=='browse'}
    for scene in scenes:
        if scene['type']=='browse':
            plans=[{'kind':'browse','version':scene['version'],'page':page,'page_count':scene['page_count'],
                    'headline':f"V{scene['version']} 完整翻閱｜{page:02} / {scene['page_count']:02}",'motion':[]} for page in range(1,scene['page_count']+1)]
            bounds={i:scene['start_frame']+i*2*FPS for i in range(len(plans)+1)}
            assert bounds[len(plans)]==scene['end_frame']
        else:
            plans=plan_for(scene);bounds={int(k):v+scene['start_frame'] for k,v in scene['local_shot_boundaries'].items()}
        for i,shot in enumerate(plans):
            shot.update(id=f"{scene['id']}-{i+1:02}",scene=scene['id'],chapter=scene['chapter'],chapter_index=chapters.index(scene['chapter'])+1,
                        start_frame=bounds[i],end_frame=bounds[i+1],frames=bounds[i+1]-bounds[i])
            if shot['kind']=='browse':shot['id']=f"{scene['id']}P{i+1:02}-01"
            if shot['kind']=='browse':document=browse_html(shot)
            elif shot['kind']=='chat':
                shot['motion']=[];document=ui_v3.render_html(shot,scene,source_map[shot['ui_source']])
                if any(r['source'].split(':')[0] in {'S22','S27','S31','S35'} for r in source_map[shot['ui_source']][-2:]):
                    document=document.replace('<main class="app-frame">','<div style="position:absolute;right:60px;top:91px;font:21px/27px DeltaTC;color:#48616f">Copilot 介面重建｜原文含其他平台指令</div><main class="app-frame">')
            else:
                if shot['kind'] in {'slide','grid'}:shot['screen_title']=scene['title']
                shot['motion']=motion.events_for(shot,scene)
                # After the right comparison is revealed, leave at least 3s to
                # compare both sides. The V2 1.37s comparison hold is eliminated.
                for event in shot['motion']:
                    event['at']=min(event['at'],max(0,shot['frames']/FPS-3.3))
                if shot['id']=='S01-01':
                    shot['motion']=[{'selector':'.case-final','at':.6,'effect':'reveal','cue':None,'cue_matched':False},
                                    {'selector':'.case-path','at':1.4,'effect':'reveal','cue':None,'cue_matched':False}]
                    document=opening_html(shot)
                elif shot['id']=='S07-03':document=schedule_html(shot)
                else:document=visuals.render_html(shot)
            # Final-review polish: semantic line breaks and meaning-led diagrams.
            breaks={'S25-02':'最初的限制，<br>要接回驗收','S29-03':'用量、節省估算<br>與帳單一起追蹤',
                    'S40-05':'精簡時，<br>不能刪掉待決事項'}
            if shot['id'] in breaks:
                document=document.replace(f'<div class="takeaway">{html.escape(shot["headline"])}</div>',
                    f'<div class="takeaway">{breaks[shot["id"]]}</div>')
            if shot['id']=='S13-02':
                document=document.replace('</body>','''<style>
                .thesis{padding:110px 0 0}.thesis .flow-items{display:flex;gap:76px;align-items:stretch}
                .thesis .flow-item{position:relative;flex:1;margin:0;padding:36px 26px 42px;border:0;border-top:8px solid #0087dc;background:#f0f7fb;font-size:46px;line-height:1.5}
                .thesis .flow-item:nth-child(2){border-color:#64d7d7}.thesis .flow-item:nth-child(3){border-color:#b9eb5f}
                .thesis .step{display:block;font-size:34px;margin-bottom:32px;color:#0075bd}
                .thesis .flow-item:not(:last-child):after{content:'→';position:absolute;right:12px;top:112px;font-size:42px;color:#0075bd}
                </style></body>''')
            if shot['id']=='S17-02':
                document=document.replace('HEVC（前一則對話的筆誤）','<span class="acronym">H<span class="changed wrong">EV</span>C</span><span class="term-note">前一則對話的筆誤</span>')
                document=document.replace('HVAC（空調系統）','<span class="acronym">H<span class="changed right">VA</span>C</span><span class="term-note">空調系統</span>')
                document=document.replace('</body>','''<style>
                .rewrite .before,.rewrite .after-copy{min-height:300px;padding:36px 42px}
                .acronym{display:block;font-size:92px;font-weight:700;letter-spacing:8px;line-height:1.2}
                .changed{padding-bottom:4px}.wrong{color:#687780;border-bottom:7px solid #b6c4cc}.right{color:#0075bd;border-bottom:7px solid #64d7d7}
                .term-note{display:block;margin-top:34px;font-size:33px;color:#48616f}
                </style></body>''')
            (folder/f"{shot['id']}.html").write_text(document);out.append(shot)
    assert out[0]['start_frame']==0
    assert all(a['end_frame']==b['start_frame'] for a,b in zip(out,out[1:]))
    assert out[-1]['end_frame']==round(data['duration_sec']*FPS)
    # Hard coverage/order gate: every full slide precedes any selective use of that deck.
    report=[]
    for version in range(1,8):
        pages=[s for s in out if s['kind']=='browse' and s['version']==version]
        assert [s['page'] for s in pages]==list(range(1,counts[version]+1))
        assert all(s['frames']==2*FPS for s in pages)
        end=pages[-1]['end_frame']
        for s in out:
            refs=([s['version']] if s.get('kind') in {'slide','grid'} else [])
            if s['kind']=='compare':refs.extend([s['left'][0],s['right'][0]])
            if version in refs:assert s['start_frame']>=end,(version,s['id'],'critique before complete browse')
        report.append({'version':version,'pages':counts[version],'start':pages[0]['start_frame']/FPS,'end':end/FPS,'minimum_page_seconds':min(s['frames']/FPS for s in pages),'complete_before_selective_analysis':True})
    save_json(W/'shots.json',out);save_json(W/'page-coverage.json',{'total_pages':89,'versions':report})
    rows=['---','mode: autonomous','---','# V4 聲音主導分鏡','',
          '完整原頁在翻閱段保持穩定，旁白後的停頓為有意閱讀時間。分析段以分步揭露比較或流程；介面維持實際字級。聲音不拉伸。','',
          '| 起點 | 鏡頭 | 畫面 | 秒數 |','| --- | --- | --- | --- |']
    for s in out:rows.append(f"| {s['start_frame']/FPS:.2f} | {s['id']} | {s['headline'].replace(chr(10),' ')} | {s['frames']/FPS:.2f} |")
    (D/'STORYBOARD.md').write_text('\n'.join(rows)+'\n')
    save_json(W/'ui-manifest.json',{'message_output_px':20,'scale':1.25,'caption_output_px':44.8,'original_messages':len(records),'chat_shots':sum(s['kind']=='chat' for s in out)})
    print(f'{len(out)} shots; 89 full pages, {len(records)} original messages',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['timing','shots']);args=parser.parse_args()
    globals()[args.stage]()
