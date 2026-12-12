"""Muted 2 s matched camera comparison for the engine decision. The final edit is separate."""
from pilot013 import *
from inspect013 import inspect
def compare(key):
 disk()
 root=Q/'013';name='pilot013-'+key
 rp=root/('sample-'+name+'.json');a=root/('analysis-'+name+'.json')
 x=read(rp);d=Path(x['capture']);y=read(a)
 assert x['inputs']==inputs() and y['sourceSha']==sha(rp) and y['allUpperWarningsSeparated']
 for n,s in x['frames'].items():assert sha(d/n)==s
 f=root/('compare-'+key+'.mp4')
 if not f.exists():
  t=f.with_suffix('.tmp.mp4')
  filters="[0:v][1:v]hstack=inputs=2,scale=1920:960:flags=lanczos,pad=1920:1080:0:120:color=0x102139"
  for label,center in [('조종석에만 표시',480),('시야에도 경고 표시',1440)]:
   filters+=r",drawtext=fontfile='C\:/Windows/Fonts/malgunbd.ttf':text='"+label+"':fontcolor=white:fontsize=51:x="+str(center)+"-text_w/2:y=32"
  with reserve('unity-comparison-preview-013'):
   args=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-filter_complex_threads','2']
   for i in range(2):args+=['-threads','2','-framerate','60','-start_number','0','-i',str(d/f'D4-{i}-%03d.jpg')]
   subprocess.run(args+['-filter_complex',filters,'-frames:v','120','-an','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-threads','4','-movflags','+faststart',t],check=True)
   assert not f.exists();t.rename(f)
 import av
 with av.open(str(f)) as inp:
  assert len(inp.streams.video)==1 and not inp.streams.audio
  times=[fr.time for fr in inp.decode(video=0)]
  assert len(times)==120 and all(abs(t-i/60)<1e-6 for i,t in enumerate(times))
 print(f,sha(f))
if __name__=='__main__':
 assert len(sys.argv)==2 and re.fullmatch('[a-f0-9]{16}',sys.argv[1])
 compare(sys.argv[1])
