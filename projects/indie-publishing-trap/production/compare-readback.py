"""Produce complete paragraph comparisons for direct editorial readback review."""
from pathlib import Path
from difflib import SequenceMatcher
import hashlib,json,re,sys,runpy
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local';Q=L/'qa'
mode=sys.argv[1];assert mode in ['source','final'];shift=0 if mode=='source' else 2
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
alignment_equivalences=runpy.run_path(str(Path(__file__).with_name('alignment-text.py')))['alignment_equivalences']
asr=read(Q/f'{mode}-asr.timestamps.json');timing=read(L/'narration/indie-publishing-trap.timing.json');ko=read(P/'script/narration.ko.json');aliases=read(P/'script/pronunciation.json')['aliases']
def norm(s):
 for a,b in sorted(aliases.items(),key=lambda x:len(x[0]),reverse=True):s=re.sub(re.escape(a),lambda _:b,s,flags=re.I)
 return alignment_equivalences(s)
report=[];lines=[]
for e,(scene,line) in zip(timing['entries'],[(s['id'],line) for s in ko['scenes'] for line in s['lines']]):
 # The first final-ASR word may be aligned over the preceding two-second
 # music logo. Include it rather than inventing a missing opening word.
 lower=0 if e['index']==1 else e['start']+shift-.2
 words=[w for w in asr['chunks'] if all(v is not None for v in w['timestamp']) and lower <= sum(w['timestamp'])/2 <= e['end']+shift+.2]
 heard=' '.join(w['text'].strip() for w in words);a=norm(line);b=norm(heard);matcher=SequenceMatcher(None,a,b,autojunk=False)
 diff=[{'type':tag,'expected':a[i:j],'recognized':b[k:l],'context':a[max(0,i-12):min(len(a),j+12)]} for tag,i,j,k,l in matcher.get_opcodes() if tag!='equal']
 report.append({'paragraph':e['index'],'scene':scene,'start':e['start']+shift,'end':e['end']+shift,'expected':line,'asr':heard,'coverage':sum(m.size for m in matcher.get_matching_blocks())/max(1,len(a)),'differences':diff})
 lines+= [f"[{scene} / {e['index']}] {e['start']+shift:.2f}–{e['end']+shift:.2f}",line,heard,'DIFF '+json.dumps(diff,ensure_ascii=False),'']
(Q/f'{mode}-complete-comparison.txt').write_text('\n'.join(lines),encoding='utf-8')
(Q/f'{mode}-complete-comparison.json').write_text(json.dumps({'audioSha256':asr['audio_sha256'],'paragraphs':report,'reviewed':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'mode':mode,'paragraphs':len(report),'minCoverage':min(x['coverage'] for x in report),'paragraphsWithDifferences':[x['paragraph'] for x in report if x['differences']]},ensure_ascii=False))
