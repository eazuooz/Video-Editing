"""097 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/097-assembly-source-v1.json');b=Q/'097';h=rec['plan']
plan=read(planpath(97))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(97))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid097.py')+sha(P/'trials/097-assembly-source-v1.json')).encode()).hexdigest()[:16]
dest=W/('edition097-'+key);media=A/'097'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'

from grid097 import grid

def check_inputs():
 assert sha(P/'grid097.py')==evidence(rec['grid'])['header']['grid']
 assert locked(97)[1]==h and verify(97,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/097-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(97,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['insetSource']==rec['inset']==sha(P/'inset097.py') and game['prior']==rec['originalPanels']==sha(b/'rush097-78d0460d44990d40.json')
 assert edit['insetFrames']==[r['frame']for r in game['frames'] if 'box' in r]==list(range(5141,5146))
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/read(D/'game'/plan['clip']/'evidence.json')['name'])==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/097-input-v1.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or b['sourcePts']-a['sourcePts'] in (16,17) for a,b in zip(game['frames'],game['frames'][1:]))
 import isotiming097
 for key,take in plan['gameShots'].items():
  shot_pts=take['cuts'][0]['pts']
  out=[r['sourcePts'] for r in game['frames'] if r['shot']==key]
  isotiming097.validate(shot_pts,out)
 assert sha(P/'rush097.py')==game['impl'] and sha(P/'film097.py')==engine['inputs']['runner']
 assert edit['detailSource']==sha(P/'isofollow097.py') and len(src)==1080 and len(set(src))==1080
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['simulation']==sha(P/'crowd097.py')==engine['config']['model'] and rec['layout']==sha(Path(__file__))
 assert rec['gridSource']==sha(P/'grid097.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-097'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);details=[]
  for c in cues:
   f=A/'097'/c['file'];assert sha(f)==c['sha256']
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
english={}
def written(line,lang):
 return english.get(line['id'],line[lang]) if lang=='en' else line[lang]
def split():
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==81 and out[-1]['end']==timeline['frames']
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
sections={'D1': '왜 한곳에 겹치지 않을까요?', 'D2': '멈출 곳이 하나뿐이라면?', 'D3': '어디를 기준으로 잡죠?', 'D4': '불 바로 옆은 뜨겁잖아요', 'D5': '얼마나 떨어져 서야 할까요?', 'D6': '둘레를 똑같이 나누면?', 'D7': '첫 번째는 노란 점', 'D8': '두 번째도 같은 곳을 고른다면?', 'D9': '먼저 골랐다고 알려 주기', 'D10': '예약과 도착은 어떻게 다르죠?', 'D11': '여섯 명 모두 자리를 잡았어요', 'D12': '한 사람이 더 오면?', 'D13': '왜 멈춰 있을까요?', 'D14': '자리를 비운 순간', 'D15': '이젠 누가 들어갈까요?', 'D16': '뒤에 벽이 있다면?', 'D17': '두 곳을 빼면 몇 명일까요?', 'D18': '탁자는 모양부터 다르죠', 'D19': '앞쪽만 쓸 수 있다면?', 'D20': '누구에게 가까울까요?', 'D21': '이미 예약한 곳을 빼면?', 'D22': '다섯 사람이 모두 서려면?', 'D23': '줄을 맞추는 방법', 'D24': '줄을 어디에 그을까요?', 'D25': '다 같이 걸어가면?', 'D26': '양옆에 공간이 더 있네요', 'D27': '사람은 그대로, 간격만 넓게', 'D28': '누구를 어디에 세울까요?', 'D29': '누가 먼저 고를까요?', 'D30': '바로 앞자리가 가장 가까워요', 'D31': '남은 곳 중 가장 가까운 곳', 'D32': '다른 자리를 줬는데 왜 만날까요?', 'D33': '먼저 왼쪽부터 세어 봐요', 'D34': '길이 엇갈리지 않네요', 'D35': '그럼 걷는 거리도 줄었을까요?', 'D36': '세 사람이 걸을 거리는?', 'D37': '목적지 둘만 바꿔 볼게요', 'D38': '한 사람은 더 걷지만', 'D39': '다른 사람은 덜 걸어요', 'D40': '전체로 보면 누가 이득일까요?', 'D41': '한눈에 비교하려면?', 'D42': '고른 자리는 한 번만', 'D43': '가장 덜 걷는 조합은?', 'D44': '실황만으로 알 수 있을까요?', 'D45': '한곳으로 모여도 겹치지 않는 이유', 'G1': '일꾼들이 공사장에 모였어요', 'G2': '발밑의 원은 몇 개일까요?', 'G3': '건물 앞에는 설 수 있을까요?', 'G4': '사람들이 나란히 걸어요', 'G5': '방향을 틀면 줄도 바뀌죠?', 'G6': '방향이 바뀐 뒤에는?'}
experiments=[['모닥불', '도착점'], ['같은 목적지', '접근'], ['중심', '불의 위치'], ['안전거리', '반지름'], ['회전', '거리는 일정'], ['균등 배치', '여섯 등분'], ['빈자리', '가까운 곳'], ['경쟁', '선택이 겹칠 때'], ['출발', '예약'], ['도착', '자리 채움'], ['배정', '한 사람에 한 곳'], ['인원 초과', '일곱 번째'], ['대기', '빈자리 없음'], ['퇴장', '예약 해제'], ['교대', '다시 배정'], ['장애물', '겹친 자리'], ['수용 인원', '네 명'], ['긴 탁자', '앞쪽 가장자리'], ['한 줄 배치', '다섯 곳'], ['같은 선택', '가운데'], ['차선책', '가까운 빈자리'], ['반복', '한 자리씩'], ['대형', '나란히 이동'], ['기준선', '앞쪽의 다섯 점'], ['정렬', '이동 방향'], ['대형의 폭', '좁게'], ['대형의 폭', '넓게'], ['세 사람', '출발 위치'], ['세 자리', '도착 위치'], ['선착순', '첫째'], ['선착순', '둘째와 셋째'], ['경로', '두 선의 교차'], ['좌우 순서', '번호'], ['같은 번호', '연결'], ['판단 기준', '이동 거리'], ['가로순', '거리의 합'], ['비교', '두 자리 교환'], ['파랑', '늘어난 거리'], ['노랑', '줄어든 거리'], ['두 사람 교환', '거리의 합'], ['거리표', '세 사람과 세 자리'], ['중복 없이', '행과 열'], ['최소 합', '여섯 가지 배정'], ['비교 조건', '평평한 바닥'], ['답', '도착점 나누기']]
from score097 import VIEWS
badges={i:f'{v:02}   {experiments[v-1][0]}   ·   {experiments[v-1][1]}' for i,v in VIEWS.items()}

def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'0 A.D.처럼 한곳에 모일 때',60,white)
 text(d,540,238,'왜 한 점에 겹치지 않을까?',51,gold)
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
  return b
 b=Image.new('RGB',(984,984),navy)
 b.paste(badge(i),(0,0))
 b.paste(grid(c,j,engine),(41,82))
 if i in (2,81):
  alpha=min(1,j/12,(c['count']-j-1)/12)
  img=cat('puzzled' if i==2 else 'relief').resize((116,116),Image.Resampling.LANCZOS)
  b.paste(img,(112 if i==2 else 755,158),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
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
  if c['id'] in range(1,82):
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
 g=guard();ticket=g.SingleWorker(W/'encode097-worker.json');ticket.acquire()
 try:
  with reserve('encode-097'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid097.py'),simulation=sha(P/'crowd097.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-097'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
