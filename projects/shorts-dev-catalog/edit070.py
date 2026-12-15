"""070 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
from grid070 import grid as original_panel, trace, say, bottom
from score070 import pose
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/070-assembly-source-v1.json');b=Q/'070';h=rec['plan']
plan=read(planpath(70))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(70))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid070.py')+sha(P/'trials/070-assembly-source-v1.json')).encode()).hexdigest()[:16]
dest=W/('edition070-'+key);media=A/'070'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'

def grid(c,v,engine):
 im=original_panel(c,v,engine)
 if c['shot'] not in {'D2','D4','D7','D11'}:return im
 row,=trace(engine['folder'])[c['views'][v][2]]
 state=pose(c['id'],int(row['tick']))
 draw=ImageDraw.Draw(im)
 cm=100*state['distance']
 def metric(units):
  if 1e-6<units<.1:return '0.1 cm 미만'
  return f'{abs(units):.1f} cm'
 left,right=bottom(state)
 a,b=left[0],right[0]
 if c['id']==15:
  b=metric(cm)
 elif c['shot']=='D4':
  a='중심 간격 '+metric(cm)
  if 0<abs(cm-50)<.05:a='중심 간격 약 50 cm'
  b='겹쳐요' if cm<50 else '떨어져요' if cm>50 else '딱 닿음'
 elif c['shot']=='D7' and c['id']>=43:
  a='중심 간격 '+metric(cm)
  if abs(cm-50)<1e-6:b='딱 닿음'
  else:
   b=('틈 ' if cm>50 else '겹침 ')+metric(abs(cm-50))
   if abs(cm-50)<.05:a='중심 간격 약 50 cm'
 elif c['shot']=='D11':
  a='겹침 '+metric(cm)
  b='각자 '+metric((10-cm)/2)
 for x,label,(prev,col) in ((232,a,left),(670,b,right)):
  if label!=prev:
   draw.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
   say(draw,x,861,label,col,35,402)
 return im

def check_inputs():
 assert locked(70)[1]==h and verify(70,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/070-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(70,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/read(D/'game'/plan['clip']/'evidence.json')['name'])==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/070-input.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or a['sourcePts']<=b['sourcePts'] for a,b in zip(game['frames'],game['frames'][1:]))
 assert sha(P/'rush070.py')==game['impl'] and sha(P/'film070.py')==engine['inputs']['runner']
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['gridSource']==sha(P/'grid070.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-070'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';fx=media/'fx.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);taps=np.zeros(n,np.float32);details=[]
  for c in cues:
   f=A/'070'/c['file'];assert sha(f)==c['sha256']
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
   ticks={7: [(60, 392)], 13: [(30, 330)], 15: [(60, 523)], 20: [(30, 392)], 25: [(60, 523)], 33: [(60, 294)], 34: [(60, 392)], 38: [(60, 523)], 44: [(60, 523)], 51: [(60, 330)], 56: [(60, 294)], 61: [(60, 392)], 66: [(60, 523)], 73: [(30, 440)], 75: [(30, 294)], 80: [(60, 523)]}
   accents={}
   for target,hz in ticks.get(c['id'],[]):
    from grid070 import trace
    frames=trace(engine['folder'])
    matches=[v for tag,v,z in c['views'] if int(frames[z][0]['tick'])==target]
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
def written(line,lang):return line[lang]
def split():
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==80 and out[-1]['end']==timeline['frames']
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
sections={'G1': '닿은 순간만 어떻게 찾을까요?', 'D1': '모든 공을 둘씩 짝지으면?', 'G2': '빈 곳까지 일일이 살필까요?', 'D2': '가까운 공과 닿은 공은 달라요', 'D3': '어느 칸에 공이 있을까요?', 'D4': '같은 칸만 보면 놓치는 것', 'G3': '크기와 간격이 제각각이죠', 'D5': '큰 공은 한 칸을 건너뛰어요', 'D6': '빈칸을 다 적어야 할까요?', 'D7': '얼마나 가까워야 닿을까요?', 'G4': '여럿이 한꺼번에 빛나요', 'D8': '앞에 있는 공만 고를 수 있을까요?', 'D9': '줄이 끝나는 곳이 중요해요', 'G5': '무리가 벌어지면 어디가 빌까요?', 'D10': '밀린 뒤 얼마나 더 갈까요?', 'D11': '똑같은 두 공은 어떻게 밀까요?', 'G6': '공이 많으면 늘 빨라질까요?', 'D12': '같은 공 256개로 재 봤어요', 'D13': '모두 한 칸에 모이면 어떨까요?', 'D14': '바닥만 보면 무엇을 놓칠까요?'}
experiments=[('비교 횟수', '공 4개와 256개'), ('로봇의 이동', '후보를 고른 뒤 확인'), ('칸의 주소', '공의 중심으로 기록'), ('모서리', '대각선의 이웃'), ('칸의 너비', '공 크기를 바꾸면'), ('공간 해싱', '칸마다 번호 찾기'), ('거리 비교', '두 반지름의 합'), ('조명 범위', '원과 부채꼴'), ('선분', '끝에서 잰 거리'), ('감속', '같은 시간에 간 거리'), ('겹침 해소', '양쪽에 절반씩'), ('흩어진 공', '전체 검사와 칸 검사'), ('몰려 있는 공', '같은 실험을 다시'), ('공의 높이', '위와 옆에서 보기')]
from score070 import VIEWS
badges={i:f'{v:02}   {experiments[v-1][0]}   ·   {experiments[v-1][1]}' for i,v in VIEWS.items()}
def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'브로타토처럼 화면이 꽉 차면',61,white)
 text(d,540,238,'누가 닿았는지 어떻게 알까?',65,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49
 breaks={2:'쌍만',16:'자리에서',39:'방법을',41:'끝까지가',43:'간격이',54:'점을',55:'지나치면',56:'늘리면',69:'실험에서',80:'잰'}
 if c['id'] in breaks and font(z,False).getlength(s)>646:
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
  if i in (1,68):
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
  if c['id'] in range(1,81):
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
 g=guard();ticket=g.SingleWorker(W/'encode070-worker.json');ticket.acquire()
 try:
  with reserve('encode-070'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid070.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-070'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
