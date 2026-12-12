"""Create time-addressable listening material from the actual master. No approval inferred."""
from series import *
import av, importlib, math, wave, numpy as np
def prepare(n):
 assert n in scope
 s=importlib.import_module(f'edit{n:03}')
 s.check_inputs()
 mix=s.media/'master.m4a'
 assert sha(mix)==read(s.qa/'levels.json')['aac']
 target=s.qa/'monitor.wav'
 log=s.qa/'monitor.json'
 if log.exists():
  assert read(log)['source']==sha(mix) and read(log)['monitor']==sha(target)
  print(log);return
 with reserve(f'audio-review-{n}'):
  assert not target.exists() and not log.exists()
  digest=hashlib.sha256();sample_count=0
  with av.open(str(mix)) as movie,wave.open(str(target),'wb') as fp:
   a=movie.streams.audio[0]
   assert a.codec_context.sample_rate==48000 and len(a.layout.channels)==2
   fp.setparams((1,2,24000,0,'NONE','not compressed'))
   conv=av.AudioResampler(format='s16',layout='mono',rate=24000)
   for packet in movie.decode(a):
    arr=packet.to_ndarray()
    assert abs(packet.time-sample_count/48000)<1/48000 and np.all(np.isfinite(arr))
    digest.update(arr.tobytes());sample_count+=packet.samples
    for part in conv.resample(packet):fp.writeframesraw(part.to_ndarray().tobytes())
   for part in conv.resample(None):fp.writeframesraw(part.to_ndarray().tobytes())
  count=s.timeline['frames']*800
  assert 0<=sample_count-count<1024
  with wave.open(str(target),'rb')as check:
   assert abs(check.getnframes()*2-sample_count)<3
  starts=[round(j/10,1) for j in range(0,math.ceil(sample_count/4800),99)]
  store(log,dict(source=sha(mix),monitor=sha(target),audio=digest.hexdigest(),samples=sample_count,format='24kHz mono PCM16 monitoring copy of decoded stereo AAC',starts=starts,maxSeconds=10,listeningConfirmed=False))
  print(log,sha(log),starts)
if __name__=='__main__':prepare(int(sys.argv[1]))
