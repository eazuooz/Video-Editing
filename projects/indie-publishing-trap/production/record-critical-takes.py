"""Record byte preservation of unchanged v2 paragraph takes in v3."""
from pathlib import Path
import hashlib,json
import soundfile as sf
import numpy as np
P=Path(__file__).resolve().parents[1];L=P/'production/local'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
old=read(L/'revisions/before-critical-v3/unchanged-takes.json');items=[]
for key,prior in old.items():
 f=L/'narration/chunks'/f'{key}-scene.wav';digest=hashlib.sha256(f.read_bytes()).hexdigest()
 items.append({'paragraph':key,'priorSha256':prior['sha256'],'currentSha256':digest,'exact':digest==prior['sha256']})
changed=[x['paragraph'] for x in items if not x['exact']]
assert set(changed)<=set(['25-02']),('Unexpected unchanged-take mutation',changed)
before_t=read(L/'revisions/before-critical-v3/narration/indie-publishing-trap.timing.json')['entries'];after_t=read(L/'narration/indie-publishing-trap.timing.json')['entries']
before,sr=sf.read(L/'revisions/before-critical-v3/narration/indie-publishing-trap.wav',dtype='float32');after,sr2=sf.read(L/'narration/indie-publishing-trap.wav',dtype='float32');assert sr==sr2
normalized=[]
for key in old:
 sid,n=key.rsplit('-',1);a=[x for x in before_t if x['scene_id']==sid][int(n)-1];b=[x for x in after_t if x['scene_id']==sid][int(n)-1]
 x=before[round(a['start']*sr):round(a['end']*sr)];y=after[round(b['start']*sr):round(b['end']*sr)]
 normalized.append({'paragraph':key,'exact':np.array_equal(x,y),'samplesBefore':len(x),'samplesAfter':len(y)})
assert all(x['exact'] for x in normalized),normalized
report={'expectedUnchangedTextCount':len(old),'exactCount':sum(x['exact'] for x in items),'preservedNormalizedParagraphCount':len(normalized),'regeneratedRawTakeNotUsed':changed,'reason':'25-02 restored byte-exactly from prior approved normalized narration after initial shared-renderer tail heuristic selected its raw take. Other valid takes reused.','items':items,'normalizedPCM':normalized}
(L/'qa/retained-pcm-v3.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Exact retained paragraph takes:',report['exactCount'],'of',len(old),flush=True)
