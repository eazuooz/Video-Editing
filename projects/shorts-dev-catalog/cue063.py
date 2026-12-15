"""063. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot063 as native
import score063
marks={3: {'start': '자동차', 'end': '볼게요'}, 4: {'start': '앞', 'end': '지붕까지'}, 5: {'start': '이으면', 'end': '생겨요.'}, 6: {'start': '둥글게', 'end': '할까요'}, 7: {'start': '르노의', 'end': '베지에는'}, 8: {'start': '차체를', 'end': '다뤘어요.'}, 11: {'start': '슬라이더를', 'end': '하나가'}, 12: {'start': '바로', 'end': '곡선이에요.'}, 13: {'start': '먼저', 'end': '정해요.'}, 14: {'start': '사이를', 'end': '어디죠?'}, 15: {'start': '가운데에', 'end': '찍어요.'}, 16: {'start': '처음부터', 'end': '보죠.'}, 17: {'start': '점이', 'end': '남아요.'}, 18: {'start': '이렇게', 'end': '찾아요.'}, 19: {'start': '이번엔', 'end': '놓아요.'}, 20: {'start': '여기까지', 'end': '내려오면'}, 21: {'start': '아까', 'end': '뾰족해지죠?'}, 22: {'start': '그럼', 'end': '비켜갈까요?'}, 23: {'start': '왼쪽', 'end': '절반'}, 24: {'start': '오른쪽', 'end': '절반에'}, 25: {'start': '파란', 'end': '놓아요'}, 26: {'start': '두', 'end': '연결해요.'}, 27: {'start': '그', 'end': '보죠'}, 28: {'start': '꼭대기는', 'end': '있는데'}, 29: {'start': '빨간', 'end': '있어요.'}, 32: {'start': '방금은', 'end': '절반이었죠'}, 33: {'start': '전부', 'end': '가요'}, 34: {'start': '왼쪽', 'end': '위로'}, 35: {'start': '오른쪽', 'end': '가요'}, 36: {'start': '새로', 'end': '가요'}, 37: {'start': '그', 'end': '키워볼게요.'}, 38: {'start': '빨간', 'end': '그려요.'}, 39: {'start': '치우면', 'end': '보여요.'}, 40: {'start': '이', 'end': '곡선입니다.'}, 41: {'start': '당기면', 'end': '올라가죠.'}, 42: {'start': '선이', 'end': '않아요'}, 43: {'start': '이렇게', 'end': '점을'}, 44: {'start': '조절점이라고', 'end': '해요.'}, 45: {'start': '세점이', 'end': '돼요.'}, 48: {'start': '점을', 'end': '해요.'}, 49: {'start': '이제', 'end': '3개예요.'}, 50: {'start': '같은', 'end': '찍고'}, 51: {'start': '그', 'end': '개'}, 52: {'start': '마지막에', 'end': '남겨요'}, 53: {'start': '마지막', 'end': '보세요.'}, 54: {'start': '한번', 'end': '돌아오죠'}, 55: {'start': '이게', 'end': '곡선이에요.'}, 58: {'start': '양', 'end': '두고'}, 59: {'start': '점', 'end': '당겨보죠.'}, 60: {'start': '출발할', 'end': '바뀌어요.'}, 61: {'start': '이렇게', 'end': '있어요.'}, 62: {'start': '글자의', 'end': '볼게요'}, 63: {'start': '바깥', 'end': '만들어요.'}, 64: {'start': '선', 'end': '완성돼요.'}, 65: {'start': '그림', 'end': '써요.'}, 66: {'start': '펜', 'end': '끌면'}, 67: {'start': '손잡이로', 'end': '있어요'}, 68: {'start': '그런데', 'end': '똑같아도'}, 69: {'start': '움직임은', 'end': '있어요'}, 70: {'start': '그래프에선', 'end': '시간이에요.'}, 71: {'start': '세로는', 'end': '갔는지예요.'}, 72: {'start': '시간의', 'end': '지나면'}, 73: {'start': '파란', 'end': '4칸'}, 74: {'start': '빨간', 'end': '가요'}, 75: {'start': '차는', 'end': '빠르게'}, 76: {'start': '끝에선', 'end': '가요.'}, 77: {'start': '두', 'end': '도착하죠.'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(15360*take['start'])<=p<round(15360*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a==256 for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=63):
 assert n==63
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/063-input.json'
 assert sha(framing)=='756f1976cf15a25661c9d35751a1a6671ecfa4d72fb1e9ad4c8e2d5473a68c8d'
 scan=Q/'063'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/063.json')['events']==read(framing)['studySha']
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=sum(len(part['pts'])for part in take['cuts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,cap-sum(ticks))
   assert len(group)==2 and room>=6*len(group),(shot,room)
   switch={'G1':2.56,'G2':2.91,'G3':2.94,'G4':2.75,'G5':2.98,'G6':2.61}[shot]
   a=min(room-6,max(6,round(60*switch)-ticks[0]));gaps=[a,room-a]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   i=r['id']
   if not is_game:pad+=max(0,span_ticks(i)+late.get(i,0)-count)
   count+=pad
   leads={1:5,2:11,9:15,10:24,30:8,31:13,46:9,47:13,56:8,57:12,78:9,79:7}
   lead=min(max(0,pad-5),leads.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==79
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
   hits=[w for w in raw['words'] if w['text'].strip()==word and w['timestamp'][1]>w['timestamp'][0]]
   assert len(hits)==1,(i,label,word)
   a,b=hits[0]['timestamp'];assert 0<=a<b<=c['samples']/24000+.0001
   c['edges'][label]=c['lead']+round(60*a)
  if c['shot'].startswith('G'):continue
  if i in score063.CLOCK:
   start=c['edges']['start']
   assert start+span_ticks(i)<c['count'],(i,c['count'],start)
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
late={3: 0, 4: 0, 5: 23, 6: 0, 7: 0, 8: 0, 11: 0, 12: 0, 13: 0, 14: 18, 15: 0, 16: 20, 17: 0, 18: 50, 19: 0, 20: 0, 21: 0, 22: 0, 23: 0, 24: 0, 25: 0, 26: 0, 27: 0, 28: 0, 29: 0, 32: 0, 33: 25, 34: 0, 35: 0, 36: 0, 37: 0, 38: 0, 39: 35, 40: 0, 41: 25, 42: 0, 43: 0, 44: 0, 45: 0, 48: 0, 49: 0, 50: 0, 51: 0, 52: 0, 53: 0, 54: 0, 55: 0, 58: 0, 59: 18, 60: 0, 61: 0, 62: 0, 63: 0, 64: 0, 65: 0, 66: 0, 67: 0, 68: 0, 69: 0, 70: 10, 71: 0, 72: 19, 73: 0, 74: 0, 75: 16, 76: 0, 77: 0}
# Same elapsed time per quarter on either side of the teaching pause.
def span_ticks(i):
 return 128 if i==75 else score063.TICKS[i]

def pause(i):
 return 20 if i in score063.ENDS else 13

def pose(i,v,total,edges):
 last=score063.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=start+dist if i in score063.CLOCK else max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score063.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score063.testposes())
 assert all(row['view'] in range(1,11) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,80))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==2040
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert all(b-a==256 for a,b in zip(pts,pts[1:]))
  assert max(abs((v-pts[0])*60-j*15360) for j,v in enumerate(pts))==0
 actual={key:[q for c in cues if c['shot']==key for q in c['sourcePts']] for key in sorted({c['shot'] for c in cues if 'sourcePts' in c})}
 for name,pts in actual.items():
  assert pts==read(planpath(63))['gameShots'][name]['cuts'][0]['pts']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogCurve063.cs.txt'),pilotRunner=sha(P/'pilot063.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'bezier063.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'063'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
