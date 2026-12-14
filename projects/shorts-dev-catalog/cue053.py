"""053. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot053 as native
import score053
marks={3: {'start': '다시'}, 4: {'start': '네', 'end': '하나,'}, 5: {'start': '넣고', 'end': '별을'}, 6: {'start': '딱', 'end': '나올까요?'}, 7: {'start': '처음'}, 8: {'start': '세', 'end': '확률은'}, 9: {'start': '여기선'}, 10: {'start': '기다림을', 'end': '있을까요?'}, 11: {'start': '세', 'end': '줘요.'}, 12: {'start': '받으면', 'end': '지워요.'}, 13: {'start': '보장', 'end': '천장이라고'}, 14: {'start': '대신', 'end': '늘어요.'}, 19: {'start': '뽑은', 'end': '남겨둬요.'}, 20: {'start': '이제', 'end': '하나가'}, 21: {'start': '또', 'end': '하나예요.'}, 22: {'start': '마지막까지', 'end': '별만'}, 23: {'start': '다'}, 24: {'start': '묶음씩', 'end': '셔플백이라고'}, 25: {'start': '천장과'}, 26: {'start': '첫', 'end': '앞에'}, 27: {'start': '다음', 'end': '끝에'}, 28: {'start': '가운데', 'end': '6개예요.'}, 31: {'start': '꽝이', 'end': '키워요.'}, 32: {'start': '기회는', 'end': '8칸이'}, 33: {'start': '한', 'end': '3배예요.'}, 34: {'start': '별을'}, 35: {'start': '칸부터', 'end': '1이면'}, 36: {'start': '기회가', 'end': '자주'}, 39: {'start': '비교하려면', 'end': '맞춰야'}, 40: {'start': '빨강은', 'end': '평균'}, 41: {'start': '4번이', 'end': '줄인'}, 42: {'start': '두', 'end': '구할까요?'}, 43: {'start': '첫', 'end': '4분의'}, 44: {'start': '12명', 'end': '당첨돼요.'}, 45: {'start': '16명', 'end': '3명꼴이에요.'}, 46: {'start': '방법으로', 'end': '그려봐요.'}, 47: {'start': '8번을', 'end': '10명'}, 48: {'start': '파랑은', 'end': '한두'}, 49: {'start': '파란', 'end': '네'}, 50: {'start': '막대는', 'end': '순서예요.'}, 51: {'start': '다음', 'end': '올라가요'}, 52: {'start': '막대', 'end': '평균이'}, 53: {'start': '평균은', 'end': '4번인데'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(15360*take['start'])<=p<round(15360*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a==256 for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=53):
 assert n==53
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/053-framing.json'
 assert sha(framing)=='e6ec5cd5a1ac6136fb8606c2c4704aca1bc60088709d1311d6fb8606037d4ea8'
 scan=Q/'053'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/053.json')['events']=='a9d4c64198bec5892314925d6ff530d932bd17fec2e9bf77bd12b61b186e9868'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=sum(len(part['pts'])for part in take['cuts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,cap-sum(ticks))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   assert len(group)==2 and room>=14,(shot,room)
   # Put the replenishment and the new count in the corresponding sentence.
   head=min(room-8,{'G1':49,'G2':62,'G3':95,'G4':130,'G5':110,'G6':75}[shot])
   gaps=[head,room-head]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   i=r['id']
   if not is_game:pad+=max(0,score053.span(i)[1]+late.get(i,0)-count)
   count+=pad
   lead=min(max(0,pad-4),{1:9,2:56,15:25,16:9,17:52,18:11,29:49,30:66,37:83,38:52,54:44,55:8}.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==55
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
  if i in score053.CLOCK:
   start=c['edges']['start']
   assert start+score053.TICKS[i]<c['count'],(i,c['count'],start)
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
late={3: 38, 5: 19, 8: 0, 9: 0, 23: 25, 33: 0, 34: 0, 36: 0, 46: 16, 51: 0, 52: 25}
def pause(i):
 return 20 if i in score053.ENDS else 13

def pose(i,v,total,edges):
 _,last=score053.span(i)
 start=edges['start']
 stop=start+last if i in score053.CLOCK else max(start+last,edges.get('end',total-pause(i)))
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score053.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score053.testposes())
 assert all(row['view'] in range(1,14) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,56))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==2610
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
 for name,time in [('G1',66),('G2',106),('G3',115),('G4',158),('G5',239),('G6',538)]:
  assert time*15360 in actual[name]
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogTickets053.cs.txt'),pilotRunner=sha(P/'pilot053.py'),shader=sha(native.editor/'DevSpatial.shader'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'053'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
