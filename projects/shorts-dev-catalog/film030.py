# Keep distinct camera views from the accepted pilot.
from cue030 import make, native, locked, verify, pose
from series import *
from lock030 import trial
import csv, score030
from PIL import Image
def inputs():
 path,timing=make()
 script,h=locked(30)
 gate=read(P/'trials/030-voice-gate.json')
 assert gate['plan']==h==timing['plan'] and gate['voice']==timing['voice']
 assert not gate['holds'] and gate['reviewed']==list(range(1,45))
 assert gate['samples']==verify(30,h)['samples']
 assert sha(path)==gate['timing'] and gate['audit']==timing['audit']
 blind=Q/'030'/('blind-'+timing['voice'][:20])
 assert sha(blind/'audit.json')==gate['audit']
 assert all(sha(blind/name)==sig for name,sig in read(blind/'audit.json')['files'].items())
 pilot=Q/'030'/trial()[0]['path']
 record=read(pilot)
 tr=read(P/'trials/030.json')
 assert sha(pilot)==tr['sha256'] and tr['proof']==pilot.name
 assert sha(Q/'030/pilot.json')==tr['pilotSha'] and read(Q/'030/pilot.json')['planSha']==h==tr['lockedPlan']
 assert [(l['id'],l['shot']) for l in script['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/030-crops.json')['lines']]
 score=W/timing['score']
 assert sha(score)==gate['scoreSha']==timing['scoreSha']
 rows=[json.loads(line) for line in score.read_text('utf8').splitlines()]
 assert len(rows)==timing['nativeImages'] and native.inputs('full',rows,native.file+'.txt')[0]['score']==timing['scoreSha']
 for c in timing['cues']:
  for v,(label,local,index) in enumerate(c.get('views',[])):
   row=rows[index]
   assert v==local and label==c['shot'] and c['id']==row['id']
   assert row['view'] in {'D1':(1,2),'D2':(3,10),'D3':(4,),'D4':(5,),'D5':(6,7,8),'D6':(9,)}[label]
   assert pose(c['id'],local,c['count'],c['edges'])==row
 pin=dict(plan=h,timing=sha(path),pilot=sha(pilot),voiceGate=sha(P/'trials/030-voice-gate.json'),runner=sha(Path(__file__)))
 return timing,rows,record,pin


def run():
 job,rows,trialDoc,meta=inputs()
 assert 69<len(rows)<10000
 folder,cfg=native.capture('full',rows)
 assert cfg['score']==job['scoreSha']
 for k in ['source','shader','assets','engine','model','driver','settings']:
  assert cfg[k]==trialDoc['inputs'][k]
 hashes=native.inspect_capture(folder,cfg,rows)
 assert sha(folder/'geometry.txt')==trialDoc['geometry']
 same=[]
 for j,pose in enumerate(score030.samples()):
  if pose not in rows:continue
  ix=rows.index(pose)
  assert hashes[f'{ix:05}.png']==trialDoc['frames'][f'{j:05}.png'],(ix,j)
  same.append(j)
 assert all(j in same for j,p in enumerate(score030.samples()) if p['t'] in (0,1)),same
 shown=sum(len(c.get('views',[])) for c in job['cues'])
 assert shown==job['engineFrames']
 proof=dict(inputs=meta,config=cfg,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,
            uniqueImages=len(set(hashes.values())),shown=shown,identicalPilots=same,visualReview=False,final=False)
 dest=Q/'030'/('capture-'+folder.name+'-'+meta['timing'][:12]+'.json')
 if not dest.exists():store(dest,proof)
 assert read(dest)==proof
 print(dest,sha(dest),len(hashes),shown,same)

if __name__=='__main__':run()
