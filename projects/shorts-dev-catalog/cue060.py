"""060. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot060 as native
import score060
marks={3: {'start': '어제는', 'end': '나왔어요.'}, 4: {'start': '다시', 'end': '할까요?'}, 5: {'start': '컴퓨터가', 'end': '고르고'}, 6: {'start': '그', 'end': '어때요?'}, 7: {'start': '그럼', 'end': '고르죠?'}, 10: {'start': 'seed는', 'end': '숫자예요.'}, 11: {'start': '우리', 'end': '출발해요'}, 12: {'start': '먼저', 'end': '늘려요.'}, 13: {'start': '넘기면', 'end': '빼요.'}, 14: {'start': '처음은', 'end': '돼요.'}, 15: {'start': '구슬', 'end': '8개예요.'}, 16: {'start': '5을', 'end': '돼요.'}, 17: {'start': '첫', 'end': '열어요'}, 18: {'start': '첫', 'end': '보석이네요.'}, 19: {'start': '다음엔', 'end': '열려요.'}, 20: {'start': '왕관은', 'end': '있었네요.'}, 21: {'start': '처음부터', 'end': '볼까요?'}, 22: {'start': '보석', 'end': '나왔어요'}, 25: {'start': '시계로', 'end': '정한다면요.'}, 26: {'start': '같은', 'end': '멈춰봐요'}, 27: {'start': '두', 'end': '멈췄어요.'}, 28: {'start': '오른쪽만', 'end': '멈추면요.'}, 29: {'start': '오른쪽은', 'end': '출발해요.'}, 30: {'start': '첫', 'end': '나오네요'}, 31: {'start': '포켓몬', 'end': '달라요'}, 32: {'start': '시작', 'end': '있어도'}, 33: {'start': '시간이', 'end': '넘어가요'}, 34: {'start': '그래서', 'end': '따라'}, 35: {'start': '색이', 'end': '있죠'}, 36: {'start': '다음', 'end': '시각'}, 37: {'start': '시작까지', 'end': '줘요.'}, 40: {'start': '그런데', 'end': '맞췄는데도'}, 41: {'start': '왕관이', 'end': '있어요'}, 42: {'start': '보석을', 'end': '나서'}, 43: {'start': '반짝일', 'end': '뽑아봐요.'}, 44: {'start': '반짝일', 'end': '썼어요.'}, 45: {'start': '다음은', 'end': '진주네요.'}, 46: {'start': '왕관을', 'end': '두려면요?'}, 47: {'start': '보물과', 'end': '줘요.'}, 48: {'start': '반짝일', 'end': '뽑아도'}, 49: {'start': '보물', 'end': '않아요'}, 50: {'start': '두', 'end': '왕관이에요.'}, 53: {'start': '같은', 'end': '다르면요.'}, 54: {'start': '왕관과', 'end': '바꿔봐요.'}, 55: {'start': '다시', 'end': '뽑았는데'}, 56: {'start': '이번엔', 'end': '나와요'}, 57: {'start': '발라트로도', 'end': '나누고'}, 58: {'start': '고를', 'end': '뽑아요.'}, 59: {'start': '빨리', 'end': '도전한다면'}, 60: {'start': '원하는', 'end': '좋겠죠'}, 61: {'start': '하지만', 'end': '있어요.'}, 62: {'start': '시작', 'end': '어렵죠.'}, 63: {'start': '그럼', 'end': '보려면요.'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(15360*take['start'])<=p<round(15360*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a==256 for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=60):
 assert n==60
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/060-input.json'
 assert sha(framing)=='f197f8a1d31478a9e0a105e863f918a7ad47116987471fa660ba8cdca11e13ec'
 scan=Q/'060'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/060.json')['events']=='388fe0041a4c857559d1f05505489112e2ef209df7f3c439f8310ab68e640142'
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
   switch={'G1':3.05,'G2':3.66,'G3':4.38,'G4':2.74,'G5':3.64,'G6':4.77}[shot]
   a=min(room-6,max(6,round(60*switch)-ticks[0]));gaps=[a,room-a]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   i=r['id']
   if not is_game:pad+=max(0,score060.span(i)[1]+late.get(i,0)-count)
   count+=pad
   leads={1:14,2:20,8:65,9:8,23:62,24:12,38:27,39:11,51:54,52:9,64:78,65:8}
   lead=min(max(0,pad-5),leads.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==65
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
  if i in score060.CLOCK:
   start=c['edges']['start']
   assert start+score060.TICKS[i]<c['count'],(i,c['count'],start)
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
late={i:0 for i in score060.VIEWS}
def pause(i):
 return 20 if i in score060.ENDS else 13

def pose(i,v,total,edges):
 _,last=score060.span(i)
 start=edges['start']
 stop=start+last if i in score060.CLOCK else max(start+last,edges.get('end',total-pause(i)))
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score060.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score060.testposes())
 assert all(row['view'] in range(1,10) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,66))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==2412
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
  assert pts==read(planpath(60))['gameShots'][name]['cuts'][0]['pts']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogStreams060.cs.txt'),pilotRunner=sha(P/'pilot060.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'streams060.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'060'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
