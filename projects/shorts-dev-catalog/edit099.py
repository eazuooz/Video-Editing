"""099 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/099-assembly-source-v1.json');b=Q/'099';h=rec['plan']
plan=read(planpath(99))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(99))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid099.py')+sha(P/'trials/099-assembly-source-v1.json')).encode()).hexdigest()[:16]
dest=W/('edition099-'+key);media=A/'099'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'

from grid099 import grid

def check_inputs():
 assert sha(P/'grid099.py')==evidence(rec['grid'])['header']['grid']
 assert locked(99)[1]==h and verify(99,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/099-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(99,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['scale']=='1/90000' and edit['sourceAverageRate']=='30000/1001'
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/read(D/'game'/plan['clip']/'evidence.json')['name'])==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/099-input-v1.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or b['sourcePts']-a['sourcePts'] in (0,3003) for a,b in zip(game['frames'],game['frames'][1:]))
 import timing099
 for key,take in plan['gameShots'].items():
  shot_pts=take['cuts'][0]['pts']
  out=[r['sourcePts'] for r in game['frames'] if r['shot']==key]
  timing099.validate(shot_pts,out)
 assert sha(P/'rush099.py')==game['impl'] and sha(P/'film099.py')==engine['inputs']['runner']
 assert edit['detailSource']==sha(P/'lakefocus099.py') and len(src)==1080 and len(set(src))==540
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['simulation']==sha(P/'rewards099.py')==engine['config']['model'] and rec['layout']==sha(Path(__file__))
 assert rec['gridSource']==sha(P/'grid099.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-099'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);details=[]
  for c in cues:
   f=A/'099'/c['file'];assert sha(f)==c['sha256']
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
english={8:'split them three ways.',64:'Put it back. Draw again.',68:'One tenth times one tenth.'}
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
sections={'D1': '같은 행운인데 왜 다를까요?', 'D2': '다이아는 꼭 늘어날까요?', 'D3': '고르는 대상은?', 'D4': '표의 색은 무슨 뜻일까?', 'D5': '보물을 얻을 수 있는 물이라면?', 'D6': '처음 표가 몇 장일까?', 'D7': '남은 열다섯 장은?', 'D8': '표가 많으면?', 'D9': '어느 번호를 뽑을까?', 'D10': '같은 판에서 다른 결과는?', 'D11': '마법 한 단계는?', 'D12': '무엇을 뺄까?', 'D13': '다시 더하면?', 'D14': '세 번 바꾸면 몇 장이 될까요?', 'D15': '열한 장은 11%일까?', 'D16': '총수가 달라진 이유는?', 'D17': '보물의 실제 비율은?', 'D18': '94번을 다시 뽑으면?', 'D19': '쓰레기만 없앤다면?', 'D20': '많이 넣지 않아도 될까요?', 'D21': '실제 제한은?', 'D22': '식을 더 연장하면?', 'D23': '채굴도 같은 표일까?', 'D24': '어느 도구를 쓸까?', 'D25': '무엇이 바뀔까?', 'D26': '어느 쪽이 더 잘 뽑힐까요?', 'D27': '어떤 숫자가 있나?', 'D28': '한 개짜리는 몇 장?', 'D29': '한 개가 나올 확률은?', 'D30': '평균은 어떻게 구할까?', 'D31': '평균만큼 보장할까?', 'D32': '표도 개수도 그대로라면?', 'D33': '어떤 규칙을 바꿀까?', 'D34': '두 번째 표의 분모는?', 'D35': '어느 쪽을 줄까?', 'D36': '쓰레기는 언제 받을까요?', 'D37': '남은 주황 칸은 몇 개죠?', 'D38': '보물은 몇 번 필요한가?', 'D39': '경우의 수를 어떻게 더할까?', 'D40': '겹친 곳을 어떻게 셀까?', 'D41': '무엇이 달라졌을까?', 'G1': '낚싯대에 행운을 더하면?', 'G2': '찌가 움직이는 순간을 보세요', 'G3': '마법은 어떤 표를 바꿀까요?', 'G4': '그럼 광석을 캘 때는요?', 'G5': '뽑는 방법만 바꿔 볼까요?'}
experiments=[['두 가지 마법', '낚싯대'], ['두 가지 마법', '곡괭이'], ['낚시', '무엇이 걸릴까'], ['낚시', '세 가지 분류'], ['낚시', '비교 조건'], ['기본 표', '물고기'], ['기본 표', '나머지 두 종류'], ['기본 표', '가중치'], ['한 번 뽑기', '번호와 위치'], ['한 번 뽑기', '두 결과 비교'], ['바다의 행운', '시작점'], ['한 단계', '줄어드는 표'], ['한 단계', '늘어나는 표'], ['세 단계', '누적 결과'], ['보물 확률', '분모 찾기'], ['보물 확률', '남은 표'], ['보물 확률', '계산'], ['같은 번호', '두 단계 비교'], ['비교 실험', '제외한 표'], ['비교 실험', '달라진 비율'], ['실제 조건', '한계'], ['가정', '같은 식의 연장'], ['채굴', '대상'], ['채굴', '도구와 마법'], ['채굴', '종류와 개수'], ['행운 III', '같은 확률'], ['행운 III', '수량표'], ['행운 III', '중복된 값'], ['채굴 확률', '한 개'], ['채굴 확률', '평균'], ['채굴 확률', '한 번의 결과'], ['보너스 실험', '조건'], ['보너스 실험', '바꾼 점'], ['보너스 실험', '두 번호'], ['보너스 실험', '한 번만 지급'], ['경우의 수', '두 번 모두'], ['경우의 수', '주황 칸'], ['경우의 수', '한 번 이상'], ['경우의 수', '두 방향'], ['경우의 수', '겹친 칸'], ['비교', '세 가지 규칙']]
from score099 import VIEWS
badges={i:f'{v:02}   {experiments[v-1][0]}   ·   {experiments[v-1][1]}' for i,v in VIEWS.items()}

def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'마인크래프트에서 행운 III인데',60,white)
 text(d,540,238,'왜 다이아가 하나만 나올까?',51,gold)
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
 if i in (2,76):
  alpha=min(1,j/12,(c['count']-j-1)/12)
  img=cat('puzzled' if i==2 else 'relief').resize((96,96),Image.Resampling.LANCZOS)
  b.paste(img,(1 if i==2 else 887,251),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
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
 g=guard();ticket=g.SingleWorker(W/'encode099-worker.json');ticket.acquire()
 try:
  with reserve('encode-099'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid099.py'),simulation=sha(P/'rewards099.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-099'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
