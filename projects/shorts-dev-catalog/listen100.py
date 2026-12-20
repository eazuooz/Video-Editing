"""Extract the decoded narration and music for review without changing the local movie."""
import edit100_v2 as edition
edition.configure()
from edit100_v2 import *
key=qa.name.removeprefix('edition-')
sha_inputs=sha(qa/'inputs.json')
import wave

if __name__=='__main__':
 with reserve('listen-100'):
  assert sha(qa/'inputs.json')==sha_inputs and pins==read(qa/'inputs.json')
  assert sha(media/'master.m4a')==read(qa/'levels.json')['aac']
  assert sha(dest/'captioned.mp4')==read(qa/'validation.json')['files']['captioned.mp4']
  wav=qa/'listen-24k.wav'
  if (qa/'listening-source.json').is_file():
   doc=read(qa/'listening-source.json')
   assert doc==dict(aac=sha(media/'master.m4a'),file=sha(dest/'captioned.mp4'),pcm=sha(wav),source=sha(Path(__file__)))
   print('Previously decoded',sha(wav))
   raise SystemExit(0)
  ff('-i',dest/'captioned.mp4','-map','0:a:0','-af',f'aresample=24000,atrim=end_sample={timeline["frames"]*400}','-ac','1','-ar','24000','-c:a','pcm_s16le',wav)
  with wave.open(str(wav)) as w:
   assert w.getparams()[:4]==(1,2,24000,timeline['frames']*400)
  store(qa/'listening-source.json',dict(aac=sha(media/'master.m4a'),file=sha(dest/'captioned.mp4'),pcm=sha(wav),source=sha(Path(__file__))))
  print(sha(wav))
