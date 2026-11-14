"""Copilot business UI correction; consumes the frozen V2 story and clock.

Build only with VIDEO_REVISION=v3. No narration or timing generation.
Other V2 plates and semantic layers are reused unchanged.
"""
import html
import json
import os
import re
import shutil
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
WORK = PROJECT / "work/v3"
DOCS = PROJECT / "revisions/v3"
REFS = PROJECT / "input/references/copilot-business"

ICONS = {
    "panel": '<rect x="4" y="5" width="16" height="14" rx="2"/><path d="M10 5v14"/>',
    "chat": '<path d="M5 19l1-4a8 8 0 1 1 3 3z"/><path d="M9 9h6M9 12h4"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
    "library": '<rect x="4" y="4" width="3" height="16" rx="1"/><rect x="10" y="4" width="3" height="16" rx="1"/><path d="M16 5l3-1 3 15-3 1z"/>',
    "agents": '<path d="M8 4H5L1 12l4 8h3M16 4h3l4 8-4 8h-3M14 4l-4 16"/>',
    "folder": '<path d="M3 7V5h6l2 3h10v11H3z"/>',
    "pin": '<path d="M14 3l7 7-3 1-3 5-3-1-6 6 2-8-1-3 5-3z"/>',
    "shield": '<path d="M12 3l8 3v6c0 4-4 7-8 9-4-2-8-5-8-9V6z"/><path d="M8 12l3 3 5-6"/>',
    "down": '<path d="M7 10l5 5 5-5"/>',
    "more": '<circle cx="5" cy="12" r=".7"/><circle cx="12" cy="12" r=".7"/><circle cx="19" cy="12" r=".7"/>',
    "mic": '<rect x="9" y="3" width="6" height="12" rx="3"/><path d="M6 10v2a6 6 0 0 0 12 0v-2M12 18v3"/>',
    "voice": '<path d="M4 10v4M8 6v12M12 3v18M16 7v10M20 10v4"/>',
    "copy": '<rect x="8" y="4" width="11" height="13" rx="2"/><path d="M5 8H4v12h11v-1"/>',
    "like": '<path d="M8 10l4-7c3 0 2 5 2 6h5l1 2-2 9H8zM3 10h3v10H3z"/>',
    "dislike": '<g transform="translate(24 24) rotate(180)"><path d="M8 10l4-7c3 0 2 5 2 6h5l1 2-2 9H8zM3 10h3v10H3z"/></g>',
    "person": '<circle cx="12" cy="8" r="4"/><path d="M4 21v-2a8 8 0 0 1 16 0v2"/>',
}


def icon(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'


def plain(text):
    return text.replace("**", "")


def normalized(text):
    return re.sub(r"\s+", "", plain(text))


def message(record, current=False):
    # Collapse excessive blank paragraph separators, not words or punctuation.
    text = re.sub(r"\n\s*\n", "\n", plain(record["text"]).strip())
    is_ai = "AI" in record["role"]
    actions = '<div class="response-actions">' + ''.join(icon(n) for n in ["copy", "like", "dislike", "more"]) + '</div>' if is_ai else ''
    return f'<article class="message {"assistant" if is_ai else "user"}" data-current="{str(current).lower()}" data-source="{record["source"]}"><div class="message-text">{html.escape(text)}</div>{actions}</article>'


CSS = """
@font-face{font-family:Segoe;src:url('REGULAR');font-weight:400}
@font-face{font-family:Segoe;src:url('SEMIBOLD');font-weight:600}
@font-face{font-family:DeltaTC;src:url('DELTA');font-weight:400}
@font-face{font-family:DeltaTC;src:url('BOLD');font-weight:700}
*{box-sizing:border-box}html,body{width:1920px;height:1080px;margin:0;overflow:hidden}
body{color:#242424;background:#fff;font-family:Segoe,'PingFang TC','Microsoft JhengHei',sans-serif;font-synthesis:none}
.frame{width:1920px;height:1080px;position:relative;overflow:hidden}
.brandline{position:absolute;left:60px;top:53px;height:5px;width:90px;display:flex}.brandline i:nth-child(1){flex:6;background:#0087dc}.brandline i:nth-child(2){flex:3;background:#64d7d7}.brandline i:nth-child(3){flex:1;background:#b9eb5f}
.eyebrow{position:absolute;top:40px;left:170px;font:23px DeltaTC;color:#526772}
.heading{position:absolute;left:60px;top:72px;width:1600px;font:700 30px/1.3 DeltaTC;color:#183747}
.logo{position:absolute;right:60px;top:42px;width:145px}
.app-frame{position:absolute;left:60px;top:128px;width:1800px;height:765px;border:1px solid #d6d6d6;border-radius:12px;overflow:hidden;background:#fcfcfc;box-shadow:0 3px 14px #00000009}
.copilot-app{position:relative;width:1440px;height:612px;transform:scale(1.25);transform-origin:top left;background:#fcfcfc;font-size:14px;line-height:20px}
svg{width:20px;height:20px;display:block;flex:none}
.nav-rail{position:absolute;left:0;top:0;bottom:0;width:44px;border-right:1px solid #dedede;display:flex;align-items:center;flex-direction:column;padding:14px 0;gap:9px}
.nav-icon{width:32px;height:30px;display:flex;align-items:center;justify-content:center;border-radius:9px}.nav-icon.selected{background:#ebebeb}.nav-icon.first{margin-bottom:11px}.nav-icon svg{width:18px;height:18px}
.account{position:absolute;bottom:14px;background:#e7e7e7;border-radius:50%;width:25px;height:25px;display:flex;align-items:center;justify-content:center;color:#666}.account svg{width:17px;height:17px}
.app-top{position:absolute;left:44px;top:0;right:0;height:48px;display:flex;align-items:center;gap:12px;padding:0 15px;font-size:14px}
.work-iq{background:#ebebeb;border-radius:10px;padding:6px 10px;font-weight:600}.model{display:flex;align-items:center;gap:5px}.model svg{width:12px;height:12px}.top-right{margin-left:auto;display:flex;gap:23px;align-items:center}.top-right svg{width:17px;height:17px}.shield{color:#00875a}
.thread-viewport{position:absolute;top:48px;left:44px;right:0;bottom:99px;overflow:hidden}
.thread{width:760px;margin:0 auto;padding:18px 10px 22px;display:flex;flex-direction:column;gap:28px}
.message{font-size:16px;line-height:25px;letter-spacing:0;font-weight:400;flex:none}
.message-text{white-space:pre-wrap;overflow-wrap:anywhere;text-align:left}
.message.user{align-self:flex-end;max-width:83%;padding:12px 16px;background:#efefef;border-radius:10px}
.message.assistant{align-self:stretch;padding:0 10px;background:transparent}
.response-actions{display:flex;gap:18px;margin-top:16px;color:#484848}.response-actions svg{width:16px;height:16px}
.composer-area{position:absolute;bottom:15px;left:44px;right:0;display:flex;align-items:center;flex-direction:column;gap:10px}
.composer{width:760px;min-height:54px;border:1px solid #d7d7d7;border-radius:28px;background:#fff;display:flex;align-items:center;gap:16px;padding:15px 18px;color:#6e6e6e;font-size:16px;line-height:22px}
.composer svg{width:19px;height:19px}.composer .placeholder{flex:1}.composer .mic{width:15px;height:15px}.disclaimer{font-size:10px;line-height:14px;color:#707070}
.record-note{position:absolute;left:60px;top:904px;font:18px/24px DeltaTC;color:#5a6b73;max-width:1690px}
.count{position:absolute;right:60px;top:904px;font:18px/24px DeltaTC;color:#5a6b73}
"""


def render_html(shot, scene, records):
    current = records[-1]
    history = records[-2:]
    custom = any(r['source'].split(':')[0] in {"S22", "S27", "S31", "S35"} for r in history)
    note = "Microsoft 365 Copilot 工作帳戶介面重建 · 原始對話 · 非公司帳號實錄"
    if custom:
        note += "｜原指令含其他平台客製功能，非 Copilot 功能演示"
    elif any(term in current['text'] for term in ['電價', '能源價格']):
        note += "｜案例中的能源／電價敘述為待查證假設"
    css = CSS.replace('REGULAR', (REFS/'segoeui-normal.woff2').as_uri()).replace('SEMIBOLD', (REFS/'segoeui-semibold.woff2').as_uri()).replace('DELTA', (PROJECT/'input/delta-work-skill/assets/fonts/NotoSansTC-Regular.otf').as_uri()).replace('BOLD', (PROJECT/'input/references/NotoSansCJKtc-Bold.otf').as_uri())
    nav = ''.join(f'<div class="nav-icon {"first" if i == 0 else ""} {"selected" if n == "chat" else ""}">{icon(n)}</div>' for i,n in enumerate(['panel','chat','plus','search','library','agents','folder','pin']))
    messages = ''.join(message(r, r is current) for r in history)
    # Each original request is one actual message, not separate giant page bubbles.
    # The original page remains the focus metadata and time allocation, unchanged.
    focus = json.dumps(normalized(shot['text']), ensure_ascii=False).replace('</', '<\\/')
    script = '''<script>window.uiReady=(async()=>{await document.fonts.ready;const view=document.querySelector('.thread-viewport');const current=document.querySelector('[data-current="true"]');view.scrollTop=view.scrollHeight-view.clientHeight;const target=FOCUS;const text=current.querySelector('.message-text').firstChild;const value=text.textContent;let clean='',map=[];for(let i=0;i<value.length;i++){if(!/\\s/.test(value[i])){clean+=value[i];map.push(i);}}const at=clean.indexOf(target);if(at<0)throw new Error('Focus page missing');const range=document.createRange();range.setStart(text,map[at]);range.setEnd(text,map[at+target.length-1]+1);let rect=range.getBoundingClientRect(),vp=view.getBoundingClientRect();if(rect.top<vp.top+12)view.scrollTop-=(vp.top+12-rect.top)/1.25;rect=range.getBoundingClientRect();window.uiMetrics={bodyPx:getComputedStyle(current).fontSize,scale:1.25,focusVisible:rect.top>=vp.top-1&&rect.bottom<=vp.bottom+1,currentHeight:current.getBoundingClientRect().height,viewportHeight:vp.height,scrollTop:view.scrollTop,source:current.dataset.source};})();</script>'''.replace('FOCUS', focus)
    logo=(PROJECT/'input/delta-work-skill/assets/brand/delta-logo-blue.png').as_uri()
    return f'''<!doctype html><html lang="zh-Hant-TW"><meta charset="utf-8"><style>{css}</style><body><div class="frame"><div class="brandline"><i></i><i></i><i></i></div><div class="eyebrow">{html.escape(scene['chapter'])}</div><div class="heading" data-fit="heading">{html.escape(scene['title'])}</div><img class="logo" src="{logo}"><main class="app-frame"><section class="copilot-app"><aside class="nav-rail">{nav}<div class="account">{icon('person')}</div></aside><div class="app-top"><div class="work-iq">Work IQ</div><div class="model">Auto {icon('down')}</div><div class="top-right"><span class="shield">{icon('shield')}</span>{icon('more')}</div></div><div class="thread-viewport"><div class="thread">{messages}</div></div><div class="composer-area"><div class="composer">{icon('plus')}<span class="placeholder">傳送訊息給 Copilot</span>{icon('mic')}{icon('voice')}</div><div class="disclaimer">AI 產生的內容可能不正確</div></div></section></main><div class="record-note">{html.escape(note)}</div><div class="count">{scene['id']} / 41</div></div>{script}</body></html>'''


def build():
    assert os.environ.get('VIDEO_REVISION') == 'v3', 'Set VIDEO_REVISION=v3'
    WORK.mkdir(parents=True,exist_ok=True); DOCS.mkdir(parents=True,exist_ok=True)
    (WORK/'plates').mkdir(exist_ok=True)
    # Reproducible, revision-isolated reuse: never write through a V2 symlink.
    for name in ['scenes.json','content.json','captions.json','captions.ffconcat','qa-timeline.json']:
        source=PROJECT/'work/v2'/name
        if source.exists():shutil.copy2(source,WORK/name)
    for name in ['caption-images','narration.wav']:
        target=WORK/name
        if not target.exists():target.symlink_to(PROJECT/'work/v2'/name)
    if not (WORK/'shots-layout-qa.json').exists():
        shutil.copy2(PROJECT/'work/v2/shots-layout-qa.json',WORK/'shots-layout-qa.json')
    for source in (PROJECT/'work/v2/plates').iterdir():
        target=WORK/'plates'/source.name
        if not target.exists():target.symlink_to(source)
    cache=PROJECT/'renders/v3/shots';cache.mkdir(parents=True,exist_ok=True)
    for source in (PROJECT/'renders/v2/shots').iterdir():
        target=cache/source.name
        if source.suffix in {'.mp4','.json'} and not target.exists():shutil.copy2(source,target)
    scenes=json.loads((PROJECT/'work/v2/scenes.json').read_text())['scenes']
    shots=json.loads((PROJECT/'work/v2/shots.json').read_text())
    records=[]
    source_map={}
    for scene in scenes:
        for i,d in enumerate(scene['dialogues']):
            record={**d,'source':f"{scene['id']}:{i}"}
            records.append(record)
            source_map[record['source']]=list(records)
        chats=[s for s in shots if s['scene']==scene['id'] and s['kind']=='chat']
        for shot in chats:
            matches=[i for i,d in enumerate(scene['dialogues']) if normalized(shot['text']) in normalized(d['text'])]
            assert len(matches)==1,(shot['id'],matches)
            shot['ui_source']=f"{scene['id']}:{matches[0]}"
            shot['ui_revision']='copilot-business-125pct'
            shot['motion']=[]
            target=WORK/'plates'/f"{shot['id']}.html"
            if target.is_symlink():target.unlink()
            target.write_text(render_html(shot,scene,source_map[shot['ui_source']]))
            for suffix in ['.png','-base.png','-motion.json']:
                target=WORK/'plates'/f"{shot['id']}{suffix}"
                if target.is_symlink():target.unlink()
    (WORK/'shots.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2)+'\n')
    manifest={"reference":"chat-advanced.png", "scale":1.25,"message_css_px":16,"message_output_px":20,"control_css_px":14,"caption_output_px":44.8,"chat_shots":sum(s['kind']=='chat' for s in shots),"dialogues":len(records),"audio":"../v2/narration.wav","timing":"../v2/scenes.json"}
    (DOCS/'ui-spec.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(manifest,ensure_ascii=False))


if __name__=='__main__':
    build()
