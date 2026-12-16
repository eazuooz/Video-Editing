"""094 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
from grid094 import grid
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/094-assembly-source-v1.json');b=Q/'094';h=rec['plan']
plan=read(planpath(94))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(94))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid094.py')+sha(P/'trials/094-assembly-source-v1.json')).encode()).hexdigest()[:16]
dest=W/('edition094-'+key);media=A/'094'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'

def check_inputs():
 assert sha(P/'grid094.py')==evidence(rec['grid'])['header']['grid']
 assert locked(94)[1]==h and verify(94,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/094-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(94,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/read(D/'game'/plan['clip']/'evidence.json')['name'])==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/094-input-v2.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or b['sourcePts']-a['sourcePts'] in (0,512) for a,b in zip(game['frames'],game['frames'][1:]))
 import timing094
 for key,take in plan['gameShots'].items():
  shot_pts=take['cuts'][0]['pts']
  out=[r['sourcePts'] for r in game['frames'] if r['shot']==key]
  timing094.validate(shot_pts,out)
 assert sha(P/'rush094.py')==game['impl'] and sha(P/'film094.py')==engine['inputs']['runner']
 assert edit['detailSource']==sha(P/'focus094.py') and len(src)==858 and len(set(src))==429
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['simulation']==sha(P/'slots094.py')==engine['config']['model'] and rec['layout']==sha(Path(__file__))
 assert rec['gridSource']==sha(P/'grid094.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-094'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);details=[]
  for c in cues:
   f=A/'094'/c['file'];assert sha(f)==c['sha256']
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
english={2: 'This fridge is new.', 3: 'Who told them where to stand?', 4: 'Try our kitchen.', 5: "Aim for the fridge's center,", 6: 'and stop at the door.', 9: 'and what changes afterward.', 10: 'First, where to stand.', 11: 'Mark the tile in front,', 12: 'then draw a facing arrow.', 13: 'What if we mark the floor', 20: 'and turns that way.', 21: 'Line two says to get food.', 24: 'Right before that, empty hands.', 26: 'Wait for them to take it out.', 27: 'Slice in hand? Add one.', 30: 'Another note here.', 31: 'Line one points to the left.', 32: 'Same resident,', 33: 'a different tile.', 34: 'See how their feet stay put?', 35: 'Time to prepare the food.', 37: 'then onto the plate.', 38: 'Now the hands are empty.', 42: 'Then gain two energy bars.', 47: 'The motion of sitting down', 48: 'must be built first.', 49: "What if someone's there?", 52: 'The one in blue moves aside.', 53: 'Now walk over and sit.', 54: 'Only then do they gain two bars.', 58: 'What if the resident learned', 59: 'each furniture name instead?', 62: 'A different spot now, right?', 63: 'So the resident follows a routine.', 64: 'Each object gives instructions.'}
def written(line,lang):
 return english.get(line['id'],line[lang]) if lang=='en' else line[lang]
def split():
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==64 and out[-1]['end']==timeline['frames']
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
sections={'D1': '누가 자리를 알까요?', 'D2': '가운데까지 가면?', 'D3': '왜 못 가죠?', 'D4': '누구에게 붙일까요?', 'D5': '무엇을 적죠?', 'D6': '발은 어디에?', 'D7': '어디를 볼까요?', 'D8': '바닥에 두면?', 'D9': '문은 어디에?', 'D10': '붙여서 돌리면?', 'D11': '주민은 뭘 읽죠?', 'D12': '어떻게 도착하죠?', 'D13': '다음 줄은?', 'D14': '손은 어디까지?', 'D15': '먼저 세면?', 'D16': '언제 받을까요?', 'D17': '몇 개가 됐죠?', 'D18': '마지막 줄은?', 'D19': '다음 물건은?', 'D20': '누가 움직이죠?', 'D21': '이번엔 어디로?', 'D22': '손이 할 일은?', 'D23': '빵은 어디로?', 'D24': '다음은 어디죠?', 'D25': '손에 남았나요?', 'D26': '새 물건이라면?', 'D27': '어떻게 앉을까요?', 'D28': '결과도 같나요?', 'D29': '주민이 달라졌나요?', 'D30': '몇 단계였죠?', 'D31': '무엇이 같죠?', 'D32': '그림만 붙이면 될까요?', 'D33': '누가 먼저 왔죠?', 'D34': '회복할 수 있나요?', 'D35': '자리를 비우면?', 'D36': '다시 시도하면?', 'D37': '언제 차죠?', 'D38': '세 물건을 보면?', 'D39': '쪽지는 몇 장이죠?', 'D40': '모두 외운다면?', 'D41': '새 종류가 오면?', 'D42': '우리 부엌은?', 'D43': '누가 알려줬죠?', 'G1': '어떻게 문 앞에 딱 설까?', 'G2': '손에는 무엇이 들렸을까?', 'G3': '이번에는 어디에 설까?', 'G4': '손이 움직일 때 발은?', 'G5': '어디에서 계속 일할까?', 'G6': '처음과 같은 자리에 설까?'}
experiments=[['주민 한 명', '설 자리'], ['중심점', '문 안쪽'], ['갈 수 없는 곳', '냉장고 안'], ['쪽지', '세 줄'], ['자리와 동작', '바뀔 값'], ['문 앞', '발 위치'], ['시선', '화살표'], ['바닥에 고정', '문만 회전'], ['원래 자리', '문 옆'], ['가구에 고정', '함께 회전'], ['목표', '문 앞'], ['같은 칸', '문 쪽으로'], ['두 번째 줄', '꺼내기'], ['손', '선반으로'], ['빈손', '너무 이른 계산'], ['빵', '선반에서 손으로'], ['꺼낸 뒤', '한 개'], ['세 번째 줄', '결과'], ['조리대', '다른 목표'], ['왼쪽', '몸 돌리기'], ['걸음', '조리대 앞'], ['손', '음식 준비'], ['도마', '빵 내리기'], ['접시', '빵 옮기기'], ['손', '빈손'], ['의자', '새 자리'], ['방향 전환', '앉기'], ['기운', '두 칸'], ['주민', '같은 순서'], ['물건', '자리와 동작'], ['공통 순서', '세 단계'], ['앉는 동작', '미리 준비'], ['먼저 온 주민', '이미 찬 자리'], ['서 있는 동안', '회복 없음'], ['다시 빈자리', '이동 가능'], ['자리 확인', '앉기'], ['앉은 뒤', '회복'], ['세 물건', '세 자리'], ['쪽지', '서로 다른 동작'], ['다른 설계', '주민의 목록'], ['새 의자', '이름 추가'], ['주민', '공통 세 단계'], ['가구', '쪽지 한 장']]
from score094 import VIEWS
badges={i:f'{v:02}   {experiments[v-1][0]}   ·   {experiments[v-1][1]}' for i,v in VIEWS.items()}

def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'심즈 2에서 처음 본',60,white)
 text(d,540,238,'냉장고를 어떻게 쓸까?',51,gold)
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
  if c['id'] in range(1,65):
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
 g=guard();ticket=g.SingleWorker(W/'encode094-worker.json');ticket.acquire()
 try:
  with reserve('encode-094'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid094.py'),simulation=sha(P/'slots094.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-094'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
