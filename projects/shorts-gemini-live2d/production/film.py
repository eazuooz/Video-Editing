"""Assemble the two vertical masters in a single native-timing pass."""
from edition import *
from PIL import Image,ImageDraw
import layers as ly
from layers import label,font,tile,ease
from functools import lru_cache
import av
T=read(H/'timeline.json')
gold='#edce83';mint='#79d4cb';white='#f5f5f5'
cuts=[
 (0,'misaka',4.76,(666,74,590),'마우스를 따라 고개가 움직여요'),
 (151,'misaka',17.02,(724,98,500),'표정 버튼을 누르면?'),
 (305,'gap',0,None,'원리 시연  ·  앞머리 아래를 보세요'),
 (969,'forge',6.43,(670,54,526),'Gemini로 분리한 그림  ·  Live2D Forge'),
 (1231,'stack',0,None,'레이어  ·  따로 움직이는 그림 조각'),
 (1574,'forge',19.39,(688,54,484),'눈만 깜빡이기'),
 (1660,'forge',24.20,(688,54,484),'고개만 끄덕이기'),
 (1744,'forge',35.83,(688,54,484),'입 모양만 바꾸기'),
 (1848,'forge',30.04,(670,54,526),'리깅  ·  분리한 그림에 움직임 연결'),
 (2103,'kumi',11.08,(451,6,690),'메시를 켜면 무엇이 보일까요?'),
 (2434,'kumi',20.12,(577,95,453),'메시  ·  그림이 붙어 있는 삼각형 그물'),
 (2759,'misaka',8.96,(665,74,605),'LangCore Studio  ·  표정 바꾸기'),
 (2979,'misaka',17.48,(665,74,605),'LangCore Studio  ·  표정 바꾸기'),
 (3137,'misaka',23.63,(721,99,505),'윙크는 그대로  ·  입 모양만 아 → 오'),
 (3300,'misaka',29.03,(721,99,505),'윙크는 그대로  ·  입 모양만 아 → 오')]
breaks=['캐릭터가',None,'움직였는데',None,'만들려면',None,'모델은','대상을','부분까지','입 모양을','규칙을','캐릭터에서',None,'그물의','머리카락의',None,'누르면,',None,'캐릭터로']
def shot(n):return next(row for row in reversed(cuts) if n>=row[0])
@lru_cache(None)
def caption(i):
 im=Image.new('RGB',(1080,240));d=ImageDraw.Draw(im)
 if i==0:return im
 r=T['cues'][i-1];k=r['ko'];b=breaks[i-1]
 lines=k.replace(b+' ',b+'\n',1).split('\n') if b else [k]
 assert ' '.join(lines)==k
 size=48
 while max(font(size,False).getlength(s) for s in lines)>800:size-=1
 assert size>=42
 w=math.ceil(max(font(size,False).getlength(s) for s in lines)/2)+23
 h=31*len(lines)+12
 d.rectangle((554-w,134-h,554+w,134+h),'#073c32')
 d.rectangle((540-w,120-h,540+w,120+h),'white','#161b18',3)
 for j,s in enumerate(lines):label(d,540,120+(2*j-len(lines)+1)*31,s,size,'#080b09',False)
 return im
def cue(n):return next((r['id'] for r in T['cues'] if r['start']<=n/60<r['end']),0)
@lru_cache(None)
def head(sub):
 im=Image.new('RGB',(1080,396));d=ImageDraw.Draw(im)
 for y,s,z,col in [(140,'그림 한 장이',77,white),(240,'어떻게 윙크할까?',77,gold),(348,sub,38,mint)]:
  assert label(d,540,y,s,z,col)<=930
 return im
@lru_cache(None)
def cat(p):
 row=next(q for q in read(R/'shared/assets/branding/cat-reactions-v1/provenance.json')['assets'] if q['pose']==p)
 assert sha(R/row['path'])==row['sha256']
 return Image.open(R/row['path']).convert('RGBA').resize((179,179),Image.Resampling.LANCZOS)
def stream(name,start):
 with av.open(str(C/(name+'-live.webm'))) as c:
  v=c.streams.video[0];v.thread_count=3
  assert (v.width,v.height)==(1920,1080)
  c.seek(int(max(start-.09,0)/v.time_base),stream=v,backward=True)
  decoder=c.decode(v);f=next(decoder)
  for j in range(1000):
   t=start+j/60
   while f.time<t-.0005:f=next(decoder)
   assert f.time-t<.15,(f.time,t)
   yield f.to_image(),f.time
def grid(im,t):
 d=ImageDraw.Draw(im)
 d.rounded_rectangle((50,713,934,944),26,fill='#121f30')
 a=ease((t-.68)/.72)*(1-ease((t-1.99)/.85))+ease((t-3.1)/.68)
 pts=[(114,759),(259,759),(404,759),(114,893),(round(252+77*a),round(831-33*a)),(404,893)]
 for j in [(0,1,4),(0,3,4),(1,2,4),(4,2,5),(3,4,5)]:
  ps=[pts[i] for i in j];d.line(ps+[ps[0]],mint,5)
 for i,(x,y) in enumerate(pts):
  r=14 if i==4 else 8;d.ellipse((x-r,y-r,x+r,y+r),gold if i==4 else mint)
 label(d,676,793,'꼭짓점을 옮기면',38,gold)
 label(d,676,861,'그림도 따라 변해요',38,white)
def render_frame(n,code,img):
 a,name,at,crop,sub=code
 t=(n-a)/60
 if crop:
  x,y,z=crop
  panel=img.crop((x,y,x+z,y+z)).resize((984,984),Image.Resampling.BICUBIC)
  if a in (2759,2979):
   # Recompose the original active control at readable scale, retaining its true state.
   left=img.crop((141,116,269,200)).resize((320,210),Image.Resampling.LANCZOS)
   d=ImageDraw.Draw(panel);d.rounded_rectangle((27,702,363,928),18,fill='#222e49')
   panel.paste(left,(35,710))
  if a==2434:grid(panel,t)
  if a==2103 and t>3.14:sub='그림에 겹쳐 보이는 작은 삼각형들'
 else:panel=ly.draw(t,name=='stack')
 if 305<=n<969:
  amount=ease((t-1.88)/1.29)*(1-ease((t-4.02)/.8)) if t<5.41 else ease((t-8.48)/1.21)
  if amount>0:
   r=round(32*amount)
   if r:panel=panel.crop((r,r,984-r,984-r)).resize((984,984),Image.Resampling.BICUBIC)
 if 12<=n<144 or 1950<=n<2092 or 3351<=n<3488:
  p,b,e=('puzzled',12,144) if n<144 else ('realize',1950,2092) if n<2092 else ('relief',3351,3488)
  opacity=min(ease((n-b)/10),ease((e-n)/10));cc=cat(p)
  if opacity<1:
   cc=cc.copy();cc.putalpha(cc.getchannel('A').point(lambda v:round(opacity*v)))
  tile(panel,cc,777,805+24*(1-opacity))
 im=Image.new('RGB',(1080,2160));im.paste(head(sub));im.paste(panel,(48,396))
 im.paste(caption(cue(n)),(0,1920))
 return im
def one(n):
 code=shot(n);a,name,at,crop,_=code
 img=next(stream(name,at+(n-a)/60))[0] if crop else None
 im=render_frame(n,code,img)
 im.paste(im.crop((0,1920,1080,2160)),(0,1480))
 return im.crop((0,0,1080,1920))
def preview():
 sheet=Image.new('RGB',(4*300,4*534),'#333')
 for j,n in enumerate([81,252,315,509,898,1055,1358,1691,2004,2183,2367,2515,2955,3071,3243,3427]):
  sheet.paste(one(n).resize((298,530),Image.Resampling.LANCZOS),(j%4*300,j//4*534))
 sheet.save(Q/'pilot.jpg',quality=92)
def movie():
 assert sha(A/'sound.m4a')==read(Q/'levels.json')['aac']
 assert Path(tempfile.gettempdir()).resolve()==(B/'temp').resolve()
 names=['clean','captioned']
 targets=[O/f'{P.name}.{s}.mp4' for s in names]
 assert not any(p.exists() for p in targets)
 filters=('[0:v]scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,split=2[all][sub];'
  '[all]crop=1080:1920:0:0,split=2[clean][base];[sub]crop=1080:240:0:1920[box];'
  '[base][box]overlay=x=0:y=1480[captioned]')
 opts=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-y','-filter_complex_threads','3',
       '-f','rawvideo','-pix_fmt','rgb24','-s','1080x2160','-framerate','60','-i','pipe:0','-i',str(A/'sound.m4a'),'-filter_complex',filters]
 for s in names:
  opts+=['-map','['+s+']','-map','1:a:0','-c:v','libx264','-threads','4','-crf','16','-preset','veryfast','-g','120','-bf','0','-pix_fmt','yuv420p',
   '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-video_track_timescale','60000','-movflags','+faststart',str(W/(s+'.mp4'))]
 pts=[]
 with subprocess.Popen(opts,stdin=subprocess.PIPE) as proc:
  try:
   for idx,code in enumerate(cuts):
    a,name,at,crop,_=code
    stop=cuts[idx+1][0] if idx+1<len(cuts) else T['frames']
    reader=stream(name,at) if crop else None
    print('frame',a,name,flush=True)
    for n in range(a,stop):
     img,ts=next(reader) if reader else (None,None)
     pts.append(ts)
     proc.stdin.write(render_frame(n,code,img).tobytes())
    if reader:reader.close()
  finally:proc.stdin.close()
  assert proc.wait()==0
 assert len(pts)==T['frames']
 save(Q/'decoded-source-pts.json',pts)
 for s,p in zip(names,targets):(W/(s+'.mp4')).rename(p)
 print('done',len(pts))
if __name__=='__main__':
 for i in range(20):caption(i)
 if sys.argv[1]=='preview':preview()
 elif sys.argv[1]=='render':
  with reserve('render'):movie()
