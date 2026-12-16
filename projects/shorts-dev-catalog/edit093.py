"""093 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
from grid093 import grid
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/093-assembly-source-v2.json');b=Q/'093';h=rec['plan']
plan=read(planpath(93))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(93))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid093.py')+sha(P/'trials/093-assembly-source-v2.json')).encode()).hexdigest()[:16]
dest=W/('edition093-'+key);media=A/'093'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'

def check_inputs():
 assert sha(P/'grid093.py')==evidence(rec['grid'])['header']['grid']
 assert locked(93)[1]==h and verify(93,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/093-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(93,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/read(D/'game'/plan['clip']/'evidence.json')['name'])==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/093-input-v1.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or b['sourcePts']-a['sourcePts'] ==256 for a,b in zip(game['frames'],game['frames'][1:]))
 import timing093
 for key,take in plan['gameShots'].items():
  shot_pts=take['cuts'][0]['pts']
  out=[r['sourcePts'] for r in game['frames'] if r['shot']==key]
  timing093.validate(shot_pts,out)
 assert sha(P/'rush093.py')==game['impl'] and sha(P/'film093.py')==engine['inputs']['runner']
 assert edit['detailSource']==sha(P/'focus093.py') and len(src)==1116
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['simulation']==sha(P/'pulse093.py')==engine['config']['model'] and rec['layout']==sha(Path(__file__))
 assert rec['gridSource']==sha(P/'grid093.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-093'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);details=[]
  for c in cues:
   f=A/'093'/c['file'];assert sha(f)==c['sha256']
   x,sr=sf.read(f,dtype='float32');assert sr==24000 and len(x)==c['samples']
   blocks=x[:len(x)//480*480].reshape(-1,480)
   db=10*np.log10(np.mean(blocks*blocks,axis=1)+1e-10)
   active=blocks[db>max(-48,db.max()-25)]
   wanted=-21.5-float(10*np.log10(np.mean(active*active)+1e-10))
   gain=min(10,max(-10,wanted),-1-20*math.log10(abs(x).max()))
   a=(c['start']+c['lead'])*400;voice[a:a+len(x)]=x*10**(gain/20)
   details.append(dict(id=c['id'],source=sha(f),gain=round(gain,3),samples=len(x)))
  sf.write(raw,voice,24000,subtype='FLOAT')
  l=measure(raw);gain=-16-float(l['input_i'])
  filters=(f'[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain}dB,asplit=2[vo][key];'
   f'[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=-15.67dB,atrim=end_sample={n},afade=t=in:d=0.18,afade=t=out:st={n/48000-.75}:d=0.75[bg];'
   '[bg][key]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=280:makeup=1[duck];'
   f'[vo][duck]amix=inputs=2:normalize=0,atrim=end_sample={n},alimiter=limit=0.78:level=false:latency=true[mix]')
  ff('-i',raw,'-stream_loop','-1','-ss','13','-i',M,'-filter_complex',filters,'-map','[mix]','-c:a','pcm_f32le',mix)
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
  store(out,dict(plan=h,items=details,voice=sha(raw),music=sha(M),gainDb=gain,correction=corr,final=final,mix=sha(mix),frames=n,aac=sha(music)))
  print('Voice and music',n,final['input_i'],final['input_tp'])
english={4: 'The glow is still there.', 11: 'See the dot above the keys?', 12: 'It marks the key to press.', 14: 'Save a position every 5 ms.', 15: 'Join the dots in order.', 17: 'The trail fades fast.', 20: 'Where is the dot now?', 23: 'Same time, twice as fast.', 24: 'We travel twice as far.', 27: 'What if we check this dot', 28: 'only twice as it speeds by?', 34: 'Try the beat timeline.', 35: 'First check at 100 ms.', 36: 'Next check at 200 ms.', 42: 'Count the beat at the interval end.', 43: 'Skip it at the next start.', 46: 'Around the target beat,', 47: 'allow 20 ms each way.', 51: '180 is inside the limit of 190.', 53: 'Only time limits changed.', 54: 'What if our clocks disagree?', 61: 'That puts us 60 ms late.', 67: 'the score rises just once.'}
def written(line,lang):
 return english.get(line['id'],line[lang]) if lang=='en' else line[lang]
def split():
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==67 and out[-1]['end']==timeline['frames']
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
@functools.lru_cache(maxsize=400)
def ink_box(s,n,bold):
 f=font(n,bold)
 mask,(left,top)=f.getmask2(s,mode='L')
 x,y,u,v=mask.getbbox()
 return left+x,top+y,left+u,top+v

def text(d,x,y,s,n,color,limit=892,bold=True):
 while font(n,bold).getlength(s)>limit:n-=1
 f=font(n,bold)
 l,t,r,z=ink_box(s,n,bold)
 d.text((round(x-(l+r)/2),round(y-(t+z)/2)),s,color,font=f)
 return n
sections={'D1': '어느 건반일까요?', 'D2': '언제 불이 켜졌죠?', 'D3': '아직 남았는데요?', 'D4': '남는 시간을 줄이면?', 'D5': '짧으면 달라질까요?', 'D6': '빛을 세면 왜 틀리죠?', 'D7': '어느 점을 보죠?', 'D8': '꼬리는 어디죠?', 'D9': '무엇을 저장할까요?', 'D10': '몇 개만 남기면?', 'D11': '더 오래 남기면?', 'D12': '어디서 출발하죠?', 'D13': '얼마나 갈까요?', 'D14': '두 배 빠르면요?', 'D15': '원래대로 돌리면?', 'D16': '두 번만 본다면?', 'D17': '처음엔 어디죠?', 'D18': '다음에는요?', 'D19': '가운데는 비었나요?', 'D20': '시각을 이으면요?', 'D21': '첫 시각은?', 'D22': '두 번째는?', 'D23': '박자가 어디 있죠?', 'D24': '지나면 몇 번이죠?', 'D25': '끝에 딱 걸리면?', 'D26': '어디에서 세죠?', 'D27': '그다음도 셀까요?', 'D28': '늦은 건 얼마죠?', 'D29': '어디까지 괜찮죠?', 'D30': '들어왔나요?', 'D31': '다시 눌렀을까요?', 'D32': '앞뒤로 넓히면?', 'D33': '이번엔 어떤가요?', 'D34': '넓어진 게 뭘까요?', 'D35': '바꾼 값은?', 'D36': '서로 다른 시계라면?', 'D37': '얼마나 어긋났죠?', 'D38': '어떻게 바꾸죠?', 'D39': '기준과 비교하면?', 'D40': '아직 범위 안인가요?', 'D41': '어떻게 맞추죠?', 'D42': '남는 건 무엇이죠?', 'D43': '정말 한 번일까요?', 'G1': '숫자가 남으면 또 오를까?', 'G2': '작은 점은 어디에 있을까?', 'G3': '빨라지면 무엇을 놓칠까?', 'G4': '언제 한 번으로 셀까?', 'G5': '조금 늦게 눌러도 될까?', 'G6': '떠난 자리엔 뭐가 남았을까?'}
experiments=[['다섯 건반', '가운데'], ['가운데', '불이 켜질 때'], ['빛과 점수', '다른 값'], ['시간', '짧은 꼬리'], ['같은 박자', '두 길이'], ['두 순간', '같은 빛'], ['지금 위치', '앞쪽 점'], ['지난 자리', '꼬리'], ['위치 기록', '순서대로'], ['짧은 기록', '최근 위치'], ['긴 기록', '지난 위치'], ['출발', '같은 곳'], ['같은 시간', '한 칸'], ['두 배 속도', '두 칸'], ['기본 속도', '한 칸'], ['두 순간', '두 위치'], ['처음', '왼쪽'], ['다음', '오른쪽'], ['가운데', '놓친 순간'], ['시간선', '두 순간'], ['첫 확인', '100'], ['다음 확인', '200'], ['기준 박자', '150'], ['구간 안', '한 번'], ['경계', '두 구간'], ['앞 구간', '끝은 포함'], ['다음 구간', '시작은 제외'], ['입력', '30만큼 늦게'], ['허용 범위', '앞뒤 20'], ['180', '범위 밖'], ['같은 입력', '180'], ['허용 범위', '앞뒤 40'], ['180', '범위 안'], ['점의 크기', '동일'], ['채점', '시간만 바꿈'], ['내 시계', '먼저 예상'], ['두 시계', '차이 30'], ['시각 환산', '180에서 210'], ['기준 박자', '60만큼 늦게'], ['210', '범위 밖'], ['점수', '예상과 확정'], ['건반', '지나간 빛'], ['한 박자', '한 점']]
from score093 import VIEWS
badges={i:f'{v:02}   {experiments[v-1][0]}   ·   {experiments[v-1][1]}' for i,v in VIEWS.items()}

def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'오스에서 잔상이 남으면',60,white)
 text(d,540,238,'점수도 두 번 오를까?',51,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49
 face=font(z,False)
 if face.getlength(s)>731 and ' ' in s:
  # Break on a complete word, keeping the Korean number and unit together.
  choices=[(s[:j],s[j+1:]) for j,char in enumerate(s) if char==' ']
  good=[pair for pair in choices if not pair[1].startswith(('점','이 초','초.','밀리초','미터','마리','개','칸','번째','더','만','수 ','일만','곳','번','쪽','걸음','점은','칸은','점이','점도'))]
  lines=min(good or choices,key=lambda pair:max(face.getlength(part)for part in pair))
 else:lines=[s]
 while max(font(z,False).getlength(a) for a in lines)>808:z-=1
 assert z>=42 and ' '.join(lines)==s,(s,z)
 w=math.ceil(max(font(z,False).getlength(a) for a in lines)/2)+24;ht=32*len(lines)+14
 d.rectangle((554-w,2062-ht,554+w,2062+ht),'#074c32')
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
  if i in (1,72):
   alpha=min(1,j/12,(c['count']-j-1)/12)
   img=cat('puzzled' if i==1 else 'relief').resize((116,116),Image.Resampling.LANCZOS)
   b.paste(img,(65 if i==1 else 796,184),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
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
  if c['id'] in range(1,68):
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
 g=guard();ticket=g.SingleWorker(W/'encode093-worker.json');ticket.acquire()
 try:
  with reserve('encode-093'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid093.py'),simulation=sha(P/'pulse093.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-093'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
