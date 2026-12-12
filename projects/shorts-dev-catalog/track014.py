"""Fix the moving blue lamp crop. Close on a fresh two-second view from the first room."""
from lamps014 import *
def center(j):
 if j<144:
  return 2*np.interp(j,[0,84,96,108,120,132,143],[516,516,534,568,651,771,882]),778
 x=2*np.interp(j,[144,156,168,180,192,204,216,228,240,252,264,276,288,300,312],[167,239,326,398,441,450,458,477,532,569,671,735,735,667,681])
 y=2*np.interp(j,[144,168,180,192,204,216,228,240,252,264,276,288,300,312],[363,369,381,410,413,416,435,450,462,470,452,360,271,255])
 if 171<=j<300:
  x=2*np.interp(j,[171,180,192,204,216,228,240,252,264,276,287,299],[262,302,345,357,369,388,435,471,538,590,635,666])
  y=2*np.interp(j,[171,204,216,228,240,252,264,276,287,299],[240,243,246,265,253,246,251,302,310,271])
 return x,y
def detail(rgb,j,last=False):
 im=plate(23 if last else 1).copy();d=ImageDraw.Draw(im);im.paste(rgb.resize((984,554),Image.Resampling.LANCZOS),(0,191))
 cx,cy=(1340,np.interp(j,[0,30,45,75,96,108,115,119],[505,505,591,750,846,924,980,988])) if last else center(j)
 cx=max(278,min(1642,round(cx)));cy=max(92,min(988,round(cy)))
 rect=(cx-278,cy-91,cx+278,cy+91)
 d.rectangle((round(rect[0]*984/1920),191+round(rect[1]*554/1080),round(rect[2]*984/1920),191+round(rect[3]*554/1080)),outline=gold,width=3)
 im.paste(rgb.crop(rect).resize((564,184),Image.Resampling.LANCZOS),(380,773))
 d.rectangle((380,773,944,957),outline=gold,width=3)
 d.rectangle((0,745,round(983*((436+j+1)/556 if last else (j+1)/324)),749),fill=gold)
 return im
def main():
 plan,h=locked(14);path,job=make()
 old=Q/'014'/'lamps014-2ffa82953360c2af.json';r=read(old)
 assert r['timing']==sha(path) and r['impl']==sha(P/'lamps014.py')
 assert job['frames']==5334
 key=hashlib.sha256((sha(old)+sha(Path(__file__))).encode()).hexdigest()[:16]
 folder=W/('track014-'+key);receipt=Q/'014'/(folder.name+'.json')
 if receipt.exists():
  assert all(sha(W/a['file'])==a['sha256'] for a in read(receipt)['frames']);return
 assert not folder.exists()
 game=plan['gameShots']['G1'];file=D/'game'/game['clip']/'game.mp4'
 assert sha(file)==game['sha256']
 revised=[];reused=0;thumbs=[]
 with reserve('game-detail-014'),av.open(str(file)) as v:
  s=v.streams.video[0];s.thread_count=2
  folder.mkdir()
  for item in r['frames']:
   z=dict(item);frame=z['frame']
   if z['id']==1 or frame>=5214:
    last=frame>=5214;j=frame-5214 if last else frame
    if j==0:
     first=403200 if last else z['sourcePts']
     v.seek(first,stream=s);frames=(f for f in v.decode(s) if f.pts>=first)
    f=next(frames);assert game['start']<=f.time<game['end']
    assert f.pts==(403200+round(j*1000/60) if last else z['sourcePts'])
    im=detail(f.to_image(),j,last)
    dst=folder/z['file'];im.save(dst,quality=97,subsampling=0)
    z.update(sourcePts=f.pts,file=dst.relative_to(W).as_posix(),sha256=sha(dst),sourceWindow='G1',change=None)
    if j%18==0 or j in (143,144,323,119):thumbs.append(im.crop((0,760,984,974)).resize((400,87)))
   else:
    f=Path(r['base'])/z['file'];assert sha(f)==z['sha256']
    z['file']=f.relative_to(W).as_posix();z['sourceWindow']=z['shot'];reused+=1
   revised.append(z)
  assert reused==736 and len({z['sourcePts'] for z in revised})==len(revised)==1180
  assert all(b['sourcePts']-a['sourcePts'] in (16,17) or b['frame'] in [3018,4778,5214] for a,b in zip(revised,revised[1:]))
  sheet=Image.new('RGB',(1200,87*((len(thumbs)+2)//3)))
  for i,im in enumerate(thumbs):sheet.paste(im,(400*(i%3),87*(i//3)))
  pic=receipt.with_suffix('.jpg');sheet.save(pic,quality=96)
  store(receipt,dict(plan=h,timing=sha(path),original=sha(old),impl=sha(Path(__file__)),base=W.as_posix(),frames=revised,reused=reused,sheetSha=sha(pic),edit='Frame 5214 returns to new G1 footage at 403.200 instead of following the player out into a black room. This PTS list supersedes the rough cut only for the final 120 frames. No audio or engine timing changes.'))
  print(receipt)
if __name__=='__main__':main()
