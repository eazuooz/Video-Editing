# Keep distinct camera views from the accepted pilot.
from cue029 import make, native, locked, verify
from series import *
from lock029 import trial
import csv, score029
from PIL import Image
def inputs():
 path,timing=make()
 script,h=locked(29)
 gate=read(P/'trials/029-voice-gate.json')
 assert gate['plan']==h==timing['plan'] and gate['voice']==timing['voice']
 assert not gate['holds'] and gate['reviewed']==list(range(1,33))
 assert gate['samples']==verify(29,h)['samples']
 assert sha(path)==gate['timing'] and gate['audit']==timing['audit']
 blind=Q/'029'/('blind-'+timing['voice'][:20])
 assert sha(blind/'audit.json')==gate['audit']
 assert all(sha(blind/name)==sig for name,sig in read(blind/'audit.json')['files'].items())
 pilot=Q/'029'/trial()[0]['path']
 record=read(pilot)
 tr=read(P/'trials/029.json')
 assert sha(pilot)==tr['sha256'] and tr['proof']==pilot.name
 assert sha(Q/'029/pilot.json')==tr['pilotSha'] and read(Q/'029/pilot.json')['planSha']==h==tr['lockedPlan']
 assert [(l['id'],l['shot']) for l in script['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/029-crops.json')['lines']]
 score=W/timing['score']
 assert sha(score)==gate['scoreSha']==timing['scoreSha']
 rows=[json.loads(line) for line in score.read_text('utf8').splitlines()]
 assert len(rows)==timing['nativeImages'] and native.inputs('full',rows,native.file+'.txt')[0]['score']==timing['scoreSha']
 for c in timing['cues']:
  for v,(label,local,index) in enumerate(c.get('views',[])):
   row=rows[index]
   assert v==local and label==c['shot'] and c['id']==row['id']
   assert row['view'] in {'D1':(0,1),'D2':(2,),'D3':(2,),'D4':(3,4)}[label]
   assert score029.shot(row['id'],row['t'])==row
 pin=dict(plan=h,timing=sha(path),pilot=sha(pilot),voiceGate=sha(P/'trials/029-voice-gate.json'),runner=sha(Path(__file__)))
 return timing,rows,record,pin


def run():
 job,rows,trialDoc,meta=inputs()
 assert 69<len(rows)<10000
 folder,cfg=native.capture('full',rows)
 assert cfg['score']==job['scoreSha']
 for k in ['source','alpha','texture','shader','assets','engine','model','driver','settings']:
  assert cfg[k]==trialDoc['inputs'][k]
 hashes=native.inspect_capture(folder,cfg,rows)
 assert sha(folder/'geometry.txt')==trialDoc['geometry']
 same=[]
 for j,pose in enumerate(score029.samples()):
  if pose not in rows:continue
  ix=rows.index(pose)
  assert hashes[f'{ix:05}.png']==trialDoc['frames'][f'{j:05}.png'],(ix,j)
  same.append(j)
 assert all(j in same for j,p in enumerate(score029.samples()) if p['t'] in (0,1)),same
 shown=sum(len(c.get('views',[])) for c in job['cues'])
 assert shown==job['engineFrames']
 proof=dict(inputs=meta,config=cfg,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,
            uniqueImages=len(set(hashes.values())),shown=shown,identicalPilots=same,visualReview=False,final=False)
 dest=Q/'029'/('capture-'+folder.name+'-'+meta['timing'][:12]+'.json')
 if not dest.exists():store(dest,proof)
 assert read(dest)==proof
 print(dest,sha(dest),len(hashes),shown,same)

if __name__=='__main__':run()
