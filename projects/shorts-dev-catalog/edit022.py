"""022 local v3 master. Captions follow real ASR word boundaries in longer explanations."""
from narrate import *
from grid022 import grid,trace
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/022-assembly-source.json');b=Q/'022';h=rec['plan']
plan=read(planpath(22))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['pilot']['plan']==sha(planpath(22))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid022.py')+sha(P/'trials/022-assembly-source.json')).encode()).hexdigest()[:16]
dest=W/('edition022-'+key);media=A/'022'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'
retake=evidence(dict(path='film022-01ba4c6bedea55eb.json',sha256='f376f42bd1be6d78fa2ed71eae1d9c6d02bf00b9371704d515e673019ee76543'))
def check_inputs():
 assert locked(22)[1]==h and verify(22,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/022-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(22,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:v['crop']for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/'game.mp4')==plan['gameShots']['G1']['sha256']
 assert game['cut']['driver']==sha(P/'settle022.py') and game['cut']['baseSha']==sha(b/game['cut']['baseReceipt'])
 assert edit['originalSpeed'] and edit['startAdjustmentFrames']=={'G2':-23}
 changed=game['cut']['changedSourcePts']
 assert changed=={'12':[x-23*256 for x in cues[11]['sourcePts']]} and changed['12'][0]==int(478.55*15360)
 src=[p for c in cues for p in changed.get(str(c['id']),c.get('sourcePts',[]))]
 assert src==[r['sourcePts']for r in game['frames']]==sorted(set(src))
 assert sha(P/'rush022.py')==game['impl'] and sha(P/'CatalogQuarry022.cs.txt')==engine['inputs']['source']
 assert len(game['frames'])+len(engine['hashes'])==timeline['frames']==7473
 assert engine['inputs']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert retake['inputs']['driver']==sha(P/'align022.py') and retake['inputs']['cut']==sha(P/'trials/022-assembly-source.json')
 assert retake['inputs']['starts']=={'13':0,'14':214,'29':452}
 for v in [engine,retake]:
  assert sha(Path(v['folder'])/'trace.csv')==v['trace'] and v['inputs']['source']==engine['inputs']['source']
  assert v['inputs']['timing']==game['timing']==rec['timing']['sha256']
  score=v['inputs']['score'];assert sha(W/('score-'+score[:20]+'.csv'))==score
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
 with reserve('mix-022'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';fx=media/'fx.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);taps=np.zeros(n,np.float32);details=[]
  for c in cues:
   f=A/'022'/c['file'];assert sha(f)==c['sha256']
   x,sr=sf.read(f,dtype='float32');assert sr==24000 and len(x)==c['samples']
   blocks=x[:len(x)//960*960].reshape(-1,960)
   db=10*np.log10(np.mean(blocks*blocks,axis=1)+1e-10);active=db[db>db.max()-25]
   wanted=-21.5-float(np.median(active))
   gain=min(10,max(-10,wanted),-1-20*math.log10(abs(x).max()))
   a=c['start']*400;voice[a:a+len(x)]=x*10**(gain/20)
   details.append(dict(id=c['id'],source=sha(f),gain=round(gain,3),samples=len(x)))
   # Physical deliveries and the actual six-stone stop, measured on the new take.
   ticks={7:218,9:57,11:105,14:12,16:36,22:0,23:170,24:128,29:66,32:106}
   if c['id'] in ticks:
    offset=ticks[c['id']]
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
 # These two English subtitle alternatives follow the heard clause order.
 alt={7:'They walk at the same speed. With two stones per load, five trips do it.',8:'Five stones remain on the left. What if we could save time on the next job too?',21:'No other path? Even players who only want a boat ride must make ten trips.',24:'If you like to take your time gathering supplies and cross safely, you can build a bridge.'}
 return alt.get(line['id'],line[lang]) if lang=='en' else line[lang]
def split():
 import re
 clean=lambda s:re.sub(r'[^가-힣a-zA-Z0-9]','',s)
 breaks={1:('어느','and at'),4:('다리','Each'),5:('다 지으려면','That'),6:('돌을','A cart'),7:('수레에','With two'),8:('다음','What'),10:('그럼','What'),11:('이제','The worker'),14:('그런데','Who'),16:('운반까지','so'),17:('오른쪽','see'),18:('저 출구에','what'),21:('배를','Even'),24:('다리를','you can'),25:('다리를','I decide'),26:('열 번씩','Both have'),28:('한 칸씩','adds'),30:('오른쪽','On the right'),31:('한 칸이','and you'),32:('이렇게','Even'),34:('이제','Now')}
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  if i in breaks:
   k,e=breaks[i];pos=ko.index(' '+k)+1;other=en.index(' '+e)+1
   words=read(blind/'asr'/('c%03d.json'%i))['words']
   target=clean(ko[:pos].replace('다섯 개가','5개가'))
   matches=[j for j in range(1,len(words)) if clean(''.join(w['text']for w in words[:j]))==target]
   assert len(matches)==1,(i,target,words)
   j=matches[0];a,z=words[j]['timestamp'];u,v=words[j-1]['timestamp']
   assert 0<=u<v<=a<z<=c['samples']/24000,(i,j,u,v,a,z)
   middle=start+round(60*a);assert min(end-middle,middle-start)>=55,(i,j,a)
   out.append(dict(id=i,start=start,end=middle,ko=ko[:pos].strip(),en=en[:other].strip()))
   start=middle;ko=ko[pos:];en=en[other:]
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==34+len(breaks) and out[-1]['end']==timeline['frames']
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
sections={'G1':'덜 일하고도 더 하고 싶은 이유','D1':'첫 번째 보상은 다음 일을 줄여 줍니다','D2':'내가 옮기지 않아도 된다면?','G2':'채굴기를 작동시키려면?','D3':'기계가 움직여도 남은 일이 있어요','G3':'출구 옆에 무엇을 놓을까요?','D4':'다리는 꼭 만들어야 할까요?','D5':'똑같이 열 번을 오가도 달라요','G4':'처음 질문으로 돌아갑니다','G5':'손을 놓으면 다음 연결이 보여요'}
badges={3:'실험 1  ·  저 멀리 부두까지 가려면?',4:'아래쪽 돌무더기를 보세요',5:'왼쪽  ·  직접 나르는 사람',6:'오른쪽  ·  수레를 받은 사람',7:'같은 속도, 같은 거리',8:'같은 시간 동안 배달한 돌의 수',9:'실험 2  ·  운반대를 놓으면?',10:'오른쪽 사람을 따라가 보세요',11:'길을 정하는 동안에도 돌은 움직여요',13:'실험 3  ·  출구 옆에 빈 상자를 놓으면?',14:'가공 장치는 아직 뒤에 있어요',15:'상자와 기계의 위치를 바꿔 볼게요',16:'이제 사람이 옮길 필요가 없어요',19:'실험 4  ·  목표는 배를 타는 것',20:'다른 길 없이 다리만 놓을 수 있다면?',21:'돌 한 개에 한 번씩 왕복합니다',22:'오른쪽 강물 위를 보세요',23:'먼저 건너는 사람을 따라가 보세요',24:'왼쪽은 모아 둔 돌로 다리를 놓아요',25:'같은 목적지, 서로 다른 선택',26:'실험 5  ·  이번에는 둘 다 맨손',27:'왼쪽은 돌 열 개를 다 모은 뒤에',28:'오른쪽 다리가 먼저 자랍니다',29:'여섯 번째 돌이 도착하는 순간',30:'같은 노력으로 보게 되는 차이',31:'다음 한 칸까지 얼마나 남았을까요?',32:'두 개 더 쌓일 때마다 한 칸씩'}
def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'팩토리오의 공장은',77,white);text(d,540,238,'왜 자꾸 키우고 싶을까?',77,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49;words=s.split()
 if font(z,False).getlength(s)>794:
  lines=min([[' '.join(words[:j]),' '.join(words[j:])] for j in range(1,len(words))],key=lambda a:max(font(z,False).getlength(v) for v in a)+(120 if a[1].split()[0] in ['수','게','때','건','더','데도','할지','칸','칸에서','가지에','개면','비친','싶은','원본을'] else 0)+(240 if a[0].split()[-1] in ("두","한","열","네","세","숲은","산은","때","옅게") else 0))
 else:lines=[s]
 manual={2:['일을 덜 하게 되는데,','왜 공장은 더 키우고 싶을까요?'],3:['여기 두 사람이','강 건너 부두까지 가려고 해요.'],13:['그런데 기계 앞에 빈 상자가 있으면','어떻게 될까요?'],20:['배를 타려면 저 다리를','무조건 완성해야 한다고 해 볼게요.']}
 if c['id'] in manual:lines=manual[c['id']]
 if s.startswith('그런데 누가'):lines=['그런데 누가 저 뒤에 있는','기계로 옮겨 주죠?']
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
  if i in (1,34):
   alpha=min(1,j/12,(c['count']-j-1)/12);img=cat('puzzled' if i==1 else 'relief')
   b.paste(img,(795,98),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
  return b
 pick=retake['inputs']['starts'].get(str(i))
 take=engine if pick is None else retake
 n=(c['unityStart'] if pick is None else pick)+j
 name=f'{n:06}.jpg';f=Path(take['folder'])/name
 assert sha(f)==take['hashes'][name]
 with Image.open(f) as frame:
  b=Image.new('RGB',(984,984),navy)
  b.paste(badge(i),(0,0))
  b.paste(grid(frame.convert('RGB').resize((902,902),Image.Resampling.LANCZOS),i,n,take),(41,82))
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
  if c['id'] in range(1,35):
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
 g=guard();ticket=g.SingleWorker(W/'encode022-worker.json');ticket.acquire()
 try:
  with reserve('encode-022'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid022.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-022'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
