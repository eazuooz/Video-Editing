"""054. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot054 as native
import score054
marks={3: {'start': '등불'}, 4: {'start': '초록빛을', 'end': '노란색이'}, 5: {'start': '파란까지', 'end': '흰색이에요'}, 6: {'start': '점', 'end': '볼게요.'}, 7: {'start': '점을', 'end': '나누어요.'}, 8: {'start': '색마다', 'end': '100이에요.'}, 9: {'start': '벽을', 'end': '20이죠?'}, 10: {'start': '40을', 'end': '60이'}, 11: {'start': '초록엔', 'end': '더했어요'}, 12: {'start': '더하는', 'end': '가산'}, 16: {'start': '오른쪽'}, 17: {'start': '90인데', 'end': '더하면요.'}, 18: {'start': '130을', 'end': '100에서'}, 19: {'start': '벽과', 'end': '10밖에'}, 20: {'start': '반투명하게'}, 21: {'start': '절반,', 'end': '절반을'}, 22: {'start': '45에', 'end': '65에요.'}, 23: {'start': '불빛이', 'end': '어두워요.'}, 26: {'start': '벽의', 'end': '켜볼게요.'}, 27: {'start': '가장자리의', 'end': '둘러요.'}, 28: {'start': '그대로인데', 'end': '잘'}, 29: {'start': '그림자는', 'end': '겹칠까요?'}, 30: {'start': '청록색', 'end': '대볼게요'}, 31: {'start': '필터는', 'end': '막아요.'}, 32: {'start': '자홍', 'end': '막죠.'}, 33: {'start': '겹치면', 'end': '없어요.'}, 34: {'start': '세색을', 'end': '통과시켜요.'}, 35: {'start': '절반을', 'end': '45가'}, 36: {'start': '곱하면', 'end': '곱하기'}, 41: {'start': '그림자를'}, 42: {'start': '쪽은', 'end': '줄었죠'}, 43: {'start': '20에서', 'end': '줄어요.'}, 44: {'start': '반을', 'end': '덜'}, 45: {'start': '남은', 'end': '어떨까요?'}, 46: {'start': '100까지', 'end': '10이에요.'}, 47: {'start': '40', 'end': '94가'}, 48: {'start': '빈자리를', 'end': '스크린이라고'}, 49: {'start': '합성은', 'end': '비율을'}, 50: {'start': '보이고', 'end': '남아요.'}, 51: {'start': '가운데선', 'end': '65가'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(15360*take['start'])<=p<round(15360*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a==256 for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=54):
 assert n==54
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/054-input.json'
 assert sha(framing)=='28c911898cc94c5dde82ed5942aaa809b601fc4e26fcebd7bdea43260809156d'
 scan=Q/'054'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/054.json')['events']=='64fda7ba639bf57f58caa2727f8be603d20c2326a7fc09ad41e17f2c6ba2cd19'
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
   assert 2<=len(group)<=3 and room>=7*len(group),(shot,room)
   # Set the second line after the flash or occlusion. Let the first flowers appear under the question.
   if len(group)==2:
    head=min(room-7,max(7,{'G1':44,'G3':85,'G4':52,'G5':83,'G6':118}[shot]))
    gaps=[head,room-head]
   else:
    assert shot=='G2'
    gaps=[round(.22*room),round(.46*room)]
    gaps.append(room-sum(gaps))
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   i=r['id']
   if not is_game:pad+=max(0,score054.span(i)[1]+late.get(i,0)-count)
   count+=pad
   lead=min(max(0,pad-4),{1:8,2:11,13:10,14:6,15:21,24:52,25:10,37:16,38:14,39:14,40:18,52:108,53:10}.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==53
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
  if i in score054.CLOCK:
   start=c['edges']['start']
   assert start+score054.TICKS[i]<c['count'],(i,c['count'],start)
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
late={}
def pause(i):
 return 20 if i in score054.ENDS else 13

def pose(i,v,total,edges):
 _,last=score054.span(i)
 start=edges['start']
 stop=start+last if i in score054.CLOCK else max(start+last,edges.get('end',total-pause(i)))
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score054.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score054.testposes())
 assert all(row['view'] in range(1,12) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,54))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==2685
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
 for name,time in [("G1",92.5),("G2",239),("G3",405),("G4",175),("G5",80),("G6",626)]:
  assert time*15360 in actual[name]
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogLight054.cs.txt'),pilotRunner=sha(P/'pilot054.py'),shader=sha(native.editor/'DevSpatial.shader'),blend=sha(native.editor/'Light054.shader'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'054'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
