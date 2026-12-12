"""013 local v3 master. Captions follow real ASR word boundaries inside the four longer explanations."""
from narrate import *
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/013-assembly.json');b=Q/'013';h=rec['plan']
plan=read(planpath(13))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['pilot']['plan']==sha(planpath(13))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'trials/013-assembly.json')).encode()).hexdigest()[:16]
dest=W/('edition013-'+key);media=A/'013'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'
def check_inputs():
 assert locked(13)[1]==h and verify(13,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(13,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 assert len(game['frames'])+len(engine['hashes'])==timeline['frames']
 assert sha(R/'unity/VideoEditing/Assets/Editor/CatalogFilm013.cs')==engine['inputs']['source']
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
 with reserve('mix-013'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';fx=media/'fx.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);taps=np.zeros(n,np.float32);details=[]
  for c in cues:
   f=A/'013'/c['file'];assert sha(f)==c['sha256']
   x,sr=sf.read(f,dtype='float32');assert sr==24000 and len(x)==c['samples']
   blocks=x[:len(x)//960*960].reshape(-1,960)
   db=10*np.log10(np.mean(blocks*blocks,axis=1)+1e-10);active=db[db>db.max()-25]
   wanted=-21.5-float(np.median(active))
   gain=min(10,max(-10,wanted),-1-20*math.log10(abs(x).max()))
   a=c['start']*400;voice[a:a+len(x)]=x*10**(gain/20)
   details.append(dict(id=c['id'],source=sha(f),gain=round(gain,3),samples=len(x)))
   if c['id'] in (8,10,16,22):
    offset={8:0,10:22,16:39,22:64}[c['id']]
    pos=(c['start']+offset)*800;t=np.arange(5900)/48000
    taps[pos:pos+len(t)]=.045*np.sin(2*np.pi*t*(720+710*t))*np.exp(-t*36)*np.minimum(1,t*520)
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
def split():
 breaks={7:('이게','That’s'),14:('그런데','But'),17:('이렇게','That order'),22:('같은','Turn the same')}
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=l['ko'],l['en']
  if i in breaks:
   k,e=breaks[i];words=read(blind/'asr'/('c%03d.json'%i))['words']
   j,=[j for j,w in enumerate(words) if w['text'].strip()==k]
   a,z=words[j]['timestamp'];assert words[j-1]['timestamp'][1]<=a<z
   middle=start+round(60*a);assert min(end-middle,middle-start)>=55
   pos=ko.index(k);other=en.index(e)
   out.append(dict(id=i,start=start,end=middle,ko=ko[:pos].strip(),en=en[:other].strip()))
   start=middle;ko=ko[pos:];en=en[other:]
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==30 and out[-1]['end']==timeline['frames']
 for lang in ['ko','en']:
  assert ' '.join(r[lang] for r in out)==' '.join(l[lang] for l in plan['lines'])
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
sections={'G1':'수심과 산소, 어떤 차이가 있을까?','D1':'급할수록 고르기 어려운 이유','D2':'하나를 익히면 다음 기능 열기','G2':'이름을 읽기 전에 보이는 것','D3':'잔량에서 행동까지 한눈에','G3':'잠수정에 타면 무엇이 바뀔까?','D4':'고개를 돌려도 놓치지 않으려면','D5':'배경이 복잡해져도 보일까?','G4':'이번에도 산소가 줄어들까?','G5':'잠시 뒤, 깊이는 달라졌는데…'}
badges={4:'훈련석의 모든 계기 켜기',5:'수온  ·  전력  ·  목적지',6:'산소가 얼마나 남았을까?',7:'정보를 고르는 수고도 인지 부하',8:'남은 산소만 확인',9:'왼쪽 버튼을 눌러 산소 보충',10:'보충 완료  →  목적지 표시',11:'한 번에 한 가지씩',14:'산소 표시만 있다면?',15:'눈금과 숫자로 잔량 확인',16:'잔량 부족  →  위로 이동',17:'강조 순서를 정하는 시각적 위계',20:'조종석에 붙인 산소계',21:'오른쪽을 보면 계기가 시야 밖으로',22:'위험할 때만 시야에 추가 경고',23:'같은 회전에 기포 추가',24:'배경과 분리한 상승 화살표'}
def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'서브노티카에서',78,white);text(d,540,238,'올라가도 불안한 이유',80,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49;words=s.split()
 if font(z,False).getlength(s)>794:
  lines=min([[' '.join(words[:j]),' '.join(words[j:])] for j in range(1,len(words))],key=lambda a:max(font(z,False).getlength(v) for v in a)+(120 if a[1].split()[0] in ['수','게','때','건','더','데도','할지'] else 0))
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
def material(c,n):
 i=c['id'];j=n-c['start']
 if c['shot'][0]=='G':
  r=gameIndex[n];assert r['id']==i
  f=Path(game['base'])/r['file'];assert sha(f)==r['sha256']
  with Image.open(f) as im:b=im.convert('RGB')
  if i in (12,13):
   # Exclude the optional self-scan prompt without touching any slot.
   ImageDraw.Draw(b).rectangle((315,779,799,799),fill=navy)
  if i in (1,26):
   # Upper corner away from the HUD and subtitle band.
   alpha=min(1,j/12,(c['count']-j-1)/12)
   img=cat('puzzled' if i==1 else 'relief')
   b.paste(img,(797,23),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
  return b
 # At "위험할" switch from the matched unmarked pan to the marked capture.
 if i==22 and j<64:
  n=cues[20]['start']-34+j
 name=f'{n:06}.jpg';f=Path(engine['folder'])/name
 assert sha(f)==engine['hashes'][name]
 with Image.open(f) as frame:
  b=Image.new('RGB',(984,984),navy)
  b.paste(badge(i),(0,0))
  # Preserve the complete square below the tag, including the upper alarm.
  b.paste(frame.resize((902,902),Image.Resampling.BILINEAR),(41,82))
 return b
def compose(c,n,base):
 out=base.copy();out.paste(material(c,n),(48,396));return out
def pilot(segs):
 sample=[(i,(s['start']+s['end'])//2) for i,s in enumerate(segs)]
 sheet=Image.new('RGB',(6*225,400*5),'#322734')
 for i,n in sample:
  s=segs[i];c=cues[s['id']-1]
  frame=compose(c,n,label(c,s));im=frame.crop((0,0,1080,1920))
  im.paste(frame.crop((0,1920,1080,2160)),(0,1480))
  if c['id'] in (1,9,17,22,25):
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
 g=guard();ticket=g.SingleWorker(W/'encode013-worker.json');ticket.acquire()
 try:
  with reserve('encode-013'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
