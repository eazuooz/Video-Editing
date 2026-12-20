"""Local paired masters for the van experiment. Open only the complete reviewed inputs."""
from series import *
import math, functools, numpy as np, soundfile as sf
from PIL import Image
from layout100 import label
from guide100 import panel
from production_scope import excluded
import film100
import rush100

M=R/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
GATE=P/'trials/100-voice-gate.json'
root=Q/'100'


def source_pins():
 return {k:sha(P/k) for k in ('edit100.py','layout100.py','guide100.py','score100.py',
                            'film100.py','rush100.py','timing100.py','cue100.py')}


def inputs():
 if not __debug__ or 100 in excluded():
  raise ValueError('Edition blocked by scope or disabled checks')
 gate=read(GATE)
 if gate['acceptedRaw'] is not True or not gate['listened'] or gate['holds']:
  raise ValueError('Finish voice checks first')
 assert sha(M)==read(prev/'levels-01.json')['music']
 job,rows,_,meta=film100.inputs()
 path,= (f for f in root.glob('capture-film100-*-'+meta['timing'][:12]+'.json')
         if read(f)['inputs']==meta)
 capture=read(path)
 folder=Path(capture['folder'])
 assert folder.resolve().parent==W.resolve() and folder.name.startswith('film100-')
 assert capture['config']['score']==job['scoreSha'] and capture['trace']==sha(folder/'trace.csv')
 assert capture['shown']==job['engineFrames'] and len(capture['hashes'])==len(rows)
 assert all(sha(folder/f'{i:05}.png')==capture['hashes'][f'{i:05}.png'] for i in range(len(rows)))
 assert job['guide']==sha(P/'guide100.py')
 panels,file,receipt,pics,*_=rush100.prepare()
 rush100.verify(panels,file,receipt,pics)
 assert receipt['timing']==meta['timing']==gate['timing']
 assert meta['voiceGate']==receipt['voiceGate']==sha(GATE)
 assert job['frames']==len(pics)+capture['shown']
 assert len(set(p['frame'] for p in pics))==1632
 from layout100 import title,sections
 script=read(P/'plans/100.json')
 assert ' '.join(title)==script['title'] and set(sections)==set(l['shot'] for l in script['lines'])
 pins=dict(n=100,plan=job['plan'],voice=job['voice'],timing=meta['timing'],capture=sha(path),
           panels=sha(file),voiceGate=sha(GATE),music=sha(M),sources=source_pins())
 return script,job,capture,read(file),pins


def configure():
 global plan,timeline,engine,game,pins,h,cues,dest,qa,media,gameIndex
 plan,timeline,engine,game,pins=inputs()
 h=pins['plan']
 cues=timeline['cues']
 key=hashlib.sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest()[:20]
 dest=W/('edition100-'+key)
 media=A/'100'/key
 qa=root/('edition-'+key)
 gameIndex={row['frame']:row for row in game['frames']}
 for f in (dest,media,qa):f.mkdir(exist_ok=True,parents=True)
 rec=qa/'inputs.json'
 if not rec.exists():store(rec,pins)
 assert read(rec)==pins


def written(line,lang):
 return line[lang]


@functools.lru_cache(maxsize=4)
def demonstration(i,tick,index):
 filename=f'{index:05}.png'
 image=Path(engine['folder'])/filename
 assert sha(image)==engine['hashes'][filename]
 with Image.open(image) as src:return panel(src.convert('RGB'),i,tick)


def material(c,n):
 j=n-c['start']
 assert 0<=j<c['count']
 if c['shot'].startswith('G'):
  row=gameIndex[n]
  assert row['id']==c['id'] and row['sourcePts']==c['sourcePts'][j]
  file=Path(game['base'])/row['file']
  assert sha(file)==row['sha256']
  with Image.open(file) as src:
   assert src.size==(984,984)
   return src.convert('RGB')
 shot,f,index=c['views'][j]
 assert shot==c['shot'] and f==j and n not in gameIndex
 return demonstration(c['id'],c['clockFrames'][j],index)


def ff(*args):
 subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-xerror','-threads','3',*map(str,args)],check=True)
def measure(f):
 s=subprocess.run(['ffmpeg','-hide_banner','-i',str(f),'-vn','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,check=True).stderr.decode('utf8',errors='replace')
 return json.loads(s[s.rindex('{'):s.rindex('}')+1])
def sound():
 out=qa/'levels.json';music=media/'master.m4a'
 if out.exists():
  assert read(out)['aac']==sha(music);return
 with reserve('mix-100'):
  assert not list(media.glob('*'))
  raw=media/'voice.wav';mix=media/'mix.wav';n=timeline['frames']*800
  voice=np.zeros(n//2,np.float32);details=[]
  for c in cues:
   f=A/'100'/c['file'];assert sha(f)==c['sha256']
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
 g=guard();ticket=g.SingleWorker(W/'encode100-worker.json');ticket.acquire()
 try:
  with reserve('encode-100'):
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'guide100.py'),simulation=sha(P/'score100.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()

def main(mode):
 if mode not in ('mix','preview','encode'):
  raise ValueError('preview | mix | encode')
 configure()
 segs=captions()
 if mode=='preview':
  with reserve('preview-100'):
   pilot(segs)
   store(qa/'preview.json',dict(images={f.name:sha(f) for f in sorted(qa.glob('*.png'))},
                                sheet=sha(qa/'proof.jpg'),inputs=sha(qa/'inputs.json')))
 elif mode=='mix':
  sound()
 else:
  review=read(qa/'preview-check.json')
  assert review['preview']==sha(qa/'preview.json') and review['holds']==[]
  assert review['levels']==sha(qa/'levels.json') and review['inputs']==sha(qa/'inputs.json')
  preview=read(qa/'preview.json')
  assert len(preview['images'])==140 and preview['sheet']==sha(qa/'proof.jpg')
  assert all(sha(qa/file)==digest for file,digest in preview['images'].items())
  assert source_pins()==pins['sources']
  encode(segs)


if __name__=='__main__':
 main(sys.argv[1])
