from edit069 import *
import av

def packets(path):
 digest=hashlib.sha256()
 with av.open(str(path)) as src:
  assert len(src.streams.video)==1 and len(src.streams.audio)==1
  for packet in src.demux(video=0):
   if packet.size:
    digest.update(str((packet.pts*packet.time_base,packet.dts*packet.time_base,packet.size)).encode())
    digest.update(bytes(packet))
 return digest.hexdigest()

def run():
 check_inputs()
 prior='a924ba23879ec7a4'
 root=W/('edition069-'+prior)
 old=b/('edition-'+prior)
 assert sha(old/'encoded.json')=='55bcbc4a90ed40e260d88487cca38195392e7eb54e5a97b02c227ea92ea3370b'
 doc=read(old/'encoded.json')
 assert doc['plan']==h and doc['annotation']==sha(P/'grid069.py')
 assert all(sha(root/k)==v for k,v in doc['files'].items())
 assert sha(old/'validation.json')=='f606602fb953aeb81a0cce054f0ef667df766ef8f18cab7844e53d485671d463'
 assert not (qa/'encoded.json').exists() and not list(dest.glob('*.mp4'))
 assert read(qa/'subtitles.json')==read(old/'subtitles.json')==split()
 new=read(qa/'levels.json');prev=read(old/'levels.json')
 assert new['aac']==sha(media/'master.m4a')!=prev['aac']
 # Float WAV headers include a PEAK creation time. Compare the actual samples.
 for field,name in [('voice','voice.wav'),('effect','fx.wav')]:
  orig=A/'069'/prior/name;now=media/name
  assert sha(orig)==prev[field] and sha(now)==new[field]
  x,sr=sf.read(orig,dtype='float32');y,hz=sf.read(now,dtype='float32')
  assert sr==hz and np.array_equal(x,y)
 for field in ('plan','items','music','gainDb','frames'):
  assert new[field]==prev[field]
 for lang in ('ko','en'):assert sha(root/(lang+'.srt'))==sha(dest/(lang+'.srt'))
 with reserve('remux-069'):
  proof={}
  for name in ('captioned.mp4','clean.mp4'):
   ff('-i',root/name,'-i',media/'master.m4a','-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',dest/name)
   proof[name]=packets(root/name)
   assert packets(dest/name)==proof[name]
  shutil.copyfile(old/'proof.jpg',qa/'proof.jpg')
  assert sha(qa/'proof.jpg')==sha(old/'proof.jpg')
  store(qa/'encoded.json',dict(plan=h,source=sha(P/'edit069.py'),annotation=sha(P/'grid069.py'),dest=dest.as_posix(),frames=timeline['frames'],files={f.name:sha(f) for f in dest.iterdir() if f.is_file()},approved=False,prior=sha(old/'encoded.json'),streamCopy=proof,remux=sha(Path(__file__)),musicDip=[44.6,45.0,45.48,46.07]))
if __name__=='__main__':run()
