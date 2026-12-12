"""021 local v3 master. Captions follow real ASR word boundaries in longer explanations."""
from narrate import *
from grid021 import grid,trace
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/021-assembly.json');b=Q/'021';h=rec['plan']
plan=read(planpath(21))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['pilot']['plan']==sha(planpath(21))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid021.py')+sha(P/'trials/021-assembly.json')).encode()).hexdigest()[:16]
dest=W/('edition021-'+key);media=A/'021'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'
def check_inputs():
 assert locked(21)[1]==h and verify(21,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(21,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:v['crop']for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 src=[pts for c in cues for pts in c.get('sourcePts',[])]
 assert game['cut']['driver']==sha(P/'settle021.py') and game['cut']['baseSha']==sha(b/game['cut']['baseReceipt'])
 assert game['decision']['openingJoinFrame']==358 and game['decision']['originalSpeed']
 src=[p+256*(27 if i<358 else 51 if i<414 else 0) for i,p in enumerate(src)]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==len(set(src))
 assert all(a<b for a,b in zip(src,src[1:]))
 assert sha(P/'rush021.py')==game['impl'] and sha(P/'CatalogCourier021.cs.txt')==engine['inputs']['source']
 assert len(game['frames'])+len(engine['hashes'])==timeline['frames']
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert engine['inputs']['score']==timeline['scoreSha']==sha(W/timeline['score']) and edit['originalDesignCues']==[30,31]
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
 with reserve('mix-021'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';fx=media/'fx.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);taps=np.zeros(n,np.float32);details=[]
  for c in cues:
   f=A/'021'/c['file'];assert sha(f)==c['sha256']
   x,sr=sf.read(f,dtype='float32');assert sr==24000 and len(x)==c['samples']
   blocks=x[:len(x)//960*960].reshape(-1,960)
   db=10*np.log10(np.mean(blocks*blocks,axis=1)+1e-10);active=db[db>db.max()-25]
   wanted=-21.5-float(np.median(active))
   gain=min(10,max(-10,wanted),-1-20*math.log10(abs(x).max()))
   a=c['start']*400;voice[a:a+len(x)]=x*10**(gain/20)
   details.append(dict(id=c['id'],source=sha(f),gain=round(gain,3),samples=len(x)))
   if c['id'] in (4,8,12,15,23,27,29,33):
    offset=round((c['count']-1)*{4:.57,8:.47,12:10/c['count'],15:.57,23:2/22,27:.38,29:timeline["draw"]["equal"]/(c["count"]-1),33:4/7}.get(c['id'],0))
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
 if lang!='ko':return line[lang]
 k=line['id'];s=line[lang]
 for j,a,b in [(1,'엠파이어 투','엠파이어 2'),(20,'이백 명','200명'),(26,'일곱 이상','7 이상'),(27,'팔이에요','8이에요'),(28,'숫자 팔을','숫자 8을'),(29,'숫자 일,','숫자 1,'),(29,'다 팔을','다 8을')]:
  if k==j:
   assert a in s
   s=s.replace(a,b)
 return s
def split():
 breaks={int(k):v for k,v in rec['subtitleBreaks'].items()}
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  if i in breaks:
   k,e=breaks[i]
   if i==26:k='7 이상'
   words=read(blind/'asr'/('c%03d.json'%i))['words']
   pos=ko.index(' '+k)+1
   import re
   clean=lambda s:re.sub(r'[^가-힣a-zA-Z0-9]','',s)
   # Exact blind prefixes for the observed readings, without subword interpolation.
   forms={int(k):v for k,v in rec['prefixes'].items()}
   target=clean(forms.get(i,ko[:pos]))
   j,=[j for j in range(1,len(words)) if clean(''.join(w['text'] for w in words[:j]))==target]
   a,z=words[j]['timestamp'];l,b=words[j-1]['timestamp'];assert 0<=l<b<=a<z<=c['samples']/24000,(i,j,a,z,l,b)
   middle=start+round(60*a);assert min(end-middle,middle-start)>=55,(i,j,a,middle-start,end-middle)
   other=en.index(' '+e)+1
   out.append(dict(id=i,start=start,end=middle,ko=ko[:pos].strip(),en=en[:other].strip()))
   start=middle;ko=ko[pos:];en=en[other:]
   if i==29:
    extra=rec['extraBreak']
    pos=ko.index(' '+extra['ko'])+1;other=en.index(' '+extra['en'])+1
    edge,=[p for p in rec['wordEdges'] if p['id']==29 and p['word']['text'].strip()=='둘']
    assert edge['word']==words[edge['wordIndex']] and edge['frame']==c['start']+timeline['draw']['equal']
    assert min(edge['frame']-start,end-edge['frame'])>=55
    out.append(dict(id=i,start=start,end=edge['frame'],ko=ko[:pos].strip(),en=en[:other].strip()))
    start=edge['frame'];ko=ko[pos:];en=en[other:]
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==36+len(breaks)+1 and out[-1]['end']==timeline['frames']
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
sections={'G1':'발걸음을 하나씩 전부 보낼까요?','G2':'만약 일꾼이 수백 명이라면?','G3':'명령이 도착할 시간을 어떻게 벌까?','G4':'같은 조건에서 같은 명령을 실행해요','D1':'한 개뿐인 열쇠를 둘 다 받는다면?','D2':'내가 누른 대로 먼저 움직여도 될까?','D3':'200명에게 명령 하나만 보내 봅시다','D4':'새소리 하나가 보상을 바꾼다면?','D5':'다 같이 기다리는 이유'}
badges={3:'같은 열쇠를 향해 다가가는 두 사람',4:'각자 먼저 집었다고 보고하면',5:'하나가 둘이 되는 모순',6:'거짓 보고도 가려내기 어려워요',7:'결과를 보내지 않고 행동을 요청해요',8:'가까이 있는지 확인하고 하나만 지급',9:'뒤의 요청은 받을 수 없어요',10:'답을 받은 뒤에만 움직인다면',11:'위쪽의 출발을 보세요',12:'같은 버튼을 동시에 누른 두 화면',13:'닫힌 문 소식이 늦게 도착해요',14:'같은 순간을 다르게 계산한 두 화면',15:'확인된 위치에서 다시 시작',16:'처음 이동 이후의 입력은 따로 보관',17:'새 위치에 입력을 다시 적용해요',20:'두 화면의 출발 위치를 맞춥니다',21:'선착장으로 이동하라는 명령 하나',22:'몇 번째에 움직일지도 맞춰요',23:'같은 규칙으로 따로 계산한 화면',24:'가끔 두 개씩 나오는 보너스',25:'무작위 결과가 서로 다르면',26:'같은 순서로 숫자를 꺼내 봅시다',27:'양쪽 다 첫 번째 숫자 3을 썼어요',28:'소리를 고르느라 차례가 밀렸어요',29:'두 번째 뽑기 직전부터 다시 비교',32:'록스텝  ·  차례를 맞춰 함께 실행',33:'예시  ·  한쪽의 명령이 늦었다면',34:'한 명의 반응과 수백 명의 통신량'}
def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'에이지 오브 엠파이어 2',72,white);text(d,540,238,'수백 명이 발을 맞추는 법',77,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49;words=s.split()
 if font(z,False).getlength(s)>794:
  lines=min([[' '.join(words[:j]),' '.join(words[j:])] for j in range(1,len(words))],key=lambda a:max(font(z,False).getlength(v) for v in a)+(120 if a[1].split()[0] in ['수','게','때','건','더','데도','할지','칸','칸에서','가지에','개면','비친','싶은','원본을'] else 0)+(240 if a[0].split()[-1] in ("두","한","열","네","세","숲은","산은","때","옅게") else 0))
 else:lines=[s]
 manual={1:['에이지 오브 엠파이어 2에서,','일꾼들이 걷고 있죠?'],6:['누가 거짓말로 아이템을 얻었다고 해도','걸러 내기 어려워요.'],9:['두 번째 요청이 왔을 땐','이미 빈자리예요.']}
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
  # Keep the tips outside both small groups. Coordinates are in the square game panel.
  follow={1:[(38,245,414),(74,300,424),(106,308,446),(154,324,479),(202,341,501)],18:[(3580,293,680),(3610,301,676),(3640,296,693),(3670,279,694),(3700,296,701)],19:[(3725,348,760),(3730,343,776),(3760,304,793),(3790,272,807),(3820,245,821)]}
  for a,v in zip(follow.get(i,[]),follow.get(i,[])[1:]):
   if a[0]<=n<v[0]:
    t=(n-a[0])/(v[0]-a[0]);x,y=(round(a[z]+t*(v[z]-a[z]))for z in [1,2]);d=ImageDraw.Draw(b)
    s=67 if i!=19 else 83
    rect=(x-s,y-s,x+s,y+s)
    d.ellipse(rect,outline=navy,width=13)
    d.ellipse((x-s+3,y-s+3,x+s-3,y+s-3),outline='#71ffe6',width=7)
  if i in (1,36):
   alpha=min(1,j/12,(c['count']-j-1)/12);img=cat('puzzled' if i==1 else 'relief')
   b.paste(img,(803,98),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
  return b
 n=c['unityStart']+j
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
  if c['id'] in range(1,37):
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
 g=guard();ticket=g.SingleWorker(W/'encode021-worker.json');ticket.acquire()
 try:
  with reserve('encode-021'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid021.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
