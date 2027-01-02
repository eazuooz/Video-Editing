"""Replace a spoken take within its booked slot, leaving both 60 Hz video tracks untouched."""
from edit import *
import shutil

def video_hash(p):
 return sp.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:v','-c','copy','-f','hash','-hash','sha256','-']).decode().strip()

def choose():
 src=V/'measurement/11.wav'
 dst=V/'voice/11.wav'
 original=V/'first-takes/11.wav'
 if not original.exists():shutil.copyfile(dst,original)
 target=sf.info(str(original)).frames
 src_len=sf.info(str(src)).frames
 ratio=src_len/target
 print('timing ratio',ratio,flush=True)
 assert .80<ratio<1.20
 ff(['-i',src,'-af',f'atempo={ratio},apad=whole_len={target},atrim=end_sample={target},afade=out:st={target/48000-.012}:d=0.012',V/'measurement/pick.wav'])

 # Keep the first question and its clean pause, then take the clearer second sentence.
 a,sr=sf.read(original);b,_=sf.read(V/'measurement/pick.wav')
 a[int(2.60*sr):]=0;b[:int(3.087*sr)]=0
 b[int(3.087*sr):int(3.087*sr)+384]*=np.linspace(0,1,384)
 sf.write(V/'measurement/pick.wav',a+b,sr)
def replace_track():
 snapshot=V/'before-pickup';snapshot.mkdir(exist_ok=True)
 assert not (snapshot/'captioned.mp4').exists()
 for key in ('timing.json','checks.json','words-voice.json','words-mix.json','levels.json','mix.json','final-mix.wav','narration.wav','captions.ko.srt','captions.en.srt'):
  shutil.copyfile(E/key,snapshot/key)
 shutil.copyfile(V/'measurement/pick.wav',V/'voice/11.wav')
 new=showtime()
 t=timing(new)
 assert read(E/'timing.json')==read(snapshot/'timing.json')
 for lang in ('ko','en'):
  key=f'captions.{lang}.srt'
  assert sha(E/key)==sha(snapshot/key)
 # Retain the levels from the checked mix to keep every other sentence unchanged.
 old=read(snapshot/'mix.json')
 gain=old['gain']
 ff(['-i',E/'narration.wav','-i',E/'music.wav','-filter_complex',f'[0:a]pan=stereo|c0=c0|c1=c0,volume={gain-3.01}dB[x];[x][1:a]amix=inputs=2:normalize=0:duration=first,alimiter=limit=.813:level=0:attack=5:release=70:latency=1','-ar','48000','-c:a','pcm_s24le',E/'final-mix.wav'])
 old['voice']=db(E/'narration.wav');old['master']=db(E/'final-mix.wav')
 save(E/'mix.json',old)
 result={}
 for name in ('captioned.mp4','clean.mp4'):
  current=E/name;patched=E/('new-'+name)
  ff(['-i',current,'-i',E/'final-mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','faststart',patched])
  assert video_hash(current)==video_hash(patched)
  result[name]=video_hash(patched)
  current.replace(snapshot/name);patched.replace(current)
 save(E/'pickup.json',dict(retainedVideoStreams=result,retainedTimeline=True,take=11,frames=t))
 verify()
if __name__=='__main__':
 if sys.argv[1]=='choose':choose()
 elif sys.argv[1]=='apply':replace_track()
