"""082 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
from display082 import grid
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/082-assembly-source-v2.json');b=Q/'082';h=rec['plan']
plan=read(planpath(82))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(82))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'display082.py')+sha(P/'trials/082-assembly-source-v2.json')).encode()).hexdigest()[:16]
dest=W/('edition082-'+key);media=A/'082'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'

def check_inputs():
 assert sha(P/'grid082.py')==evidence(rec['grid'])['header']['plate']
 assert locked(82)[1]==h and verify(82,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/082-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(82,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/read(D/'game'/plan['clip']/'evidence.json')['name'])==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/082-input-v2.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or b['sourcePts']-a['sourcePts']==256 for a,b in zip(game['frames'],game['frames'][1:]))
 assert sha(P/'rush082.py')==game['impl'] and sha(P/'film082.py')==engine['inputs']['runner']
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['simulation']==sha(P/'herd082.py')==engine['config']['model'] and rec['layout']==sha(Path(__file__))
 assert rec['gridSource']==sha(P/'display082.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-082'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);details=[]
  for c in cues:
   f=A/'082'/c['file'];assert sha(f)==c['sha256']
   x,sr=sf.read(f,dtype='float32');assert sr==24000 and len(x)==c['samples']
   blocks=x[:len(x)//480*480].reshape(-1,480)
   db=10*np.log10(np.mean(blocks*blocks,axis=1)+1e-10)
   active=blocks[db>max(-48,db.max()-25)]
   wanted=-21.5-float(10*np.log10(np.mean(active*active)+1e-10))
   gain=min(10,max(-10,wanted),-1-20*math.log10(abs(x).max()))
   # Leave the peak-limited middle line alone. Soften its two neighbours at constant gain.
   gain-={16:1.25,18:1.60}.get(c['id'],0.)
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
 assert len(out)==72 and out[-1]['end']==timeline['frames']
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
sections={'D1': '어떻게 다시 줄을 맞출까?', 'D2': '모두 따로 길을 잡을까?', 'D3': '무리는 어떻게 생겼나?', 'D4': '어느 자리를 따라갈까?', 'D5': '어디까지 움직일까?', 'D6': '점은 어디인가?', 'D7': '길은 몇 개 필요한가?', 'D8': '어디가 걸을 수 있는 곳일까?', 'D9': '다리는 이어져 있나?', 'D10': '한 자리는 어떻게 옮기나?', 'D11': '나머지 자리는?', 'D12': '가운데 길을 그대로 따라가면?', 'D13': '왜 고리와 떨어졌을까요?', 'D14': '건너편만 보면 될까?', 'D15': '언제 돌아야 하나?', 'D16': '누가 먼저 좁히나?', 'D17': '한 줄에서는 몇 마리인가?', 'D18': '세 줄이라면?', 'D19': '폭을 넓히면?', 'D20': '다섯 칸이 다 들어가면?', 'D21': '고리와 양은 같이 도착하나?', 'D22': '몇 마리가 남았나?', 'D23': '내 자리를 잊지 않았나?', 'D24': '왜 다시 줄이 맞나?', 'G1': '흙길에서 줄을 살펴보세요', 'G2': '다리 끝에서 어디로 향하죠?', 'G3': '입구에서 줄이 어떻게 되죠?', 'G4': '다리 위의 긴 줄을 보세요', 'G5': '어디서 다시 나란히 서죠?', 'G6': '기둥 앞과 뒤를 비교해 보세요'}
experiments=[['다리 앞', '좁아진 줄'], ['양 열다섯 마리', '길 찾기'], ['가로 다섯', '세 줄'], ['가운뎃줄', '오른쪽 끝'], ['출발점', '깃발'], ['무리의 중심', '점 하나'], ['가운데 점', '한 번의 탐색'], ['이어진 삼각형', '걸을 땅'], ['풀밭', '나무다리'], ['가운데 점', '오른쪽 두 칸'], ['초록 고리', '고정된 간격'], ['좁은 폭', '바깥 자리'], ['물 위의 고리', '땅 위의 양'], ['시작과 끝', '그 사이'], ['다리 앞', '안쪽 길'], ['앞줄', '그다음 줄'], ['양 다섯 마리', '가운데 한 마리'], ['가로 다섯', '세 줄의 합'], ['넓어진 다리', '각 줄의 양 끝'], ['더 넓은 다리', '직진'], ['고리의 위치', '양의 위치'], ['남은 양', '줄마다 네 마리'], ['몸이 지나는 길', '고리의 길'], ['출발할 때', '도착한 뒤']]
from score082 import VIEWS
badges={i:f'{v:02}   {experiments[v-1][0]}   ·   {experiments[v-1][1]}' for i,v in VIEWS.items()}

def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'피크민처럼 좁은 다리를 건넌 뒤',50,white)
 text(d,540,238,'어떻게 다시 줄을 맞출까?',64,gold)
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
  if i in (1,67):
   alpha=min(1,j/12,(c['count']-j-1)/12)
   img=cat('puzzled' if i==1 else 'relief').resize((116,116),Image.Resampling.LANCZOS)
   b.paste(img,(817,184),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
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
  if c['id'] in range(1,73):
   im.save(qa/f'check-{i:02}.png');im.resize((375,667),Image.Resampling.LANCZOS).save(qa/f'phone-{i:02}.png')
  sheet.paste(im.resize((225,400),Image.Resampling.LANCZOS),(i%6*225,i//6*400))
 sheet.save(qa/'proof.jpg',quality=96)
 print('Preview',qa,sha(qa/'proof.jpg'))
def packets(path,stream):
 import av
 total=0
 digest=hashlib.sha256()
 with av.open(str(path)) as src:
  track=src.streams.video[0] if stream=='video' else src.streams.audio[0]
  for p in src.demux(track):
   if p.pts is None:continue
   stamp=(p.pts*track.time_base,p.dts*track.time_base,p.duration*track.time_base,p.size)
   digest.update(str(stamp).encode())
   digest.update(bytes(p))
   total+=1
 return dict(count=total,digest=digest.hexdigest())


def remux():
 first=rec['firstMix']
 original=W/('edition082-'+first['key'])
 audit=b/('edition-'+first['key'])
 assert all(sha(audit/f)==s for f,s in first['evidence'].items())
 assert all(sha(original/name)==pin for name,pin in read(audit/'validation.json')['files'].items())
 before=read(audit/'levels.json')
 corrected=read(qa/'levels.json')
 assert sha(media/'master.m4a')==corrected['aac']!=before['aac']
 assert corrected['frames']==before['frames'] and corrected['music']==before['music']
 assert [a['id'] for a,z in zip(before['items'],corrected['items'],strict=True) if a!=z]==[16,18]
 assert all(sha(dest/k)==sha(original/k)for k in ('ko.srt','en.srt'))
 assert sha(qa/'subtitles.json')==sha(audit/'subtitles.json')
 assert not any(dest.glob('*.mp4'))
 with reserve('remux-082'):
  if not (qa/'proof.jpg').exists():shutil.copyfile(audit/'proof.jpg',qa/'proof.jpg')
  assert sha(qa/'proof.jpg')==first['evidence']['proof.jpg']
  checks={}
  for variant in ['clean.mp4','captioned.mp4']:
   path=dest/variant
   ff('-i',original/variant,'-i',media/'master.m4a','-map','0:v:0','-map','1:a:0','-c','copy',
      '-video_track_timescale','60000','-movflags','+faststart',path)
   video=packets(path,'video')
   assert video==packets(original/variant,'video') and video['count']==timeline['frames']
   audio=packets(path,'audio')
   assert audio==packets(media/'master.m4a','audio')
   checks[variant]=dict(video=video,audio=audio,previous=sha(original/variant),result=sha(path))
  store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'display082.py'),simulation=sha(P/'herd082.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False,packets=checks))
  print('Both video tracks and clocks identical',sha(qa/'encoded.json'))


if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-082'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['remux']:remux()
 else:raise ValueError('preview | mix | remux')
