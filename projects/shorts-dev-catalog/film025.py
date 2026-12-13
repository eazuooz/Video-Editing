# Keep distinct camera views from the accepted pilot.
from cue025 import make, native, locked, verify
from series import *
from lock025 import trial
import csv, score025
from PIL import Image
def inputs():
 path,timing=make()
 script,h=locked(25)
 gate=read(P/'trials/025-voice-gate.json')
 assert gate['plan']==h==timing['plan'] and gate['voice']==timing['voice']
 assert not gate['holds'] and gate['reviewed']==list(range(1,28))
 assert gate['samples']==verify(25,h)['samples']
 assert sha(path)==gate['timing'] and gate['audit']==timing['audit']
 blind=Q/'025'/('blind-'+timing['voice'][:20])
 assert sha(blind/'audit.json')==gate['audit']
 assert all(sha(blind/name)==sig for name,sig in read(blind/'audit.json')['files'].items())
 pilot=Q/'025'/trial()[0]['path']
 record=read(pilot)
 tr=read(P/'trials/025.json')
 assert sha(pilot)==tr['sha256'] and tr['proof']==pilot.name
 assert sha(Q/'025/pilot.json')==tr['pilotSha'] and read(Q/'025/pilot.json')['planSha']==h==tr['lockedPlan']
 assert [(l['id'],l['shot']) for l in script['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/025-preflight.json')['lines']]
 score=W/timing['score']
 assert sha(score)==gate['scoreSha']==timing['scoreSha']
 rows=[json.loads(line) for line in score.read_text('utf8').splitlines()]
 assert len(rows)==timing['nativeImages'] and native.inputs('full',rows,native.file+'.txt')[0]['score']==timing['scoreSha']
 for c in timing['cues']:
  for v,(label,local,index) in enumerate(c.get('views',[])):
   row=rows[index]
   assert v==local and label==c['shot'] and c['id']==row['id']
   assert row['view'] in {'D1':(0,1),'D2':(0,1,2,3),'D3':(4,),'D4':(0,1,2,3),'D5':(5,6,7,8)}[label]
   assert 0<=row['sit']<=1 and 0<=row['heel']<=8
   assert row['view']!=8 or -38<=row['step']<=-32
   assert row['view']!=7 or -15<=row['step']<=15
 pin=dict(plan=h,timing=sha(path),pilot=sha(pilot),voiceGate=sha(P/'trials/025-voice-gate.json'),runner=sha(Path(__file__)))
 return timing,rows,record,pin


def validate(poses,trace):
 assert len(poses)==len(trace)
 for i,(p,r) in enumerate(zip(poses,trace)):
  assert int(r['frame'])==i and int(r['id'])==p['id'] and int(r['view'])==p['view']
  def close(key,value):assert abs(float(r[key])-value)<.002,(i,key,value,r[key])
  view=p['view']
  if view!=8:close('miss',0)
  if view<=4:
   close('sole',p['lift']-p['heel'])
   close('ankle',7+p['lift'])
   close('knee',49+p['lift']-p['shorten'])
   if view==2:close('hip',49+p['lift']-p['shorten'])
   if view==3 and p['phase']==1:
    close('handX',29)
    close('handY',108+p['lift']*(1-p['action'])-p['shorten'])
   if view==4 and p['phase']==1:
    close('handY',134+p['lift'])
    close('handX',0)
    close('otherY',float(r['palmY'])+p['lift']*1080/p['size'])
  if view in (6,7):
   close('sole',0)
   if p['toe']==1:close('forefoot',19)
  if view==8:
   if p['step']==-38:close('miss',1.63893)
   if p['step']==-32:close('miss',0);close('sole',0);close('forefoot',19)
  if view==5:assert float(r['sole'])>=-.001


def run():
 job,rows,trialDoc,meta=inputs()
 assert 34<len(rows)<10000
 folder,cfg=native.capture('full',rows)
 assert cfg['score']==job['scoreSha']==sha(folder.with_suffix('.jsonl'))
 for k in ['source','shader','atlas','engine','rig','driver','settings']:
  assert cfg[k]==trialDoc['inputs'][k]
 version,count,seat=(folder/'done.txt').read_text('utf-8-sig').split()
 assert version==cfg['engine']['version'] and abs(float(seat)-43.20544)<.001
 assert int(count)==len(rows)==len(list(folder.glob('*.png')))
 trace=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
 validate(rows,trace)
 hashes={};same=[]
 for ix,row in enumerate(rows):
  f=folder/f'{ix:05}.png'
  with Image.open(f)as im:
   assert im.size==(1080,1080) and im.format=='PNG'
   im.verify()
  hashes[f.name]=sha(f)
  for j,pose in enumerate(score025.samples()):
   if row==pose:
    assert hashes[f.name]==trialDoc['frames'][f'{j:05}.png'],(ix,j)
    same.append(j)
 assert {2,4,5,7,9,10,11,13,14,15,17,18,19,20,21,26,27,28,32,33}<=set(same),same
 shown=sum(len(c.get('views',[])) for c in job['cues'])
 assert shown==job['engineFrames']
 proof=dict(inputs=meta,config=cfg,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,
            uniqueImages=len(set(hashes.values())),shown=shown,identicalPilots=same,visualReview=False,final=False)
 dest=Q/'025'/('capture-'+folder.name+'-'+meta['timing'][:12]+'.json')
 if not dest.exists():store(dest,proof)
 assert read(dest)==proof
 print(dest,sha(dest),len(hashes),shown,same)

if __name__=='__main__':run()
