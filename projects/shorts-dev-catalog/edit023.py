"""023 local v3 master. Captions follow real ASR word boundaries in longer explanations."""
from narrate import *
from grid023 import grid
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/023-assembly-source.json');b=Q/'023';h=rec['plan']
plan=read(planpath(23))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['pilot']['plan']==sha(planpath(23))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid023.py')+sha(P/'trials/023-assembly-source.json')).encode()).hexdigest()[:16]
dest=W/('edition023-'+key);media=A/'023'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'
def check_inputs():
 assert locked(23)[1]==h and verify(23,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/023-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(23,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:v['crop']for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/'game.mp4')==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/023-framing.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']]==sorted(set(src))
 assert sha(P/'rush023.py')==game['impl'] and sha(P/'CatalogLens023.cs.txt')==engine['inputs']['source']
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['inputs']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['trail']==sha(P/'trail023.py')
 for folder in [dest,qa,media]:folder.mkdir(parents=True,exist_ok=True)
def ff(*args):
 subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-xerror','-threads','3',*map(str,args)],check=True)
def measure(f):
 s=subprocess.run(['ffmpeg','-hide_banner','-i',str(f),'-vn','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,check=True).stderr.decode('utf8',errors='replace')
 return json.loads(s[s.rindex('{'):s.rindex('}')+1])
def sound():
 out=qa/'levels.json';music=media/'master.m4a'
 if out.exists():
  assert read(out)['aac']==sha(music);return
 with reserve('mix-023'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';fx=media/'fx.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);taps=np.zeros(n,np.float32);details=[]
  for c in cues:
   f=A/'023'/c['file'];assert sha(f)==c['sha256']
   x,sr=sf.read(f,dtype='float32');assert sr==24000 and len(x)==c['samples']
   blocks=x[:len(x)//960*960].reshape(-1,960)
   db=10*np.log10(np.mean(blocks*blocks,axis=1)+1e-10);active=db[db>db.max()-25]
   wanted=-21.5-float(np.median(active))
   gain=min(10,max(-10,wanted),-1-20*math.log10(abs(x).max()))
   a=c['start']*400;voice[a:a+len(x)]=x*10**(gain/20)
   details.append(dict(id=c['id'],source=sha(f),gain=round(gain,3),samples=len(x)))
   # Listen for the gates at half-second intervals, then the pass by the side camera.
   if c['id'] in (5,6,32):
    for j,(mode,tick,*_) in enumerate(c['views']):
     if mode=='pair' and tick%30==0:
      pos=(c['start']+j)*800;t=np.arange(5400)/48000
      taps[pos:pos+len(t)]=.032*np.sin(2*np.pi*t*(610+550*t))*np.exp(-t*31)*np.minimum(1,t*450)
     if mode=='side' and tick==30:
      pos=(c['start']+j-10)*800;t=np.arange(16000)/48000
      noise=np.random.default_rng(23).standard_normal(len(t))
      taps[pos:pos+len(t)]=.035*np.sin(3*np.pi*t)**4*np.convolve(noise,np.ones(8)/8,mode='same')
  sf.write(raw,voice,24000,subtype='FLOAT');sf.write(fx,taps,48000,subtype='FLOAT')
  l=measure(raw);gain=-16-float(l['input_i'])
  filters=(f'[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain}dB,asplit=2[vo][key];'
   f'[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=-15.67dB,atrim=end_sample={n},afade=t=in:d=0.18,afade=t=out:st={n/48000-.75}:d=0.75[bg];'
   '[bg][key]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=280:makeup=1[duck];'
   f'[vo][duck][2:a]amix=inputs=3:normalize=0,atrim=end_sample={n},alimiter=limit=0.78:level=false:latency=true[mix]')
  ff('-i',raw,'-stream_loop','-1','-ss','13','-i',M,'-i',fx,'-filter_complex',filters,'-map','[mix]','-c:a','pcm_f32le',mix)
  assert sf.info(mix).frames==n
  corr=0
  for j in range(3):
   m=media/f'test-{j}.m4a'
   ff('-i',mix,'-af',f'volume={corr}dB','-c:a','aac','-b:a','192k',m)
   final=measure(m)
   if float(final['input_tp'])<=-1.5:break
   corr+=-1.85-float(final['input_tp'])
  assert float(final['input_tp'])<=-1.5
  shutil.copyfile(m,music)
  store(out,dict(plan=h,items=details,voice=sha(raw),music=sha(M),effect=sha(fx),gainDb=gain,correction=corr,final=final,mix=sha(mix),frames=n,aac=sha(music)))
  print('Voice and music',n,final['input_i'],final['input_tp'])
def written(line,lang):
 return line[lang]
def split():
 import re
 clean=lambda s:re.sub(r'[^가-힣a-zA-Z0-9]','',s)
 breaks={1:('화면','It stays'),2:('느낌이','Does'),4:('파란','count'),8:('이걸','We call'),10:('바로','also catches'),11:('그래서','That can'),12:('옆의','watch'),15:('카메라만','and pull'),16:('앞으로','Did'),17:('카메라가','The camera'),19:('차가 제자리에','so the'),20:('다시','and then'),22:('길가가','and more'),24:('일 초에','Let’s'),28:('덜','so the'),29:('이렇게','See the'),30:('두 곳에서','from two'),32:('차가 화면을','and the car'),33:('그래서','That makes'),34:('길 가장자리로','then shift'),35:('길가가','the roadside')}
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  if i in breaks:
   k,e=breaks[i];pos=ko.index(' '+k)+1;other=en.index(' '+e)+1
   words=read(blind/'asr'/('c%03d.json'%i))['words']
   target=clean(ko[:pos])
   matches=[j for j in range(1,len(words)) if clean(''.join(w['text']for w in words[:j]))==target]
   if i==29:
    # The preceding particle is ambiguous. Anchor the intact second sentence to its own onset.
    assert sha(blind/'asr/c029.json')=='404a456b584de231b3de641dfe4b860570bb6be479d5f33ba9d0a5a0efa9fb84'
    assert clean(ko[pos:])=='이렇게잔상이따라오죠'
    matches=[j for j in range(1,len(words)) if clean(''.join(w['text'] for w in words[j:]))==clean(ko[pos:])]
   assert len(matches)==1,(i,target,words)
   j=matches[0];a,z=words[j]['timestamp'];u,v=words[j-1]['timestamp']
   assert 0<=u<v<=a<z<=c['samples']/24000,(i,j,u,v,a,z)
   middle=start+round(60*a);assert min(end-middle,middle-start)>=55,(i,j,a)
   out.append(dict(id=i,start=start,end=middle,ko=ko[:pos].strip(),en=en[:other].strip()))
   start=middle;ko=ko[pos:];en=en[other:]
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==35+len(breaks) and out[-1]['end']==timeline['frames']
 for lang in ['ko','en']:
  assert ' '.join(r[lang] for r in out)==' '.join(written(l,lang) for l in plan['lines'])
 return out
def stamp(frame):
 n=round(frame*1000/60);return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
def captions():
 seg=split();store(qa/'subtitles.json',seg)
 for lang in ['ko','en']:
  s='\n\n'.join(f"{j}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c[lang]}" for j,c in enumerate(seg,1))+'\n'
  (dest/(lang+'.srt')).write_bytes(s.encode())
 return seg
@functools.lru_cache(None)
def font(n,bold=True):
 f=ImageFont.truetype('C:/Windows/Fonts/'+('malgunbd.ttf' if bold else 'NotoSansKR-VF.ttf'),n)
 if not bold:f.set_variation_by_name('Medium')
 return f
def text(d,x,y,s,n,color,limit=892,bold=True):
 while font(n,bold).getlength(s)>limit:n-=1
 f=font(n,bold);l,t,r,z=d.textbbox((0,0),s,font=f)
 d.text((round(x-(l+r)/2),round(y-(t+z)/2)),s,color,font=f)
 return n
sections={'G1':'차를 볼 때와 길을 볼 때','D1':'두 차가 같은 속도로 달린다면?','G2':'가까운 벽과 먼 길을 비교하세요','D2':'차와 카메라 사이의 거리','D3':'카메라가 조금 늦게 출발한다면?','G3':'길가에 줄무늬가 있어요','D4':'줄무늬가 번지는 까닭','D5':'같은 순간을 두 곳에서 보면?','G4':'처음 질문으로 돌아갑니다'}
badges={3:'파란 문을 먼저 지나는 차는?',4:'위아래 파란 문을 세어 보세요',5:'문 사이 거리 10 m',6:'두 차 모두 반 초에 한 번씩',7:'걸린 시간과 거리가 같아요',8:'시야각만 달라요',9:'멀리 있는 문을 보세요',10:'아래 오른쪽 기둥을 보세요',11:'가까운 기둥이 먼저 사라져요',14:'속도를 그대로 두고 가속 느낌 내기',15:'카메라만 뒤로',16:'차의 크기가 달라졌어요',17:'옆에서 다시 보기  ·  카메라에 주목',18:'실제로 가속하면?',19:'위쪽의 차를 보세요',20:'이번에는 아래쪽을 보세요',21:'거리가 벌어지는 순간',22:'거리를 회복한 뒤 시야 넓히기',24:'같은 무늬로 만든 실험 도로',25:'노란 원 안의 줄을 보세요',26:'움직인 동안의 경로',27:'옆 기둥과 줄무늬가 번져요',28:'두 화면 모두 초당 15장',29:'이전 위치에 차를 남기는 효과',30:'노란 선을 지날 때',31:'차와 함께 이동하는 시점',32:'차만 움직이는 시점',33:'두 화면이 동시에 선을 지나요'}
def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'트랙매니아에서 왜',77,white);text(d,540,238,'길가를 보면 더 빨라 보일까?',77,gold)
 text(d,540,345,'모션 블러와 다른 잔상' if c['id']==29 else sections[c['shot']],41,mint)
 s=sub['ko'];z=49;words=s.split()
 if font(z,False).getlength(s)>794:
  lines=min([[' '.join(words[:j]),' '.join(words[j:])] for j in range(1,len(words))],key=lambda a:max(font(z,False).getlength(v) for v in a)+(120 if a[1].split()[0] in ['수','게','때','건','더','데도','할지','칸','칸에서','가지에','개면','비친','싶은','원본을'] else 0)+(240 if a[0].split()[-1] in ("두","한","열","네","세","숲은","산은","때","옅게") else 0))
 else:lines=[s]
 while max(font(z,False).getlength(a) for a in lines)>808:z-=1
 assert z>=42 and ' '.join(lines)==s,(s,z)
 w=math.ceil(max(font(z,False).getlength(a) for a in lines)/2)+24;ht=32*len(lines)+14
 d.rectangle((554-w,2054-ht,554+w,2054+ht),'#073c32')
 d.rectangle((540-w,2040-ht,540+w,2040+ht),'white','#161b18',3)
 for j,l in enumerate(lines):text(d,540,2040+(2*j-len(lines)+1)*32,l,z,'#080b09',808,False)
 return im
@functools.lru_cache(None)
def cat(p):
 row=next(z for z in read(R/'shared/assets/branding/cat-reactions-v1/provenance.json')['assets'] if z['pose']==p)
 assert sha(R/row['path'])==row['sha256']
 return Image.open(R/row['path']).convert('RGBA').resize((159,159),Image.Resampling.LANCZOS)
@functools.lru_cache(None)
def badge(i):
 pic=Image.new('RGB',(984,82),navy);d=ImageDraw.Draw(pic)
 text(d,117,41,'Unity 3D',32,mint,174);d.rectangle((220,20,223,62),fill='#486178')
 text(d,607,41,badges[i],36,gold,726)
 return pic
gameIndex={r['frame']:r for r in game['frames']}
# Centres of the rear display measured in the cropped G4 game frames.
# The track changes direction quickly around 7316. Only the digits are covered.
display_centres=[
 (7212,558,778),(7220,555,779),(7228,552,780),(7236,545,781),
 (7244,540,782),(7252,538,782),(7260,537,782),(7268,537,781),
 (7276,542,781),(7284,544,781),(7292,539,779),(7300,529,778),
 (7308,514,776),(7316,500,766),(7324,483,767),(7332,466,778),
 (7340,459,781),(7348,455,783),(7356,454,784),(7364,455,785),
 (7372,454,785),(7380,452,785),(7388,451,785),(7396,450,785),
 (7404,449,785),(7412,450,784),(7420,450,783),(7428,451,783),
 (7436,452,782),(7444,451,782),(7450,453,783)]
def display_centre(n):
 assert cues[-1]['start']==display_centres[0][0] and timeline['frames']==display_centres[-1][0]+1
 for (start,x,y),(end,u,v) in zip(display_centres,display_centres[1:]):
  if start<=n<=end:
   a=(n-start)/(end-start)
   return round(x+a*(u-x)),round(y+a*(v-y))
 raise ValueError(n)
def shield_display(img,n):
 x,y=display_centre(n)
 d=ImageDraw.Draw(img)
 d.rounded_rectangle((x-52,y-27,x+52,y+27),radius=9,fill=navy,outline=mint,width=3)
 text(d,x,y,'?',38,mint,80)
def screen_point(x,y,z,tick,fov):
 # Match the recorded square pursuit camera in CatalogLens023.Display.
 dx=y-2.05
 dz=z-(tick/3-6)
 size=math.sqrt(1+.233**2)
 depth=(dz-.233*dx)/size
 if depth<.12:return None
 focal=451/math.tan(math.radians(fov/2))
 return 451+focal*x/depth,451-focal*(dx+.233*dz)/(size*depth)
def focus_demo(pic,idx,tick):
 if idx not in (9,10,11,25):return
 d=ImageDraw.Draw(pic)
 def ring(x,y,r,colour):
  x,y=round(x),round(y)
  for size,w,c in [(r+3,12,navy),(r,6,colour)]:
   d.ellipse((x-size,y-size,x+size,y+size),outline=c,width=w)
 if idx==25:
  # Red road paint at a fixed world coordinate. Connect two observed exposures.
  x,y=screen_point(3.12,.021,16.5,tick,75)
  if tick>=4:
   u,v=screen_point(3.12,.021,16.5,tick-4,75)
   if x-u>=22:
    d.line((u,v,x,y),navy,width=10)
    d.line((u,v,x,y),mint,width=5)
    d.ellipse((u-7,v-7,u+7,v+7),fill=mint,outline=navy,width=2)
  ring(x,y,22,gold)
  return
 # Map the two original 1080x1080 views through the actual 548x422 comparison crops.
 top=idx==9
 for z in ([410] if top else [460,500,540,570]):
  distance=z-tick/3+6
  if not 4<distance<=(75 if top else 30):continue
  x,y=screen_point(3.5,1.9,z,tick,38 if top else 75)
  x=x*548/902
  y=(y*1080/902-43)*422/832+(0 if top else 480)
  if 30<x<518 and (30<y<392 if top else 510<y<872):
   ring(x,y,24,mint if top else gold)
def material(c,n):
 i=c['id'];j=n-c['start']
 if c['shot'][0]=='G':
  r=gameIndex[n];assert r['id']==i
  f=Path(game['base'])/r['file'];assert sha(f)==r['sha256']
  with Image.open(f) as im:b=im.convert('RGB')
  if i==35:shield_display(b,n)
  if i in (1,34):
   alpha=min(1,j/12,(c['count']-j-1)/12);img=cat('puzzled' if i==1 else 'relief')
   b.paste(img,(795,98),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
  return b
 b=Image.new('RGB',(984,984),navy)
 b.paste(badge(i),(0,0))
 view=c['views'][j]
 pic=grid(view,i,engine)
 focus_demo(pic,i,view[1])
 b.paste(pic,(41,82))
 return b
def compose(c,n,base):
 out=base.copy();out.paste(material(c,n),(48,396));return out
def pilot(segs):
 sample=[(i,(s['start']+s['end'])//2) for i,s in enumerate(segs)]
 sheet=Image.new('RGB',(6*225,400*math.ceil(len(segs)/6)),'#322734')
 for i,n in sample:
  s=segs[i];c=cues[s['id']-1]
  frame=compose(c,n,label(c,s));im=frame.crop((0,0,1080,1920))
  im.paste(frame.crop((0,1920,1080,2160)),(0,1480))
  if c['id'] in range(1,36):
   im.save(qa/f'check-{i:02}.png');im.resize((375,667),Image.Resampling.LANCZOS).save(qa/f'phone-{i:02}.png')
  sheet.paste(im.resize((225,400),Image.Resampling.LANCZOS),(i%6*225,i//6*400))
 sheet.save(qa/'proof.jpg',quality=96)
 print('Preview',qa,sha(qa/'proof.jpg'))
def encode(segs):
 assert sha(media/'master.m4a')==read(qa/'levels.json')['aac']
 assert (qa/'proof.jpg').exists() and not any(dest.glob('*.mp4'))
 filters=('[0:v]scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,split=2[all][sub];'
 '[all]crop=1080:1920:0:0,split=2[clean][base];[sub]crop=1080:240:0:1920[box];[base][box]overlay=x=0:y=1480[captioned]')
 opts=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-n','-filter_complex_threads','4','-f','rawvideo','-pix_fmt','rgb24','-s','1080x2160','-framerate','60','-i','pipe:0','-i',str(media/'master.m4a'),'-filter_complex',filters]
 for k in ['clean','captioned']:
  opts+=['-map','['+k+']','-map','1:a:0','-c:v','libx264','-threads','5','-crf','16','-preset','veryfast','-g','120','-bf','0','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-video_track_timescale','60000','-movflags','+faststart',str(dest/(k+'.mp4'))]
 g=guard();ticket=g.SingleWorker(W/'encode023-worker.json');ticket.acquire()
 try:
  with reserve('encode-023'):
   with subprocess.Popen(opts,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
    try:
     ticket.update(child=g.identity(proc.pid))
     for sub in segs:
      c=cues[sub['id']-1];base=label(c,sub)
      print('Encoding',sub['id'],sub['start'],sub['end'],flush=True)
      for n in range(sub['start'],sub['end']):
       proc.stdin.write(compose(c,n,base).tobytes())
    finally:proc.stdin.close()
    assert proc.wait()==0
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid023.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-023'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
