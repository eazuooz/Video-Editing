"""095 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
from grid095 import grid
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/095-assembly-source-v1.json');b=Q/'095';h=rec['plan']
plan=read(planpath(95))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(95))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid095.py')+sha(P/'trials/095-assembly-source-v1.json')).encode()).hexdigest()[:16]
dest=W/('edition095-'+key);media=A/'095'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'

def check_inputs():
 assert sha(P/'grid095.py')==evidence(rec['grid'])['header']['grid']
 assert locked(95)[1]==h and verify(95,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/095-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(95,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/read(D/'game'/plan['clip']/'evidence.json')['name'])==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/095-input-v1.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or b['sourcePts']-a['sourcePts'] in (0,33,34) for a,b in zip(game['frames'],game['frames'][1:]))
 import timing095
 for key,take in plan['gameShots'].items():
  shot_pts=take['cuts'][0]['pts']
  out=[r['sourcePts'] for r in game['frames'] if r['shot']==key]
  timing095.validate(shot_pts,out)
 assert sha(P/'rush095.py')==game['impl'] and sha(P/'film095.py')==engine['inputs']['runner']
 assert edit['detailSource']==sha(P/'focus095.py') and len(src)==910 and len(set(src))==455
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['simulation']==sha(P/'tiles095.py')==engine['config']['model'] and rec['layout']==sha(Path(__file__))
 assert rec['gridSource']==sha(P/'grid095.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-095'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);details=[]
  for c in cues:
   f=A/'095'/c['file'];assert sha(f)==c['sha256']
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
english={1: 'Is there a line under that car?', 2: "It's hidden right now.", 3: 'Should we save it anyway?', 4: "Let's test a tiny road.", 5: 'Left, save every change.', 6: 'Right, save by tile.', 9: 'As it slides, the line returns.', 10: 'Pick one hidden pixel.', 12: "Let's use just 64 pixels.", 13: 'Road, line, car. Three boxes.', 15: 'Two triangles per box.', 16: 'One gray triangle', 17: 'can color many pixels.', 18: 'For every change of color,', 19: 'write to external memory.', 24: 'Only the blue shows.', 25: 'Why waste two writes?', 26: 'A phone needs power', 27: 'to compute and move colors.', 28: 'Especially off-chip.', 33: 'Four tiles in all.', 36: 'Take triangle 5 on the car.', 37: 'List it in each tile it covers.', 41: 'Gray turns to white,', 43: 'No external writes yet.', 44: 'Once all 16 pixels are done,', 46: 'Clear that space', 47: 'and draw the next tile.', 50: 'On the left, 64 for the road,', 52: "That's 96 writes in all.", 53: 'On the right, only 64.', 54: 'Same drop in power use?', 55: 'Lists need power too.', 57: 'Change one thing.', 58: 'What if we need the road alone?', 60: 'Then the final image.', 61: 'Saving 64 pixels twice', 62: 'takes 128 writes.', 63: 'Move over. The line returns.', 64: 'The colors change again.', 66: 'so data volume can vary.', 67: 'Same image for less?', 68: "Don't just count the math.", 69: 'Do hidden colors get saved?', 70: 'Count those writes, too.'}
def written(line,lang):
 return english.get(line['id'],line[lang]) if lang=='en' else line[lang]
def split():
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==70 and out[-1]['end']==timeline['frames']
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
sections={'D1': '차선은 어디 갔죠?', 'D2': '무엇을 바꿀까요?', 'D3': '한 번에 한 색씩?', 'D4': '작게 나눠 그리면?', 'D5': '끝난 화면은?', 'D6': '가린 한 점을 고르면?', 'D7': '얼마나 줄이죠?', 'D8': '어떤 모양이죠?', 'D9': '삼각형은 왜 나오죠?', 'D10': '한 조각에 몇 점일까요?', 'D11': '언제 저장하죠?', 'D12': '먼저 무슨 색이죠?', 'D13': '흰 선이 지나면?', 'D14': '차까지 덮으면?', 'D15': '한 점은 몇 번인가요?', 'D16': '남은 두 색은요?', 'D17': '어디서 전기를 쓰죠?', 'D18': '칩 밖으로 나가면?', 'D19': '안에 전부 두면?', 'D20': '얼마나 들어가죠?', 'D21': '어떻게 나누죠?', 'D22': '어디에 걸치죠?', 'D23': '어떤 칸에 닿나요?', 'D24': '번호는 어디 쓰나요?', 'D25': '어디부터 볼까요?', 'D26': '목록은 어디에 쓰죠?', 'D27': '색이 몇 번 바뀌죠?', 'D28': '밖으로 나간 건요?', 'D29': '언제 완성되죠?', 'D30': '이제 보내면?', 'D31': '다음 구역은요?', 'D32': '네 곳을 모으면?', 'D33': '이름은 뭘까요?', 'D34': '처음엔 몇 번이죠?', 'D35': '모두 더하면요?', 'D36': '구역별로 쓰면?', 'D37': '전력도 같을까요?', 'D38': '다른 그림도 필요하면?', 'D39': '몇 장을 보내죠?', 'D40': '항상 줄어드나요?', 'D41': '차가 지나가면?', 'D42': '실제 장치도 같나요?', 'D43': '무엇을 셀까요?', 'D44': '어떤 색을 보낼까요?', 'G1': '차 밑에 선이 있을까요?', 'G2': '차가 비키면?', 'G3': '결국 무슨 색이 남죠?', 'G4': '차는 어디에 걸칠까요?', 'G5': '차 뒤에는 뭐가 있죠?', 'G6': '다음 순간엔 무슨 색이죠?'}
experiments=[['흰 차선', '가려진 점'], ['도로 두 장', '같은 조건'], ['왼쪽', '바꿀 때마다'], ['오른쪽', '구역별로'], ['같은 그림', '저장 횟수는?'], ['한 점', '흰색과 파란색'], ['작은 화면', '점 64개'], ['네모 세 장', '길과 선과 차'], ['대각선', '두 조각'], ['한 조각', '여러 점'], ['칩 밖', '색을 기록'], ['처음', '회색'], ['차선', '흰색'], ['차', '파란색'], ['한 점', '세 번 기록'], ['가려진 색', '앞의 두 번'], ['전기', '계산과 전송'], ['칩 밖', '색을 전송'], ['칩 안', '좁은 공간'], ['작업 공간', '점 16개'], ['가로와 세로', '두 칸씩'], ['차', '네 곳에 걸침'], ['5번 조각', '차의 절반'], ['구역별 목록', '번호 5'], ['시작', '왼쪽 위'], ['목록 순서', '조각 불러오기'], ['칩 안', '색 세 번'], ['칩 밖', '아직 0번'], ['첫 구역', '점 16개'], ['마지막 색', '한 번씩'], ['빈자리', '다음 구역'], ['그림 한 장', '네 구역'], ['구역별 완성', '타일 렌더링'], ['왼쪽', '64 + 16 + 16'], ['첫 방식', '96번'], ['네 구역', '16 × 4'], ['추가 작업', '목록 만들기'], ['중간 그림', '차가 없는 길'], ['전송 두 번', '도로와 완성본'], ['두 장', '64 + 64'], ['다음 화면', '드러난 차선'], ['색 압축', '전송량 변화'], ['계산 횟수', '저장 횟수'], ['마지막 색', '한 번만 전송']]
from score095 import VIEWS
badges={i:f'{v:02}   {experiments[v-1][0]}   ·   {experiments[v-1][1]}' for i,v in VIEWS.items()}

def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'아스팔트 9의 가려진',60,white)
 text(d,540,238,'차선까지 저장해야 할까?',51,gold)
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
  if c['id'] in range(1,71):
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
 g=guard();ticket=g.SingleWorker(W/'encode095-worker.json');ticket.acquire()
 try:
  with reserve('encode-095'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid095.py'),simulation=sha(P/'tiles095.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-095'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
