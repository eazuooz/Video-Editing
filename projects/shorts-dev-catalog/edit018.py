"""018 local v3 master. Captions follow real ASR word boundaries in longer explanations."""
from narrate import *
from grid018 import grid,trace
import math,functools,itertools,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
rec=read(P/'trials/018-assembly.json');b=Q/'018';h=rec['plan']
plan=read(planpath(18))
def evidence(v):
 f=b/v.get('path',v.get('file'));assert sha(f)==v['sha256'];return read(f)
timeline=evidence(rec['timing']);engine=evidence(rec['capture']);game=evidence(rec['panels'])
assert timeline['plan']==game['plan']==engine['inputs']['pilot']['plan']==sha(planpath(18))==h
blind=b/('blind-'+rec['voice'][:20])
cues=timeline['cues']
M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
assert sha(M)==read(prev/'levels-01.json')['music']
key=hashlib.sha256((sha(Path(__file__))+sha(P/'grid018.py')+sha(P/'trials/018-assembly.json')).encode()).hexdigest()[:16]
dest=W/('edition018-'+key);media=A/'018'/key;qa=b/('edition-'+key)
mint='#79e3ce';white='#f5f5f5';navy='#101d32';gold='#edce83'
def check_inputs():
 assert locked(18)[1]==h and verify(18,h)['samples']==rec['rawSamples']
 assert sha(blind/'audit.json')==rec['blindSha']
 assert all(sha(blind/k)==v for k,v in read(blind/'audit.json')['files'].items())
 assert sha(proofpath(18,h))==rec['voice']==timeline['voice']
 assert not timeline['shortages']
 edit=game['decision']
 assert edit['source']==plan['clip'] and edit['nativeFps']==60 and edit['square']==[386,0,1024]
 src=[pts for c in cues for pts in c.get('sourcePts',[])]
 assert src==[r['sourcePts']for r in game['frames']] and len(src)==len(set(src))
 assert all(a<b for a,b in zip(src,src[1:]))
 assert sha(P/'zoo018.py')==game['impl'] and sha(P/'CatalogMarket018.cs.txt')==engine['inputs']['source']
 assert len(game['frames'])+len(engine['hashes'])==timeline['frames']
 assert sha(R/'unity/VideoEditing/Assets/Editor/CatalogMarket018.cs')==engine['inputs']['source']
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
 with reserve('mix-018'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';fx=media/'fx.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);taps=np.zeros(n,np.float32);details=[]
  for c in cues:
   f=A/'018'/c['file'];assert sha(f)==c['sha256']
   x,sr=sf.read(f,dtype='float32');assert sr==24000 and len(x)==c['samples']
   blocks=x[:len(x)//960*960].reshape(-1,960)
   db=10*np.log10(np.mean(blocks*blocks,axis=1)+1e-10);active=db[db>db.max()-25]
   wanted=-21.5-float(np.median(active))
   gain=min(10,max(-10,wanted),-1-20*math.log10(abs(x).max()))
   a=c['start']*400;voice[a:a+len(x)]=x*10**(gain/20)
   details.append(dict(id=c['id'],source=sha(f),gain=round(gain,3),samples=len(x)))
   if c['id'] in (8,11,15,18,22,27,28):
    offset=round((c['count']-1)*{8:.46,11:.23,18:.5,28:.28}.get(c['id'],0))
    pos=(c['start']+offset)*800;t=np.arange(5900)/48000
    taps[pos:pos+len(t)]=.045*np.sin(2*np.pi*t*(720+710*t))*np.exp(-t*36)*np.minimum(1,t*520)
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
   ff('-i',mix,'-af',f'volume={corr}dB','-c:a','aac','-b:a','192k',m)
   final=measure(m)
   if float(final['input_tp'])<=-1.5:break
   corr+=-1.85-float(final['input_tp'])
  assert float(final['input_tp'])<=-1.5
  shutil.copyfile(m,music)
  store(out,dict(plan=h,items=details,voice=sha(raw),music=sha(M),effect=sha(fx),gainDb=gain,correction=corr,final=final,mix=sha(mix),frames=n,aac=sha(music)))
  print('Voice and music',n,final['input_i'],final['input_tp'])
def written(line,lang):
 # The voiced game name is read aloud as "two". Preserve the official numeral on screen.
 if lang=='ko' and line['id']==1:
  assert line['ko'].startswith('플래닛 주 투에서 ')
  return line['ko'].replace('플래닛 주 투에서 ','플래닛 주 2에서 ',1)
 return line[lang]
def split():
 breaks={int(k):v for k,v in rec['subtitleBreaks'].items()}
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=written(l,'ko'),written(l,'en')
  if i in breaks:
   k,e=breaks[i];words=read(blind/'asr'/('c%03d.json'%i))['words']
   pos=ko.index(' '+k)+1
   import re
   clean=lambda s:re.sub(r'[^가-힣a-zA-Z0-9]','',s)
   # Exact blind prefixes for the two numeric readings and the audible game name at cue 13.
   forms={int(k):v for k,v in rec['prefixes'].items()}
   target=clean(forms.get(i,ko[:pos]))
   j,=[j for j in range(1,len(words)) if clean(''.join(w['text'] for w in words[:j]))==target]
   a,z=words[j]['timestamp'];l,b=words[j-1]['timestamp'];assert 0<=l<b<=a<z<=c['samples']/24000,(i,j,a,z,l,b)
   middle=start+round(60*a);assert min(end-middle,middle-start)>=55,(i,j,a,middle-start,end-middle)
   other=en.index(e)
   out.append(dict(id=i,start=start,end=middle,ko=ko[:pos].strip(),en=en[:other].strip()))
   start=middle;ko=ko[pos:];en=en[other:]
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==31+len(breaks) and out[-1]['end']==timeline['frames']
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
def text(d,x,y,s,n,color,limit=892,bold=True):
 while font(n,bold).getlength(s)>limit:n-=1
 f=font(n,bold);l,t,r,z=d.textbbox((0,0),s,font=f)
 d.text((round(x-(l+r)/2),round(y-(t+z)/2)),s,color,font=f)
 return n
sections={'G1':'어느 길로 갈지 누가 정할까요?','D1':'사람을 그리는 일과 길을 고르는 일','G2':'지나는 손님과 멈추는 손님','D2':'같은 공연을 보고도 반응이 다른 이유','D3':'목적지는 같이, 발걸음은 따로','D4':'한 장의 안내도를 같이 쓴다면?','G3':'다 함께 걸어도 보폭은 달라요','G4':'여럿이 함께 쓸 수 있는 길 안내'}
badges={
 3:'직접 만든 시장   ·   한 명을 따라서',4:'사람을 그리는 비용',5:'가까운 사람과 부딪히지 않으려면?',
 6:'방향을 묻는 횟수만 셉니다',7:'같은 인원   ·   시점 이동',8:'삼각형 수만 줄이면?',9:'이번엔 판단 주기를 변경',10:'걷기는 계속, 확인은 띄엄띄엄',11:'확인 사이에 길이 막힌다면?',12:'가까운 사람에게 더 많은 계산',13:'가까운 행인과 먼 행인',
 15:'공연 시작   ·   누가 올까요?',16:'성향만 바꾼 두 손님',17:'거리만 바꾸고 반응 비교',18:'공연자가 오른쪽을 봅니다',19:'정면과 뒤의 반응 차이',
 20:'네 명에게 각각 출구를 묻기',21:'두 갈래로 갈라진 가족',22:'이번엔 한쪽 출구로 함께',23:'앞사람을 피하는 건 각자',
 24:'공연이 끝나고 한꺼번에 퇴장',25:'숫자는 출구까지 남은 칸 수',26:'한 칸 작은 숫자를 따라서',27:'길을 막아 보겠습니다',28:'우회하는 거리 다시 계산',29:'여러 출발점에서 하나의 출구로'}
def label(c,sub):
 im=Image.new('RGB',(1080,2160));d=ImageDraw.Draw(im)
 text(d,540,137,'플래닛 주 2처럼',78,white);text(d,540,238,'손님 100명이 걷는다면?',80,gold)
 text(d,540,345,sections[c['shot']],41,mint)
 s=sub['ko'];z=49;words=s.split()
 if font(z,False).getlength(s)>794:
  lines=min([[' '.join(words[:j]),' '.join(words[j:])] for j in range(1,len(words))],key=lambda a:max(font(z,False).getlength(v) for v in a)+(120 if a[1].split()[0] in ['수','게','때','건','더','데도','할지','칸','칸에서','가지에','개면','비친','싶은','원본을'] else 0)+(240 if a[0].split()[-1] in ("두","한","열","네","세","숲은","산은","때","옅게") else 0))
 else:lines=[s]
 manual={1:['플래닛 주 2에서','이 길이 텅 비면 어떨까요?']}
 if c['id'] in manual:lines=manual[c['id']]
 while max(font(z,False).getlength(a) for a in lines)>808:z-=1
 assert z>=42 and ' '.join(lines)==s,(s,z)
 w=math.ceil(max(font(z,False).getlength(a) for a in lines)/2)+24;ht=32*len(lines)+14
 d.rectangle((554-w,2054-ht,554+w,2054+ht),'#073c32')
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
  if i in (1,31):
   alpha=min(1,j/12,(c['count']-j-1)/12);img=cat('puzzled' if i==1 else 'relief')
   b.paste(img,(803,98),img.getchannel('A').point(lambda p:round(max(0,alpha)*p)))
  return b
 n=c['unityStart']+j
 name=f'{n:06}.jpg';f=Path(engine['folder'])/name
 assert sha(f)==engine['hashes'][name]
 with Image.open(f) as frame:
  b=Image.new('RGB',(984,984),navy)
  b.paste(badge(i),(0,0))
  # Scale the full engine view under the header and use actual per-frame counts.
  b.paste(grid(frame.resize((902,902),Image.Resampling.LANCZOS),i,n,engine),(41,82))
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
  if c['id'] in range(1,32):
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
 g=guard();ticket=g.SingleWorker(W/'encode018-worker.json');ticket.acquire()
 try:
  with reserve('encode-018'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'grid018.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()
if __name__=='__main__':
 check_inputs();segs=captions()
 if sys.argv[1:]==['preview']:pilot(segs)
 elif sys.argv[1:]==['mix']:sound()
 elif sys.argv[1:]==['encode']:encode(segs)
 else:raise ValueError('preview | mix | encode')
