"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit049 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit049.py') and doc['annotation']==sha(P/'grid049.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid049 import trace,grid
 from score049 import pose,span
 last_idx=-1;tested=0
 pose_rows=trace(engine['folder'])
 side={c['id']:0 for c in cues if c['shot'].startswith('D')}
 entries={};gate={}
 tests={c['start']+j:(c['id'],j,index) for c in cues if c['id'] in side for j,(_,_,index) in enumerate(c['views'])}

 file=dest/(k+'.mp4')
 anchors={n:s for s in segments for n in [s['start'],s['end']-1,(s['end']+s['start'])//2]}
 marked=0;low=[]
 errs=[];mids=[];black=[];sampled=0;panes=[];changes=[];prev=None
 with av.open(str(file)) as f:
  assert len(f.streams.video)==len(f.streams.audio)==1
  stream=f.streams.video[0];stream.thread_count=3
  assert (stream.width,stream.height,stream.average_rate)==(1080,1920,60)
  for n,frame in enumerate(f.decode(stream)):
   assert abs(frame.time-n/60)<.00001 and frame.format.name=='yuv420p'
   pl=frame.planes[0];y=np.frombuffer(pl,np.uint8).reshape(-1,pl.line_size)[:1920,:1080]
   roi=y[396:1380:10,48:1032:10].astype(np.float32);panes.append(round(float(roi.std()),2))
   # A close view of a single material can be flat. Check each flagged
   # decoded frame against its precise annotated game crop, including edges.
   if n%1500==0:print(k,n,len(low),flush=True)
   if panes[-1]<=20:
    assert 0<=n<timeline['frames']
    c=next(q for q in cues if q['start']<=n<q['start']+q['count'])
    expected=np.asarray(material(c,n)).astype(np.int16)
    actual=frame.to_ndarray(format='rgb24')[396:1380,48:1032].astype(np.int16)
    err=float(np.abs(expected-actual).mean())
    a=expected[::5,::5].mean(2);a-=a.mean()
    z=actual[::5,::5].mean(2);z-=z.mean()
    detail=float((a*z).sum()/math.sqrt((a*a).sum()*(z*z).sum()))
    assert err<10 and detail>.96 and actual.max()-actual.min()>120,(n,err,detail)
    low.append([n,round(err,4),round(detail,6)])
   if prev is not None:changes.append(float(np.abs(roi-prev).mean()))
   prev=roi
   has=bool(np.count_nonzero(y[1480:1720:5,56:1024:5]>160)>85)
   if has!=(k=='captioned'):black.append(n)
   if n in tests:
    i,j,idx=tests[n]
    r=pose_rows[idx];tick=float(r['tick'])
    rgb=frame.to_ndarray(format='rgb24')[478:1380,89:991].astype(np.int16)
    state=pose(i,int(tick))
    if idx!=last_idx:
     ref=np.array(grid(cues[i-1],j,engine),dtype=np.int16);last_idx=idx
    assert int(r['view'])==state['view'] and int(r['id'])==i
    for field,key in (('visible','visibleCount'),('clock','clock'),('eye','eye'),('rays','rays'),('edge','edge'),('middle','middle'),('angle','angle')):
     assert abs(float(r[field])-state.get(key,0))<.00002,(i,j,field,r[field],state.get(key))
    # Three projected features in each camera. In a first-person view measure
    # the actual viewport, not the point behind the camera.
    spots=[(f'point{q}',round(float(r[f'x{q}'])*902/1080),round(float(r[f'y{q}'])*902/1080))for q in range(3)]
    if state.get('pov'):spots=[('left',218,440),('middle',451,440),('right',684,440)]
    if 27<=i<=36:spots.extend([('leftBar',326,585),('rightBar',576,585)])
    for tag,x,y in spots:
     assert 0<x<902 and 92<y<750,(i,j,tag,x,y)
     radius=159 if state.get('pov') else 96
     box=np.s_[max(92,y-radius):min(750,y+radius),max(0,x-radius):min(902,x+radius)]
     ref_part=ref[box];zone=rgb[box]
     err=float(np.abs(zone-ref_part).mean())
     a=ref_part.mean(2);a-=a.mean()
     z=zone.mean(2);z-=z.mean()
     # Include the edge of the wall for a feature on a plain face.
     if a.std()<5:
      box=np.s_[max(92,y-175):min(750,y+175),max(0,x-175):min(902,x+175)]
      a=ref[box].mean(2);a-=a.mean()
      z=rgb[box].mean(2);z-=z.mean()
     assert a.std()>1 and z.std()>1,(i,j,tag,x,y)
     corr=float((a*z).sum()/math.sqrt((a*a).sum()*(z*z).sum()))
     assert corr>.94 and err<13,(i,j,idx,tag,x,y,err,corr)
     lid=f'{i}-{tag}'
     if lid not in entries or entries[lid][1]<err:entries[lid]=[n,err,x,y,corr]
     tested+=1
    if j==cues[i-1]['count']-1:
     gate[str(i)]=dict(frame=n,**{k:float(r[k]) for k in ('tick','eye','clock','visible','edge','middle','angle','rays')})
    side[i]+=1;marked+=1
   if n not in anchors:continue
   sub=anchors[n];c=cues[sub['id']-1];template=label(c,sub)
   pic=np.asarray(compose(c,n,template));decoded=frame.to_ndarray(format='rgb24')
   def mae(a,b):return round(float(np.mean(np.abs(a.astype(np.int16)-b))),3)
   mr=mae(decoded[396:1380,48:1032],pic[396:1380,48:1032])
   mt=mae(decoded[:384],pic[:384]);ms=mae(decoded[1480:1720],pic[1920:] if has else pic[1480:1720])
   errs.append([n,mt,mr,ms])
   if n==(sub['end']+sub['start'])//2:
    mids.append(Image.fromarray(decoded).resize((180,320),Image.Resampling.LANCZOS))
    if k=='captioned' and sub['id'] in range(1,49):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score049 import pose,span
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  last=pose(i,span(i)[1])
  assert row['tick']==last['tick']
 assert gate['14']['rays']==2 and gate['15']['rays']==8 and gate['16']['visible']==1
 assert [gate[str(i)]['clock']for i in (18,19,20)]==[60,0,60]
 assert gate['29']['edge']==2*gate['29']['middle']
 assert gate['31']['edge']<gate['31']['middle'] and gate['35']['edge']==gate['35']['middle']
 assert gate['41']['angle']>0 and gate['42']['angle']==0
 assert gate['46']['eye']==2.25 and gate['47']['visible']==1
 assert tested==3*marked+2*sum(side[i]for i in range(27,37))
 print('Checked',tested,'projected features across',len(gate),'lines.')
 assert not black and len(low)==sum(v<=20 for v in panes),(black[:8],min(panes))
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
 res=dict(file=sha(file),projectedPixels=entries,projectedSamples=tested,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==678950]
 assert gameIndex[idx]['id']==1
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'마인테스트 창밖의 사과',63,white,875);text(dr,540,635,'가까운데 왜 안 보일까?',67,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A44','B93')];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='TheCornerStore' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #레이캐스팅 #유니티 #인디게임 #마인테스트' if ko else 'Why did the nearer apple disappear? #GameDev #Raycasting #Unity #IndieGame #Minetest'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='한 발 옆으로 옮기자 사과가 사라집니다. 두 점과 기둥으로 시야가 바뀌는 이유를 실험해 볼게요. 이 원리로 평면 지도에서 방 안 풍경을 그리거나 천장의 기울기를 잴 수도 있을까요?' if ko else 'One step sideways and the apple disappears. Try the same change of viewpoint with two dots and a post. Can we also use a ray to draw a room from a floor plan or measure a ceiling slope?'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='마인테스트 네 구간을 원속도로 발췌하고 소리를 뺀 뒤 설명 순서로 편집해 확대 화면과 표식을 더했습니다. 반경 9 m와 연속 1초는 별도 유니티 실험의 규칙입니다. 마인테스트 내부 동작은 확인하지 않았습니다.' if ko else 'Four silent excerpts from Minetest are shown at their original speed in lesson order with magnified views and guides. The nine-metre radius and one-second rule belong to our Unity experiment. We did not verify how Minetest implements visibility.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nMinetest\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-049'):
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
