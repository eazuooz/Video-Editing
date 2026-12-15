"""063 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
from grid063 import grid
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/063-assembly-source.json');b=Q/'063';h=rec['plan']
plan=read(planpath(63))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(63))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid063.py')+sha(P/'trials/063-assembly-source.json')).encode()).hexdigest()[:16]
dest=W/('edition063-'+key);media=A/'063'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'
def check_inputs():
 assert locked(63)[1]==h and verify(63,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/063-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(63,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/read(D/'game'/plan['clip']/'evidence.json')['name'])==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/063-input.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or a['sourcePts']<=b['sourcePts'] for a,b in zip(game['frames'],game['frames'][1:]))
 assert sha(P/'rush063.py')==game['impl'] and sha(P/'film063.py')==engine['inputs']['runner']
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['gridSource']==sha(P/'grid063.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-063'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';fx=media/'fx.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);taps=np.zeros(n,np.float32);details=[]
  for c in cues:
   f=A/'063'/c['file'];assert sha(f)==c['sha256']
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
   ticks={5:[(64,392)],14:[(64,440)],19:[(64,523)],23:[(64,440)],24:[(64,494)],
          27:[(64,659)],28:[(64,587)],29:[(64,494)],33:[(64,440)],40:[(0,523)],
          45:[(64,392)],50:[(64,440)],51:[(64,523)],52:[(64,659)],59:[(64,392)],
          64:[(64,523)],67:[(64,587)],72:[(64,494)],76:[(64,659)]}
   accents={}
   for target,hz in ticks.get(c['id'],[]):
    from grid063 import trace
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
english={4:'Join the windshield to the roof',5:'with straight lines and you get a corner.',
 9:'In osu!, you hold and follow a path',10:'called a slider.',14:'Where is the halfway point?',
 18:'Linear interpolation finds a point this way.',20:'Go straight up to that point and back down,',
 21:'and you get the same sharp corner.',22:'How far below the tip will the curve go?',
 23:'Go halfway up the left side',24:'and halfway down the right.',
 35:'The right one moves down from the tip.',36:'Go a quarter along the new line, too.',
 41:'Raise the top point and the curve follows.',48:'Add a fourth point. Stagger the inner two.',
 50:'Use the same fraction on all three segments,',51:'then mark two points between them,',
 65:'Drawing tools use the same idea.',69:'the motion can be different.',
 70:'Time runs along the horizontal axis.',73:'the blue car has moved four squares,',
 74:'but the red car has moved just two and a half.',75:'The red car starts slowly, speeds up,',
 76:'then slows down near the finish.'}
def written(line,lang):
 return english.get(line['id'],line['en']) if lang=='en' else line[lang]
def split():
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==79 and out[-1]['end']==timeline['frames']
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
 'G1':'커서가 지나갈 길을 먼저 보세요','D1':'차 지붕에 모서리가 생긴다면?',
 'G2':'누르고 따라가는 길의 이름','D2':'두 점 사이에서 시작해요',
 'D3':'가운데 점까지 가면 생기는 문제','D4':'두 중점을 다시 이으면?',
 'G3':'움직이는 점 하나와 길 전체','D5':'절반을 4분의 1로 바꾸면?',
 'D6':'닿지 않아도 모양을 바꿀 수 있어요','G4':'한 번 더 휘려면?',
 'D7':'세 번에 걸쳐 점을 이어요','G5':'굽은 정도만 바꿀 수 있을까요?',
 'D8':'출발하는 방향을 바꾸는 법','D9':'글자와 그림에 숨어 있는 곡선',
 'D10':'같은 길에서 달라지는 속도','G6':'길의 모양과 이동 속도를 따로 정해요'}
experiments=[
 ('차체 설계','꺾이는 지점'),('두 점','사이 찾기'),('세 점','꺾인 길'),
 ('구슬 두 개','가운데 찾기'),('같은 비율','한 점의 자취'),('조절점','높이 바꾸기'),
 ('점 네 개','세 번 잇기'),('조절점','방향 바꾸기'),('글자와 그림','윤곽선'),
 ('자동차 두 대','시간과 거리')]
from score063 import VIEWS
badges={i:f'{v:02}   {experiments[v-1][0]}   ·   {experiments[v-1][1]}' for i,v in VIEWS.items()}
def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'오스의 구불구불한 길',61,white)
 text(d,540,238,'점 몇 개로 그리는 법',68,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49
 breaks={3: '옆모습을', 5: '이으면', 6: '만들려면', 7: '기술자', 8: '때', 9: '채', 11: '그리는', 14: '사이를', 16: '처음부터', 17: '자리에', 18: '이렇게', 19: '위에', 22: '꼭대기를', 27: '절반에', 28: '꼭대기는', 29: '구슬은', 30: '커서가', 31: '전체를', 32: '모두', 33: '전부', 34: '구슬은', 35: '구슬은', 36: '선에서도', 37: '계속', 38: '구슬이', 40: '이름은', 41: '당기면', 42: '찍고', 45: '서면', 46: '길은', 47: '반대로', 48: '놓고', 50: '비율로', 53: '점이', 54: '휘었다가', 55: '삼차', 56: '휘는', 57: '옮겨야', 60: '때의', 61: '지붕도', 62: '부분을', 63: '선을', 64: '채우면', 67: '곡선을', 69: '다르게', 70: '그래프에선', 71: '세로는', 72: '시간의', 75: '천천히,', 76: '다시', 78: '모양과', 26: '구슬을', 65: '도구에도', 79: '따로'}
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
  if i in (1,79):
   alpha=min(1,j/12,(c['count']-j-1)/12)
   img=cat('puzzled' if i==1 else 'relief').resize((116,116),Image.Resampling.LANCZOS)
   b.paste(img,(51,184),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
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
  if c['id'] in range(1,80):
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
 g=guard();ticket=g.SingleWorker(W/'encode063-worker.json');ticket.acquire()
 try:
  with reserve('encode-063'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid063.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-063'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
