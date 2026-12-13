"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit031 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit031.py') and doc['annotation']==sha(P/'grid031.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 file=dest/(k+'.mp4')
 anchors={n:s for s in segments for n in [s['start'],s['end']-1,(s['end']+s['start'])//2]}
 marked=0;axis={}
 errs=[];mids=[];black=[];sampled=0;panes=[];changes=[];prev=None
 with av.open(str(file)) as f:
  assert len(f.streams.video)==len(f.streams.audio)==1
  stream=f.streams.video[0];stream.thread_count=3
  assert (stream.width,stream.height,stream.average_rate)==(1080,1920,60)
  for n,frame in enumerate(f.decode(stream)):
   assert abs(frame.time-n/60)<.00001 and frame.format.name=='yuv420p'
   pl=frame.planes[0];y=np.frombuffer(pl,np.uint8).reshape(-1,pl.line_size)[:1920,:1080]
   roi=y[396:1380:10,48:1032:10].astype(np.float32);panes.append(round(float(roi.std()),2))
   if n in rec['axisCheck']['positions']:
    assert 1192<=n<=1629 and panes[-1]>20
    # Compare the three fields within the game-sized square.
    # Check the two colored ends independently of their position on the number line.
    rgb=frame.to_ndarray(format='rgb24')
    fields=[]
    for x in [135,451,766]:
     part=rgb[478+660:478+705,89+x-40:89+x+40].reshape(-1,3)
     fields.append([round(float(u))for u in np.median(part,axis=0)])
    neg,zero,pos=fields
    assert neg[0]-neg[1]>60 and min(zero)>190 and pos[1]-pos[0]>60,(n,fields)
    axis[str(n)]={'colors':fields,'sd':panes[-1]}
   if prev is not None:changes.append(float(np.abs(roi-prev).mean()))
   prev=roi
   has=bool(np.count_nonzero(y[1480:1720:5,56:1024:5]>160)>85)
   if has!=(k=='captioned'):black.append(n)
   if cues[14]['start']<=n<cues[20]['start']:
    # The magnified unit pair sits in the bottom left of the square.
    # Check its right and bottom border, the blue direction and the yellow moving arrow.
    area=y[478:1380,89:991]
    cb=frame.planes[1]
    plane=np.frombuffer(cb,np.uint8).reshape(-1,cb.line_size)
    pair=plane[(478+585)//2:(478+815)//2,(89+35)//2:(89+292)//2]
    assert np.count_nonzero(pair>158)>75 and np.count_nonzero(pair<87)>45,n
    assert (area[870:885,35:295]>145).sum()>240,n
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
    if k=='captioned' and sub['id'] in range(1,40):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert marked==cues[20]['start']-cues[14]['start']
 assert len(axis)==3 and not black and min(panes)>20,(black[:8],min(panes))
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
 res=dict(file=sha(file),axisRetest=axis,sectionFramesChecked=marked,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx=min((j for j,r in gameIndex.items()if r['shot']=='G1'),key=lambda j:abs(gameIndex[j]['sourcePts']/15360-192.7))
 assert abs(gameIndex[idx]['sourcePts']/15360-192.7)<.02
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'섀도우 택틱스',70,white,875);text(dr,540,635,'같은 길인데 왜 여기만 보일까?',68,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 assert list(plan['refmap'])==['A24']
 srcs=[source(k) for k in plan['refmap']];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='AJ Nguyen' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #인디게임 #유니티 #섀도우택틱스 #게임그래픽' if ko else 'Why is part of the path green in Shadow Tactics? #GameDev #IndieDev #Unity #ShadowTactics #Math'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='섀도우 택틱스에서 길의 일부만 초록색인 장면을 관찰합니다. 두 화살표로 방향을 재고, 안내 로봇의 시야와 정원 문을 지나는 걸음, 나무 공에 비친 빛이 어떻게 이어지는지 실험합니다.' if ko else 'Why is only part of the path green in Shadow Tactics? Two arrows connect a guide robot, a garden doorway and a patch of light on a wooden ball.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  note='AJ Nguyen의 게임 영상을 소리 없이 원속도로 발췌하고 정사각형으로 잘라 자막과 표식을 더했습니다. 각도와 거리, 판정식, 조명 비율은 직접 제작한 유니티 모형의 값입니다. 게임 내부 수치는 확인하지 않았습니다.' if ko else 'Silent excerpts by AJ Nguyen at original speed, cropped square with labels and captions. The numerical limits, test logic and light factors belong to our own Unity model. We have not verified the game’s internal calculations.'
  note+='\n\n'+('추가 자료' if ko else 'Further reading')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']+' · '+'Shadow Tactics: Blades of the Shogun · Mimimi Games / Daedalic Entertainment'+'\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-031'):
  a,b=[test_movie(k,split()) for k in ('captioned','clean')]
  assert a['decodedAudio']==b['decodedAudio'] and a['frames']==b['frames']
  decoded=hashlib.sha256()
  with av.open(str(media/'master.m4a')) as src:
   for pcm in src.decode(audio=0):decoded.update(pcm.to_ndarray().tobytes())
  assert decoded.hexdigest()==a['decodedAudio']
  assert all(max(o['anchorMax'])<9 for o in [a,b])
  meta()
  store(qa/'validation.json',dict(verification=sha(Path(__file__)),encodedSha=sha(qa/'encoded.json'),captioned=sha(qa/'captioned-audit.json'),clean=sha(qa/'clean-audit.json'),audio=a['decodedAudio'],files={p.name:sha(p) for p in dest.iterdir() if p.is_file()},userApproved=False))
 print('Decoded both',sha(qa/'validation.json'))
if __name__=='__main__':run()
