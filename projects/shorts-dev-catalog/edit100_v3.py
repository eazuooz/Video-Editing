"""Third cut. Keep the second cut's source frames, overlays outside D25-27 and mix."""
from series import *
import math, functools
from PIL import Image
from layout100 import label
from assist100 import panel
import edit100_v2 as recrop

root, GATE, stamp, ff, prior, media = recrop.root, recrop.GATE, recrop.stamp, recrop.ff, recrop.prior, recrop.media
patch_frames = recrop.patch_frames
apply_patch_files = recrop.apply_patch_files


def source_pins():
 return {**recrop.source_pins(), **{name:sha(P/name) for name in
        ('edit100_v3.py','assist100.py','review100_v3.py')}}


def configure(build=False):
 global plan,timeline,engine,game,pins,h,cues,dest,qa,gameIndex,patch_folder
 recrop.configure()
 before = recrop.qa
 assert before.name=='edition-e63782d2351b07843a0c'
 assert sha(before/'preview.json')=='515c48121fb538ed84c2ac734bb4743d97891110fb5a56b7e46a4cbd5e9cafbb'
 assert sha(before/'patch.json')=='fb8e330182b2443233891e4f371ae53ccbefbfa14b15bd53304b7f47157bcdd4'
 plan,timeline,engine,game = recrop.plan,recrop.timeline,recrop.engine,recrop.game
 h,cues,gameIndex,patch_folder = recrop.h,recrop.cues,recrop.gameIndex,recrop.patch_folder
 pins=dict(recrop.pins,sources=source_pins(),second=sha(before/'inputs.json'))
 key=hashlib.sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest()[:20]
 dest=W/('edition100-'+key)
 qa=root/('edition-'+key)
 if build:
  assert not qa.exists() and not dest.exists()
  qa.mkdir(parents=True)
  dest.mkdir()
  for name in ('patch.json','levels.json'):
   shutil.copyfile(before/name,qa/name)
  store(qa/'inputs.json',pins)
 assert read(qa/'inputs.json')==pins and sha(qa/'levels.json')==pins['levels']
 assert sha(qa/'patch.json')==pins['patch']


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
  file=(patch_folder if n in patch_frames else Path(game['base']))/row['file']
  assert sha(file)==row['sha256']
  with Image.open(file) as src:
   assert src.size==(984,984)
   return src.convert('RGB')
 shot,f,index=c['views'][j]
 assert shot==c['shot'] and f==j and n not in gameIndex
 return demonstration(c['id'],c['clockFrames'][j],index)


def split():
 out=[]
 for c,l in zip(cues,plan['lines'],strict=True):
  i=c['id'];assert l['id']==i;start=c['start'];end=start+c['count']
  ko,en=l['ko'],l['en']
  out.append(dict(id=i,start=start,end=end,ko=ko,en=en))
 assert len(out)==70 and out[-1]['end']==timeline['frames']
 for lang in ['ko','en']:
  assert ' '.join(r[lang] for r in out)==' '.join(l[lang] for l in plan['lines'])
 return out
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
   store(qa/'encoded.json',dict(plan=h,source=sha(Path(__file__)),annotation=sha(P/'assist100.py'),framing=sha(P/'framing100.py'),patch=pins['patch'],simulation=sha(P/'score100.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False))
 finally:ticket.close()


def encode_checked():
 configure()
 segs=split()
 assert read(qa/'subtitles.json')==segs and sha(qa/'subtitles.json')==sha(prior/'subtitles.json')
 review=read(qa/'preview-check.json')
 assert review['grid']==sha(qa/'inspection.json') and review['patch']==pins['patch']
 assert review['preview']==sha(qa/'preview.json') and review['holds']==[]
 assert review['levels']==sha(qa/'levels.json') and review['inputs']==sha(qa/'inputs.json')
 preview=read(qa/'preview.json')
 assert len(preview['images'])==140 and preview['sheet']==sha(qa/'proof.jpg')
 assert all(sha(qa/file)==digest for file,digest in preview['images'].items())
 assert source_pins()==pins['sources']
 encode(segs)

if __name__=='__main__':
 if sys.argv[1:]!=['encode']:raise ValueError('Expected encode')
 encode_checked()
