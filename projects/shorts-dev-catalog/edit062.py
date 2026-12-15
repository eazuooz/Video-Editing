"""062 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
from grid062 import grid
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/062-assembly-source.json');b=Q/'062';h=rec['plan']
plan=read(planpath(62))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(62))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid062.py')+sha(P/'trials/062-assembly-source.json')).encode()).hexdigest()[:16]
dest=W/('edition062-'+key);media=A/'062'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'
def check_inputs():
 assert locked(62)[1]==h and verify(62,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/062-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(62,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/'game.mp4')==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/062-input.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or a['sourcePts']<=b['sourcePts'] for a,b in zip(game['frames'],game['frames'][1:]))
 assert sha(P/'rush062.py')==game['impl'] and sha(P/'film062.py')==engine['inputs']['runner']
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['gridSource']==sha(P/'grid062.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-062'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';fx=media/'fx.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);taps=np.zeros(n,np.float32);details=[]
  for c in cues:
   f=A/'062'/c['file'];assert sha(f)==c['sha256']
   x,sr=sf.read(f,dtype='float32');assert sr==24000 and len(x)==c['samples']
   blocks=x[:len(x)//480*480].reshape(-1,480)
   db=10*np.log10(np.mean(blocks*blocks,axis=1)+1e-10)
   active=blocks[db>max(-48,db.max()-25)]
   wanted=-21.5-float(10*np.log10(np.mean(active*active)+1e-10))
   gain=min(10,max(-10,wanted),-1-20*math.log10(abs(x).max()))
   a=(c['start']+c['lead'])*400;voice[a:a+len(x)]=x*10**(gain/20)
   details.append(dict(id=c['id'],source=sha(f),gain=round(gain,3),samples=len(x)))
   # Short original tones signal switches in the model, never game audio.
   # Each change uses the first frame that displays the requested simulation tick.
   ticks={4:[(64,440)],10:[(0,494)],12:[(0,392)],16:[(64,523)],19:[(0,587)],20:[(0,440)],
          23:[(64,494)],24:[(64,523)],26:[(64,587)],28:[(64,659)],29:[(64,784)],
          42:[(0,392)],43:[(0,440)],47:[(64,392)],48:[(64,494)],53:[(64,523)],
          55:[(64,587)],62:[(64,659)],69:[(64,330)],74:[(64,659)]}
   accents={}
   for target,hz in ticks.get(c['id'],[]):
    from grid062 import trace
    frames=trace(engine['folder'])
    matches=[v for tag,v,z in c['views'] if int(frames[z]['tick'])==target]
    assert matches,(c['id'],target)
    accents.setdefault(c['id'],[]).append((matches[0],hz))
   for frame,freq in accents.get(c['id'],[]):
    pos=(c['start']+frame)*800;t=np.arange(7200)/48000
    taps[pos:pos+len(t)]=.027*np.sin(2*np.pi*freq*t)*np.exp(-t*28)*np.minimum(1,t*390)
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
   ff('-i',mix,'-af',f'volume={corr}dB','-c:a','aac','-b:a','256k',m)
   final=measure(m)
   if float(final['input_tp'])<=-1.5:break
   corr+=-1.85-float(final['input_tp'])
  assert float(final['input_tp'])<=-1.5
  shutil.copyfile(m,music)
  store(out,dict(plan=h,items=details,voice=sha(raw),music=sha(M),effect=sha(fx),gainDb=gain,correction=corr,final=final,mix=sha(mix),frames=n,aac=sha(music)))
  print('Voice and music',n,final['input_i'],final['input_tp'])
english={3: 'Where the blue craft sat near the bottom,', 5: 'Here is our map from above.', 16: 'Lift a single tile out of the road.', 18: 'Put copies in the other cells', 21: 'How many tiles right? How many up?', 25: 'It moves without changing shape.', 28: 'We can rotate it around the center', 38: 'One affine transformation', 39: 'cannot bring those parallel sides together.', 41: 'Think of an old TV with a picture tube.', 43: 'then drops to the next row.', 48: 'Stretch four map tiles across the screen.', 53: 'Higher rows read farther into the map.', 57: 'Two tiles out of twelve', 58: 'cover just one sixth of the screen.', 59: 'That is a third of the width near the van.', 65: 'turn the rows we read from the map, too.', 70: 'How did the F-Zero team solve that?'}
def written(line,lang):
 return english.get(line['id'],line['en']) if lang=='en' else line[lang]
def split():
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==76 and out[-1]['end']==timeline['frames']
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
sections={
 'G1':'파란 기체와 출발선을 비교해요','D1':'움직이는 건 차일까요, 도로일까요?',
 'D2':'지도 전체를 줄였을 때 생기는 문제','G2':'체크무늬는 어떻게 커질까요?',
 'D3':'길을 이루는 작은 조각','D4':'점 하나를 숫자 두 개로 표시해요','D5':'한꺼번에 바꿀 때 남는 것',
 'G3':'코너를 돌 때 길의 양옆을 보세요','D6':'배경 한 장을 나눠 보면?',
 'D7':'가까운 길이 넓어 보이는 이유','G4':'빨간 점 사이가 어떻게 변하죠?',
 'D8':'먼 길의 폭은 얼마나 될까요?','D9':'가로줄을 모으면 길이 돼요',
 'G5':'배경은 얼마나 움직일까요?','D10':'길 아래에 도시가 생긴 이유','G6':'틈으로 보인 건 뭐였을까요?'}
experiments=[
 ('우편차와 지도','출발선'),('한꺼번에 축소','폭 비교'),('타일','반복 배치'),
 ('좌표','평행 이동'),('아핀 변환','나란한 변'),('가로줄','화면 그리기'),
 ('가까운 줄','네 칸'),('먼 줄','열두 칸'),('한 줄씩','방향 바꾸기'),('높이 차이','떠 있는 길')]
from score062 import VIEWS
badges={i:f'{v:02}   {experiments[v-1][0]}   ·   {experiments[v-1][1]}' for i,v in VIEWS.items()}
def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'에프제로의 평평한 도로가',61,white)
 text(d,540,238,'멀수록 좁아 보이는 이유',68,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49
 breaks={1: '에프제로의', 2: '평면인데', 3: '아래', 4: '우편차를', 5: '내려다보면', 7: '앞으로', 8: '뭐가', 9: '있는', 10: '앞이랑', 11: '그림을', 12: '도로까지', 13: '이번엔', 14: '오니까', 15: '한 장을', 16: '도로', 17: '조각을', 18: '조각을', 19: '길도', 20: '모서리에', 21: '칸,', 22: '위치를', 23: '점을', 24: '반 칸', 25: '그대로', 26: '가로로만', 27: '정사각형이', 28: '잡고', 29: '옆으로', 30: '변화를', 31: '그런데', 32: '선은', 33: '돌면', 34: '여전히', 35: '지도에도', 36: '지도를', 37: '밑에서', 38: '변환', 39: '양옆을', 40: '어디를', 41: '화면을', 42: '점이', 43: '줄로', 44: '패미컴의', 45: '지도를', 46: '설정을', 47: '앞의', 48: '네 칸을', 49: '도로는', 50: '화면의', 51: '점이', 52: '작고', 53: '가로줄은', 54: '열두 칸을', 55: '폭에', 56: '여전히', 57: '중', 58: '육분의 일만', 59: '비교하면', 60: '한 줄씩', 61: '갈수록', 62: '길이', 63: '길은', 64: '방향을', 65: '줄도', 66: '도로는', 67: '건물은', 68: '지도에', 69: '바닥에', 70: '개발진은', 71: '시연에선', 72: '돌아가는', 73: '일일이', 74: '도로를', 75: '때', 76: '틈으로'}
 if c['id'] in breaks and font(z,False).getlength(s)>655:
  at=s.index(breaks[c['id']]+' ')+len(breaks[c['id']])
  lines=[s[:at],s[at+1:]]
 else:lines=[s]
 while max(font(z,False).getlength(a) for a in lines)>808:z-=1
 assert z>=42 and ' '.join(lines)==s,(s,z)
 w=math.ceil(max(font(z,False).getlength(a) for a in lines)/2)+24;ht=32*len(lines)+14
 d.rectangle((554-w,2062-ht,554+w,2062+ht),'#073c32')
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
  if i in (1,76):
   alpha=min(1,j/12,(c['count']-j-1)/12)
   img=cat('puzzled' if i==1 else 'relief').resize((116,116),Image.Resampling.LANCZOS)
   b.paste(img,(54,102),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
  return b
 b=Image.new('RGB',(984,984),navy)
 b.paste(badge(i),(0,0))
 b.paste(grid(c,j,engine),(41,82))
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
  if c['id'] in range(1,77):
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
 g=guard();ticket=g.SingleWorker(W/'encode062-worker.json');ticket.acquire()
 try:
  with reserve('encode-062'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid062.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-062'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
