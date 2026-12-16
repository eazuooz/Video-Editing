"""096 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/096-assembly-source-v2.json');b=Q/'096';h=rec['plan']
plan=read(planpath(96))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(96))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid096.py')+sha(P/'trials/096-assembly-source-v2.json')).encode()).hexdigest()[:16]
dest=W/('edition096-'+key);media=A/'096'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'

def grid(c,j,engine):
    """In the answer, bring back the yellow route point seen in the overhead view."""
    from grid096 import grid as scene, trace, scale, project, line
    from score096 import pose
    image=scene(c,j,engine)
    if c['id']!=76:
        return image
    index=c['views'][j][2]
    part=trace(engine['folder'])[index][1]
    state=pose(76,int(part['tick']))
    assert not state['dual'] and state['angle']==0 and abs(float(part['x'])-state['x'])<.0001
    def loc(x,y):
        px,py=project(state['below'],(x,y,state['z']),1)
        return round(px*scale),round(py*scale)
    d=ImageDraw.Draw(image)
    x,y=loc(state['x'],0)
    assert 90<x<810 and 690<y<850
    line(d,[loc(-2.5,0),(x,y)],mint,7)
    line(d,[loc(state['x'],.72),(x,y)],gold,5)
    d.ellipse((x-22,y-22,x+22,y+22),fill=gold,outline=navy,width=5)
    return image

def check_inputs():
 assert sha(P/'grid096.py')==evidence(rec['grid'])['header']['grid']
 assert locked(96)[1]==h and verify(96,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/096-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(96,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/read(D/'game'/plan['clip']/'evidence.json')['name'])==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/096-input-v1.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or b['sourcePts']-a['sourcePts'] in (0,1001) for a,b in zip(game['frames'],game['frames'][1:]))
 import timing096
 for key,take in plan['gameShots'].items():
  shot_pts=take['cuts'][0]['pts']
  out=[r['sourcePts'] for r in game['frames'] if r['shot']==key]
  timing096.validate(shot_pts,out)
 assert sha(P/'rush096.py')==game['impl'] and sha(P/'film096.py')==engine['inputs']['runner']
 assert edit['detailSource']==sha(P/'focus096.py') and len(src)==1056 and len(set(src))==528
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['simulation']==sha(P/'rail096.py')==engine['config']['model'] and rec['layout']==sha(Path(__file__))
 assert rec['gridSource']==sha(P/'grid096.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-096'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);details=[]
  for c in cues:
   f=A/'096'/c['file'];assert sha(f)==c['sha256']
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
english={1: 'See the posts by the yellow train?', 5: 'Hide the wheels below.', 16: 'If both points rise equally,', 17: 'the whole cart rises.', 19: 'From above, it slides sideways.', 20: 'I left out the turn.', 22: 'Now spin the wheels.', 23: 'To roll without slipping,', 35: 'It ignores the new bump.', 36: 'The front wheel sinks in.', 44: 'Once the rear clears it,', 45: 'the load keeps bobbing.', 46: 'As the springs rebound,', 47: 'resist motion to damp the bounce.', 48: 'We chose the distance first.', 49: 'Wheel spin came next.', 53: 'The front wheel climbs.', 54: 'The rear stays level.', 57: 'can spin, but it can’t push.', 60: 'On level ground, watch the push.', 62: 'Cargo doubles the total mass.', 63: 'Same speed, side by side.', 65: 'Light carts speed up faster.', 66: 'Stop both carts again.', 69: 'Twice the mass, half as far.', 71: 'For passing scenery,', 72: 'a fixed path is enough.', 74: 'Use force and mass over time.', 75: 'Why did the cart keep going?', 76: 'The dot kept moving forward.'}
def written(line,lang):
 return english.get(line['id'],line[lang]) if lang=='en' else line[lang]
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
sections={'D1': '수레도 멈출까요?', 'D2': '바퀴를 감추면?', 'D3': '어느 쪽이 먼저죠?', 'D4': '무엇이 움직이죠?', 'D5': '수레를 붙이면?', 'D6': '높이는 어디서 재죠?', 'D7': '내린 선이 닿으면?', 'D8': '어느 쪽이 높죠?', 'D9': '같이 올라가면?', 'D10': '길이 휘었다면?', 'D11': '앞을 돌리면?', 'D12': '바퀴도 돌아갔나요?', 'D13': '얼마나 돌릴까요?', 'D14': '언제 맨 위로 돌아오죠?', 'D15': '한 바퀴 거리는?', 'D16': '굽은 길을 만들려면?', 'D17': '점을 매끈하게 이으면?', 'D18': '뒤 수레는 어디에?', 'D19': '길에 없는 턱이 생기면?', 'D20': '무엇을 놓쳤을까요?', 'D21': '상자는 어떻게 될까요?', 'D22': '무엇부터 올라가죠?', 'D23': '짐은 어디에 놓죠?', 'D24': '어느 쪽이 늦죠?', 'D25': '왜 계속 출렁이죠?', 'D26': '어떻게 멈추죠?', 'D27': '무엇부터 정했죠?', 'D28': '순서를 바꾸면?', 'D29': '각자 움직이면?', 'D30': '앞만 턱에 있다면?', 'D31': '바닥에 닿을까요?', 'D32': '떠서 돌아가면?', 'D33': '누가 누구를 미나요?', 'D34': '수레에 남는 힘은?', 'D35': '어느 쪽이 무겁죠?', 'D36': '속도를 미리 정하면?', 'D37': '힘이 같아도?', 'D38': '속도는 어떻게 되죠?', 'D39': '몇 초를 밀었죠?', 'D40': '얼마나 갔을까요?', 'D41': '배경에 지나간다면?', 'D42': '짐이 영향을 준다면?', 'D43': '계속 움직인 건 뭘까요?', 'G1': '기차가 달리는 걸 어떻게 알죠?', 'G2': '길은 어디에 있죠?', 'G3': '왜 앞을 돌려야 하죠?', 'G4': '뒤 칸은 어디로 가죠?', 'G5': '지나간 뒤에도 움직일까요?', 'G6': '어떻게 움직여야 할까요?'}
experiments=[['첫 실험', '회전 멈춤'], ['바퀴 표시', '위와 아래'], ['도착 지점', '노란 기둥'], ['경로', '민트색 선'], ['위치', '움직이는 점'], ['바닥 찾기', '턱의 높이'], ['아래로', '선을 내리기'], ['두 곳', '높이 비교'], ['같은 높이', '기울기 유지'], ['굽은 길', '옆으로 밀림'], ['방향', '곡선에 맞추기'], ['앞바퀴', '회전 확인'], ['회전', '이동 거리'], ['반 바퀴', '노란 점'], ['한 바퀴', '약 2 m'], ['경로', '세 점을 연결'], ['스플라인', '완만한 곡선'], ['뒤 칸', '간격 유지'], ['새로운 턱', '경로는 그대로'], ['앞바퀴', '턱에 겹침'], ['높이 적용', '즉시 상승'], ['접촉', '높이 반영'], ['상자 아래', '스프링'], ['시간 차이', '늦게 상승'], ['턱을 지난 뒤', '남은 움직임'], ['진동 줄이기', '반대 방향 힘'], ['경로 중심', '거리로 회전'], ['역으로', '힘으로 이동'], ['앞뒤 바퀴', '독립적으로'], ['높이 차이', '앞쪽만 상승'], ['접지', '바닥까지 거리'], ['빈틈', '밀지 못함'], ['힘의 방향', '서로 반대'], ['평지 실험', '미는 힘'], ['출발점', '다른 질량'], ['같은 속도', '같은 거리'], ['같은 힘', '각각 100 N'], ['속도 변화', '가벼울수록 큼'], ['같은 시간', '2초 동안'], ['결과', '4 m와 2 m'], ['풍경', '경로 중심'], ['질량 차이', '이동 거리'], ['첫 실험', '정지한 회전']]
from score096 import VIEWS
badges={i:f'{v:02}   {experiments[v-1][0]}   ·   {experiments[v-1][1]}' for i,v in VIEWS.items()}

def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'트레인 시뮬레이터',60,white)
 text(d,540,238,'바퀴가 멈춰도 달릴까?',51,gold)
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
  if i in (1,63):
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
 g=guard();ticket=g.SingleWorker(W/'encode096-worker.json');ticket.acquire()
 try:
  with reserve('encode-096'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid096.py'),simulation=sha(P/'rail096.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-096'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
