"""Compare the exported pose stream to the actual Unity trace, including the camera and route changes."""
from series import *
from itertools import combinations
from math import dist
import csv,numpy as np
def verify(engine,job):
 base=Path(engine['folder'])
 assert sha(base/'trace.csv')==engine['trace']
 score=W/job['score'];assert sha(score)==job['scoreSha']==engine['inputs']['score']
 with open(base/'trace.csv',encoding='utf-8-sig')as lines:
  states=list(csv.DictReader(lines))
 assert len(states)==job['engineFrames']
 summaries={};gap={};near=1e3;count=0
 with score.open(encoding='utf8')as lines:
  for n,(text,log)in enumerate(zip(lines,states,strict=True)):
   item=json.loads(text);people=item['actors'];i=item['cue']
   assert n==item['frame']==int(log['frame'])
   assert n==job['cues'][i-1]['unityStart']+int(log['local'])
   assert int(log['cue'])==i and len(people)==int(log['guests'])
   assert sum(p['far']for p in people)==int(log['low'])
   assert sum(not p['idle']for p in people)==int(log['walking'])
   assert int(log['queries'])==item['queries']
   check=summaries.setdefault(i,dict(samples=0,queries=0,moving=0,actors=len(people),
    span=[int(log['triangles'])]*2,start=[(p['x'],p['z'])for p in people[:5]],ends=[]))
   check['span']=[min(check['span'][0],int(log['triangles'])),max(check['span'][1],int(log['triangles']))]
   check['samples']+=1;check['queries']+=int(log['queries']);check['moving']+=int(log['walking'])
   check['ends']=[(p['x'],p['z'])for p in people[:5]]
   if item['mode']==1:
    assert len(people)==100
    if i in (3,4,5,6,12,13):
     # Eye to upper-torso sight line. A clearance test does not replace final visibility review.
     x,y,z,tx,ty,tz,_=item['cam'];v=np.array([tx-x,tz-z])
     offset=np.array([(p['x']-x,p['z']-z)for p in people[1:]])
     t=np.clip(offset@v/(v@v),0,1)
     reach=np.linalg.norm(offset-t[:,None]*v,axis=1)
     near=min(near,float(np.min(reach)))
   else:
    for p,q in combinations(people,2):gap[i]=min(gap.get(i,99),dist((p['x'],p['z']),(q['x'],q['z'])))
   count+=1
 assert count==len(states) and min(gap.values())>1.0
 for n,rec in summaries.items():
  assert rec['samples']==job['cues'][n-1]['count']
 assert summaries[8]['span']==[125322,359653] and summaries[12]['span'][0]>125322
 totals={}
 for i,want in [(6,6000),(9,1000),(10,1000)]:
  actual=[int(r['queries']) for r in states if int(r['cue'])==i]
  totals[i]=[sum(actual[j:j+60])for j in range(0,len(actual)-59,60)]
  assert totals[i] and set(totals[i])=={want}
  assert summaries[i]['moving']==summaries[i]['samples']*100
 def delta(c,k):return dist(summaries[c]['start'][k],summaries[c]['ends'][k])
 assert delta(17,1)>delta(17,2)>0
 assert summaries[16]['ends'][1][1]>summaries[16]['start'][1][1] and summaries[16]['ends'][2][1]<summaries[16]['start'][2][1]
 for i,want in [(21,2),(23,4)]:
  assert sum(x>0 for x,z in summaries[i]['ends'][1:])==want
 for i,path in [(26,4),(28,8)]:
  places=[[p['x'],p['z']] for line in score.open(encoding='utf8') if (obj:=json.loads(line))['cue']==i for p in obj['actors']]
  measured=np.sum(np.abs(np.diff(places,axis=0)))/1.42
  assert abs(measured-path)<.001,(measured,path)
 return dict(source=sha(Path(__file__)),score=job['scoreSha'],trace=engine['trace'],samples=count,
   totals=totals,spacing=gap,minimumCameraLineClearance=near,measurements=summaries,countsOnly=True)
if __name__=='__main__':
 from edit018 import engine,timeline,qa
 out=qa/'measures.json';report=verify(engine,timeline)
 if out.exists():assert read(out)==json.loads(json.dumps(report))
 else:store(out,report)
 print(sha(out),report['totals'],report['minimumCameraLineClearance'])
