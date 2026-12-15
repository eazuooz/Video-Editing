"""074 local v3 master. Keep each natural utterance and its translation in one cue."""
from narrate import *
from grid074 import grid
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/074-assembly-source-v1.json');b=Q/'074';h=rec['plan']
plan=read(planpath(74))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['plan']==sha(planpath(74))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
# Keep capture provenance. The new audio has the same first and last word onsets
# at 60 Hz. Extend only the last stationary pose of each adjoining shot.
def revised_timing():
 from cue074 import pose
 f=P/'trials/074-line26.json'
 assert sha(f)=='47103be497da3606bfc21432451746bee4804dc7d210c6a7a9e7952b982ef8f3'
 patch=read(f);take=patch['selection']
 assert patch['baseline']==rec['timing']['sha256'] and patch['priorGate']==rec['voiceGate']
 alt=b/'alternate26-0d4f7a6b22d4.json'
 test=b/('blind-'+patch['newTakes'][:20])/'audit.json'
 assert sha(alt)==patch['newTakes'] and sha(test)==patch['newChecks']
 assert read(test)['options'][1]==take and all(sha(test.parent/k)==v for k,v in read(test)['files'].items())
 assert sha(A/'074'/take['file'])==take['sha256']
 score=[json.loads(row)for row in (W/timeline['score']).read_text('utf8').splitlines()]
 t=0
 for c in cues:
  i=c['id']
  c['start']=t
  if i==26:
   c.update({k:take[k]for k in ('file','sha256','samples')})
   assert c['edges']=={k:round(take['words'][j]['timestamp'][0]*60)for k,j in [('start',0),('end',-1)]}
  if i in (25,26):
   c['count']+=patch['clocks']['extra'][str(i)]
   c['silence']=400*c['count']-c['samples']
   for j in range(len(c['views']),c['count']):
    c['views'].append([c['shot'],j,c['views'][-1][2]])
   for _,j,idx in c['views']:
    assert pose(i,j,c['count'],c['edges'])==score[idx]
  assert c['silence']>=0
  t+=c['count']
 assert t==patch['clocks']['after']==10782
 assert sum(c['samples']for c in cues)==patch['newSpeechSamples']
 for row in game['frames']:
  if row['id']>26:row['frame']+=13
 assert [r['frame']for r in game['frames']]==[c['start']+j for c in cues for j in range(len(c.get('sourcePts',[])))]
 engine['shown']=timeline['engineFrames']=patch['clocks']['unity']
 timeline.update(frames=t,line26=sha(f))
 return patch
line26=revised_timing()
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid074.py')+sha(P/'trials/074-assembly-source-v1.json')).encode()).hexdigest()[:16]
dest=W/('edition074-'+key);media=A/'074'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'

def check_inputs():
 assert locked(74)[1]==h and verify(74,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha'] and sha(P/'trials/074-voice-gate.json')==rec['voiceGate']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(74,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['speed']==1 and edit['crops']=={k:[t['viewport']for t in v['cuts']]for k,v in plan['gameShots'].items()} and not edit['originalAudio']
 assert sha(D/'game'/plan['clip']/read(D/'game'/plan['clip']/'evidence.json')['name'])==plan['gameShots']['G1']['sha256']
 assert edit['framing']==sha(P/'trials/074-input.json')
 src=[p for c in cues for p in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==timeline['gameFrames'] and len(set(src))==timeline['uniqueGameFrames']
 assert all(a['shot']!=b['shot'] or a['sourcePts']<=b['sourcePts'] for a,b in zip(game['frames'],game['frames'][1:]))
 assert sha(P/'rush074.py')==game['impl'] and sha(P/'film074.py')==engine['inputs']['runner']
 assert len(game['frames'])+engine['shown']==timeline['frames']
 assert len(engine['hashes'])==timeline['nativeImages']
 assert engine['config']['score']==timeline['scoreSha']==sha(W/timeline['score'])
 assert sha(Path(engine['folder'])/'trace.csv')==engine['trace']
 assert engine['inputs']['timing']==game['timing']==rec['timing']['sha256']
 assert rec['gridSource']==sha(P/'grid074.py') and evidence(rec['grid'])['header']['capture']==rec['capture']['sha256']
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
 with reserve('mix-074'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';fx=media/'fx.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);taps=np.zeros(n,np.float32);details=[]
  for c in cues:
   f=A/'074'/c['file'];assert sha(f)==c['sha256']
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
   ticks={6: [(30, 330)], 8: [(60, 392)], 13: [(60, 440)], 18: [(60, 392)], 27: [(60, 440)], 32: [(30, 523)], 37: [(60, 440)], 42: [(60, 523)], 46: [(60, 440)], 54: [(30, 392)], 59: [(30, 294)], 63: [(60, 392)], 67: [(30, 523)], 72: [(30, 440)], 79: [(30, 523)], 82: [(60, 294)], 84: [(60, 440)], 86: [(60, 330)], 88: [(60, 523)], 92: [(60, 523)]}
   accents={}
   for target,hz in ticks.get(c['id'],[]):
    from grid074 import trace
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
 assert len(out)==92 and out[-1]['end']==timeline['frames']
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
sections={'G1': '잘린 돌의 속을 보세요', 'D1': '뚜껑을 들어 보면?', 'D2': '늘 같은 자리라면', 'G2': '어디를 자를지 내가 고른다면?', 'D3': '자를 자리에 판을 넣어요', 'D4': '작은 삼각형 하나부터', 'D5': '판의 어느 쪽에 있을까요?', 'G3': '파란 선 양쪽을 봐요', 'D6': '하나가 셋이 되는 과정', 'D7': '새 점의 정확한 위치', 'D8': '무늬가 왜 꺾일까요?', 'D9': '빛을 계산할 방향', 'G4': '돌이 기울 때 뒤를 봐요', 'D10': '구멍의 가장자리를 따라가요', 'D11': '막으면 안 되는 곳', 'D12': '어느 모퉁이부터 덮을까요?', 'D13': '여덟 개로 덮인 별', 'D14': '위아래 면의 방향은 반대예요', 'G5': '속과 겉이 어떻게 다를까요?', 'D15': '겉은 줄무늬, 속은 빵', 'D16': '빈 틈에 공이 걸린다?', 'D17': '오목한 곳이 남아야 해요', 'G6': '틈 사이를 보세요', 'D18': '새로 생긴 두 면'}
experiments=[('별 케이크', '겉과 속'), ('미리 만들기', '고정된 높이'), ('평면', '자를 위치'), ('옆면 확대', '작은 삼각형'), ('거리의 부호', '위와 아래'), ('삼각형 분할', '두 교점'), ('위치 계산', '네 칸 중 한 칸'), ('무늬 좌표', '같은 비율'), ('법선', '길이 맞추기'), ('구멍 찾기', '닫힌 테두리'), ('모퉁이 검사', '안쪽 점'), ('한 귀씩', '남은 점'), ('이어 클리핑', '단면 완성'), ('옆면과 연결', '각각 덮기'), ('무늬 비교', '절단면'), ('충돌 모양', '벌어진 틈'), ('볼록한 덮개', '별의 홈'), ('완성', '두 단면')]
from score074 import VIEWS
badges={i:f'{v:02}   {experiments[v-1][0]}   ·   {experiments[v-1][1]}' for i,v in VIEWS.items()}
def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'타이니 앤 빅에서 돌을 자르면',61,white)
 text(d,540,238,'속은 누가 채울까?',65,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49
 face=font(z,False)
 if face.getlength(s)>731 and ' ' in s:
  # Break on a complete word, keeping the Korean number and unit together.
  choices=[(s[:j],s[j+1:]) for j,char in enumerate(s) if char==' ']
  good=[pair for pair in choices if not pair[1].startswith(('점 ','개','칸','번째','더','만','수 ','일만','곳','번','쪽'))]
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
  if i in (1,90):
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
  if c['id'] in range(1,93):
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
 g=guard();ticket=g.SingleWorker(W/'encode074-worker.json');ticket.acquire()
 try:
  with reserve('encode-074'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid074.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:
  with reserve('preview-074'):pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
