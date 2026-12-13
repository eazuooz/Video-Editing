"""Replace the clipped tooltip, point to the fixed outlet and retain the other gameplay frames."""
from rush022 import *
import copy
def mark(im,cue,frame,track):
 if cue==12:
  # The extraneous hover card begins at x891. Recenter the 842 px pane without resizing.
  pane=im.crop((42,82,884,984))
  im.paste(navy,(41,82,943,984))
  im.paste(pane,(71,82))
  return
 d=ImageDraw.Draw(im)
 a,b,confidence=track[str(frame)]
 assert confidence>.97 and b==739 and 771<=a<=823
 if cue==18:assert a==823
 x,y,r=(a,b,88) if cue==17 else (440,572,48)
 col=gold if cue==17 else mint
 for rad,width,color in ((r+4,15,navy),(r,7,col)):
  d.ellipse((x-rad,y-rad,x+rad,y+rad),outline=color,width=width)
 left=x-205;top=y-r-157
 d.rounded_rectangle((left-76,top-32,left+76,top+32),radius=12,fill=navy)
 d.text((left,top-4),'용광로' if cue==17 else '출구',font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',38),fill=col,anchor='mm')
 for w,c in [(15,navy),(7,col)]:
  d.line((left+38,top+26,x-r*.74,y-r*.74),fill=c,width=w)
def frames():
 p,timing=make();root=Q/'022'
 old=root/'rush022-26cbb7043ca8fcc2.json';assert sha(old)=='5231746a9237c6663460cb46566937a397ef1c0c523e0a722852a0593298e4c1'
 plan,h=locked(22);evidence=read(old)
 assert sha(P/'rush022.py')==evidence['impl'] and evidence['timing']==sha(p)
 assert sha(p)==read(P/'trials/022-voice-gate.json')['timing']
 src=read(root/read(P/'trials/022-framing.json')['receipt'])
 test=next(z for z in src['items']if z['shot']=='G2')
 cues=copy.deepcopy(timing['cues']);target=cues[11]
 assert target['id']==12 and target['shot']=='G2' and target['count']==152
 assert target['sourcePts'][0]==round(478.55*60+23)*256
 target['sourcePts']=[t-23*256 for t in target['sourcePts']]
 assert all(t in test['pts'] and 478550*15360<=1000*t<481700*15360 for t in target['sourcePts'])
 drift=root/'drift-f6ec6607fba60f13.json'
 assert sha(drift)=='476f2a7fae1643005547d0830bae9eb3d5f6b013cb111b735a5cf6e9a10808fe'
 tr=read(drift)
 assert tr['driver']==sha(P/'track022.py') and tr['source']==sha(old) and len(tr['tracked'])==515
 inputs=dict(motion=sha(drift),driver=sha(Path(__file__)),baseSha=sha(old),baseReceipt=old.name,timing=sha(p),changedSourcePts={'12':target['sourcePts']},arrows=[17,18],fuelPanel=dict(crop=[42,82,884,984],origin=[71,82]))
 key=hashlib.sha256(json.dumps(inputs,sort_keys=True).encode()).hexdigest()[:16]
 folder=W/('settle022-'+key);receipt=root/(folder.name+'.json')
 if receipt.is_file():
  v=read(receipt);assert v['cut']==inputs and all(sha(folder/x['file'])==x['sha256']for x in v['frames'])
  print(receipt);return
 assert not folder.exists()
 with reserve('select022'):
  folder.mkdir()
  changed={};sheet=Image.new('RGB',(4*305,6*330));dr=ImageDraw.Draw(sheet)
  for k in [12,17,18]:
   c=cues[k-1];g=plan['gameShots'][c['shot']];vf=D/'game'/g['clip']
   video=vf/read(vf/'evidence.json')['name'];assert sha(video)==g['sha256']
   prev=None;checks=[round((c['count']-1)*j/7) for j in range(8)]
   for i,src,idx,im in sequence(video,g,[c]):
    assert idx==k
    mark(im,k,i,tr['tracked']);f=folder/f'{i:06}.jpg';im.save(f,quality=97,subsampling=0)
    y=np.asarray(im.crop((41,82,943,984)).convert('L').resize((96,54)),dtype=np.float32)
    delta=None if prev is None else round(float(np.abs(y-prev).mean()),3);prev=y
    changed[i]=dict(shot=c['shot'],id=idx,frame=i,sourcePts=src,file=f.name,sha256=sha(f),change=delta)
    if i-c['start'] in checks:
     j=[12,17,18].index(k)*8+checks.index(i-c['start']);x=j%4*305;y=j//4*330
     sheet.paste(im.resize((305,305),Image.Resampling.LANCZOS),(x,y));dr.text((x+6,y+307),f'{i}   {src/15360:.4f}')
  rows=[]
  for v in evidence['frames']:
   if v['id'] in (12,17,18):
    rows.append(changed.pop(v['frame']));continue
   orig=Path(evidence['base'])/v['file'];assert sha(orig)==v['sha256']
   (folder/v['file']).hardlink_to(orig);rows.append(v)
  pts=[t for c in cues for t in c.get('sourcePts',[])]
  assert not changed and pts==sorted(set(pts))==[r['sourcePts']for r in rows] and len(rows)==1661
  assert all(sha(folder/r['file'])==r['sha256']for r in rows)
  sample=receipt.with_suffix('.jpg');sheet.save(sample,quality=97)
  record=dict(evidence,cut=inputs,base=folder.as_posix(),frames=rows,previews=[],sheetSha=sha(sample),decision=dict(evidence['decision'],originalSpeed=True,startAdjustmentFrames={'G2':-23}))
  store(receipt,record);print(receipt,sha(receipt))
if __name__=='__main__':frames()
