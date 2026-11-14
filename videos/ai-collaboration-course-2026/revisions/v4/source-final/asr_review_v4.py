"""Rank ASR disagreements for human text review; never an audio listening score."""
import difflib,json,re,subprocess,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent
records=json.loads((P/'work/v4/audio-asr.json').read_text())['takes']
assert len(records)==48,'Wait for complete ASR before the final review'
DIGITS='零一二三四五六七八九'
def number(n):
    n=int(n)
    if n<10:return DIGITS[n]
    if n<20:return '十'+(DIGITS[n%10] if n%10 else '')
    if n<100:return DIGITS[n//10]+'十'+(DIGITS[n%10] if n%10 else '')
    if n<1000:return DIGITS[n//100]+'百'+(('零' if n%100<10 else '')+number(n%100) if n%100 else '')
    return ''.join(DIGITS[int(c)] for c in str(n))
def numbers(s):
    s=re.sub(r'(\d+)%',lambda m:'百分之'+number(m[1]),s)
    return re.sub(r'\d+(?:\.\d+)?',lambda m:number(m[0].split('.')[0])+('點'+''.join(DIGITS[int(x)] for x in m[0].split('.')[1]) if '.' in m[0] else ''),s)
strings=[numbers(r[k]) for r in records for k in ['expected','asr']]
converted=json.loads(subprocess.check_output(['swift',str(P/'normalize_asr.swift')],input=json.dumps(strings,ensure_ascii=False).encode()))
def norm(s):return ''.join(c.casefold() for c in unicodedata.normalize('NFKC',s) if c.isalnum())
out=[]
for i,r in enumerate(records):
    expected,actual=map(norm,converted[i*2:i*2+2]);sm=difflib.SequenceMatcher(None,expected,actual,autojunk=False)
    diffs=[{'expected':expected[a:b],'asr':actual[c:d],'context':expected[max(0,a-8):min(len(expected),b+8)]} for tag,a,b,c,d in sm.get_opcodes() if tag!='equal']
    out.append({'id':r['id'],'similarity':round(sm.ratio(),4),'differences':diffs,'peak':r['peak'],'clipped_samples':r['clipped_samples']})
out.sort(key=lambda r:r['similarity'])
report={'purpose':'ASR disagreement candidates after script/numeric normalization; not perceptual listening or proof of pronunciation','takes':out}
(P/'work/v4/asr-differences.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(out,ensure_ascii=False,indent=2))
