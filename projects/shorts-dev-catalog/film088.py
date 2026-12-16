# Keep distinct camera views from the accepted pilot.
from cue088 import make, native, locked, verify, pose
from series import *
from lock088 import trial

from PIL import Image
def inputs():
 path,timing=make()
 script,h=locked(88)
 gate=read(P/'trials/088-voice-gate.json')
 assert gate['plan']==h==timing['plan'] and gate['voice']==timing['voice']
 assert not gate['holds'] and gate['reviewed']==list(range(1,83))
 assert gate['samples']==verify(88,h)['samples']
 assert sha(path)==gate['timing'] and gate['audit']==timing['audit']
 blind=Q/'088'/('blind-'+timing['voice'][:20])
 assert sha(blind/'audit.json')==gate['audit']
 assert all(sha(blind/name)==sig for name,sig in read(blind/'audit.json')['files'].items())
 pilot=Q/'088'/trial()[0]['path']
 record=read(pilot)
 tr=read(P/'trials/088.json')
 assert sha(pilot)==tr['sha256'] and tr['proof']==pilot.name
 assert sha(Q/'088/pilot.json')==tr['pilotSha'] and read(Q/'088/pilot.json')['planSha']==h==tr['lockedPlan']
 assert [(l['id'],l['shot']) for l in script['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/088-pilot.json')['lines']]
 score=W/timing['score']
 assert sha(score)==gate['scoreSha']==timing['scoreSha']
 rows=[json.loads(line) for line in score.read_text('utf8').splitlines()]
 assert len(rows)==timing['nativeImages'] and native.inputs('full',rows,native.file+'.txt')[0]['score']==timing['scoreSha']
 for c in timing['cues']:
  for v,(label,local,index) in enumerate(c.get('views',[])):
   row=rows[index]
   assert v==local and label==c['shot']
   assert row['view']==int(label[1:])
   assert pose(c['id'],local,c['count'],c['edges'])==row and c['clockFrames'][v]==row['step']
 pin=dict(plan=h,timing=sha(path),pilot=sha(pilot),voiceGate=sha(P/'trials/088-voice-gate.json'),runner=sha(Path(__file__)))
 return timing,rows,record,pin


def run():
 job,rows,trialDoc,meta=inputs()
 from score088 import TICKS
 assert len(rows)==sum(t+1 for t in TICKS.values())
 assert {(q['id'],q['tick']) for q in rows}=={(i,j) for i,t in TICKS.items() for j in range(t+1)}
 folder,cfg=native.capture('full',rows)
 assert cfg['score']==job['scoreSha']
 for k in ['source','shader','assets','engine','model','route','motion','driver','settings']:
  assert cfg[k]==trialDoc['inputs'][k]
 logged=Q/'088'/(folder.name+'-record.json')
 if logged.exists():
  assert sha(logged)=='517593b83272590f21ca3e7d91a9a1dec4b0ba991e601d056ab9ff1abb397c9c'
  result=read(logged)
  assert result['config']==cfg and result['folder']==folder.name
  assert result['trace']==sha(folder/'trace.csv') and result['stats']['frames']==len(rows)
  assert len(result['frames'])==len(list(folder.glob('*.png')))==len(rows)
  for j,pin in enumerate(result['frames']):
   assert sha(folder/f'{j:05}.png')==pin
 else:
  result=native.validate(folder,cfg,rows)
 hashes={f'{i:05}.png':v for i,v in enumerate(result['frames'])}
 first=Path(trialDoc['capture'])/'geometry.txt'
 last=folder/'geometry.txt'
 assert sha(first)==trialDoc['geometry'] and sha(last)==result['geometry']
 assert sha(first)==sha(last)
 parts=[line.split() for line in last.read_text('utf-8-sig').strip().splitlines()]
 assert len(parts)==27 and parts[-1]==['leaf','196','200']
 assert [r[0]for r in parts[:10]]==read(P/'trials/088-props.json')['actor']['parts']
 assert result['stats']['centres']==24*len(rows)==65928
 assert result['stats']['feet']==4*len(rows)
 assert result['stats']['maxError']<.01 and result['stats']['ikError']<.0002
 assert result['stats']['aligned']>=84
 same=[]
 for j,pose in enumerate(native.pilot_rows()):
  if pose not in rows:continue
  ix=rows.index(pose)
  assert hashes[f'{ix:05}.png']==trialDoc['frames'][f'{j:05}.png'],(ix,j)
  same.append(j)
 assert same==list(range(380))
 shown=sum(len(c.get('views',[])) for c in job['cues'])
 assert shown==job['engineFrames']
 proof=dict(inputs=meta,config=cfg,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,
            geometry=[sha(first),sha(last)],parts=parts,validatedRecord=sha(logged),uniqueImages=len(set(hashes.values())),shown=shown,identicalPilots=same,visualReview=False,final=False)
 dest=Q/'088'/('capture-'+folder.name+'-'+meta['timing'][:12]+'.json')
 if not dest.exists():store(dest,proof)
 assert read(dest)==proof
 print(dest,sha(dest),len(hashes),shown,len(same))

if __name__=='__main__':run()
