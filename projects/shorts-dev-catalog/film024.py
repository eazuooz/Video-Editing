# Keep distinct camera views from the accepted pilot.
from cue024 import make, native, locked, verify
from series import *
from lock024 import verified
from PIL import Image
def inputs():
 path,timing=make()
 script,h=locked(24)
 gate=read(P/'trials/024-voice-gate.json')
 assert gate['plan']==h==timing['plan'] and gate['voice']==timing['voice']
 assert not gate['holds'] and gate['reviewed']==list(range(1,35))
 assert gate['samples']==verify(24,h)['samples']
 assert sha(path)==gate['timing'] and gate['audit']==timing['audit']
 blind=Q/'024'/('blind-'+timing['voice'][:20])
 assert sha(blind/'audit.json')==gate['audit']
 assert all(sha(blind/name)==sig for name,sig in read(blind/'audit.json')['files'].items())
 pilot,record=verified()
 tr=read(P/'trials/024.json')
 assert sha(pilot)==tr['sha256'] and tr['proof']==pilot.name
 assert sha(Q/'024/pilot.json')==tr['pilotSha'] and read(Q/'024/pilot.json')['planSha']==h==tr['lockedPlan']
 assert [(l['id'],l['shot']) for l in script['lines']]==[(l['id'],l['shot']) for l in read(native.draft)['lines']]
 score=W/timing['score']
 assert sha(score)==gate['scoreSha']==timing['scoreSha']
 rows=[list(map(float,line.split(','))) for line in score.read_text('utf8').splitlines()]
 assert len(rows)==timing['nativeImages'] and native.csv_bytes(rows)==score.read_bytes()
 for c in timing['cues']:
  for v,(label,j,*ids) in enumerate(c.get('views',[])):
   assert j==v and len(ids)==(2 if c['id']==21 else 1)
   assert label==('pair' if len(ids)==2 else c['shot'])
   for ix in ids:
    row=rows[ix];mode=int(row[0])
    assert mode in {'D1':(1,),'D2':(2,),'D3':(3,4),'D4':(4,),'D5':(5,6)}[c['shot']]
    if mode in (4,5):
     assert len(row)==11 and (row[10] in (-1,160) or row[10]==268 and row[5]==1)
    elif mode in (1,2):
     assert 0<=row[5]<=11 and 0<=row[6]<=1
 return timing,rows,record,dict(plan=h,timing=sha(path),pilot=record['inputs'],voiceGate=sha(P/'trials/024-voice-gate.json'),runner=sha(Path(__file__)))
def run():
 job,rows,trial,meta=inputs()
 assert len(rows)>len(native.shots()) and len(rows)<10000
 folder,cfg=native.capture(rows,'unity-film-024')
 assert cfg['settings']['.csv']==job['scoreSha']==sha(folder.with_suffix('.csv'))
 assert all(cfg[k]==trial['inputs'][k] for k in cfg if k!='settings')
 assert all(cfg['settings'][k]==trial['inputs']['settings'][k] for k in ['.map','.txt'])
 version,count,*tris=(folder/'done.txt').read_text('utf-8-sig').split()
 assert version==cfg['engine']['version'] and list(map(int,tris))==trial['triangles']
 assert int(count)==len(rows)==len(list(folder.glob('*.png')))
 hashes={};same=[]
 samples={tuple(row):n for n,row in enumerate(native.shots())}
 for ix,row in enumerate(rows):
  f=folder/f'{ix:04}.png'
  with Image.open(f)as im:
   assert im.size==(1080,1080) and im.format=='PNG'
   im.verify()
  hashes[f.name]=sha(f)
  if tuple(row) in samples:
   j=samples[tuple(row)]
   assert hashes[f.name]==trial['frames'][f'{j:04}.png'],(ix,j)
   same.append(j)
 assert {12,13,14,17,18,19,20,21}<=set(same),same
 shown=sum(len(c.get('views',[])) for c in job['cues'])
 assert shown==job['engineFrames']
 proof=dict(inputs=meta,config=cfg,folder=folder.as_posix(),trace=sha(folder.with_suffix('.csv')),hashes=hashes,
            uniqueImages=len(set(hashes.values())),shown=shown,identicalPilots=same,visualReview=False,final=False)
 dest=Q/'024'/('capture-'+folder.name+'-'+meta['timing'][:12]+'.json')
 if not dest.exists():store(dest,proof)
 assert read(dest)==proof
 print(dest,sha(dest),len(hashes),shown,same)
if __name__=='__main__':run()
