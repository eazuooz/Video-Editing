"""Cue two consecutive meanings only when the speech evidence has a whole word on each side."""
from cue020 import *
from speech_review import clean
cuts={
 1:('그늘로','See the runner'),
 6:('빛이','The fence'),
 7:('칸마다','Record the depth'),
 8:('그림자 맵이라고','is called'),
 9:('여기엔','This cell'),
 10:('그래서','That leaves'),
 11:('나란한','Switch to'),
 13:('계단이','See the smaller'),
 14:('도시 전체를','Imagine'),
 17:('민트색','The mint'),
 18:('가까운 쪽은','The one nearby'),
 20:('제작진은','How far'),
 24:('빛을 가리는','so do the shadows'),
 25:('이걸','This is called'),
 27:('미리 저장한','The saved map'),
 29:('여기서','Here is'),
 31:('투명도까지','Alpha makes'),
 34:('멀리서','From a distance'),
 35:('섞으면','Blending makes')}
# One subtitle for cue 16. English puts the distance at the end of this sentence.
prefixes={1:'포켓몬 레전드 ZA 발밑을 보세요',14:'대신 저장할 칸은 4배죠',18:'두 구역 모두 가로로 64칸이에요'}
def bind():
 f,timing=make();h=timing['plan'];pin=timing['voice']
 base=Q/'020';job=base/('blind-'+pin[:20]);a=read(job/'audit.json')
 assert a['plan']==h and a['voice']==pin
 assert all(sha(job/q)==v for q,v in a['files'].items())
 entries=[];x=read(planpath(20))
 for i,(k,e) in cuts.items():
  src=x['lines'][i-1];ko,en=src['ko'],src['en'];c=timing['cues'][i-1]
  assert ' '+k in ko and ' '+e in en
  words=read(job/'asr'/f'c{i:03}.json')['words']
  target=clean(prefixes.get(i,ko.split(' '+k)[0]))
  found=[j for j in range(1,len(words)) if target==clean(''.join(w['text'] for w in words[:j]))]
  assert len(found)==1,(i,target,[w['text'] for w in words]);j=found[0]
  aa,bb=words[j-1]['timestamp'];cc,dd=words[j]['timestamp']
  frame=round(cc*60)
  assert 0<=aa<bb<=cc<dd<=c['samples']/24000 and 55<=frame<=c['count']-55,(i,aa,bb,cc,dd,frame,c['count'])
  entries.append(dict(id=i,wordIndex=j,word=words[j],preceding=words[j-1],frame=c['start']+frame))
 target=job/'word-edges.json'
 doc=dict(wordEdges=entries,subtitleBreaks=cuts,prefixes=prefixes,plan=h,voice=pin,timing=dict(path=f.name,sha256=sha(f)))
 if target.exists():assert read(target)==json.loads(json.dumps(doc))
 else:store(target,doc)
 print(target.name,sha(target),len(entries))
if __name__=='__main__':bind()
