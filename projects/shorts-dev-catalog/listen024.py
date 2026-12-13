"""Extract the decoded narration and music for review without changing the local movie."""
from edit024 import *
import wave

if __name__=='__main__':
 with reserve('listen-024'):
  check_inputs()
  assert sha(media/'master.m4a')==read(qa/'levels.json')['aac']=='5bce088c05fa95bfaf2f7f7f149c255b4cf6d73670694a754b005176bb9f9376'
  assert sha(dest/'captioned.mp4')==read(qa/'validation.json')['files']['captioned.mp4']
  wav=qa/'listen-24k.wav'
  ff('-i',dest/'captioned.mp4','-map','0:a:0','-af',f'aresample=24000,atrim=end_sample={timeline["frames"]*400}','-ac','1','-ar','24000','-c:a','pcm_s16le',wav)
  with wave.open(str(wav)) as w:
   assert w.getparams()[:4]==(1,2,24000,3288800)
  print(sha(wav))
