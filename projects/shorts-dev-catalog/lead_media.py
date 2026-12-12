"""Acquire the selected silent full HD local analysis source under the shared production guard."""
from cc_sources import *
from decisions import planpath
def acquire(k):
 assert int(k) in scope and k==str(int(k)).zfill(3)
 trial=P/'trials'/(k+'-input.json');plan=read(planpath(int(k)));clip=plan['clip']
 lead=Q/'leads'/k/(clip+'.json');r=read(trial)
 assert sha(lead)==r['leadSha'] and read(lead)['url']==r['gameLead']
 l=inspect(k,clip)
 assert l['license']=='Creative Commons Attribution license (reuse allowed)' and 0<l['duration']<=2400 and l['formats']
 dest=G/clip;ev=dest/'evidence.json'
 if not ev.is_file():
  with reserve('acquire-'+k):
   assert not ev.is_file() and sha(lead)==r['leadSha']
   fetch(k,clip)
 a=read(ev)
 assert all(l[t]==a[t] for t in ('id','url','title','author','license'))
 assert a['sha256']==sha(dest/a['name'])
 assert not a['publicUseConfirmed']
 v,=a['probe']['streams']
 assert (v['codec_type'],v['width'],v['height'])==('video',1920,1080)
 print(k,sha(ev),v['avg_frame_rate'])
if __name__=='__main__':acquire(sys.argv[1])
