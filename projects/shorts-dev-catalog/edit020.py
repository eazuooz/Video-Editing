"""020 local v3 master. Captions follow real ASR word boundaries in longer explanations."""
from narrate import *
from grid020 import grid,trace
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/020-assembly.json');b=Q/'020';h=rec['plan']
plan=read(planpath(20))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['pilot']['plan']==sha(planpath(20))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid020.py')+sha(P/'trials/020-assembly.json')).encode()).hexdigest()[:16]
dest=W/('edition020-'+key);media=A/'020'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'
def check_inputs():
 assert locked(20)[1]==h and verify(20,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(20,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:v['crop']for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 src=[pts for c in cues for pts in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==len(set(src))
 assert all(a<b for a,b in zip(src,src[1:]))
 assert sha(P/'rush020.py')==game['impl'] and sha(P/'CatalogHarbor020.cs.txt')==engine['inputs']['source']
 assert len(game['frames'])+len(engine['hashes'])==timeline['frames']
 assert sha(Path(engine['folder'])/'trace.txt')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert engine['depth']==read(b/read(P/'trials/020.json')['proof'])['checks']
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
 with reserve('mix-020'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';fx=media/'fx.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);taps=np.zeros(n,np.float32);details=[]
  for c in cues:
   f=A/'020'/c['file'];assert sha(f)==c['sha256']
   x,sr=sf.read(f,dtype='float32');assert sr==24000 and len(x)==c['samples']
   blocks=x[:len(x)//960*960].reshape(-1,960)
   db=10*np.log10(np.mean(blocks*blocks,axis=1)+1e-10);active=db[db>db.max()-25]
   wanted=-21.5-float(np.median(active))
   gain=min(10,max(-10,wanted),-1-20*math.log10(abs(x).max()))
   a=c['start']*400;voice[a:a+len(x)]=x*10**(gain/20)
   details.append(dict(id=c['id'],source=sha(f),gain=round(gain,3),samples=len(x)))
   if c['id'] in (6,10,13,19,25,28,35):
    offset=round((c['count']-1)*{6:.23,10:.75,13:.45,19:.02,25:.50,28:.23,35:.25}.get(c['id'],0))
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
def written(line,lang):
 if lang=='ko' and line['id']==1:
  assert line[lang].startswith('포켓몬 레전드 제트 에이.')
  return line[lang].replace('제트 에이.', 'Z-A.')
 return line[lang]
def split():
 breaks={int(k):v for k,v in rec['subtitleBreaks'].items()}
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  if i in breaks:
   k,e=breaks[i];words=read(blind/'asr'/('c%03d.json'%i))['words']
   pos=ko.index(' '+k)+1
   import re
   clean=lambda s:re.sub(r'[^가-힣a-zA-Z0-9]','',s)
   # Exact blind prefixes for the observed readings, without subword interpolation.
   forms={int(k):v for k,v in rec['prefixes'].items()}
   target=clean(forms.get(i,ko[:pos]))
   j,=[j for j in range(1,len(words)) if clean(''.join(w['text'] for w in words[:j]))==target]
   a,z=words[j]['timestamp'];l,b=words[j-1]['timestamp'];assert 0<=l<b<=a<z<=c['samples']/24000,(i,j,a,z,l,b)
   middle=start+round(60*a);assert min(end-middle,middle-start)>=55,(i,j,a,middle-start,end-middle)
   other=en.index(e)
   out.append(dict(id=i,start=start,end=middle,ko=ko[:pos].strip(),en=en[:other].strip()))
   start=middle;ko=ko[pos:];en=en[other:]
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==37+len(breaks) and out[-1]['end']==timeline['frames']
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
sections={'G1':'해가 움직이면 건물도 매번 다시 그릴까요?','G2':'앞쪽 수십 미터까지는 자세하게','D1':'빛은 바닥의 두 점을 모두 볼 수 있을까?','D2':'울타리 그림자는 왜 계단처럼 꺾일까?','G3':'그 너머의 건물은 어떻게 할까요?','D3':'멀리 있는 틈까지 자세히 그려야 할까?','D4':'고정된 그림자는 저장해 두면 어떨까?','D5':'시간에 따라 달라지는 그림자의 비밀','G4':'먼 곳에선 저장한 그림자를 섞어요'}
badges={3:'항구에 세운 울타리',4:'옆에서 보는 바닥',5:'등대 불빛이 있는 자리로 이동',6:'가로대에 가려진 빨간 점',7:'빛이 가장 먼저 만난 표면',8:'깊이를 기록하는 그림자 맵',9:'옆에서 다시 보니',10:'왜 빨간 점만 어두워질까요?',11:'햇빛처럼 나란한 빛으로 바꾸기',12:'큰 칸으로 경계를 그리면',13:'같은 구도에서 칸만 더 잘게',14:'도시 전체에 쓰기엔 너무 많은 칸',15:'두 울타리의 틈을 비교해 보세요',16:'가까운 곳과 먼 곳의 차이',17:'거리별로 격자를 나눠 쓰면',18:'가로 칸 수를 같게 맞춘 두 격자',19:'발밑에만 촘촘한 격자를 켜면',20:'캐스케이드 그림자 맵',23:'움직이지 않는 두 조명',24:'빛과 탑의 위치가 그대로라면',25:'미리 구워 두는 베이크',26:'켜진 쪽의 빛만 더하면',27:'그림자 없이 움직이는 배',28:'움직인 배의 그림자만 갱신',29:'해의 방향이 바뀌면',30:'미리 그린 그림자 네 장',31:'한 그림에 담는 네 가지 값',32:'방향에 따라 한 칸씩',33:'아침과 낮을 절반씩',34:'그림자가 움직이는 듯한 효과',35:'바로 교체할 때와 섞을 때',36:'가까운 곳만 자주 계산하는 이유'}
def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'포켓몬 레전드 Z-A',77,white);text(d,540,238,'왜 그림자를 미리 그릴까?',77,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49;words=s.split()
 if font(z,False).getlength(s)>794:
  lines=min([[' '.join(words[:j]),' '.join(words[j:])] for j in range(1,len(words))],key=lambda a:max(font(z,False).getlength(v) for v in a)+(120 if a[1].split()[0] in ['수','게','때','건','더','데도','할지','칸','칸에서','가지에','개면','비친','싶은','원본을'] else 0)+(240 if a[0].split()[-1] in ("두","한","열","네","세","숲은","산은","때","옅게") else 0))
 else:lines=[s]
 manual={}
 if c['id'] in manual:lines=manual[c['id']]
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
  if i==22:
   # The camera looks straight up at a facade. It is not a distance measurement.
   d=ImageDraw.Draw(b);d.rectangle((396,0,983,81),fill=navy)
   text(d,674,41,'실제 플레이   ·   건물 위쪽',33,gold,550)
  if i in (1,37):
   alpha=min(1,j/12,(c['count']-j-1)/12);img=cat('puzzled' if i==1 else 'relief')
   b.paste(img,(803,98),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
  return b
 n=c['nativeStart']+j
 name=f'{n:06}.jpg';f=Path(engine['folder'])/name
 assert sha(f)==engine['hashes'][name]
 with Image.open(f) as frame:
  b=Image.new('RGB',(984,984),navy)
  b.paste(badge(i),(0,0))
  # Scale the full engine view under the header and annotate the measured pose.
  b.paste(grid(frame.convert('RGB').resize((902,902),Image.Resampling.LANCZOS),i,n,engine),(41,82))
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
  if c['id'] in range(1,38):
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
 g=guard();ticket=g.SingleWorker(W/'encode020-worker.json');ticket.acquire()
 try:
  with reserve('encode-020'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid020.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
