# Keep distinct camera views from the accepted pilot.
from cue083 import make, native, locked, verify, pose
from series import *
from lock083 import trial

from PIL import Image
def inputs():
 path,timing=make()
 script,h=locked(83)
 gate=read(P/'trials/083-voice-gate.json')
 assert gate['plan']==h==timing['plan'] and gate['voice']==timing['voice']
 assert not gate['holds'] and gate['reviewed']==list(range(1,72))
 assert gate['samples']==verify(83,h)['samples']
 assert sha(path)==gate['timing'] and gate['audit']==timing['audit']
 blind=Q/'083'/('blind-'+timing['voice'][:20])
 assert sha(blind/'audit.json')==gate['audit']
 assert all(sha(blind/name)==sig for name,sig in read(blind/'audit.json')['files'].items())
 pilot=Q/'083'/trial()[0]['path']
 record=read(pilot)
 tr=read(P/'trials/083.json')
 assert sha(pilot)==tr['sha256'] and tr['proof']==pilot.name
 assert sha(Q/'083/pilot.json')==tr['pilotSha'] and read(Q/'083/pilot.json')['planSha']==h==tr['lockedPlan']
 assert [(l['id'],l['shot']) for l in script['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/083-pilot.json')['lines']]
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
 pin=dict(plan=h,timing=sha(path),pilot=sha(pilot),voiceGate=sha(P/'trials/083-voice-gate.json'),runner=sha(Path(__file__)))
 return timing,rows,record,pin


def run():
 job,rows,trialDoc,meta=inputs()
 from score083 import TICKS
 assert len(rows)==sum(t+1 for t in TICKS.values())
 assert {(q['id'],q['tick']) for q in rows}=={(i,j) for i,t in TICKS.items() for j in range(t+1)}
 # Verification of the completed shoot only.
 folder=W/'gems083-6bdabb13c3b6d8b8'
 assert (folder/'done.txt').is_file()
 assert sha(Q/'083'/(folder.name+'-record.json'))=='b1087e02ab4b955ed5dcd1c5e258ccc17e1292bcf9fdff6456f962fd42013986'
 cfg=native.inputs('full',rows,native.file+'.txt')[0]
 assert cfg==read(Q/'083'/(folder.name+'-attempt.json'))
 assert cfg['score']==job['scoreSha']
 for k in ['source','shader','assets','engine','model','route','motion','driver','settings']:
  assert cfg[k]==trialDoc['inputs'][k]
 result=native.validate(folder,cfg,rows)
 hashes={f'{i:05}.png':v for i,v in enumerate(result['frames'])}
 # Unity enumerated the two chest meshes in the opposite order. The rendered
 # mesh, pinned inputs, and every pilot picture must still agree exactly.
 first=Path(trialDoc['capture'])/'geometry.txt'
 last=folder/'geometry.txt'
 assert sha(first)==trialDoc['geometry']=='9c2394d593a9dcd904f819760585b18181aa6981c9a9e92be3fbbf68ba0b6bb6'
 assert sha(last)==result['geometry']=='f970ce6c04952cbf66f2ac7615a96ecbc5497fac9b4c2b497064621f1d8c206e'
 def parts(file):
  for name,meshes,vertices,faces in csv.reader(file.read_text('utf-8-sig').splitlines()):
   yield name,sorted(map(int,meshes.split('+'))),int(vertices),int(faces)
 import csv
 assert list(parts(first))==list(parts(last))
 assert result['stats']['centres']==sum(len(list(native.witnesses(row))) for row in rows)==17898
 assert result['stats']['maxError']<.01 and result['stats']['curveError']<=.00001
 assert result['stats']['gems']==2710
 same=[]
 for j,pose in enumerate(native.pilot_rows()):
  if pose not in rows:continue
  ix=rows.index(pose)
  assert hashes[f'{ix:05}.png']==trialDoc['frames'][f'{j:05}.png'],(ix,j)
  same.append(j)
 assert same==list(range(325))
 shown=sum(len(c.get('views',[])) for c in job['cues'])
 assert shown==job['engineFrames']
 proof=dict(inputs=meta,config=cfg,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,
            geometry=[sha(first),sha(last)],parts=list(map(list,parts(last))),uniqueImages=len(set(hashes.values())),shown=shown,identicalPilots=same,visualReview=False,final=False)
 dest=Q/'083'/('capture-'+folder.name+'-'+meta['timing'][:12]+'.json')
 if not dest.exists():store(dest,proof)
 assert read(dest)==proof
 print(dest,sha(dest),len(hashes),shown,len(same))

if __name__=='__main__':run()
