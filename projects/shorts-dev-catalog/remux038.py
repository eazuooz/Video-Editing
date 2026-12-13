"""038. Reuse both compressed video tracks after a line-level correction."""
from edit038 import *
import av

def packets(f):
 with av.open(str(f)) as m:
  for p in m.demux(video=0):
   if p.size:yield (p.pts*p.time_base,p.dts*p.time_base,hashlib.sha256(bytes(p)).hexdigest())

def run():
 check_inputs()
 prior='372ed62e1c6e88d0'
 old=b/('edition-'+prior)
 original=W/('edition038-'+prior)
 assert prior!=key and sha(old/'validation.json')=='c058f3231db238ccd996138fd61d7b31d258b535a907fc7ff527446b80a4c9fc'
 first=read(old/'encoded.json')
 assert first['plan']==h and first['source']==sha(old/'edit038.py')
 assert first['annotation']==sha(P/'grid038.py')
 assert sha(media/'master.m4a')==read(qa/'levels.json')['aac']
 assert read(old/'subtitles.json')==split()==read(qa/'subtitles.json')
 before=sf.read(A/'038'/prior/'voice.wav',dtype='float32')[0]
 after=sf.read(media/'voice.wav',dtype='float32')[0]
 l=cues[37]['start']*400;r=l+cues[37]['samples']
 assert np.array_equal(before[:l],after[:l]) and np.array_equal(before[r:],after[r:])
 assert np.max(np.abs(before[l:r]*10**(-1.4/20)-after[l:r]))<1e-6
 # libsndfile stores the creation time in the PEAK header of float WAVs.
 fx=A/'038'/prior/'fx.wav'
 assert sha(fx)==read(old/'levels.json')['effect']
 assert sha(media/'fx.wav')==read(qa/'levels.json')['effect']
 left,right=fx.read_bytes(),(media/'fx.wav').read_bytes()
 timestamp=left.index(b'PEAK')+12
 assert left[:timestamp]==right[:timestamp] and left[timestamp+4:]==right[timestamp+4:]
 assert np.array_equal(sf.read(fx)[0],sf.read(media/'fx.wav')[0])
 assert not (qa/'encoded.json').exists()
 for name in ('proof.jpg',):
  if not (qa/name).exists():shutil.copyfile(old/name,qa/name)
  assert sha(qa/name)==sha(old/name)
 counts={}
 for name,sig in first['files'].items():
  src=original/name;out=dest/name
  assert sha(src)==sig
  if name.endswith('.srt'):
   assert sha(out)==sig
   continue
  ff('-i',src,'-i',media/'master.m4a','-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',out)
  count=0
  for p,q in zip(packets(src),packets(out),strict=True):
   assert p==q
   count+=1
  assert count==timeline['frames']
  counts[name]=count
 store(qa/'encoded.json',dict(plan=h,source=sha(P/'edit038.py'),annotation=sha(P/'grid038.py'),dest=dest.as_posix(),frames=timeline['frames'],files={name:sha(dest/name) for name in first['files']},approved=False,
  change=dict(driver=sha(Path(__file__)),priorEdition=prior,priorEncoded=sha(old/'encoded.json'),priorContinuity=sha(old/'continuity.json'),cue=38,voiceDeltaDb=-1.4,range24k=[l,r],identicalVideoPackets=counts)))
 print('Unchanged encoded frames and timestamps',counts)
if __name__=='__main__':
 with reserve('remux-038'):run()
