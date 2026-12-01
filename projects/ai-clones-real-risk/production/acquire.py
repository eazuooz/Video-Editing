from pathlib import Path
import requests,json,subprocess,hashlib
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[3];P=R/'projects/ai-clones-real-risk';L=P/'production/local';A=L/'assets'
records=[]
for app,key in [(4564070,'fish'),(2978180,'cafe')]:
 data=json.loads((A/f'{app}.json').read_text('utf-8'))[str(app)]['data']; movie=data['movies'][0]
 url=movie['hls_h264']; master=requests.get(url,timeout=30).text
 (A/f'{key}-manifest.m3u8').write_text(master,'utf-8')
 lines=master.splitlines(); variants=[]
 from urllib.parse import urljoin
 for i,line in enumerate(lines):
  if 'RESOLUTION=1920x1080' in line: variants.append(urljoin(url,lines[i+1]))
 if not variants:raise RuntimeError(('No verified1080p variant',key,master))
 target=A/f'{key}.mp4'
 if not target.exists():subprocess.run(['ffmpeg','-v','error','-y','-i',variants[0],'-c','copy','-movflags','+faststart',str(target)],check=True,timeout=180)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(target)]));v=next(x for x in probe['streams'] if x['codec_type']=='video')
 assert(v['width'],v['height'])==(1920,1080)
 rec={'key':key,'game':data['name'],'file':target.relative_to(R).as_posix(),'url':f'https://store.steampowered.com/app/{app}/','mediaUrl':url,'kind':'official-gameplay-promotional-trailer','duration':float(probe['format']['duration']),'width':v['width'],'height':v['height'],'fps':v['r_frame_rate'],'sha256':hashlib.file_digest(target.open('rb'),'sha256').hexdigest(),'rights':'Limited excerpts for direct editorial analysis and criticism of this game; no blanket reuse permission inferred. No source narration; trailer soundtrack omitted because its separate license is not verified.','audio':'muted-trailer-music','downloadSize':target.stat().st_size}
 records.append(rec)
 for i,shot in enumerate(data.get('screenshots',[])[:3]):
  f=A/f'{key}-store-{i}.jpg'
  if not f.exists():f.write_bytes(requests.get(shot['path_full'],timeout=30).content)
  rec.setdefault('screenshots',[]).append({'file':f.relative_to(R).as_posix(),'url':shot['path_full']})
 print(key,rec['duration'],rec['downloadSize'],flush=True)
acnh=R/'production/batches/animation-18-20261031/contrast-v5/footage/local/acnh-catch-expression.mp4'
audit=json.loads((acnh.parent.parent/'acnh-catch-expression-audit.json').read_text('utf-8'))
records.append({'key':'acnh','game':'모여봐요 동물의 숲','file':acnh.relative_to(R).as_posix(),'audit':str(acnh.parent.parent/'acnh-catch-expression-audit.json'),'kind':'independent-gameplay','rights':'Nintendo game-content guidelines plus limited direct commentary excerpt; recording rights remain distinguished from game-content policy.','audio':'existing-synchronized-source-audio','duration':float(json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-of','json',str(acnh)]))['format']['duration'])})
for rec in records:
 f=R/rec['file']; seconds=rec['duration']; picks=[round(seconds*x,2) for x in (.08,.2,.33,.46,.58,.7,.82,.92)]
 contact=Image.new('RGB',(1280,800),'#0b1412');d=ImageDraw.Draw(contact)
 for i,t in enumerate(picks):
  fp=A/f"{rec['key']}-review-{i}.jpg"
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(f),'-frames:v','1','-vf','scale=640:360',str(fp)],check=True)
  tile=Image.open(fp);tile.thumbnail((320,180));x=i%4*320;y=i//4*220;contact.paste(tile,(x,y));d.text((x+5,y+185),f"{rec['key']} {t}s",fill='white')
 contact.crop((0,0,1280,440)).save(A/f"{rec['key']}-contact.jpg")
(P/'sources/media.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n','utf-8')
