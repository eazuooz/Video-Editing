from pathlib import Path
from urllib.parse import urljoin
import requests,json,subprocess,hashlib
from bs4 import BeautifulSoup
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';A=P/'production/local/assets'
sources=[
('redbrick-front','https://www.gamevu.co.kr/news/articleView.html?idxno=61142'),
('redbrick-back','https://www.gamevu.co.kr/news/articleView.html?idxno=61156'),
('indiecater','https://indiecater.io/'),
('indiecater-stove','https://forcreators.stoveindie.com/post/?bmode=view&idx=173584889'),
('boost-lab','https://forcreators.stoveindie.com/feedback'),
('stove-publishing','https://newsroom.smilegate.com/bbs/board.php?bo_table=news&wr_id=1728'),
('slotbound-interview','https://m.inven.co.kr/webzine/wznews.php?idx=323777&site=indie'),
('steam-payments','https://partner.steamgames.com/doc/finance/payments_salesreporting/faq'),
('raw-fury-resources','https://rawfury.com/developer-resources/')]
records=[]
for key,url in sources:
 target=A/f'{key}.html'
 try:
  if not target.exists():
   r=requests.get(url,timeout=35);r.raise_for_status();r.encoding=r.apparent_encoding;target.write_text(r.text,'utf-8')
  soup=BeautifulSoup(target.read_text('utf-8'),'html.parser')
  for e in soup(['script','style','noscript']):e.decompose()
  body=soup.select_one('#article-view-content-div') or soup.select_one('#powerbbsContent') or soup.select_one('article') or soup
  content=body.get_text('\n',strip=True);(A/f'{key}.txt').write_text(content,'utf-8')
  records.append({'key':key,'url':url,'retrieved':'2026-12-03','textFile':f'production/local/assets/{key}.txt','length':len(content),'sha256':hashlib.sha256(target.read_bytes()).hexdigest()});print(key,len(content),flush=True)
 except Exception as e:records.append({'key':key,'url':url,'error':str(e)});print(key,str(e),flush=True)
(P/'sources/retrieval.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n','utf-8')
media=[]
for app,key in [(4459590,'slotbound'),(1669170,'northend'),(671440,'industry')]:
 meta=A/f'{app}.json'
 if not meta.exists():
  r=requests.get('https://store.steampowered.com/api/appdetails',params={'appids':app,'l':'english'},timeout=35);r.raise_for_status();meta.write_text(r.text,'utf-8')
 data=json.loads(meta.read_text('utf-8'))[str(app)]['data'];movie=data['movies'][0];url=movie.get('hls_h264')
 target=A/f'{key}.mp4'
 if url:
  master=requests.get(url,timeout=35).text;(A/f'{key}-manifest.m3u8').write_text(master,'utf-8');lines=master.splitlines()
  variants=[urljoin(url,lines[i+1]) for i,s in enumerate(lines) if 'RESOLUTION=1920x1080' in s];assert variants,(key,master)
  chosen=variants[0]
 else:chosen=movie.get('mp4',{}).get('max');assert chosen,(key,movie)
 if not target.exists():subprocess.run(['ffmpeg','-v','error','-nostdin','-i',chosen,'-c','copy','-movflags','+faststart',str(target)],check=True,timeout=240)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(target)]));v=next(s for s in probe['streams'] if s['codec_type']=='video');assert v['width']>=1920 and v['height']>=1080
 rec={'key':key,'appId':app,'game':data['name'],'developer':data.get('developers'),'publisher':data.get('publishers'),'url':f'https://store.steampowered.com/app/{app}/','mediaUrl':chosen,'file':target.relative_to(R).as_posix(),'duration':float(probe['format']['duration']),'width':v['width'],'height':v['height'],'fps':v['r_frame_rate'],'bytes':target.stat().st_size,'sha256':hashlib.file_digest(target.open('rb'),'sha256').hexdigest(),'role':'official game footage, limited excerpts directly identifying and discussing this game','rights':'Editorial criticism/analysis excerpt, not blanket reuse permission. Credits retained in description.','audio':'Trailer music excluded: separate music license unverified; no claim to recovered original game audio.'}
 for i,shot in enumerate(data.get('screenshots',[])[:2]):
  f=A/f'{key}-store-{i}.jpg'
  if not f.exists():f.write_bytes(requests.get(shot['path_full'],timeout=30).content)
  rec.setdefault('screenshots',[]).append({'file':f.relative_to(R).as_posix(),'url':shot['path_full']})
 contact=Image.new('RGB',(1280,660),'#080e0b');d=ImageDraw.Draw(contact)
 for i,t in enumerate([rec['duration']*x for x in (.06,.14,.22,.30,.38,.46,.54,.62,.70,.78,.86,.94)]):
  f=A/f'{key}-review-{i}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(target),'-frames:v','1','-vf','scale=320:180',str(f)],check=True)
  x=i%4*320;y=i//4*220;contact.paste(Image.open(f),(x,y));d.text((x+8,y+186),f'{key} {t:.2f}s',fill='white')
 contact.save(A/f'{key}-contact.jpg');media.append(rec);print(key,rec['duration'],rec['width'],flush=True)
(P/'sources/media.json').write_text(json.dumps(media,ensure_ascii=False,indent=2)+'\n','utf-8')
