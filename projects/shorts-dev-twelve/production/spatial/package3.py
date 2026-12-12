from prep import *
from notes3 import notes
import base64,shutil
from html import escape
refs2={'02':'https://threadreaderapp.com/thread/1238338574220546049.html','05':'https://www.gamedeveloper.com/design/the-pac-man-dossier','09':'https://online.ucpress.edu/jsmg/article/2/1/1/115922/Finding-Untitled-Goose-Game-s-Dynamic-Music-in-the','10':'https://developer.nvidia.com/blog/visualizing-depth-precision/'}
def package(k):
 ep=read(Z/f'timeline-{k}.json');qa=read(Z/f'qa-{k}.json')
 d=O/k;v1=V/'output'/k
 info=read(X/'delivery.json')[k]
 shots=ep['sources'];sources=list({s['src']:s for s in shots}.values())
 for lang,token,label,disclaimer in [('ko','배경음악　','게임 화면 출처','게임 장면은 화면에서 보이는 현상을 비교하기 위한 자료입니다. Unity 예시는 원리 설명용으로 만들었으며 각 게임의 코드를 재현한 것은 아닙니다.'),('en','Music　','Gameplay sources','Gameplay illustrates the visible behavior. The Unity demonstrations are independent examples and do not establish how each game is implemented.')]:
  title=f'title.{lang}.txt'
  tag='#'+(v1/title).read_text('utf8').strip().split('#',1)[1]
  en={'06':'How to Save a Farm Like Stardew Valley', '07':'Riding Platforms in Super Mario 3D World','10':'Why Roads Can Flicker in GTA'}.get(k,ep['english'])
  newtitle=(ep['top']+' '+ep['bot'] if lang=='ko' else en)+' '+tag
  assert len(newtitle)<=100 and tag.count('#')==5
  (d/title).write_bytes((newtitle+'\n').encode())
  if lang=='ko':info['title']=newtitle
  text=(v1/f'description.{lang}.txt').read_text('utf8')
  assert text.count(token)==1
  desc=notes[k]['intro' if lang=='ko' else 'eng']
  text=desc+'\n\n'+text.split('\n\n',1)[1]
  links={'03':['https://media.gdcvault.com/gdc2024/Slides/GDC%2Bslide%2Bpresentations/Tanaka_Kosuke_3D_Toon_Rendering.pdf#page=62'],'06':['https://bulbapedia.bulbagarden.net/wiki/Save_data_structure_in_Generation_I','https://bulbapedia.bulbagarden.net/wiki/Save_data_structure_in_Generation_III'],'04':['https://dev.epicgames.com/documentation/en-us/unreal-engine/using-spring-arm-components?application_version=4.27'],'09':['https://www.gamedeveloper.com/design/behind-the-honk-an-i-untitled-goose-game-i-q-a']}.get(k,[])
  if links:text=text.replace(token,('추가 자료' if lang=='ko' else 'Further reading')+'\n'+'\n'.join(links)+'\n\n'+token)
  assert len(text)<=5000
  (d/f'description.{lang}.txt').write_bytes(text.encode())
  info['description' if lang=='ko' else 'english']=('' if lang=='ko' else (d/title).read_text('utf8'))+text.strip()
 cover=Image.new('RGB',(1080,1920),film.navy)
 b=[1,0,1,0,0,0,0,0,1,0,0,1][int(k)-1]
 shot=shots[b];fno=shot['start']+int(shot['count']*{'01':.70,'04':.10,'08':.90}.get(k,.54))
 with av.open(str(d/'clean.mp4')) as f:
  st=f.streams.video[0];f.seek(int(fno/60/float(st.time_base)),stream=st)
  frame=next(x for x in f.decode(st) if round(x.time*60)==fno)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 txt(dr,540,529,ep['top'],81,film.white,maxw=875);txt(dr,540,635,ep['bot'],82,gold,maxw=875)
 cover.save(d/'cover.jpg',quality=97,subsampling=0)
 encoded=base64.b64encode((d/'captioned.mp4').read_bytes())
 assert hashlib.sha256(base64.b64decode(encoded,validate=True)).hexdigest()==qa['captioned']['sha256']
 (d/'player.html').write_bytes(('<!doctype html><html lang="ko"><meta charset="utf-8"><title>'+escape(info['title'])+'</title><body style="margin:0;background:#101931"><video controls playsinline style="display:block;margin:auto;width:100%;height:100vh" src="data:video/mp4;base64,').encode()+encoded+b'"></video></body></html>')
 fs={p.name:sha(p) for p in sorted(d.iterdir()) if p.is_file()}
 assert len(fs)==10 and all(qa[s]['sha256']==fs[s+'.mp4'] for s in ('captioned','clean'))
 level=read(Z/f'levels-{k}.json')['final']
 info.update(unity=round(ep['unityFrames']/60,3),hash=fs['captioned.mp4'],duration=round(ep['frames']/60,3),files=fs,lufs=level['input_i'],original=round(ep['gameFrames']/60,3),shots=[dict(game=next(c['game'] for c in ep['cues'] if c.get('block')==i),sec=round(q['start']/60,3),duration=round(q['count']/60,3),point=next(c['tag'] for c in ep['cues'] if c.get('block')==i),source=q['url'],author=q['author']) for i,q in enumerate(shots)])
 return info
if __name__=='__main__':
 dest=Z/'delivery.json';parts=read(dest) if dest.exists() else {}
 for k in sys.argv[1:] or episodes:
  if (X/f'qa-{k}.json').exists() and (k not in parts or k in sys.argv[1:]):
   parts[k]=package(k);save(dest,parts);print('packaged',k)
