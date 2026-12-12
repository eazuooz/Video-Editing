from board import *
from check import *
from html import escape
def package(k):
 from audit import credit
 d=O/k
 qa=read(H/f'qa-{k}.json');ep=read(H/f'timeline-{k}.json')
 r=primary[int(k)-1]
 m=(H/'metadata.txt').read_text('utf8').splitlines()[int(k)-1]
 title,kr,us,lead,eng=m.split('|')
 result={}
 for lang,name,tags,text in [('ko',r['title'],'게임개발 게임제작 유니티 '+kr,lead),('en',title,'GameDev IndieGame Unity '+us,eng)]:
  title1=name+' '+ ' '.join('#'+s for s in tags.split())
  assert len(title1)<=100 and len(set(tags.split()))==5, title1
  base=(R/'projects/shorts-four-mechanics/publishing/01'/f'description.{lang}.txt').read_text('utf8')
  body=base[base.index('얌얌코딩은 DirectX' if lang=='ko' else 'Yamyam Coding —'):].strip()
  if k=='09':
   body=body[:body.index('배경음악　' if lang=='ko' else 'Music　')]+('배경음악　얌얌코딩 자체 제작 건반 구절 · 두 박 단위로 연주 전환' if lang=='ko' else 'Music　Original keyboard phrases by Yamyam Coding, switched every two beats')
  desc=text+'\n\n'+body
  for file,value in [(f'title.{lang}.txt',title1),(f'description.{lang}.txt',desc)]:
   (d/file).write_bytes((value+'\n').encode())
  if lang=='ko':result.update(title=title1,description=desc)
  else:result['english']=title1+'\n'+desc
 cover=Image.new('RGB',(1080,1920),navy)
 idx=[0,1,7,11,3,8,6,4,1,0,11,5][int(k)-1];c=ep['cues'][idx]
 pic=panel(k,idx,c,c['count']//2,False)
 cover.paste(Image.fromarray(pic),(48,717));dr=ImageDraw.Draw(cover)
 txt(dr,540,529,ep['top'],81,white,maxw=875);txt(dr,540,635,ep['bot'],82,gold,maxw=875)
 cover.save(d/'cover.jpg',quality=97,subsampling=0)
 import base64
 encoded=base64.b64encode((d/'captioned.mp4').read_bytes())
 assert hashlib.sha256(base64.b64decode(encoded,validate=True)).hexdigest()==qa['captioned']['sha256']
 (d/'player.html').write_bytes(('<!doctype html><html lang="ko"><meta charset="utf-8"><title>'+escape(r['title'])+'</title><body style="margin:0;background:#101931"><video controls playsinline style="display:block;margin:auto;width:100%;height:100vh" src="data:video/mp4;base64,').encode()+encoded+b'"></video></body></html>')
 fs={p.name:sha(p) for p in sorted(d.iterdir()) if p.is_file()}
 assert all(qa[s]['sha256']==fs[s+'.mp4'] for s in ('captioned','clean'))
 assert len(fs)>=9
 level=read(H/f'levels-{k}.json')['final']
 result.update(hash=fs['captioned.mp4'],duration=round(ep['frames']/60,3),files=fs,lufs=level['input_i'])
 credit(k,r,result)
 return result
def register(k):
 f=H/'delivery.json'
 a=read(f) if f.exists() else {}
 if k not in a:a[k]=package(k);save(f,a);sheet()
def run():
 import csv
 assert sha(R/'unity/VideoEditing/Assets/Editor/DevTwelveCapture.cs')==read(H/'pilot3.json')['code']
 if not (H/'capture.json').exists():capture(False)
 log=W/'capture/trace.csv'
 assert sha(log)==read(H/'capture.json')['trace']
 with log.open(encoding='utf-8-sig') as f:
  rows=csv.DictReader(f)
  for shot in shots():
   for j in range(shot['count']):
    row=next(rows);assert [int(row[k]) for k in ('episode','cue','frame')]==[shot['ep'],shot['i'],shot['start']+j]
    assert all(math.isfinite(float(v)) for v in row.values())
  assert next(rows,None)==None
 for k in episodes:
  if not (O/k/'captioned.mp4').exists():
   with reserve('encode-'+k):movie(k)
  if not (H/f'qa-{k}.json').exists():
   with reserve('qa-'+k):verify(k)
  register(k)
if __name__=='__main__':
 if sys.argv[1]=='finish':run()
 if sys.argv[1]=='pilot':
  assert (H/'voice-proof.json').exists()
  for k in episodes:prepare(k)
  capture(True)
  for k in episodes:preview(k)
  sheet()
 if sys.argv[1]=='audio':
  for k in episodes:
   if not (H/f'levels-{k}.json').exists():
    with reserve('mix-'+k):sound(k)
  if not (Q/'readback-v2/short.asr-review.json').exists():
   with reserve('asr'):asr()
 if sys.argv[1]=='checkinfo':
  for k,r in zip(episodes,primary):
   title,kr,us,lead,eng=(H/'metadata.txt').read_text('utf8').splitlines()[int(k)-1].split('|')
   assert max(len(title+' #GameDev #IndieGame #Unity #'+us.replace(' ',' #')),len(r['title']+' #게임개발 #게임제작 #유니티 #'+kr.replace(' ',' #')))<=100
  print('12 metadata records ready')
