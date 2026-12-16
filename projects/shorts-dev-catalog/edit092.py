"""092 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
from grid092 import grid
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/092-assembly-source-v2.json');b=Q/'092';h=rec['plan']
plan=read(planpath(92))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(92))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid092.py')+sha(P/'trials/092-assembly-source-v2.json')).encode()).hexdigest()[:16]
dest=W/('edition092-'+key);media=A/'092'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'

def check_inputs():
 assert sha(P/'grid092.py')==evidence(rec['grid'])['header']['grid']
 assert locked(92)[1]==h and verify(92,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/092-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(92,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/read(D/'game'/plan['clip']/'evidence.json')['name'])==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/092-input-v3.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or b['sourcePts']-a['sourcePts'] ==1001 for a,b in zip(game['frames'],game['frames'][1:]))
 import timing089
 for key,take in plan['gameShots'].items():
  src=take['cuts'][0]['pts']
  out=[r['sourcePts'] for r in game['frames'] if r['shot']==key]
  timing089.validate(src,out)
 assert sha(P/'rush092.py')==game['impl'] and sha(P/'film092.py')==engine['inputs']['runner']
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['simulation']==sha(P/'flame092.py')==engine['config']['model'] and rec['layout']==sha(Path(__file__))
 assert rec['gridSource']==sha(P/'grid092.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-092'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);details=[]
  for c in cues:
   f=A/'092'/c['file'];assert sha(f)==c['sha256']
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
def written(line,lang):return line[lang]
def split():
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==74 and out[-1]['end']==timeline['frames']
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
sections={'D1': '불 그림이 달라질까?', 'D2': '공이 지나가면?', 'D3': '이번엔 어디가 비지?', 'D4': '실제로 비었을까?', 'D5': '어느 조건이 다르지?', 'D6': '무엇이 움직일까?', 'D7': '어디까지 계산할까?', 'D8': '가로와 세로는?', 'D9': '뒤엔 뭐가 있지?', 'D10': '한 칸에 뭘 두지?', 'D11': '얼마나 더 탈까?', 'D12': '어느 방향으로 갈까?', 'D13': '연기는 얼마지?', 'D14': '어디서 시작할까?', 'D15': '탈 때 생기는 건?', 'D16': '왜 일어서지 않지?', 'D17': '밀어 올리면?', 'D18': '열은 어디로 갈까?', 'D19': '연속해서 돌리면?', 'D20': '자연스러울까?', 'D21': '불끝이 휘려면?', 'D22': '어디가 밝아야 하지?', 'D23': '화면에 어떻게 그릴까?', 'D24': '더 뜨거우면?', 'D25': '뒤쪽은 어떻게 하지?', 'D26': '공이 어디로 가지?', 'D27': '안쪽에도 흐를까?', 'D28': '밀리면 어디로 가지?', 'D29': '위쪽은 왜 남지?', 'D30': '밑에서 오는 건?', 'D31': '틈은 어떻게 되지?', 'D32': '냄비라면?', 'D33': '그 아래에서는?', 'D34': '그다음은?', 'D35': '비스듬하면?', 'D36': '양쪽이 같을까?', 'D37': '매번 그릴까?', 'D38': '주변은 어떨까?', 'D39': '무엇이 어색하지?', 'D40': '어디를 따라갈까?', 'D41': '점들이 똑같을까?', 'D42': '어디서 균형을 잡지?', 'D43': '세기는 어떻게 할까?', 'D44': '바람을 넣으면?', 'D45': '빛은 어떻게 되지?', 'D46': '계산할 시간은?', 'D47': '초당 예순 장이면?', 'D48': '얼마나 걸렸을까?', 'D49': '수치가 언제나 같을까?', 'D50': '함께 본다면?', 'D51': '실제로 갈라질까?', 'D52': '돌은 달라졌을까?', 'G1': '불을 가르면 어떻게 될까요?', 'G2': '연기는 어디로 가죠?', 'G3': '어느 쪽이 밝을까요?', 'G4': '무엇을 올리면 좋을까요?', 'G5': '빛이 어디까지 닿죠?', 'G6': '불빛이 닿는 곳을 볼까요?'}
experiments=[['화덕', '모닥불'], ['불꽃 그림', '반복'], ['움직이는 공', '한 칸의 열'], ['정지', '시점 바꾸기'], ['두 조건', '열의 차이'], ['공기', '흐름'], ['상자', '계산 범위'], ['작은 칸', '가로와 세로'], ['공간', '깊이'], ['열', '저장할 값'], ['연료', '남은 양'], ['속도', '방향과 크기'], ['연기', '다른 값'], ['불씨', '열과 연료'], ['연소', '연료와 연기'], ['상승 끔', '아랫부분'], ['상승 켬', '뜨거운 공기'], ['공기의 흐름', '열의 이동'], ['한 단계', '초당 60번'], ['한 가지 색', '곧은 기둥'], ['소용돌이', '휘는 끝'], ['뜨거운 부분', '빛내기'], ['셰이더', '색 계산'], ['한 층', '열과 밝기'], ['여러 층', '빛의 합'], ['같은 공', '천천히'], ['경계', '비우는 칸'], ['밀려난 공기', '옆으로'], ['한 칸의 열', '빈자리'], ['아래의 열', '위로'], ['불기둥', '틈 메우기'], ['넓은 냄비', '바닥'], ['가운데', '가로막힌 길'], ['가장자리', '상승'], ['기울어진 고기', '경계'], ['두 끝', '높이 차이'], ['다른 모양', '다른 불길'], ['돌에 비친 빛', '관찰'], ['고정 조명', '그대로'], ['빛나는 곳', '점 찍기'], ['밝기', '점의 무게'], ['조명', '균형 잡기'], ['밝기의 합', '조명 세기'], ['바람', '오른쪽'], ['조명', '이동'], ['한 장', '주어진 시간'], ['초당 60장', '시간 나누기'], ['참고작', '측정 사례'], ['실험 조건', '해상도'], ['화덕', '불과 돌'], ['공의 움직임', '틈'], ['불기둥', '돌의 밝기']]
from score092 import VIEWS
badges={i:f'{v:02}   {experiments[v-1][0]}   ·   {experiments[v-1][1]}' for i,v in VIEWS.items()}

def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'발헤임의 모닥불처럼,',60,white)
 text(d,540,238,'불꽃도 길을 비킬까?',61,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49
 face=font(z,False)
 if face.getlength(s)>731 and ' ' in s:
  # Break on a complete word, keeping the Korean number and unit together.
  choices=[(s[:j],s[j+1:]) for j,char in enumerate(s) if char==' ']
  good=[pair for pair in choices if not pair[1].startswith(('점','이 초','초.','밀리초','미터','마리','개','칸','번째','더','만','수 ','일만','곳','번','쪽','걸음','점은','칸은','점이','점도'))]
  if c['id']==69:
   good=[pair for pair in good if pair[0]=='불에만 약' and pair[1].startswith('이 점 사 밀리초')]
   assert len(good)==1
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
  if i in (1,71):
   alpha=min(1,j/12,(c['count']-j-1)/12)
   img=cat('puzzled' if i==1 else 'relief').resize((116,116),Image.Resampling.LANCZOS)
   b.paste(img,(817 if i==1 else 48,184),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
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
  if c['id'] in range(1,75):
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
 g=guard();ticket=g.SingleWorker(W/'encode092-worker.json');ticket.acquire()
 try:
  with reserve('encode-092'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid092.py'),simulation=sha(P/'flame092.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-092'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
