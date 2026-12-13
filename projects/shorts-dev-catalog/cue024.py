"""024. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
from fractions import Fraction
import math
import world024 as native
marks={
 4:{'sea':'파란'},5:{'divide':'나눠도'},6:{'remove':'빼면'},7:{'add':'더했어요'},
 8:{'finer':'작은','again':'반복할수록','bay':'해안선이'},9:{'snow':'눈밭이라면'},
 10:{'buffer':'중간'},11:{'wet':'습도만'},12:{'left':'왼쪽엔','right':'오른쪽엔'},
 13:{'sand':'노란띠는','river':'파란'},
 18:{'first':'작은','again':'촘촘한'},19:{'near':'가까이','rough':'작은'},
 21:{'left':'왼쪽','flat':'평지와'},22:{'map':'지도에서','point':'점을'},
 23:{'open':'뚫어도'},24:{'roof':'천장과','floor':'바닥은'},26:{'value':'높이마다'},
 27:{'solid':'빨간','air':'파란'},28:{'down':'아래로','roof':'천장이고','again':'다시','floor':'바닥이에요.'},
 29:{'water':'왼쪽은','right':'오른쪽'},32:{'tip':'뾰족한'},33:{'roof':'천장과','floor':'바닥이'}
}
def packets(n=24):
 assert n==24
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 choice=read(P/'trials/024-framing.json');scan=Q/'024'/choice['receipt']
 assert sha(scan)==choice['sha256']
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/15360'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['header']['video']
   proposal=x['gameCandidates'][shot]
   orig=next(z for z in data['items'] if z['shot']==proposal['testShot'])
   lo,hi=proposal['rangeMs']
   assert [lo,hi]==[round(1000*take[k])for k in ('start','end')]
   assert orig['rangeMs']==[lo,hi] and take['ptsSha']==sha(scan)
   source=orig['pts']
   assert all(lo*15360<=pts*1000<hi*15360 for pts in source)
   cap=len(source)
   assert cap==proposal['frameCount'] and take['crop']==orig['square']
   assert all(b-a==256 for a,b in zip(source,source[1:]))
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)+(13 if shot=='G4' else 0)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)

   offset=round((cap-takeCount)*{'G1':.14,'G2':.2,'G3':.84,'G4':.94}[shot])
   source=source[offset:offset+takeCount]
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==34
 def pic(row):
  key=tuple(round(v,7) for v in row)
  if key not in lookup:
   lookup[key]=len(score)
   score.append(list(key))
  return lookup[key]
 def ease(t):
  t=max(0,min(1,t));return t*t*(3-2*t)
 def section(rel=1,angle=0,hollow=False,water=False,colour=False,point=-1):
  assert point in (-1,160,268)
  assert not water or hollow
  return [4 if i<=24 else 5,angle,4.5+angle/560,5.6,0,int(hollow),int(water),0,rel,int(colour),point]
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
   c['edges'][label]=round(60*a)
  if c['shot'].startswith('G'):continue
  c['views']=[]
  for v in range(c['count']):
   def after(label,length):return ease((v-c['edges'][label])/length)
   def between(first,second):
    a,b=(c['edges'][z] for z in (first,second))
    assert b>a
    return ease((v-a)/(b-a))
   def coast(phase,progress=1):
    return native.coast_view(phase,progress,(c['start']+v-result[2]['start'])/60)
   u=v/max(1,c['count']-1)
   if i in (3,4):r=coast(0)
   elif i==5:r=coast(int(v>=c['edges']['divide']))
   elif i==6:r=coast(2,after('remove',39))
   elif i==7:r=coast(3,after('add',33))
   elif i==8:r=coast(3+sum(v>=c['edges'][a] for a in ('finer','again','bay')))
   elif i==9:r=coast(7)
   elif i==10:r=coast(8,after('buffer',42))
   elif i==11:r=coast(9,after('wet',47))
   elif i==12:
    r=native.shots()[22].copy()
    r[6]=after('left',33)
    r[7]=v/60
   elif i==13:r=coast(11,.32*after('sand',12)+.68*after('river',40))
   elif i==16:r=section(angle=28)
   elif i==17:r=native.relief(0,0)
   elif i==18:r=native.relief(between('first','again'),after('again',42))
   elif i==19:
    zoom=between('near','rough')
    r=native.relief(1,1,14-5*zoom,5.6-3.6*zoom,4.6+2.5*zoom)
   elif i==20:
    zoom=1-ease(u*2)
    r=native.relief(1,1,14-5*zoom,5.6-3.6*zoom,4.6+2.5*zoom)
   elif i==21:
    # Same trees and angle, only the left profile changes.
    left=1-.82*between('left','flat')
    c['views'].append(['pair',v,pic(section(left,28)),pic(section(1,28))])
    continue
   elif i==22:r=section(angle=28*(1-between('map','point')),point=160 if v>=c['edges']['point'] else -1)
   elif i==23:r=section(hollow=v>=c['edges']['open'],point=160)
   elif i==24:r=section(hollow=True,point=160)
   elif i in (26,27):r=section(hollow=True,colour=i==27 or v>=c['edges']['value'],point=160)
   elif i==28:r=section(hollow=True,point=160)
   elif 29<=i<=31:
    dry=i==31 or (i==29 and v>=c['edges']['right'])
    r=section(hollow=True,water=i!=29 or v>=c['edges']['water'],point=268 if dry else 160)
   elif i==32:r=[6,0,3.05,2.5-.32*ease(u),-.55,0,0,0,0,0]
   elif i==33:r=section(hollow=True,point=160)
   else:raise AssertionError(i)
   c['views'].append([c['shot'],v,pic(r)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

def make():
 timing,rows=packets()
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,35))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert pts==sorted(set(pts)) and len(pts)==timing['gameFrames']
 assert all(len(c.get('views',c.get('sourcePts')))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 pair=cues[20]['views']
 assert pair[0][2]==pair[0][3] and rows[pair[-1][2]][8]==.18 and rows[pair[-1][3]][8]==1
 assert all(rows[a][1:8]==rows[b][1:8] for _,v,a,b in pair)
 assert rows[cues[21]['views'][-1][2]][10]==160
 data=native.csv_bytes(rows);key=native.digest(data)
 target=W/('score-'+key[:20]+'.csv')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),world=sha(P/'world024.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'024'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
