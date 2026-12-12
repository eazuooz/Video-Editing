from common import *
import yt_dlp
def grab(key,n):
 id,d,c,t=read(G/(key+'-search.json'))[int(n)] if n.isnumeric() else [n,0,'','']
 name=key+'_'+n
 url='https://www.youtube.com/watch?v='+id
 if (G/(name+'.json')).exists():return
 with yt_dlp.YoutubeDL(dict(cachedir=False,quiet=True,noprogress=True,no_warnings=True,format='bv[height=1080][ext=mp4]/bv[height=1080]/bv[height=1440]/bv[height=2160]/bv[height=720]',outtmpl=str(G/(name+'.%(ext)s')),socket_timeout=14,retries=1,extractor_retries=1)) as y:
  info=y.extract_info(url,download=False)
  print(name,info['height'],info['duration'],int((info.get('filesize') or info.get('filesize_approx') or 0)/1e6),flush=True)
  if info['duration']>1850:return
  y.process_info(info)
  p=Path(y.prepare_filename(info))
  probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,width,height,avg_frame_rate','-of','json',str(p)]))
  save(G/(name+'.json'),dict(url=url,id=id,name=p.name,title=info['title'],author=info['uploader'],license=info.get('license'),sha256=sha(p),probe=probe))
for arg in sys.argv[1:]:
 try:grab(*arg.split('_',1))
 except Exception as e:print(arg,type(e).__name__,str(e)[:115])
