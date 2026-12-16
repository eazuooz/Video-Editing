# Keep distinct camera views from the accepted pilot.
from cue078 import make, native, locked, verify, pose
from series import *
from lock078 import trial

from PIL import Image
def inputs():
 path,timing=make()
 script,h=locked(78)
 gate=read(P/'trials/078-voice-gate.json')
 assert gate['plan']==h==timing['plan'] and gate['voice']==timing['voice']
 assert not gate['holds'] and gate['reviewed']==list(range(1,85))
 assert gate['samples']==verify(78,h)['samples']
 assert sha(path)==gate['timing'] and gate['audit']==timing['audit']
 blind=Q/'078'/('blind-'+timing['voice'][:20])
 assert sha(blind/'audit.json')==gate['audit']
 assert all(sha(blind/name)==sig for name,sig in read(blind/'audit.json')['files'].items())
 pilot=Q/'078'/trial()[0]['path']
 record=read(pilot)
 tr=read(P/'trials/078.json')
 assert sha(pilot)==tr['sha256'] and tr['proof']==pilot.name
 assert sha(Q/'078/pilot.json')==tr['pilotSha'] and read(Q/'078/pilot.json')['planSha']==h==tr['lockedPlan']
 assert [(l['id'],l['shot']) for l in script['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/078-pilot.json')['lines']]
 score=W/timing['score']
 assert sha(score)==gate['scoreSha']==timing['scoreSha']
 rows=[json.loads(line) for line in score.read_text('utf8').splitlines()]
 assert len(rows)==timing['nativeImages'] and native.inputs('full',rows,native.file+'.txt')[0]['score']==timing['scoreSha']
 for c in timing['cues']:
  for v,(label,local,index) in enumerate(c.get('views',[])):
   row=rows[index]
   assert v==local and label==c['shot']
   assert row['view']==int(label[1:])
   assert pose(c['id'],local,c['count'],c['edges'])==row
 pin=dict(plan=h,timing=sha(path),pilot=sha(pilot),voiceGate=sha(P/'trials/078-voice-gate.json'),runner=sha(Path(__file__)))
 return timing,rows,record,pin


def run():
 job,rows,trialDoc,meta=inputs()
 assert len(rows)==3594
 folder,cfg=native.capture('full',rows)
 assert cfg['score']==job['scoreSha']
 for k in ['source','linearDepth','shader','assets','engine','model','route','motion','driver','settings']:
  assert cfg[k]==trialDoc['inputs'][k]
 result=native.validate(folder,cfg,rows)
 assert result['depth']['heights']==list(range(160,311))
 assert result['depth']['targetChecks']==302
 assert result['depth']==read(Q/'078'/'sight078-09166692a4d2e119-record.json')['depth']
 hashes={f'{i:05}.png':v for i,v in enumerate(result['frames'])}
 assert sha(folder/'geometry.txt')==trialDoc['geometry']
 same=[]
 for j,pose in enumerate(native.pilot_rows()):
  if pose not in rows:continue
  ix=rows.index(pose)
  assert hashes[f'{ix:05}.png']==trialDoc['frames'][f'{j:05}.png'],(ix,j)
  same.append(j)
 assert same==list(range(765))
 shown=sum(len(c.get('views',[])) for c in job['cues'])
 assert shown==job['engineFrames']
 proof=dict(inputs=meta,config=cfg,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,
            depth=result["depth"],uniqueImages=len(set(hashes.values())),shown=shown,identicalPilots=same,visualReview=False,final=False)
 dest=Q/'078'/('capture-'+folder.name+'-'+meta['timing'][:12]+'.json')
 if not dest.exists():store(dest,proof)
 assert read(dest)==proof
 print(dest,sha(dest),len(hashes),shown,len(same))

if __name__=='__main__':run()
