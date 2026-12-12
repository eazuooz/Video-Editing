"""Replace the two scout flash cuts in the opening with uninterrupted views of the villagers."""
from rush021 import *
import copy
def frames():
 # Position and duration of every voice, engine cue and subtitle remain identical.
 p,timing=make();root=Q/'021'
 old=root/'rush021-fca5536ed9d87dcb.json';assert sha(old)=='cdc284c9eea5d5fd86dcad314da7760a68e23db7f0e5a040617e77c36e5b71c0'
 assert sha(P/'rush021.py')==read(old)['impl']
 evidence=read(old);assert evidence['timing']==sha(p)
 assert [(z['frame'],z['sourcePts']) for z in evidence['frames'] if z['shot']=='G1' and (z['change']or 0)>18]==[(i,838912+i*256)for i in [1,27,385,409]]
 plan,h=locked(21);g=plan['gameShots']['G1']
 src=read(root/read(P/'trials/021-framing.json')['receipt'])
 seen=next(x for x in src['items']if x['shot']=='G1a')
 assert g['crop']==seen['square']
 opening=copy.deepcopy(timing['cues'][:2])
 assert sum(c['count']for c in opening)==414
 for c in opening:
  c['sourcePts']=[t+256*(27 if j+c['start']<358 else 51) for j,t in enumerate(c['sourcePts'])]
  assert all(u in seen['pts'] and g['start']<=u/15360<g['end'] for u in c['sourcePts'])
 file=D/'game'/g['clip'];video=file/read(file/'evidence.json')['name'];assert sha(video)==g['sha256']
 # Keep rush receipt, sampling grid and poses intact. The new cut list is explicit in source ticks.
 inputs=dict(driver=sha(Path(__file__)),baseSha=sha(old),baseReceipt=old.name,timing=sha(p))
 key=hashlib.sha256(json.dumps(inputs,sort_keys=True).encode()).hexdigest()[:16]
 folder=W/('settle021-'+key);receipt=root/(folder.name+'.json')
 if receipt.is_file():
  assert read(receipt)['cut']==inputs
  print(receipt);return
 a,b=opening
 part=dict(b,count=144,sourcePts=b['sourcePts'][:144])
 end=dict(b,start=358,count=56,sourcePts=b['sourcePts'][144:])
 with reserve('select021'):
  folder.mkdir()
  rows=[];prev=None;sheet=Image.new('RGB',(4*305,6*330));dr=ImageDraw.Draw(sheet)
  checks=[0,1,10,27,54,78,104,125,150,180,213,214,230,255,280,310,330,350,357,358,375,390,408,413]
  for group in [[a,part],[end]]:
   for i,src,idx,im in sequence(video,g,group):
    f=folder/f'{i:06}.jpg';im.save(f,quality=97,subsampling=0)
    y=np.asarray(im.crop((41,82,943,984)).convert('L').resize((96,54)),dtype=np.float32)
    delta=None if prev is None else round(float(np.abs(y-prev).mean()),3)
    # Views 398..413 inspected at each tick. The same two villagers stay visible as the town hall shifts down.
    if delta is not None and delta>=18 and i!=358:
     assert 399<=i<=413,(i,delta)
     with Image.open(root/'inspect399.jpg') as ref:
      u=i-398;xx=u%4*223;yy=u//4*223
      diff=np.mean(np.abs(np.asarray(ref.crop((xx,yy,xx+223,yy+223)),dtype=np.float32)-np.asarray(im.resize((223,223)),dtype=np.float32)))
      assert diff<6,(i,diff)
    prev=y
    rows.append(dict(shot='G1',id=idx,frame=i,sourcePts=src,file=f.name,sha256=sha(f),change=delta))
    if i in checks:
     j=checks.index(i);x=j%4*305;y=j//4*330
     sheet.paste(im.resize((305,305),Image.Resampling.LANCZOS),(x,y))
     dr.text((x+6,y+307),str(i)+'   '+str(src/15360))
  assert [r['frame']for r in rows]==list(range(414))
  for v in evidence['frames'][414:]:
   assert v['shot']!='G1'
   orig=Path(evidence['base'])/v['file']
   assert sha(orig)==v['sha256']
   (folder/v['file']).hardlink_to(orig)
   rows.append(v)
  assert len(rows)==1619 and all(a['sourcePts']<b['sourcePts']for a,b in zip(rows,rows[1:]))
  assert all(sha(folder/r['file'])==r['sha256']for r in rows)
  sample=receipt.with_suffix('.jpg');sheet.save(sample,quality=97)
  v=dict(evidence,base=folder.as_posix(),frames=rows,cut=inputs,previews=[rows[i]for i in checks],sheetSha=sha(sample))
  v['decision'].update(openingTicks=[rows[0]['sourcePts'],rows[357]['sourcePts'],rows[358]['sourcePts'],rows[413]['sourcePts']],openingJoinFrame=358,skipSeconds=24/60,originalSpeed=True)
  store(receipt,v)
  print(receipt.name,sha(receipt),rows[358]['change'],v['decision']['openingTicks'])
if __name__=='__main__':frames()
