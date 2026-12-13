"""Survey independent game clips. Keep frame times, differences, samples and the earlier episode boundary."""
from series import *
import av,numpy as np
from PIL import Image,ImageDraw
from fractions import Fraction
# Seconds, step, initial view for locating changes and identifying the controls.
spans={22:[(68,96,1,(692,267,546)),(174,200,1,(705,267,550)),(446,576,1,(700,270,540))],
       23:[(60,308,2,(490,108,900))]}
def inspect(n):
 base=Q/f'{n:03}'
 draft=P/f'plans/{n:03}.json';plan=read(draft)
 notes=P/f'trials/{n:03}-input.json';e=read(notes);game=plan['clip'];g=D/'game'/game
 meta=g/'evidence.json';m=read(meta);src=g/m['name']
 ref=base/'reference-survey.json'
 assert sha(draft)==e['draft'] and src.resolve().is_relative_to(g.resolve())
 assert sha(src)==m['sha256'] and m['id']==game and 'Creative Commons Attribution' in m['license'] and not m['publicUseConfirmed']
 assert e['media']==read(ref)[e['source']]['source']==sha(refs/source(e['source'])['local'])
 if n==22:
  assert sha(meta)=='ea6076f4f46b19eefde718cf8104868aa56b1031541fa984d94534d26bb9c016'
  assert m['url']==e['gameLead'] and sha(Q/'leads/022'/f'{game}.json')==e['leadSha']
  assert sha(base/'survey-SozuVdkxdE8-e2146a719b30.json')=='c69377a424e817fe140fe855786a9eabc2225744cdb04c8c0d683a46dcdcab87'
 else:
  prior=P/'plans/019.json';v=e['game']
  assert sha(prior)==v['priorEpisode']==read(P/'delivery/019.json')['planSha']
  assert sha(meta)==v['evidence'] and v['sha256']==m['sha256']
  assert max(k['end'] for k in read(prior)['gameShots'].values())==v['startAfterSeconds']<min(a for a,*_ in spans[n])
 header=dict(n=n,script=sha(draft),input=sha(notes),source=sha(src),metadata=sha(meta),referenceSurvey=sha(ref),driver=sha(Path(__file__)))
 fp=hashlib.sha256(json.dumps(header,sort_keys=True).encode()).hexdigest()[:16]
 path=base/f'footage-{fp}.json'
 if path.exists():
  doc=read(path);assert doc['header']==header and all(sha(base/f)==v for f,v in doc['sheets'].items())
  print(path,sha(path));return
 with reserve(f'game-scan-{n}'):
  assert not path.exists()
  sheets={};windows=[]
  with av.open(str(src))as f:
   s=f.streams.video[0];s.thread_count=2
   assert (s.width,s.height)==(1920,1080) and not f.streams.audio
   for start,end,step,crop in spans[n]:
    f.seek(int(start/s.time_base),stream=s)
    frames=[];diff=[];sample=[];prev=None;page=None
    x,y,w=crop
    for frm in f.decode(s):
     sec=frm.pts*s.time_base
     if sec<start:continue
     if sec>=end:break
     frames.append(frm.pts)
     gray=frm.reformat(192,108,'gray').to_ndarray().astype(np.int16)
     if prev is not None:diff.append(round(float(np.abs(prev-gray).mean()),3))
     prev=gray
     j=len(sample)
     if sec<start+j*step:continue
     sample.append(len(frames)-1)
     if j%36==0:
      dst=base/f'footage-{fp}-{start}-{j//36}.jpg';assert not dst.exists()
      page=Image.new('RGB',(6*214,((min(36,(end-start)//step-j)+5)//6)*233))
     xx=j%6*214;yy=j%36//6*233
     page.paste(frm.to_image().crop((x,y,x+w,y+w)).resize((212,212),Image.Resampling.LANCZOS),(xx,yy))
     ImageDraw.Draw(page).text((xx+2,yy+213),f'{float(sec):.4f}s    #{len(frames)-1}')
     if j%36==35 or start+(j+1)*step>=end:
      page.save(dst,quality=95);sheets[dst.name]=sha(dst)
    assert len(sample)==(end-start)//step and len(frames)==len(diff)+1
    gaps=[(i+1,float((b-a)*s.time_base)) for i,(a,b)in enumerate(zip(frames,frames[1:])) if abs(float((b-a)*s.time_base)-1/60)>.001]
    assert frames==sorted(set(frames)) and 0<=frames[0]*s.time_base-start<Fraction(1,30)
    assert 0<end-frames[-1]*s.time_base<=Fraction(1,30)
    if n==22:assert not gaps and len(frames)==(end-start)*60
    windows.append(dict(start=start,end=end,scale=str(s.time_base),pts=frames,diff=diff,samples=sample,gaps=gaps,crop=crop))
    print(n,start,len(frames),len(gaps),len(sample),flush=True)
  store(path,dict(header=header,windows=windows,sheets=sheets,localOnly=True,locked=False,releaseApproved=False))
  print(path,sha(path))
if __name__=='__main__':inspect(int(sys.argv[1]))
