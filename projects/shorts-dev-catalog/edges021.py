"""Cue two consecutive meanings only when the speech evidence has a whole word on each side."""
from cue021 import *
from speech_review import clean
cuts={int(k):v for k,v in {"4":["친구도","My friend"],"5":["열쇠","and one"],"8":["먼저","The first"],"11":["오른쪽을","Press right"],"12":["이게","That's"],"13":["나한테만","I found"],"14":["서버에선","The server"],"16":["거기서","I replay"],"17":["내 조작도","I keep"],"19":["보내야 할","that means"],"21":["다 같이","send one"],"23":["따로","and both"],"25":["벌써","The rewards"],"26":["일곱","Seven"],"27":["양쪽","Both sides"],"29":["되감고","Rewind"],"32":["이걸","This is"],"33":["다만","A late"],"34":["수백","With hundreds"],"35":["모든","Do we"],"36":["그럴","we don't"]}.items()}
prefixes={14:'내 화면에서 문을 통과했는데',27:'두 번째 숫자는 8이에요',29:'오른쪽은 숫자 1 한 상자만 봤죠'}
def bind():
 f,timing=make();h=timing['plan'];pin=timing['voice']
 base=Q/'021';job=base/('blind-'+pin[:20]);a=read(job/'audit.json')
 assert a['plan']==h and a['voice']==pin
 assert all(sha(job/q)==v for q,v in a['files'].items())
 entries=[];x=read(planpath(21))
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
  if i==29:
   assert frame==timing['draw']['rewind']
   n,=[k for k,w in enumerate(words)if w['text'].strip()=='둘']
   assert words[n-1]['text'].strip()=='두면' and words[n+1]['text'].strip()=='다'
   assert 0<words[n-1]['timestamp'][0]<words[n-1]['timestamp'][1]<=words[n]['timestamp'][0]<words[n]['timestamp'][1]
   final=round(60*words[n]['timestamp'][0])
   assert final==timing['draw']['equal'] and frame+55<=final<=c['count']-55
   entries.append(dict(id=29,wordIndex=n,word=words[n],preceding=words[n-1],frame=c['start']+final))
 target=job/'word-edges.json'
 doc=dict(wordEdges=entries,subtitleBreaks=cuts,extraBreak=dict(id=29,ko="둘 다",en="Both draw"),prefixes=prefixes,plan=h,voice=pin,timing=dict(path=f.name,sha256=sha(f)))
 if target.exists():assert read(target)==json.loads(json.dumps(doc))
 else:store(target,doc)
 print(target.name,sha(target),len(entries))
if __name__=='__main__':bind()
