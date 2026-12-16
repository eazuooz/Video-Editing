"""Correct only the moving inset on the last five frames of G5."""
from isofollow097 import upper,plate
from rush097 import Image,ImageDraw,np,av,read,sha,P,Q,D,W,store,reserve
from pathlib import Path
import hashlib

CENTRES=[(1221,554),(1202,512),(1178,493),(1094,431),(977,362)]

def correction(index):
    assert 175<=index<=179
    x,y=CENTRES[index-175]
    return x-451,y-242,x+451,y+242

def panel(pic,n,shot,index):
    assert pic.size==(1920,1080)
    im=plate(n,shot).copy()
    view=upper.get(shot,(0,0,1920,1080))
    im.paste(pic.crop(view).resize((768,432),Image.Resampling.LANCZOS),(108,58))
    box=correction(index)
    draw=ImageDraw.Draw(im)
    x0,y0,x1,y1=view
    assert x0<=box[0]<box[2]<=x1 and y0<=box[1]<box[3]<=y1
    l,t,r,b=[round((v-pos)*scale) for v,pos,scale in zip(box,(x0,y0)*2,(768/(x1-x0),432/(y1-y0))*2,strict=True)]
    for x,s in ((l+108,1),(r+108,-1)):
        for y,u in ((t+58,1),(b+58,-1)):
            path=[(x+s*28,y),(x,y),(x,y+u*23)]
            draw.line(path,'#172a44',8)
            draw.line(path,'#ffe589',5)
    im.paste(pic.crop(box).resize((820,440),Image.Resampling.LANCZOS),(82,544))
    return im



def main():
 src=Q/'097/rush097-78d0460d44990d40.json'
 assert sha(src)=='54e15e8c18996e3b075226dd54c0e8271408a93eaee5a8c1852742a115596f72'
 doc=read(src)
 assert sha(P/'rush097.py')==doc['impl'] and sha(P/'isofollow097.py')==doc['decision']['detailSource']
 impl=sha(Path(__file__))
 out=W/('inset097-'+impl[:16])
 receipt=src.parent/(out.name+'.json')
 assert not receipt.exists() and not out.exists()
 trace=doc['frames']
 plan=read(P/'plans/097.json')
 assert sha(P/'plans/097.json')==doc['plan']
 assert len(trace)==1080 and all(sha(Path(doc['base'])/r['file'])==r['sha256'] for r in trace)
 check=src.parent/'contact-d9be67bacaa97bc9/frames.json'
 assert sha(check)=='e8fa69c53f22622a929c3add249dfa26827666890d4755c9980bafcea18dbf5e'
 raw=read(check)['shots']['G5']
 video=D/'game'/plan['clip']/'game.mp4'
 assert sha(video)==plan['gameShots']['G5']['sha256']
 with reserve('inset097'),av.open(str(video)) as movie:
  st,=movie.streams
  st.thread_count=2
  movie.seek(raw['pts'][174],stream=st,backward=True)
  stream=movie.decode(st)
  out.mkdir()
  def measure(im):
   return np.asarray(im.crop((41,82,943,984)).convert('L').resize((96,54)),dtype=np.float32)
  root=W
  for row in trace:
   row['file']=str(Path(doc['base']).name)+'/'+row['file']
  for index in range(174,180):
   pts=raw['pts'][index]
   row=trace[720+index]
   frame=next(f for f in stream if f.pts>=pts)
   assert frame.pts==row['sourcePts']==pts and row['shot']=='G5' and row['frame']==4966+index
   pic=frame.to_image()
   assert hashlib.sha256(pic.tobytes()).hexdigest()==raw['fullFrameHashes'][index]
   if index==174:
    from isofollow097 import panel as prior
    last=measure(prior(pic,97,'G5',index))
    continue
   im=panel(pic,97,'G5',index)
   y=measure(im)
   delta=round(float(np.abs(y-last).mean()),3)
   last=y
   f=out/Path(row['file']).name
   im.save(f,quality=97,subsampling=0)
   row.update(file=f.relative_to(root).as_posix(),sha256=sha(f),change=delta,box=list(correction(index)))
  keep={r['frame'] for r in doc['previews']}|set(range(5140,5146))
  sample=[r for r in trace if r['frame'] in keep]
  original=read(src)['frames']
  assert [r['frame']for r,x in zip(trace,original,strict=True) if r['sha256']!=x['sha256']]==list(range(5141,5146))
  assert [r['sourcePts'] for r in original]==[r['sourcePts'] for r in trace]
  assert all(sha(root/r['file'])==r['sha256'] for r in trace)
  sheet=Image.new('RGB',(4*304,326*((len(sample)+3)//4)))
  d=ImageDraw.Draw(sheet)
  for j,c in enumerate(sample):
   x,y=j%4*304,j//4*326
   with Image.open(root/c['file']) as im:sheet.paste(im.resize((304,304),Image.Resampling.LANCZOS),(x,y))
   d.text((x+6,y+306),str(c['id'])+'   '+str(c['frame'])+'   src '+str(c['sourcePts']))
  p=receipt.with_suffix('.jpg');sheet.save(p,quality=96)

  doc.update(base=root.as_posix(),sheetSha=sha(p),previews=sample,prior=sha(src))
  doc['decision'].update(insetSource=impl,insetFrames=list(range(5141,5146)),insetCentres=CENTRES)
  store(receipt,doc)
  print(receipt,sha(receipt),len(sample))
if __name__=='__main__':main()
