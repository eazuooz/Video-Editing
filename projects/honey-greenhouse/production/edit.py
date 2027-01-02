"""Edit at 60 fps with intact frame boundaries and two synchronized caption tracks."""
import os,sys,json,math,hashlib,subprocess as sp
import numpy as np
import soundfile as sf
from pathlib import Path
from design import V,P,R,S,E,branding,font,Image,ImageDraw,Y,M,W,D,L,O
sys.path.insert(0,str(R/'projects/animation-breaking-down-attack-animations/production/grid-v1'))
import caption_pipeline as cp
os.chdir(R)
script=[s.split('|') for s in (P/'story.txt').read_text(encoding='utf8').splitlines()]
def save(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ff(cmd):
 proc=sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-filter_threads','2','-filter_complex_threads','2',*map(str,cmd)],stderr=sp.PIPE)
 if proc.returncode:raise ValueError(proc.stderr.decode('utf8','replace')[-1000:])
def probe(p):
 return json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_streams','-of','json',str(p)]))['streams']
def db(p):
 output=sp.run(['ffmpeg','-nostdin','-hide_banner','-i',str(p),'-vn','-af','loudnorm=print_format=json','-f','null','-'],stderr=sp.PIPE).stderr.decode('utf8','replace')
 return json.JSONDecoder().raw_decode(output[output.rfind('{'):])[0]
def showtime(preview=False):
 rows=[];t=0
 for i,(name,ko,en) in enumerate(script,1):
  f=V/f'voice/{i:02}.wav'
  if preview and not f.exists():n=round(max(2.3,len(ko)/8.5)*48000)
  else:
   info=sf.info(str(f));assert info.samplerate==48000
   n=info.frames
  gap=27 if i in (3,6,8,12,15,18,22,26,28,32,34,36) else 13
  if i==38:gap=45
  start=t+(11 if i==1 else 0)
  end=start+math.ceil(n/800);stop=end+gap
  if i==4:stop=max(t+120,end+4)
  rows.append(dict(i=i,key=name,ko=ko,en=en,first=t,start=start/60,end=end/60,count=stop-t))
  t=stop
 return rows
def timing(rows,voice_path=None,wrap=cp.wrap):
 font=cp.measured_font(Path('C:/Windows/Fonts/malgun.ttf'),500)
 b=cp.measured_font(Path('C:/Windows/Fonts/malgunbd.ttf'),700)
 t=rows[-1]['first']+rows[-1]['count']+600
 audio=np.zeros(t*800,dtype=np.float32)
 for r in rows:
  f=voice_path(r['key']) if voice_path else V/('voice/%02d.wav'%r['i'])
  a,sr=sf.read(str(f),dtype='float32')
  i=round(r['start']*sr);audio[i:i+len(a)]=a
 for lang in ('ko','en'):
  srt='';ass=cp.ass_header('Malgun Gothic')
  for r in rows:
   lines=wrap(r[lang],font)
   assert lines,(lang,r)
   s='\n'.join(lines);g=cp.geometry(s,font,b)
   r['lines_'+lang]=lines
   srt+=str(r['i'])+'\n'+cp.srt_stamp(r['start'])+' --> '+cp.srt_stamp(r['end'])+'\n'+s+'\n\n'
   ass+=cp.ass_events(r,g,lang)
  (E/f'captions.{lang}.srt').write_text(srt,encoding='utf8')
  (E/f'captions.{lang}.ass').write_text(ass,encoding='utf8')
 sf.write(E/'narration.wav',audio,48000,subtype='PCM_24')
 save(E/'timing.json',dict(rows=rows,frames=t))
 return t
def mix(t,bed_lufs=-32):
 music=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
 assert sha(music).lower()=='06ddb8d0f2aa82e499ab2cb398b8a241c626d9d3da82bbaf274d1178435f8c08'
 voice=E/'narration.wav'
 v=db(voice);m=db(music)
 gain=-16-float(v['input_i']);mg=bed_lufs-float(m['input_i'])
 # Two full-amplitude channels from mono add 3 dB in the stereo loudness measurement.
 filters=f'aresample=48000,atrim=end_sample={t*800},volume={mg}dB,afade=in:d=0.40,afade=out:st={t/60-1.6}:d=1.6'
 if t/60>float(probe(music)[0]['duration']):
  # Crossfade the existing channel bed before its fadeout, keeping the speech stem independent.
  inputs=['-i',music,'-i',music,'-filter_complex',f'[0:a]atrim=end=265[a];[a][1:a]acrossfade=d=5:c1=qsin:c2=qsin,{filters}']
 else:inputs=['-i',music,'-af',filters]
 ff([*inputs,'-c:a','pcm_s24le',E/'music.wav'])
 assert sf.info(E/'music.wav').frames==t*800
 ff(['-i',voice,'-i',E/'music.wav','-filter_complex',f'[0:a]pan=stereo|c0=c0|c1=c0,volume={gain-3.01}dB[x];[x][1:a]amix=inputs=2:normalize=0:duration=first,alimiter=limit=.813:level=0:attack=5:release=70:latency=1','-ar','48000','-c:a','pcm_s24le',E/'final-mix.wav'])
 result=db(E/'final-mix.wav')
 save(E/'mix.json',dict(voice=v,music=m,gain=gain,bgmGain=mg,master=result))
 print('Master',result['input_i'],result['input_tp'],flush=True)
def label(im,x,y,t,size,c,anchor='lm',weight=750):
 ImageDraw.Draw(im).text((x,y),t,font=font(size,weight),fill=c,anchor=anchor)
def compose(k):
 im=Image.new('RGB',(1920,1080),D)
 draw=ImageDraw.Draw(im)
 if k in ('blind','reveal','slow','rewatch'):
  blind=k=='blind'
  label(im,74,75,'같은 기술, 어느 쪽이 더 묵직할까?' if blind else '효과가 시작되는 순간' if k=='reveal' else '무릎이 내려가는 순간을 보세요',62,W)
  label(im,1848,73,'Burst   /   ¼ 배속' if k in ('slow','rewatch') else 'Burst   /   기본 속도',36,Y,'rm')
  for j in [0,1]:
   x=74+j*900
   label(im,x,188,'AB'[j],48,[O,M][j])
   if not blind:label(im,x+75,188,['즉시 발동','0.32초 후 발동'][j],46,[O,M][j])
   draw.line((x,235,x+872,235),[O,M][j],6)
  if k=='slow':label(im,959,856,'입력 직후     /     같은 시간의 자세 비교',35,L,'mm')
  if k=='rewatch':label(im,959,856,'0.32초     /     60fps 기준 약 19프레임',36,Y,'mm')
  return im
 elif k in ('run','layers','start','anim','shade','model','rig','hero','follow','remain','crown','final','step','game'):
  words={'run':('꿀이 터지는 순간','3   /   Burst'),'layers':('꿀이 터지는 세 층','입자   +   덩어리   +   웅덩이'),'start':('Honey Greenhouse','Three.js   /   NixieFX'),'hero':('그림에서 게임까지','모델링    →    셰이딩    →    애니메이션    →    이펙트'),'anim':('동작 옮기기','손목 보정과 발 고정'),'model':('단면을 연결한 표면','메시  ·  Mesh'),'shade':('셀 셰이딩','빛과 그림자의 경계'),'rig':('관절에 연결하기','Humanoit   /   관절 47개'),'follow':('회전 공격은 캐릭터를 따라간다','1   /   Sweep'),'remain':('폭발은 발동한 자리에 남는다','3   /   Burst'),'crown':('솟아오르는 꿀','NixieFX   /   Burst'),'final':('무릎을 낮추고, 꿀이 터진다','Burst   /   기본 속도'),'step':('3번 기술의 코드','src/skills.js'),'game':('기술을 나누는 기준','NixieFX')}
  a,b=words[k];label(im,87,63,a,45,Y)
  label(im,1833,63,b,34,M,'rm')
  return im
 else:raise KeyError(k)
def contact():
 # Compare the first visible frame of each effect. The game camera pulls back while casting.
 im=Image.new('RGB',(1920,1080),D)
 label(im,74,75,'꿀이 처음 보이는 순간의 자세',60,W)
 label(im,1848,73,'Burst   /   첫 프레임 확대',36,Y,'rm')
 draw=ImageDraw.Draw(im)
 for j,(src,crop,txt,tip) in enumerate([
   ('instant/018.jpg',(524,193,1396,763),'바로 발동   ·   다리가 펴져 있어요',(458,309)),
   ('original/037.jpg',(689,250,1299,649),'0.32초 후   ·   무릎이 접혔어요',(401,467))]):
  x=74+j*900;c=[O,M][j]
  label(im,x,188,'AB'[j],46,c)
  label(im,x+75,188,txt,42,c)
  draw.line((x,235,x+872,235),c,6)
  pic=Image.open(V/src).convert('RGB').crop(crop).resize((872,570),Image.Resampling.LANCZOS)
  im.paste(pic,(x,242))
  a=x+tip[0];b=242+tip[1]
  color=['#b73729','#006956'][j]
  draw.ellipse((a-49,b-49,a+49,b+49),outline='#fffdf2',width=12)
  draw.ellipse((a-47,b-47,a+47,b+47),outline=color,width=8)
  d=1 if j==0 else -1
  draw.line((a+47*d,b,a+148*d,b),color,7)
  center=a+211*d
  draw.rounded_rectangle((center-62,b-32,center+62,b+32),radius=12,fill=color)
  label(im,center,b-3,'무릎',34,W,'mm')
 label(im,959,856,'같은 기술    /    이펙트가 시작될 때의 포즈 비교',34,L,'mm')
 return im
def encoder():
 return ['-an','-r','60','-c:v','libx264','-preset','veryfast','-threads','4','-crf','15','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','60000']
def gen_background(k):
 p=E/(k+'-base.png')
 if not p.exists() or p.stat().st_mtime<Path(__file__).stat().st_mtime:compose(k).save(p)
 return p
def pair(k,n,out):
 # An exact common simulation clock; hold on a chosen frame at the end of a comparison.
 slow=k in ('slow','rewatch');times=4 if slow else 1
 span=min(145,math.ceil(n/times)) if slow else min(n,135)
 start=7 if slow else 0
 if k=='slow':span=min(span,38)
 if k=='rewatch':start=13
 inputs=['-loop','1','-framerate','60','-i',gen_background(k)]
 for key in ['instant','original']:
  inputs+=['-framerate','60','-start_number',str(start),'-i',V/key/'%03d.jpg']
 def filt(j):
  period=span*times
  repeat=f',loop=loop=-1:size={period}:start=0' if not slow and n>period else ''
  return f'[{j}:v]trim=end_frame={span},crop=1420:928:250:76,scale=872:570:flags=lanczos,setpts=N*{times}/(60*TB),fps=60{repeat},tpad=stop_mode=clone:stop_duration={n/60+.1}[g{j}];'
 graphs=filt(1)+filt(2)+'[0:v][g1]overlay=74:242[t];[t][g2]overlay=974:242'
 ff(inputs+['-filter_complex',graphs,'-frames:v',n,*encoder(),out])
def film(k,n,out,src,a,b):
 # Resample only the indicated source range, never play unrelated following shots.
 if src=='X':args=['-ss',str(a/60),'-i',S]
 else:args=['-framerate',60,'-start_number',a,'-i',V/src/'%03d.jpg']
 speed=n/(b-a)
 vf=f'trim=end_frame={b-a},settb=1/60000,setpts=N*{speed*1000},fps=60,scale=1408:792:flags=lanczos,tpad=stop_mode=clone:stop_duration=1'
 ff([*args,'-loop','1','-framerate','60','-i',gen_background(k),'-filter_complex',f'[0:v]{vf}[p];[1:v][p]overlay=256:111','-frames:v',n,*encoder(),out])
def still(k,n,out):
 # Reveal each step alongside the matching speech. The guide wipe replays the two original passes.
 filters=[]
 sec=n/60
 if k=='coords':
  for j,h in enumerate([0,28,35,25,0]):
   start=j*sec/5;end=(j+1)*sec/5
   for x,y,w,hgt in [(100+189*j,628-h*9,72,72),(1190,300+j*93,551,89)]:
    filters.append(f"drawbox=x={x}:y={y}:w={w}:h={hgt}:color=0x78ddc8:t=5:enable='between(t,{start},{end})'")
 if k=='contact':contact().save(V/'contact.png')
 if k=='rings':
  from profile_view import reveal
  motion=sp.Popen(['ffmpeg','-nostdin','-y','-v','error','-filter_complex_threads','2','-loop','1','-framerate','60','-i',str(V/'rings.png'),'-f','rawvideo','-pix_fmt','rgb24','-s','750x520','-r','60','-i','-','-filter_complex','[0:v][1:v]overlay=1020:262:shortest=1','-frames:v',str(n),*encoder(),str(out)],stdin=sp.PIPE)
  for data in reveal(n):motion.stdin.write(data)
  motion.stdin.close()
  assert motion.wait()==0
  return
 if k in ('shell0','shell1','code2'):
  x,y,w,h={'shell0':(164,333,1590,172),'shell1':(164,525,382,173),'code2':(945,506,704,193)}[k]
  filters.append(f"drawbox=x={x}:y={y}:w={w}:h={h}:color=0x78ddc8:t=3:enable='gt(t,{min(1,sec*.25)})'")
 if k=='palette':
  for j in range(1,3):
   filters.append(f"drawbox=x=916:y={290+186*j}:w=930:h=163:color=0x0b1414:t=fill:enable='lt(t,{sec*j/3})'")
 if k=='feet':
  for j in range(1,3):
   filters.append(f"drawbox=x=1050:y={300+172*j}:w=816:h=155:color=0x0b1414:t=fill:enable='lt(t,{sec*j/3})'")
 if k=='both':
  filters.append("drawbox=x=1173:y=279:w=584:h=492:color=0x78ddc8:t=6:enable='gt(t,.35)'")
 if k=='guide':
  # Offline comparison wipe, replayed at the native position on the documentation page.
  before,after=[Image.open(V/'guide.png').convert('RGB') for _ in range(2)]
  for pic,num,shade in [(before,2,'#ffffff'),(after,1,'#fff8e8')]:
   ImageDraw.Draw(pic).rectangle((1019,144,1571,673),fill=shade)
   fig=Image.open(V/f'pic{num}').convert('RGBA').resize((203,490),Image.Resampling.LANCZOS)
   pic.paste(fig,(1195,155),fig)
   pic.paste(Image.open(V/'guide.png').crop((0,778,1920,1080)),(0,778))
  motion=sp.Popen(['ffmpeg','-y','-v','error','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',*encoder(),str(out)],stdin=sp.PIPE)
  for f in range(n):
   x=1296+round(191*math.sin(f*2*math.pi/n))
   page=before.copy();page.paste(after.crop((x,144,1572,674)),(x,144))
   pen=ImageDraw.Draw(page);pen.line((x,144,x,673),fill='#086164',width=4);pen.ellipse((x-18,519,x+18,555),fill='#086164')
   label(page,x,535,'<>',19,W,'mm')
   motion.stdin.write(page.tobytes())
  motion.stdin.close()
  assert motion.wait()==0
  return
 ff(['-loop',1,'-framerate',60,'-i',V/(k+'.png'),*(['-vf',','.join(filters)] if filters else []),'-frames:v',n,*encoder(),out])
def shotlist(rows):
 for r in rows:
  i=r['i'];n=r['count']
  stills={7:'repo',8:'guide',9:'turn',10:'prompt',11:'width',13:'closed',14:'gap',15:'both',17:'palette',22:'feet',26:'vat',29:'shell0',30:'shell0',31:'shell1',32:'url',34:'code2',37:'last'}
  films={1:('run','original',0,140),5:('start','X',3155,3434),6:('hero','X',287,547),16:('shade','X',740,893),18:('shade','X',889,1145),19:('rig','X',1149,1246),20:('rig','X',1192,1305),21:('anim','X',1325,1618),23:('layers','X',2627,2793),24:('crown','X',1922,1976),27:('game','X',1625,1848)}
  if i in stills:yield i,n,stills[i]
  elif i in films:yield i,n,films[i]
  elif i==4:yield i,n,'branding'
  elif i==12:
   yield i,int(.63*n),'rings'
   yield i,n-int(.63*n),('model','X',697,740)
  elif i in [2,3]:yield i,n,{2:'blind',3:'reveal'}[i]
  elif i==35:
   # After the slow replay, keep the contrasting knee poses on screen while the line ends.
   yield i,min(151,n-54),'slow'
   yield i,n-min(151,n-54),'contact'
  elif i==36:
   yield i,n,'rewatch'
  elif i==25:
   yield i,n,'coords'
  elif i==28:
   yield i,n//2,('follow','sweep',10,72)
   yield i,n-n//2,('remain','original',15,108)
  elif i==33:
   yield i,n//2,('run','original',0,100)
   yield i,n-n//2,'code1'
  elif i==38:
   yield i,n-130,'last'
   yield i,130,('final','original',0,130)
  else:raise RuntimeError(i)
 yield 99,600,'membership'
def cut(i,n,k,out):
 if isinstance(k,tuple):film(k[0],n,out,*k[1:])
 elif k in ('blind','reveal','slow','rewatch'):pair(k,n,out)
 elif k in ('branding','membership'):ff(['-i',branding/(k+'.mp4'),'-vf','fps=60,setsar=1,tpad=stop_mode=clone:stop_duration=2','-frames:v',n,*encoder(),out])
 else:still(k,n,out)
def visuals(rows,only=None):
 listing=[];total=0
 for j,(i,n,k) in enumerate(shotlist(rows)):
  f=E/f'{i:02}-{j:02}-{n}.mp4'
  if only and i not in only: continue
  if not f.exists() or f.stat().st_mtime<Path(__file__).stat().st_mtime:
   print(f.name,k,flush=True)
   path=f.with_suffix('.part.mp4')
   cut(i,n,k,path)
   v=probe(path)[0]
   assert int(v['nb_frames'])==n and v['r_frame_rate']=='60/1',(v['nb_frames'],n)
   path.replace(f)
  listing.append(dict(file=f.name,frame=total,n=n,source=k,line=i));total+=n
 if only:return
 save(E/'cuts.json',listing)
 (E/'sequence.txt').write_text(''.join("file '"+d['file']+"'\nduration %.9f\n"%(d['n']/60) for d in listing))
def master(t):
 ff(['-f','concat','-safe','0','-i',E/'sequence.txt','-i',E/'final-mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','faststart',E/'clean.mp4'])
 ff(['-i',E/'clean.mp4','-vf',"ass='"+(E/'captions.ko.ass').relative_to(R).as_posix()+"'",*[f for f in encoder() if f!='-an'],'-c:a','copy','-movflags','faststart',E/'captioned.mp4'])
def verify():
 data=read(E/'timing.json');result={}
 for tag in ['clean','captioned']:
  src=E/(tag+'.mp4')
  video,audio=probe(src)
  assert (video['width'],video['height'],video['r_frame_rate'],int(video['nb_frames']))==(1920,1080,'60/1',data['frames'])
  assert abs(float(audio['duration'])-data['frames']/60)<.04
  ff(['-xerror','-i',src,'-f','null','-'])
  pts=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',str(src)])
  pts=np.sort(np.fromstring(pts.decode(),sep='\n'))
  delta=max(abs(pts-np.arange(data['frames'])/60));assert delta<.001,delta
  result[tag]=dict(sha256=sha(src),duration=video['duration'],frames=len(pts),maxTimestampError=delta)
 result['audio']=db(E/'captioned.mp4')
 save(E/'checks.json',result);print(result)
if __name__=='__main__':
 stage=sys.argv[1]
 if stage=='pending':
  rows=showtime(True)
  visuals(rows,{r['i'] for r in rows if (V/f"voice/{r['i']:02}.wav").exists()})
 elif stage=='sample':
  rows=showtime(True)
  visuals(rows,set(map(int,sys.argv[2:])))
 elif stage=='check':verify()
 elif stage=='captions':timing(showtime(True))
 else:
  rows=showtime()
  t=timing(rows)
  if stage in ('mix','all'):mix(t)
  if stage in ('cut','all'):visuals(rows)
  if stage in ('render','all'):master(t);verify()
