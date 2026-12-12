from common import *
import yt_dlp
qs=['Ghost of Tsushima walking tall grass field horse no commentary','Celeste chapter 1 gameplay no commentary forsaken city','Rollerdrome gameplay 4k no commentary','Dark Souls 3 camera wall boss camera issues gameplay','pac man arcade level 1 original gameplay','Stardew Valley first day sleep saving game gameplay no commentary','Super Mario 3D World moving platforms gameplay switch world 1-2','Elden ring open stormveil castle doors gameplay no commentary','untitled goose game garden gameplay no commentary','minecraft z-fighting distance bug far from spawn','animal crossing new horizons island walk no commentary fall','Zelda breath of the wild inventory scrolling weapons armor menu']
def search(k,q):
 with yt_dlp.YoutubeDL(dict(cachedir=False,quiet=True,no_warnings=True,extract_flat=True,socket_timeout=12,retries=1,extractor_retries=1)) as y:
  info=y.extract_info('ytsearch7:'+q,download=False)
  items=[[x['id'],x.get('duration'),x.get('channel'),x.get('title')] for x in info['entries'] if x]
  save(G/(k+'-search.json'),items);print(k,len(items))
if len(sys.argv)>1:search(sys.argv[1],sys.argv[2])
else:
 for j,q in enumerate(qs,1):
  try:search('%02d'%j,q)
  except Exception as e:print(str(e)[:150])
