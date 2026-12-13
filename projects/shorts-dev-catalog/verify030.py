"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit030 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit030.py') and doc['annotation']==sha(P/'grid030.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 file=dest/(k+'.mp4')
 anchors={n:s for s in segments for n in [s['start'],s['end']-1,(s['end']+s['start'])//2]}
 marked=0
 errs=[];mids=[];black=[];sampled=0;panes=[];changes=[];prev=None
 with av.open(str(file)) as f:
  assert len(f.streams.video)==len(f.streams.audio)==1
  stream=f.streams.video[0];stream.thread_count=3
  assert (stream.width,stream.height,stream.average_rate)==(1080,1920,60)
  for n,frame in enumerate(f.decode(stream)):
   assert abs(frame.time-n/60)<.00001 and frame.format.name=='yuv420p'
   pl=frame.planes[0];y=np.frombuffer(pl,np.uint8).reshape(-1,pl.line_size)[:1920,:1080]
   roi=y[396:1380:10,48:1032:10].astype(np.float32);panes.append(round(float(roi.std()),2))
   if prev is not None:changes.append(float(np.abs(roi-prev).mean()))
   prev=roi
   has=bool(np.count_nonzero(y[1480:1720:5,56:1024:5]>160)>85)
   if has!=(k=='captioned'):black.append(n)
   if any(cues[j]['start']<=n<cues[j]['start']+cues[j]['count'] for j in (5,15,37,40,41)) or n==cues[34]['start']-1:
    # Inspect red chroma in the reflected patch, excluding arrow, skin and the foreground walker.
    cr=frame.planes[2];plane=np.frombuffer(cr,np.uint8).reshape(-1,cr.line_size)
    def red(a,b,c,d):
     return int(np.count_nonzero(plane[(478+b)//2:(478+d)//2,(89+a)//2:(89+c)//2]>194))
    if n<cues[16]['start']:
     assert red(727,391,822,497)>400,(n,'planar')
    elif n<cues[34]['start']:
     assert red(507,390,600,500)<18,(n,'static')
    elif n<cues[38]['start']:
     assert red(510,390,590,499)>180,(n,'screen')
    else:
     assert red(280,380,418,555)>350 and red(720,380,858,555)<12,(n,'edge')
    marked+=1
   if n not in anchors:continue
   sub=anchors[n];c=cues[sub['id']-1];template=label(c,sub)
   pic=np.asarray(compose(c,n,template));decoded=frame.to_ndarray(format='rgb24')
   def mae(a,b):return round(float(np.mean(np.abs(a.astype(np.int16)-b))),3)
   mr=mae(decoded[396:1380,48:1032],pic[396:1380,48:1032])
   mt=mae(decoded[:384],pic[:384]);ms=mae(decoded[1480:1720],pic[1920:] if has else pic[1480:1720])
   errs.append([n,mt,mr,ms])
   if n==(sub['end']+sub['start'])//2:
    mids.append(Image.fromarray(decoded).resize((180,320),Image.Resampling.LANCZOS))
    if k=='captioned' and sub['id'] in range(1,45):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert marked==sum(cues[i]['count']for i in (5,15,37,40,41))+1
 assert not black and min(panes)>20,(black[:8],min(panes))
 sheet=Image.new('RGB',(6*180,320*math.ceil(len(mids)/6)))
 for j,im in enumerate(mids):sheet.paste(im,(j%6*180,j//6*320))
 sheetfile=qa/(k+'-decoded.jpg');sheet.save(sheetfile,quality=96)
 m=hashlib.sha256();samples=0;duration=0
 with av.open(str(file)) as f:
  stream=f.streams.audio[0];duration=float(stream.duration*stream.time_base)
  assert stream.codec_context.sample_rate==48000 and len(stream.layout.channels)==2
  for packet in f.decode(stream):
   assert abs(packet.time-samples/48000)<1/48000
   y=packet.to_ndarray();m.update(y.tobytes());samples+=packet.samples
 assert 0<=samples-timeline['frames']*800<1024 and abs(duration-timeline['frames']/60)<.001
 res=dict(file=sha(file),sectionFramesChecked=marked,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx=min((j for j,r in gameIndex.items()if r['shot']=='G1'),key=lambda j:abs(gameIndex[j]['sourcePts']/1000-104.10))
 assert abs(gameIndex[idx]['sourcePts']/1000-104.10)<.02
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'디트로이트 비컴 휴먼',70,white,875);text(dr,540,635,'거울마다 조명을 다시 계산한 이유',68,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A22','B59')];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='n00b Squad Gaming' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #인디게임 #유니티 #디트로이트비컴휴먼 #게임그래픽' if ko else 'Why mirrors change lighting in Detroit: Become Human #GameDev #IndieDev #Unity #Detroit #Graphics'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='등 뒤에서 보는데 얼굴까지 보입니다. 디트로이트 비컴 휴먼의 거울에서 시작해, 같은 방과 같은 가방을 두고 시야를 바꾸면 왜 조명 목록까지 달라지는지 확인해 봅니다.' if ko else 'Why can we see her face from behind? A mirror in Detroit: Become Human leads us into a room where a change of view changes which lights belong to each cell.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  note='n00b Squad Gaming의 게임 영상을 무음으로 발췌해 원속도를 유지하고 정사각형으로 잘라 표식과 자막을 더했습니다. 보이는 거울별 조명 계산은 Ronan Marchalot의 GDC 2018 발표 95쪽을 참조했습니다. 가방이 있는 방과 조명의 배치, 해상도와 갱신 간격, 반사 방식 비교는 이해를 돕기 위해 Unity에서 직접 만든 실험입니다.' if ko else 'Silent excerpts by n00b Squad Gaming at original speed, cropped square with markers and captions. The per-mirror lighting discussion draws on Ronan Marchalot’s GDC 2018 talk, slide 95. The backpack room, light layout, resolution, update cadence and reflection comparisons are our own Unity experiments.'
  note+='\n\n'+('추가 자료' if ko else 'Further reading')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']+' · '+'Detroit: Become Human · Quantic Dream'+'\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-030'):
  a,b=[test_movie(k,split()) for k in ('captioned','clean')]
  assert a['decodedAudio']==b['decodedAudio'] and a['frames']==b['frames']
  decoded=hashlib.sha256()
  with av.open(str(media/'master.m4a')) as src:
   for pcm in src.decode(audio=0):decoded.update(pcm.to_ndarray().tobytes())
  assert decoded.hexdigest()==a['decodedAudio']
  assert all(max(o['anchorMax'])<9 for o in [a,b])
  meta()
  store(qa/'validation.json',dict(encodedSha=sha(qa/'encoded.json'),captioned=sha(qa/'captioned-audit.json'),clean=sha(qa/'clean-audit.json'),audio=a['decodedAudio'],files={p.name:sha(p) for p in dest.iterdir() if p.is_file()},userApproved=False))
 print('Decoded both',sha(qa/'validation.json'))
if __name__=='__main__':run()
