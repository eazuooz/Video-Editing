"""046. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot046 as native
import score046
marks={4: {'action': '바꿔볼게요.'}, 9: {'action': '아래'}, 11: {'action': '빼볼게요'}, 14: {'action': '옮겨'}, 25: {'action': '옮겼더니'}, 27: {'action': '밝게'}, 28: {'action': '어둡게'}, 34: {'action': '칸씩'}, 36: {'action': '조금씩'}, 37: {'action': '움직이는'}, 39: {'action': '어두운'}, 41: {'action': '밝은'}, 43: {'action': '밝은'}, 47: {'action': '4개만'}, 50: {'action': '중간색이'}, 54: {'action': '덜어냈더니'}, 5: {'end': '혹이'}, 19: {'start': '여우등은'}, 20: {'second': '3칸,', 'third': '2칸,', 'fourth': '1칸으로'}, 24: {'start': '옆을'}, 30: {'start': '한'}, 31: {'start': '시선은'}, 32: {'start': '서브'}, 53: {'start': '크기로'}, 7: {'start': '두'}, 15: {'short': '한', 'long': '세'}, 18: {'action': '맞추면'}, 29: {'action': '옮겨요'}, 48: {'eight': '8개,', 'twelve': '12개를'}}
def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 ref=limits['shots'][cut['window']]
 pts=cut['pts']
 assert cut['window']==name and cut['viewport']==ref['viewport']
 assert pts==ref['pts'] and all(z-a==256 for a,z in zip(pts,pts[1:]))
 assert 0<need<=len(pts),(name,need,len(pts))
 # Only cut within the reviewed 60 fps windows, without repeating the source.
 base={'G1':358.0,'G2':40.9-need/60,'G3':59.1-need/120,'G4':95.35}[name]
 pos=min(len(pts)-need,max(0,round((base*15360-pts[0])/256)))
 return pts[pos:pos+need]

def packets(n=46):
 assert n==46
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'046'/read(P/'trials/046-input.json')['sourceStudy']
 assert sha(scan)==read(P/'trials/046.json')['events']=='d976b90e06d595d925aa4454f0ca016caed58437a6f17573a23b8560f9aa9b31'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=len(take['cuts'][0]['pts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),{'G1':35,'G2':50,'G3':76,'G4':42}[shot]))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   lead=min(pad,{'G1':16,'G2':18,'G3':44,'G4':17}.get(shot,0))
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
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
def pause(i):
 # Leave a short beat for comparing the changed tile.
 if i in (5,12,18,22,26,32,37,40,43,46,51,55):return 23
 if i in (4,8,10,14,16,20,25,29,34,41,47,48,50,54):return 15
 return 8

breaks={4:10,9:10,11:10,14:10,18:10,25:10,27:10,28:10,29:10,34:16,36:16,37:16,
        39:9,41:9,43:9,47:9,48:14,50:16,54:10}
def pose(i,v,total,edges):
 a,b=score046.span(i)
 if not b:return score046.pose(i,0)
 start=edges.get('start',0)
 stop=edges.get('end',total-pause(i))
 assert stop-start>=b-a,(i,total,edges,a,b)
 knots=[(start,a)]
 if i==20:
  knots.extend([(edges['second'],10),(edges['third'],15),(edges['fourth'],19)])
 elif i==48:
  knots.extend([(edges['eight'],6),(edges['twelve'],14)])
 elif i==15:
  knots.extend([(edges['short'],10),(edges['long'],11)])
 elif 'action' in edges:
  knots.append((edges['action'],breaks[i]))
 knots.append((stop,b))
 for (l,x),(r,y) in zip(knots,knots[1:]):
  assert r-l>=max(1,y-x),(i,knots)
  if v<=r:
   return score046.pose(i,x+(y-x)*max(0,v-l)//(r-l))
 return score046.pose(i,b)

def make():
 timing,rows=packets()
 assert all(r in rows for r in score046.testposes())
 assert all(row['view'] in range(1,10) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,56))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames'] and all(len(list(g))==1 for _,g in groupby(pts))
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert all(b-a==256 for a,b in zip(pts,pts[1:]))
  assert max(abs((v-pts[0])*60-j*15360) for j,v in enumerate(pts))<=60
 actual={c['shot']:c['sourcePts'] for c in cues if c['shot'].startswith('G')}
 assert 5506560 in actual['G1'] and round(39.5*15360) in actual['G2']
 assert round(58.4*15360) in actual['G3'] and round(59.65*15360) in actual['G3']
 assert round(96.65*15360) in actual['G4']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogWeave046.cs.txt'),pilotRunner=sha(P/'pilot046.py'),shader=sha(native.editor/'DevSpatial.shader'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'046'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
