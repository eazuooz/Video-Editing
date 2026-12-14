"""058. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot058 as native
import score058
marks={4: {'start': '실험용', 'end': '준비했어요'}, 5: {'start': '박자에', 'end': '가요.'}, 6: {'start': '왼쪽을', 'end': '칸'}, 7: {'start': '오른쪽을', 'end': '가요.'}, 8: {'start': '누른', 'end': '남겨볼게요.'}, 11: {'start': '화면만', 'end': '어렵죠.'}, 12: {'start': '우리', 'end': '읽어볼게요.'}, 13: {'start': '왼쪽', 'end': '2번'}, 14: {'start': '오른쪽', 'end': '번'}, 15: {'start': '다시', 'end': '번이에요.'}, 16: {'start': '처음보다', 'end': '왔어요.'}, 19: {'start': '오른쪽을', 'end': '당겨보죠'}, 20: {'start': '번째', 'end': '갈라져요.'}, 21: {'start': '세', 'end': '만나요.'}, 22: {'start': '시간에', 'end': '도착했어요.'}, 23: {'start': '중간', 'end': '달랐는데도'}, 24: {'start': '그러니', 'end': '해요.'}, 25: {'start': '그런데', 'end': '읽죠?'}, 26: {'start': '위에는', 'end': '있고'}, 27: {'start': '아래에는', 'end': '있어요.'}, 28: {'start': '위에서', 'end': '하면'}, 29: {'start': '아래에서', 'end': '가져와요.'}, 30: {'start': '다음은', 'end': '움직여요.'}, 33: {'start': '재현하려면', 'end': '해요.'}, 34: {'start': '그래서', 'end': '가요.'}, 35: {'start': '그런데', 'end': '연결하면요?'}, 36: {'start': '기록은', 'end': '바꿔요'}, 37: {'start': '왼쪽이면', 'end': '끄고'}, 38: {'start': '오른쪽이면', 'end': '켜요.'}, 39: {'start': '몇', 'end': '켜질까요?'}, 40: {'start': '세', 'end': '켜졌어요.'}, 41: {'start': '오른쪽을', 'end': '누르면요.'}, 42: {'start': '두', 'end': '옮겨갔죠?'}, 43: {'start': '두', 'end': '바꿨어요.'}, 44: {'start': '그런데', 'end': '따라요.'}, 45: {'start': '컴퓨터에도', 'end': '있어요'}, 46: {'start': '다음', 'end': '표식이에요.'}, 47: {'start': '이걸', 'end': '해요.'}, 48: {'start': '그럼', 'end': '읽었을까요?'}, 49: {'start': '또', 'end': '구분해요.'}, 50: {'start': '시간의', 'end': '시연에선'}, 51: {'start': '원래', 'end': '실행했어요'}, 52: {'start': '우리', 'end': '거예요.'}, 55: {'start': '불빛', 'end': '모르겠죠?'}, 56: {'start': '전구를', 'end': '놓아봐요.'}, 57: {'start': '가운데', 'end': '켜고'}, 58: {'start': '위아래로', 'end': '꺾어봐요.'}, 59: {'start': '한', 'end': '25박자예요.'}, 60: {'start': '5줄을', 'end': '읽어볼게요'}, 61: {'start': '박자에', 'end': '채워져요.'}, 62: {'start': '다섯', 'end': '나와요.'}, 63: {'start': '여럿이', 'end': '셈이죠.'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(1000*take['start'])<=p<round(1000*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a in (16,17) for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=58):
 assert n==58
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/058-input.json'
 assert sha(framing)=='14894c052762b4f70ba8bc4bc289badfbb027f0f9e1b4d1b6d66832a8a37e992'
 scan=Q/'058'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/058.json')['events']=='3b8dfb9a7df6d54d6f77190b9ae80fcf6ebb99180fa543705fb59bd568973e61'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=sum(len(part['pts'])for part in take['cuts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,cap-sum(ticks))
   # Give the roadside signs and the wheel lift time to come into view.
   assert len(group)==(3 if shot=='G1' else 2) and room>=6*len(group),(shot,room)
   if shot=='G1':
    a=round(room*.22);b=round(room*.28);gaps=[a,b,room-a-b]
   else:
    # Preserve whole source cuts. Position the second line relative to the first visible action.
    switch={'G2':2.65,'G3':2.74,'G4':2.76,'G5':2.23,'G6':2.72}[shot]
    a=min(room-6,max(6,round(60*switch)-ticks[0]));gaps=[a,room-a]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   i=r['id']
   if not is_game:pad+=max(0,score058.span(i)[1]+late.get(i,0)-count)
   count+=pad
   lead=min(max(0,pad-5),{1:5,2:8,3:15,9:34,10:7,17:47,18:16,31:64,32:12,
                             53:35,54:13,64:31,65:8}.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/1000')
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
  if i in score058.CLOCK:
   start=c['edges']['start']
   assert start+score058.TICKS[i]<c['count'],(i,c['count'],start)
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
late={4: 0, 5: 11, 6: 0, 7: 0, 8: 0, 11: 0, 12: 0, 13: 0, 14: 0, 15: 0, 16: 0, 19: 0, 20: 10, 21: 0, 22: 16, 23: 0, 24: 0, 25: 0, 26: 0, 27: 0, 28: 0, 29: 0, 30: 0, 33: 0, 34: 0, 35: 0, 36: 0, 37: 0, 38: 0, 39: 0, 40: 0, 41: 0, 42: 0, 43: 0, 44: 0, 45: 0, 46: 0, 47: 0, 48: 0, 49: 0, 50: 0, 51: 0, 52: 0, 55: 0, 56: 0, 57: 0, 58: 0, 59: 0, 60: 0, 61: 7, 62: 0, 63: 0}
def pause(i):
 return 20 if i in score058.ENDS else 13

def pose(i,v,total,edges):
 _,last=score058.span(i)
 start=edges['start']
 stop=start+last if i in score058.CLOCK else max(start+last,edges.get('end',total-pause(i)))
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score058.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score058.testposes())
 assert all(row['view'] in range(1,10) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,66))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==2118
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
  assert max(abs((v-pts[0])*60-j*1000) for j,v in enumerate(pts))<500
 actual={key:[q for c in cues if c['shot']==key for q in c['sourcePts']] for key in sorted({c['shot'] for c in cues if 'sourcePts' in c})}
 for name,pts in actual.items():
  assert pts==read(planpath(58))['gameShots'][name]['cuts'][0]['pts']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogSignals058.cs.txt'),pilotRunner=sha(P/'pilot058.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'signals058.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'058'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
