"""056 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
from grid056 import grid
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/056-assembly-source.json');b=Q/'056';h=rec['plan']
plan=read(planpath(56))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(56))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid056.py')+sha(P/'trials/056-assembly-source.json')).encode()).hexdigest()[:16]
dest=W/('edition056-'+key);media=A/'056'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'
def check_inputs():
 assert locked(56)[1]==h and verify(56,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/056-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(56,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/'game.mp4')==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/056-input.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or a['sourcePts']<=b['sourcePts'] for a,b in zip(game['frames'],game['frames'][1:]))
 assert sha(P/'rush056.py')==game['impl'] and sha(P/'film056.py')==engine['inputs']['runner']
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['gridSource']==sha(P/'grid056.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-056'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';fx=media/'fx.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);taps=np.zeros(n,np.float32);details=[]
  for c in cues:
   f=A/'056'/c['file'];assert sha(f)==c['sha256']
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
   ticks={4:[(36,494),(72,392)],13:[(48,392)],22:[(72,554)],28:[(1,523),(48,392)],
          33:[(48,392)],35:[(48,587)],43:[(48,440)],47:[(48,494)],49:[(48,494)],
          50:[(48,392)],53:[(72,523)],55:[(72,587)],58:[(72,523)]}
   accents={}
   for target,hz in ticks.get(c['id'],[]):
    from grid056 import trace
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
def written(line,lang):
 return line[lang]
def split():
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==60 and out[-1]['end']==timeline['frames']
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
sections={'G1':'공중에서 주어진 짧은 기회','D1':'올라갈 때와 내려올 때','G2':'발판도 움직이면 어떨까요?','D2':'더 빨리 다시 뛰려면?','G3':'턱을 넘을 만큼 뛰려면?','D3':'버튼을 누르는 시간과 높이','G4':'좁은 발판에 닿으려면?','D4':'꼭대기에서 생기는 여유','D5':'같은 조작으로 어디까지 갈까?','G5':'다음 순간 발은 어디에?','D6':'첫 단계  ·  속도 바꾸기','D7':'다음 단계  ·  위치 구하기','D8':'점이 포물선보다 낮은 이유','D9':'계산 횟수와 그림 수','G6':'짧은 여유가 착지를 바꿔요'}
badges={3:'발과 바닥이 만나는 곳',4:'오른쪽으로 뛰는 모습',5:'바닥에 다시 닿을 때까지',6:'오른쪽 끝의 점을 보세요',7:'한 번 뛰는 데 걸린 시간',
10:'비교 실험  ·  바닥 고정',11:'주황색이 더 빨리 떨어지려면?',12:'같은 출발 속도',13:'꼭대기에서 0.25초 뒤',14:'두 시계가 멈추는 순간',15:'바닥에 닿아야 다시 뛴다면',
18:'비교 실험  ·  높이 조절',19:'하늘색의 속도가 줄어들어요',20:'주황색의 속도를 보세요',21:'초속 4m로 출발',22:'같이 출발한 두 발밑 점',23:'두 최고 높이를 비교해요',
25:'주인공의 궤적을 살펴봐요',26:'셀레스트의 원리를 단순화한 실험',27:'꼭대기에 가까워질수록',28:'두 색이 바뀌는 순간',29:'다시 빠르게 떨어지면 원래대로',
30:'비교 실험  ·  착지 조절',31:'두 사람의 가로 속도는 같아요',32:'초록 칸이 목표예요',33:'0.5초 뒤 오른쪽은 아직 공중',34:'왼쪽 점과 초록 칸의 틈',35:'왼쪽이 멈춘 뒤의 움직임',36:'시간이 늘면 더 멀리 갈 수 있어요',
39:'중력은 처음처럼 일정하게',40:'위쪽은 양수예요',41:'위로 가는 속도가 줄어들어요',42:'계산 간격은 1초의 4분의 1',43:'화살표가 짧아지는 만큼',44:'발을 움직일 준비가 됐어요',
45:'시간을 곱하면 이동 거리',46:'0.25초가 지나면?',47:'높이가 50cm 늘어요',48:'위로 가는 속도가 0이 되면?',49:'높이 변화도 0이에요',50:'아래쪽은 음수예요',
51:'발밑 점과 흰 점의 차이',52:'시작할 때보다 느린 값',53:'이전의 두 점을 이은 선과 비교',54:'같은 시간 안에 네 번 계산',55:'점이 촘촘해진 뒤를 보세요',
56:'순서가 중요해요',57:'새 속도로 한 걸음',58:'계산과 화면 표시를 따로'}
def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'셀레스트',61,white)
 text(d,540,238,'점프 꼭대기에서 왜 중력을 줄일까?',68,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49
 breaks={1: '왜', 2: '중력을', 3: '발밑의', 4: '가면서', 5: '빼고', 6: '높이로', 7: '초,', 8: '발판은', 9: '재면', 10: '바닥은', 11: '중력을', 12: '높이까지', 13: '주황색이', 14: '시간이', 15: '점프를', 17: '높이는', 18: '누르는', 19: '뛰자마자', 20: '더', 21: '동안', 22: '시작하니까', 23: '눌러도', 24: '발판에', 25: '제작진은', 26: '채로', 27: '속력이', 28: '구간에서', 29: '직전과', 30: '각자', 31: '오른쪽으로', 32: '점이', 33: '그대로면', 35: '쪽은', 36: '사이에', 37: '모습을', 38: '발을', 39: '뛰던', 40: '미터씩', 41: '초에', 42: '동안에는', 43: '일이니까', 44: '속도는', 45: '속도에', 46: '초면', 47: '올리고', 48: '계산하면', 49: '점도', 50: '속도가', 51: '선은', 52: '속도로', 53: '간격을', 54: '이번엔', 55: '계산하면', 56: '바꿔서', 57: '오일러', 58: '사이에도', 59: '작은', 60: '떠서'}
 if c['id'] in breaks:
  at=s.index(breaks[c['id']]+' ')+len(breaks[c['id']])
  lines=[s[:at],s[at+1:]]
 else:lines=[s]
 while max(font(z,False).getlength(a) for a in lines)>808:z-=1
 assert z>=42 and ' '.join(lines)==s,(s,z)
 w=math.ceil(max(font(z,False).getlength(a) for a in lines)/2)+24;ht=32*len(lines)+14
 d.rectangle((554-w,2056-ht,554+w,2056+ht),'#073c32')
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
  if i in (1,60):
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
  if c['id'] in range(1,61):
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
 g=guard();ticket=g.SingleWorker(W/'encode056-worker.json');ticket.acquire()
 try:
  with reserve('encode-056'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid056.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-056'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
