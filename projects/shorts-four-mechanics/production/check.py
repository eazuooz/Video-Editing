from master import *
import av
from fractions import Fraction
def audio(file):
 digest=hashlib.sha256();samples=0
 with av.open(str(file)) as f:
  st=f.streams.audio[0];assert st.rate==48000 and st.channels==2
  end=None
  for p in f.demux(st):
   if p.pts is None:continue
   if end is not None:assert end==p.pts
   end=p.pts+p.duration;digest.update(bytes(p))
   for a in p.decode():
    samples+=a.samples
    assert np.isfinite(a.to_ndarray()).all()
  return dict(sha256=digest.hexdigest(),samples=samples,duration=float(end*st.time_base))
def verify(k):
 ep=read(H/f'timeline-{k}.json');n=ep['frames'];d=O/k;report={}
 a=audio(A/f'{k}.m4a')
 assert abs(a['samples']-n*800)<=1024
 assert abs(a['duration']-n/60)<=.001
 for lang in ['ko','en']:
  assert (d/(lang+'.srt')).read_text('utf8')==''.join(f"{i+1}\n{stamp(c['start'])} --> {stamp(c['start']+c['count'])}\n{c[lang]}\n\n" for i,c in enumerate(ep['cues']))
 mid={c['start']+c['count']//2:i for i,c in enumerate(ep['cues'])}
 sheet=Image.new('RGB',(4*252,math.ceil(len(mid)/4)*448),'#243041')
 for kind in ['clean','captioned']:
  path=d/(kind+'.mp4');assert audio(path)==a
  low=1000.;black=0;bright=0;count=0;delta=[];before=None
  with av.open(str(path)) as f:
   st=f.streams.video[0];st.thread_count=3
   assert st.width==1080 and st.height==1920 and st.average_rate==60 and st.sample_aspect_ratio==1 and st.codec_context.name=='h264'
   for j,img in enumerate(f.decode(st)):
    assert img.pts*img.time_base==Fraction(j,60)
    y=np.frombuffer(img.planes[0],np.uint8,count=img.planes[0].line_size*1920).reshape(1920,-1)[:,:1080]
    area=y[396:1380:8,48:1032:8].astype(np.float32)
    assert max(y[396:1380:9,:38].max(),y[396:1380:9,-38:].max())<44
    low=min(low,float(area.std()));black+=int(area.std()<7);bright+=int(y[1480:1720:5,130:950:5].max()>200)
    if before is not None:delta.append(float(abs(area-before).mean()))
    before=area;count+=1
    if j in mid and kind=='captioned':
     i=mid[j];pic=img.to_image()
     sheet.paste(pic.resize((250,445),Image.Resampling.LANCZOS),((i%4)*252,(i//4)*448))
     if i=={'01':11,'02':3,'03':9,'04':3}[k]:pic.resize((375,667),Image.Resampling.LANCZOS).save(Q/f'mobile-{k}.png')
   assert count==n and black==0 and bright==(n if kind=='captioned' else 0),(kind,count,n,black,bright)
  report[kind]=dict(frames=count,width=1080,height=1920,fps=60,audio=a,captionFrames=bright,lowContrastFrames=black,minimumPanelSd=low,meanFrameChange=float(np.mean(delta)),sha256=sha(path))
 sheet.save(Q/f'encoded-{k}.jpg',quality=92)
 save(H/f'qa-{k}.json',report)
 print('Verified',k,count,report['captioned']['sha256'],flush=True)
if __name__=='__main__':
 with reserve('decode-qa'):
  for k in sys.argv[1:] or episodes:verify(k)
