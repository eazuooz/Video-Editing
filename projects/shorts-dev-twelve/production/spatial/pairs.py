from prep import *
from notes3 import features
import re
from difflib import SequenceMatcher
def norm(s):return re.sub('[^가-힣a-z0-9]','',s.lower())
def seek(f,t,wide):
 st=f.streams.video[0]
 at=int(t/st.time_base);f.seek(at,stream=st)
 for frame in f.decode(st):
  if frame.time>=t-.00001:
   pic=frame.to_image()
   if wide:pic=pic.crop((48,396,1032,1380))
   pic.thumbnail((180,180),Image.Resampling.LANCZOS);return pic,frame.time
 raise ValueError(t)
def pairs(k):
 row=ref[k];source=refs/(row['code']+'.analysis.mp4')
 assert sha(source)==row['sourceSha']
 tl=read(Z/f'timeline-{k}.json');encoded=O/k/'captioned.mp4'
 assert sha(encoded)==read(Z/f'qa-{k}.json')['captioned']['sha256']
 feature,mm=features(k);a=read(V/f'review/ref-asr/asr/{k}.json')
 assert a['audio_sha256']==sha(V/f'review/ref-asr/chunks/{k}-scene.wav')
 m=Image.new('RGB',(3*337,math.ceil(len(mm)/3)*232),'#152344');d=ImageDraw.Draw(m)
 records=[]
 with av.open(str(source)) as f,av.open(str(encoded)) as g:
  for index,r in enumerate(mm):
   t=r['ref'];start=r['sec']
   ix=next(i for i,c in enumerate(tl['cues']) if round(c['start']/60,2)==start)
   cue=tl['cues'][ix]
   x,y=(index%3)*337,(index//3)*232
   img,rt=seek(f,t,False);pic,ot=seek(g,(cue['start']+cue['count']//2)/60,True)
   m.paste(img,(x+(150-img.width)//2,y));m.paste(pic,(x+150,y))
   txt(d,x+163,y+194,f"{k}  {rt:.1f}s  →  {ot:.1f}s",16,mint,maxw=319)
   txt(d,x+163,y+216,r['why'],15,gold,maxw=319)
   records.append(dict(**r,originalFrameSec=rt,reviewFrameSec=ot,cueIndex=ix,sourceWords=sum(1 for v in a['words'] if abs(v['timestamp'][0]-t)<2.01)))
 m.save(Q/f'paired-{k}.jpg',quality=93)
 return dict(anchors=records,original=sha(source),file=sha(encoded),sheet=sha(Q/f'paired-{k}.jpg'))
def compareAudio(k):
 raw=read(Q/f'mix-asr/asr/{k}.json')
 assert raw['audio_sha256']==sha(Q/f'mix-asr/chunks/{k}-scene.wav')
 tl=read(Z/f'timeline-{k}.json')
 x=norm(''.join(c['ko'] for c in tl['cues']));y=norm(raw['text'])
 check=SequenceMatcher(None,x,y,autojunk=False)
 diffs=[(x[a:b],y[u:v]) for op,a,b,u,v in check.get_opcodes() if op!='equal']
 print(k,round(check.ratio(),3),diffs[:15])
 return dict(ratio=check.ratio(),diff=diffs,audio=raw['audio_sha256'])
if __name__=='__main__':
 if sys.argv[1]=='audio':save(Z/'voice-comparison.json',{k:compareAudio(k) for k in book})
 else:
  with reserve('source-pairs'):
   parts={k:pairs(k) for k in sys.argv[2:] or book}
   save(Z/'paired.json',parts)
