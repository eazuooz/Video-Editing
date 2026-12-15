"""062. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot062 as native
import score062
marks={3: {'start': '화면', 'end': '자리에'}, 4: {'start': '우리', 'end': '세워볼게요.'}, 5: {'start': '위에서', 'end': '지도예요.'}, 6: {'start': '지도를', 'end': '밀어보죠.'}, 7: {'start': '차가', 'end': '보여요.'}, 8: {'start': '그런데', 'end': '어색한가요?'}, 9: {'start': '저', 'end': '길도'}, 10: {'start': '바로', 'end': '똑같아요'}, 11: {'start': '그럼', 'end': '될까요?'}, 12: {'start': '앞에', 'end': '좁아져요.'}, 15: {'start': '그림', 'end': '될까요?'}, 16: {'start': '먼저', 'end': '꺼낼게요'}, 17: {'start': '이런', 'end': '해요.'}, 18: {'start': '같은', 'end': '놓으면'}, 19: {'start': '긴', 'end': '있죠'}, 20: {'start': '이제', 'end': '찍어요'}, 21: {'start': '오른쪽으로', 'end': '칸.'}, 22: {'start': '두', 'end': '좌표예요.'}, 23: {'start': '모든', 'end': '반칸'}, 24: {'start': '위로도', 'end': '볼게요.'}, 25: {'start': '모양은', 'end': '따라오죠.'}, 26: {'start': '이번엔', 'end': '늘려요.'}, 27: {'start': '정사각형이', 'end': '됐죠?'}, 28: {'start': '중심을', 'end': '있고'}, 29: {'start': '윗변만', 'end': '있어요'}, 30: {'start': '이런', 'end': '해요.'}, 31: {'start': '그런데', 'end': '보세요.'}, 32: {'start': '나란하던', 'end': '나란하죠?'}, 35: {'start': '우리', 'end': '해볼게요.'}, 36: {'start': '한', 'end': '돌리면'}, 37: {'start': '우편차', 'end': '돌아가죠.'}, 38: {'start': '하지만', 'end': '번으로는'}, 39: {'start': '저렇게', 'end': '없어요.'}, 40: {'start': '그럼', 'end': '바꿀까요?'}, 41: {'start': '옛날', 'end': '보세요'}, 42: {'start': '빛나는', 'end': '훑고'}, 43: {'start': '바로', 'end': '내려가요.'}, 44: {'start': '슈퍼', 'end': '7은'}, 45: {'start': '배경', 'end': '있었어요.'}, 46: {'start': '줄마다', 'end': '해볼까요?'}, 47: {'start': '우편차', 'end': '볼게요.'}, 48: {'start': '지도', 'end': '채워요'}, 49: {'start': '그', 'end': '칸이에요'}, 50: {'start': '도로가', 'end': '차지해요.'}, 53: {'start': '위쪽', 'end': '읽어요.'}, 54: {'start': '이번엔', 'end': '가져와서'}, 55: {'start': '같은', 'end': '넣어볼게요.'}, 56: {'start': '도로는', 'end': '칸이에요.'}, 57: {'start': '12칸', 'end': '2칸이면'}, 58: {'start': '화면의', 'end': '차지해요.'}, 59: {'start': '아래쪽과', 'end': '1이죠.'}, 60: {'start': '빈', 'end': '채워보죠'}, 61: {'start': '위로', 'end': '읽으니까'}, 62: {'start': '같은', 'end': '모여보여요.'}, 63: {'start': '지도', 'end': '그대로예요'}, 64: {'start': '우편차가', 'end': '틀면'}, 65: {'start': '읽어오는', 'end': '돌려요.'}, 68: {'start': '그런데', 'end': '그리면'}, 69: {'start': '건물도', 'end': '누워버려요.'}, 70: {'start': 'F0', 'end': '풀었을까요?'}, 71: {'start': '초기', 'end': '두고'}, 72: {'start': '아래쪽은', 'end': '채웠어요.'}, 73: {'start': '건물을', 'end': '대신'}, 74: {'start': '도로를', 'end': '거예요.'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(15360*take['start'])<=p<round(15360*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a==256 for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=62):
 assert n==62
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/062-input.json'
 assert sha(framing)=='ba4782342783ca6e63f35bdf1b503bef26840a40c97a70e15df60abd8cecc0ff'
 scan=Q/'062'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/062.json')['events']=='1398c68813a55a8c2437675768ec6fcf8e194ab37b8d08f220088b7f94e6f396'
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
   switch={'G1':2.63,'G2':1.98,'G3':3.23,'G4':2.82,'G5':2.87,'G6':2.05}[shot]
   a=min(room-6,max(6,round(60*switch)-ticks[0]));gaps=[a,room-a]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   i=r['id']
   if not is_game:pad+=max(0,score062.span(i)[1]+late.get(i,0)-count)
   count+=pad
   leads={1:8,2:18,13:12,14:9,33:21,34:15,51:12,52:12,66:8,67:8,75:8,76:5}
   lead=min(max(0,pad-5),leads.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==76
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
  if i in score062.CLOCK:
   start=c['edges']['start']
   assert start+score062.TICKS[i]<c['count'],(i,c['count'],start)
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
late={3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: 0, 10: 0, 11: 0, 12: 0, 15: 0, 16: 0, 17: 0, 18: 0, 19: 0, 20: 0, 21: 0, 22: 0, 23: 0, 24: 0, 25: 0, 26: 0, 27: 0, 28: 0, 29: 0, 30: 0, 31: 0, 32: 0, 35: 0, 36: 0, 37: 0, 38: 0, 39: 0, 40: 0, 41: 0, 42: 0, 43: 0, 44: 0, 45: 0, 46: 0, 47: 0, 48: 0, 49: 0, 50: 0, 53: 0, 54: 0, 55: 0, 56: 0, 57: 0, 58: 0, 59: 0, 60: 0, 61: 0, 62: 0, 63: 0, 64: 0, 65: 0, 68: 0, 69: 0, 70: 0, 71: 0, 72: 0, 73: 0, 74: 0}
def pause(i):
 return 20 if i in score062.ENDS else 13

def pose(i,v,total,edges):
 _,last=score062.span(i)
 start=edges['start']
 stop=start+last if i in score062.CLOCK else max(start+last,edges.get('end',total-pause(i)))
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score062.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score062.testposes())
 assert all(row['view'] in range(1,11) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,77))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==2160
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
  assert pts==read(planpath(62))['gameShots'][name]['cuts'][0]['pts']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogRoute062.cs.txt'),pilotRunner=sha(P/'pilot062.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'delivery_map062.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'062'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
