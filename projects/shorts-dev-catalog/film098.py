# Keep distinct camera views from the accepted pilot.
from cue098 import make, native, locked, verify, pose
from series import *
from lock098 import trial

from PIL import Image
def inputs():
 path,timing=make()
 script,h=locked(98)
 gate=read(P/'trials/098-voice-gate.json')
 assert gate['plan']==h==timing['plan'] and gate['voice']==timing['voice']
 assert not gate['holds'] and gate['reviewed']==list(range(1,70))
 assert gate['samples']==verify(98,h)['samples']
 assert sha(path)==gate['timing'] and gate['audit']==timing['audit']
 blind=Q/'098'/('blind-'+timing['voice'][:20])
 assert sha(blind/'audit.json')==gate['audit']
 assert all(sha(blind/name)==sig for name,sig in read(blind/'audit.json')['files'].items())
 pilot=Q/'098'/trial()[0]['path']
 record=read(pilot)
 tr=read(P/'trials/098.json')
 assert sha(pilot)==tr['sha256'] and tr['proof']==pilot.name
 assert sha(Q/'098/pilot.json')==tr['pilotSha'] and read(Q/'098/pilot.json')['planSha']==h==tr['lockedPlan']
 assert [(l['id'],l['shot']) for l in script['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/098-pilot.json')['lines']]
 score=W/timing['score']
 assert sha(score)==gate['scoreSha']==timing['scoreSha']
 rows=[json.loads(line) for line in score.read_text('utf8').splitlines()]
 assert len(rows)==timing['nativeImages'] and native.inputs('full',rows,native.file+'.txt')[0]['score']==timing['scoreSha']
 for c in timing['cues']:
  for v,(label,local,index) in enumerate(c.get('views',[])):
   row=rows[index]
   assert v==local and label==c['shot']
   assert row['view']==int(label[1:])
   assert pose(c['id'],local,c['count'],c['edges'])==row and c['clockFrames'][v]==row['tick']
 pin=dict(plan=h,timing=sha(path),pilot=sha(pilot),voiceGate=sha(P/'trials/098-voice-gate.json'),runner=sha(Path(__file__)))
 return timing,rows,record,pin


def run():
 job,rows,trialDoc,meta=inputs()
 from score098 import TICKS
 assert len(rows)==sum(t+1 for t in TICKS.values())
 assert {(q['id'],q['tick']) for q in rows}=={(i,j) for i,t in TICKS.items() for j in range(t+1)}
 folder,cfg=native.capture('full',rows)
 assert cfg['score']==job['scoreSha']
 for k in ['source','shader','assets','engine','model','route','motion','driver','settings','game']:
  assert cfg[k]==trialDoc['inputs'][k]
 logged=Q/'098'/(folder.name+'-record.json')
 result=native.validate(folder,cfg,rows)
 assert sha(logged) and read(logged)==result
 hashes={f'{i:05}.png':v for i,v in enumerate(result['frames'])}
 first=Path(trialDoc['capture'])/'geometry.txt'
 last=folder/'geometry.txt'
 assert sha(first)==trialDoc['geometry'] and sha(last)==result['geometry']
 assert sha(first)==sha(last)
 parts=[line.split() for line in last.read_text('utf-8-sig').strip().splitlines()]
 assert parts==[['Assets/ThirdParty/YamyamAssetLibrary/011-cartoon-city-massive-pack-characters-unity-godot-fbx/Characters', 'Full/Unity', 'FBX/Characters/Character_1_1_1.fbx', '2534', 'vertices', 'Idle_A', 'Walk_A', '1.03333', '0.00985'], ['0', '179', '256'], ['1', '296', '560'], ['2', '218', '356'], ['3', '196', '341']]
 assert result['stats']['checks']==6*len(rows)==22770
 assert result['stats']['worst']<.001 and abs(result['stats']['minMargin']-115.71428571428578)<1e-5
 assert result['stats']['minPanelSpread']>=read(P/'trials/098.json')['measurements']['stats']['minPanelSpread']
 same=[]
 for j,pose in enumerate(native.pilot_rows()):
  if pose not in rows:continue
  ix=rows.index(pose)
  assert hashes[f'{ix:05}.png']==trialDoc['frames'][f'{j:05}.png'],(ix,j)
  same.append(j)
 assert same==list(range(370))
 shown=sum(len(c.get('views',[])) for c in job['cues'])
 assert shown==job['engineFrames']
 proof=dict(inputs=meta,config=cfg,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,
            geometry=[sha(first),sha(last)],parts=parts,validatedRecord=sha(logged),uniqueImages=len(set(hashes.values())),shown=shown,identicalPilots=same,visualReview=False,final=False)
 dest=Q/'098'/('capture-'+folder.name+'-'+meta['timing'][:12]+'.json')
 if not dest.exists():store(dest,proof)
 assert read(dest)==proof
 print(dest,sha(dest),len(hashes),shown,len(same))

if __name__=='__main__':run()
