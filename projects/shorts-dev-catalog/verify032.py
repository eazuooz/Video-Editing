"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit032 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit032.py') and doc['annotation']==sha(P/'grid032.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid032 import points
 pose_rows=points(engine['folder'],engine['trace'])
 side={26:0,28:0}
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
   # Compare the exact same side angle of the single and crossed cards after encoding.
   if cues[25]['start']<=n<cues[28]['start']:
    c=next(c for c in cues[25:28] if c['start']<=n<c['start']+c['count'])
    j=c['views'][n-c['start']][2]
    r=pose_rows[j]
    if float(r['angle'])==90 and c['id'] in (26,28):
     rgb=frame.to_ndarray(format='rgb24')[783:1128,310:770].astype(np.int16)
     green=np.count_nonzero((rgb[:,:,1]-rgb[:,:,0]>22)&(rgb[:,:,1]-rgb[:,:,2]>17)&(rgb[:,:,1]>96))
     if c['id']==26:assert green<1200,(n,green)
     else:assert green>4800,(n,green)
     marked+=1;side[c['id']]+=1
   if n not in anchors:continue
   sub=anchors[n];c=cues[sub['id']-1];template=label(c,sub)
   pic=np.asarray(compose(c,n,template));decoded=frame.to_ndarray(format='rgb24')
   def mae(a,b):return round(float(np.mean(np.abs(a.astype(np.int16)-b))),3)
   mr=mae(decoded[396:1380,48:1032],pic[396:1380,48:1032])
   mt=mae(decoded[:384],pic[:384]);ms=mae(decoded[1480:1720],pic[1920:] if has else pic[1480:1720])
   errs.append([n,mt,mr,ms])
   if n==(sub['end']+sub['start'])//2:
    mids.append(Image.fromarray(decoded).resize((180,320),Image.Resampling.LANCZOS))
    if k=='captioned' and sub['id'] in range(1,39):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert marked==sum(side.values()) and side[26]>=10 and side[28]>=33,side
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
 res=dict(file=sha(file),sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx=min((j for j,r in gameIndex.items()if r['shot']=='G1'),key=lambda j:abs(gameIndex[j]['sourcePts']/30000-1.10))
 assert abs(gameIndex[idx]['sourcePts']/30000-1.10)<.02
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'호라이즌 제로 던',70,white,875);text(dr,540,635,'이 풀밭을 한 잎씩 다 그릴까?',68,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A25',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='Improvised Gameplay' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #인디게임 #유니티 #호라이즌제로던 #게임그래픽' if ko else 'How does Horizon Zero Dawn draw grass? #GameDev #IndieDev #Unity #HorizonZeroDawn #Graphics'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='가까운 풀잎과 멀리 보이는 풀밭을 같은 방식으로 그려야 할까요? 48포기에서 시작해, 바라보는 방향과 거리에 따라 어떤 잎을 남길지 골라 봅니다.' if ko else 'Does a distant field need as much detail as the grass at your feet? Start with 48 clumps and watch what changes when the view and distance change.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=read(P/'trials/032-game-survey.json')['credit']
  assert plan['notes'][2]==credit and 'FZysTBC5850' in credit
  note='호라이즌 제로 던에서 풀밭을 지나는 장면을 원속도 무음으로 발췌해 정사각형으로 자르고 표식과 자막을 더했습니다. 컬링과 거리별 모형, 바람과 교차면, 인스턴싱을 비교한 장면은 Unity에서 따로 만든 실험입니다. 포기 수와 삼각형 수, 그리기 요청 횟수는 이 실험에서 얻은 수치입니다.' if ko else 'Silent footage at the original speed, cropped square with markers and captions. The culling, level of detail, wind, crossed cards and instancing comparisons are separate experiments built in Unity. Plant, triangle and draw request counts refer to our tests.'
  note+='\n\n'+('추가 자료' if ko else 'Further reading')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']+' · '+'Horizon Zero Dawn · Guerrilla Games'+'\n'+note+'\n\n'+credit+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-032'):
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
