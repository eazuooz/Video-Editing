"""Isolated game footage candidates. Local use only; licensed public use is never inferred."""
from series import *
import yt_dlp,re
G=D/'game'
def setup(**kw):
 return yt_dlp.YoutubeDL(dict(cachedir=False,noplaylist=True,no_warnings=True,quiet=True,noprogress=True,socket_timeout=15,retries=1,extractor_retries=1,**kw))
def query(n,term):
 assert int(n) in scope and n==str(int(n)).zfill(3)
 disk();G.mkdir(exist_ok=True,parents=True)
 f=G/f'{n}-{hashlib.sha256(term.encode()).hexdigest()[:12]}.json'
 if not f.exists():
  with setup(extract_flat=True) as y:
   items=y.extract_info('ytsearch10:'+term,download=False)['entries']
   store(f,dict(n=n,query=term,items=[{k:i.get(k) for k in ['id','channel','title','duration']} for i in items if i]))
 for i in read(f)['items']:print(i['id'],i['duration'],i['channel'],i['title'][:92])
def fetch(n,id_):
 disk()
 assert int(n) in scope and n==str(int(n)).zfill(3)
 assert re.fullmatch('[a-zA-Z0-9_-]{11}',id_)
 assert any(it['id']==id_ for f in G.glob(n+'-*.json') for it in read(f)['items'])
 dest=G/id_;dest.mkdir(exist_ok=True)
 if (dest/'evidence.json').exists():
  v=read(dest/'evidence.json');assert sha(dest/v['name'])==v['sha256'];print(v['name']);return
 url='https://www.youtube.com/watch?v='+id_
 with setup(format='bv[width=1920][height=1080][ext=mp4]/bv[width=1920][height=1080]',outtmpl=str(dest/'game.%(ext)s')) as y:
  info=y.extract_info(url,download=False)
  assert info['id']==id_ and info['duration']<=2400 and info['acodec']=='none'
  y.process_info(info)
  p=Path(y.prepare_filename(info))
  probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,width,height,avg_frame_rate','-of','json',str(p)]))
  assert len(probe['streams'])==1 and probe['streams'][0]['width']==1920 and probe['streams'][0]['height']==1080
  v=dict(url=url,id=id_,title=info['title'],author=info.get('uploader'),license=info.get('license'),sha256=sha(p),probe=probe,name=p.name,publicUseConfirmed=False)
  store(dest/'evidence.json',v);print(v)
if __name__=='__main__':
 cmd,n,x=sys.argv[1:];{'query':query,'fetch':fetch}[cmd](n,x)
