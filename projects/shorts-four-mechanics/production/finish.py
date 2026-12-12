from master import *
from mapping import map_inputs,trace
from check import verify
from package import page
from fix import select
if __name__=='__main__':
 for mode in sys.argv[1:]:
  if mode=='pilot':
   select()
   map_inputs()
   capture(True)
   for k in episodes:preview(k)
  if mode=='native':
   capture(False)
   trace()
  if mode=='mix':
   with reserve('sound-revision'):
    for k in ('01','04'):sound(k)
  if mode=='encode':
   with reserve('paired-vertical-encode'):
    for k in episodes:
     if not (O/k/'captioned.mp4').exists():movie(k)
  if mode=='readback':
   with reserve('asr'):asr()
  if mode=='check':
   with reserve('decode-qa'):
    for k in episodes:verify(k)
  if mode=='package':page()
