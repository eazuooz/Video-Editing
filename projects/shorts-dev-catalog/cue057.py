"""057. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot057 as native
import score057
marks={4: {'start': '밝고', 'end': '있죠?'}, 5: {'start': '밝을수록', 'end': '올려볼게요.'}, 6: {'start': '옆에서', 'end': '가시밭이에요.'}, 7: {'start': '바로', 'end': '무시하고'}, 8: {'start': '점마다', 'end': '뽑았거든요.'}, 11: {'start': '이웃끼리', 'end': '좋을까요?'}, 12: {'start': '우선', 'end': '그려요.'}, 13: {'start': '선이', 'end': '놓고'}, 14: {'start': '방향을', 'end': '정해요'}, 15: {'start': '한', 'end': '둬요.'}, 16: {'start': '옆', 'end': '하니까요.'}, 19: {'start': '그', 'end': '볼게요.'}, 20: {'start': '왼쪽', 'end': '그어요.'}, 21: {'start': '길이가', 'end': '보죠.'}, 22: {'start': '점까지', 'end': '갔나요?'}, 23: {'start': '한', 'end': '0'}, 24: {'start': '아래로', 'end': '세요.'}, 25: {'start': '이게', 'end': '내적이에요.'}, 26: {'start': '오른쪽', 'end': '재볼까요?'}, 27: {'start': '노란', 'end': '봐요.'}, 28: {'start': '그런데', 'end': '있어요'}, 29: {'start': '그래서', 'end': '0'}, 30: {'start': '나머지', 'end': '0'}, 31: {'start': '양수가', 'end': '하나네요.'}, 32: {'start': '이', 'end': '정할까요?'}, 33: {'start': '가운데선', 'end': '볼게요.'}, 34: {'start': '위쪽', 'end': '그대로예요.'}, 35: {'start': '아래쪽은', 'end': '돼요.'}, 36: {'start': '위아래도', 'end': '0'}, 37: {'start': '점이', 'end': '어떨까요?'}, 38: {'start': '다시', 'end': '써요.'}, 39: {'start': '가장자리에선', 'end': '바꿔요.'}, 40: {'start': '그냥', 'end': '될까요?'}, 41: {'start': '이', 'end': '볼게요'}, 42: {'start': '왼쪽', 'end': '둘이에요.'}, 43: {'start': '오른쪽은', 'end': '1이에요.'}, 44: {'start': '같은', 'end': '둘이죠'}, 45: {'start': '비율을', 'end': '남아요.'}, 46: {'start': '두', 'end': '나와요.'}, 49: {'start': '낮은', 'end': '칠해요.'}, 50: {'start': '모든', 'end': '구해봐요.'}, 51: {'start': '비슷한', 'end': '이루죠.'}, 52: {'start': '이게', 'end': '노이즈예요.'}, 55: {'start': '처음과', 'end': '올려요'}, 56: {'start': '두', 'end': '잘라볼게요.'}, 57: {'start': '물', 'end': '맞춰요'}, 58: {'start': '처음엔', 'end': '바뀌었어요.'}, 59: {'start': '이번엔', 'end': '번이에요.'}, 60: {'start': '이웃한', 'end': '쓰고'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(60000*take['start'])<=p<round(60000*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a==1001 for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=57):
 assert n==57
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/057-input.json'
 assert sha(framing)=='d824af4a8cc01931686a2d1dad5b21ec62341e91680d935dc09b8caad487096e'
 scan=Q/'057'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/057.json')['events']=='ed4ac053ad603b31eaedca9e7477167329055725deab300dab6cfe3b405ce413'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=sum(len(part['pts'])for part in take['cuts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,cap-sum(ticks))
   # The last grass crossing and the first visible water need time to read.
   assert len(group)==(3 if shot=='G1' else 2) and room>=6*len(group),(shot,room)
   if shot=='G1':
    a=round(room*.22);b=round(room*.29);gaps=[a,b,room-a-b]
   else:
    a=round(room*.51);gaps=[a,room-a]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   i=r['id']
   if not is_game:pad+=max(0,score057.span(i)[1]+late.get(i,0)-count)
   count+=pad
   lead=min(max(0,pad-5),{1:6,2:6,3:13,9:30,10:8,17:36,18:6,47:13,48:8,
                             53:24,54:8,61:11,62:6}.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/60000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==62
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
  if i in score057.CLOCK:
   start=c['edges']['start']
   assert start+score057.TICKS[i]<c['count'],(i,c['count'],start)
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
late={4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 11: 0, 12: 0, 13: 0, 14: 0, 15: 0, 16: 0, 19: 0, 20: 0, 21: 0, 22: 0, 23: 0, 24: 0, 25: 0, 26: 0, 27: 0, 28: 0, 29: 0, 30: 0, 31: 0, 32: 0, 33: 0, 34: 0, 35: 0, 36: 0, 37: 0, 38: 0, 39: 0, 40: 0, 41: 0, 42: 0, 43: 0, 44: 0, 45: 0, 46: 0, 49: 0, 50: 0, 51: 0, 52: 0, 55: 0, 56: 0, 57: 0, 58: 0, 59: 0, 60: 0}
def pause(i):
 return 20 if i in score057.ENDS else 13

def pose(i,v,total,edges):
 _,last=score057.span(i)
 start=edges['start']
 stop=start+last if i in score057.CLOCK else max(start+last,edges.get('end',total-pause(i)))
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score057.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score057.testposes())
 assert all(row['view'] in range(1,9) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,63))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==2047
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert all(b-a==1001 for a,b in zip(pts,pts[1:]))
  assert max(abs((v-pts[0])-j*1000) for j,v in enumerate(pts))<500
 actual={key:[q for c in cues if c['shot']==key for q in c['sourcePts']] for key in sorted({c['shot'] for c in cues if 'sourcePts' in c})}
 for name,pts in actual.items():
  assert pts==read(planpath(57))['gameShots'][name]['cuts'][0]['pts']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogCoast057.cs.txt'),pilotRunner=sha(P/'pilot057.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'slope057.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'057'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
