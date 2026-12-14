"""056. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot056 as native
import score056
marks={3: {'start': '발밑의', 'end': '보세요.'}, 4: {'start': '오른쪽으로', 'end': '점프해요.'}, 5: {'start': '공기저항은', 'end': '둬요.'}, 6: {'start': '높이로', 'end': '내려왔죠.'}, 7: {'start': '올라갈', 'end': '반초예요.'}, 10: {'start': '바닥은', 'end': '두고'}, 11: {'start': '중력을', 'end': '키워봐요'}, 12: {'start': '같은', 'end': '올라가요.'}, 13: {'start': '주황색이', 'end': '닿죠.'}, 14: {'start': '떨어지는', 'end': '줄었어요.'}, 15: {'start': '다음', 'end': '있어요'}, 18: {'start': '버튼을', 'end': '바꿔요'}, 19: {'start': '뛰자마자', 'end': '떼어'}, 20: {'start': '오른쪽은', 'end': '있어요'}, 21: {'start': '누르는', 'end': '유지해줘요.'}, 22: {'start': '늦게', 'end': '올라가죠.'}, 23: {'start': '길게', 'end': '끝나요'}, 25: {'start': '제작진은', 'end': '줬어요.'}, 26: {'start': '누른', 'end': '가까워지면'}, 27: {'start': '움직이는', 'end': '작아져요.'}, 28: {'start': '구간에서', 'end': '줄여요.'}, 29: {'start': '오르다가', 'end': '때죠.'}, 30: {'start': '각자', 'end': '순간'}, 31: {'start': '오른쪽으로', 'end': '움직여요'}, 32: {'start': '초록', 'end': '해요.'}, 33: {'start': '그대로면', 'end': '닿아요.'}, 34: {'start': '조금'}, 35: {'start': '쪽은', 'end': '생겨요'}, 36: {'start': '사이에', 'end': '거예요.'}, 39: {'start': '처음에', 'end': '볼게요.'}, 40: {'start': '위로', 'end': '시작해요.'}, 41: {'start': '1초에', 'end': '느려져요.'}, 42: {'start': '4분의', 'end': '줄까요?'}, 43: {'start': '초속', 'end': '빼요.'}, 44: {'start': '속도는', 'end': '2m죠.'}, 45: {'start': '구한', 'end': '곱해요.'}, 46: {'start': '2m로', 'end': '50cm죠.'}, 47: {'start': '발을', 'end': '찍어요.'}, 48: {'start': '계산하면', 'end': '0이에요.'}, 49: {'start': '점도', 'end': '찍히죠.'}, 50: {'start': '음수가', 'end': '내려가요.'}, 51: {'start': '그렸던', 'end': '올라갔죠?'}, 52: {'start': '느려진', 'end': '계산한'}, 53: {'start': '계산', 'end': '줄여봐요.'}, 54: {'start': '이번엔'}, 55: {'start': '60번', 'end': '가까워져요.'}, 56: {'start': '속도부터', 'end': '위치를'}, 57: {'start': '반암시적', 'end': '해요'}, 58: {'start': '사이에도', 'end': '있어요'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(1000*take['start'])<=p<round(1000*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a in (16,17) for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=56):
 assert n==56
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/056-input.json'
 assert sha(framing)=='1f7f25a88a50800683cbe61ece6b5f5fb98443cfc834f842911279ff290ccf96'
 scan=Q/'056'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/056.json')['events']=='89871a7bb6d71bb185ea1294ec89f3a45bcbce9f83bf0beffd371f5cc461d2f9'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=sum(len(part['pts'])for part in take['cuts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,cap-sum(ticks))
   # Compare the first moving platform while it is in view. In G3 the camera
   # scrolls to the low corridor before the second question. G4 has one line.
   assert len(group)==(1 if shot=='G4' else 2) and room>=6*len(group),(shot,room)
   if len(group)==1:gaps=[room]
   else:
    transition={'G1':118,'G2':170,'G3':163,'G5':178,'G6':186}[shot]
    first=min(room-7,max(7,transition-ticks[0]))
    gaps=[first,room-first]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   i=r['id']
   if not is_game:pad+=max(0,score056.span(i)[1]+late.get(i,0)-count)
   count+=pad
   lead=min(max(0,pad-5),{1:9,2:8,8:36,9:9,16:92,17:11,24:32,37:14,38:12,59:70,60:11}.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/1000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==60
 def pic(row):

  key=json.dumps(row,sort_keys=True)
  if key not in lookup:
   lookup[key]=len(score)
   score.append(row)
  return lookup[key]
 for c,z in zip(result,audit['items'],strict=True):
  i=c['id']
  assert i==z['id'] and z['sha256']==c['sha256']
  f=auditDir/f'asr/c{i:03}.json'
  assert sha(f)==audit['files']['asr/'+f.name]
  raw=read(f);assert raw['audio_sha256']==z['sha256']
  c['edges']={}
  for label,word in marks.get(i,{}).items():
   hits=[w for w in raw['words'] if w['text'].strip()==word]
   assert len(hits)==1,(i,label,word)
   a,b=hits[0]['timestamp'];assert 0<=a<b<=c['samples']/24000+.0001
   c['edges'][label]=c['lead']+round(60*a)
  if c['shot'].startswith('G'):continue
  if i in score056.CLOCK:
   start=c['edges']['start']
   assert start+score056.TICKS[i]<c['count'],(i,c['count'],start)
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
late={}
def pause(i):
 return 20 if i in score056.ENDS else 13

def pose(i,v,total,edges):
 _,last=score056.span(i)
 start=edges['start']
 stop=start+last if i in score056.CLOCK else max(start+last,edges.get('end',total-pause(i)))
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score056.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score056.testposes())
 assert all(row['view'] in range(1,10) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,61))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==1764
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
  assert max(abs((v-pts[0])*60-j*1000) for j,v in enumerate(pts))<=20
 actual={key:[q for c in cues if c['shot']==key for q in c['sourcePts']] for key in sorted({c['shot'] for c in cues if 'sourcePts' in c})}
 for name,pts in actual.items():
  assert pts==read(planpath(56))['gameShots'][name]['cuts'][0]['pts']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogApex056.cs.txt'),pilotRunner=sha(P/'pilot056.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'airtime056.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'056'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
