from pathlib import Path
import json,re,sys
P=Path(__file__).resolve().parents[1];R=P.parents[1]
sys.path.insert(0,str(R/'projects/animation-breaking-down-attack-animations/production/grid-v1'))
import caption_pipeline as cp
ko=json.loads((P/'script/narration.ko.json').read_text('utf-8'));en=json.loads((P/'script/narration.en.json').read_text('utf-8'))
font=cp.measured_font(Path('C:/Windows/Fonts/malgun.ttf'),500)
groups=[];large=[];two=[]
for a,b in zip(ko['segments'],en['segments']):
 assert a['id']==b['id'];sentences=re.split(r'(?<=[.!?])\s+',a['text']);assert len(sentences)==len(b['sentences']),(a['id'],len(sentences),len(b['sentences']))
 units=[]
 for i,(k,e) in enumerate(zip(sentences,b['sentences'])):
  row={'sentence':i,'ko':k,'en':e};wraps=[cp.wrap(x,font)for x in [k,e]]
  if any(x is None for x in wraps):large.append({'scene':a['id'],**row})
  elif any(len(x)>1 for x in wraps):two.append({'scene':a['id'],**row})
  units.append(row)
 groups.append({'id':a['id'],'units':units})
(P/'production/caption-draft.json').write_text(json.dumps({'groups':groups,'overflow':large,'needsSemanticTwoLineReason':two},ensure_ascii=False,indent=2),encoding='utf-8')
print('Sentence pairs',sum(len(x['units'])for x in groups),'overflow',len(large),'two-line',len(two))
for x in large:print(x['scene'],x['sentence'],x['ko'],'|',x['en'])
