"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit067 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit067.py') and doc['annotation']==sha(P/'grid067.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid067 import trace,grid,xy
 from score067 import pose,span
 last_idx=-1;tested=0;measured=0;dots=0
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
    actual=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[396:1380,48:1032].astype(np.int16)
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
    parts=pose_rows[idx]
    r=parts[0]
    tick=int(r['tick'])
    state=pose(i,tick)
    rgb=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[478:1380,89:991].astype(np.int16)
    if idx!=last_idx:
     ref=np.array(grid(cues[i-1],j,engine),dtype=np.int16)
     last_idx=idx
    assert len(parts)==1 and int(r['view'])==state['view'] and int(r['id'])==i
    assert int(r['frame'])==idx and float(r['error'])<.00001
    assert math.dist([float(r['x']),float(r['y'])],state['firefly'][:2])<.00001
    measured+=1
    marks={}
    points=['mainBug','sideBug','sideFloor','mainFlower','sideFlower']
    if state['view'] in (2,4,5,6):points.extend(['mainCursor','sideCursor'])
    if state['view'] in (9,10):points.extend(['mainFlat','sideFlat'])
    for part_name in points:
     x,y=xy(r,part_name)
     assert 0<=x<902 and 0<=y<902
     a,b=int(np.clip(x,37,864)),int(np.clip(y,37,864))
     region=np.s_[b-37:b+38,a-37:a+38]
     patch=ref[region]
     err=float(np.abs(rgb[region]-patch).mean())
     assert err<17,(i,n,part_name,tick,err)
     marks[part_name]=[x,y,round(err,4)]
     dots+=1
    x,y=marks['sideBug'][:2]
    assert 0<=x<902 and 510<y<828
    if state['method']=='follow':
     assert 63<=marks['sideFloor'][1]-y<=65,(i,n,marks)
    box=np.s_[80:823:4,0:902:4]
    ref_part=ref[box];zone=rgb[box]
    err=float(np.abs(zone-ref_part).mean())
    a=ref_part.mean(2);a-=a.mean()
    z=zone.mean(2);z-=z.mean()
    assert a.std()>1 and z.std()>1,(i,j,x,y)
    corr=float((a*z).sum()/math.sqrt((a*a).sum()*(z*z).sum()))
    assert corr>.94 and err<13,(i,j,idx,x,y,err,corr)
    probe_key=f'{i}-centre'
    if probe_key not in entries or entries[probe_key][1]<err:entries[probe_key]=[n,err,x,y,corr]
    tested+=1
    if j==cues[i-1]['count']-1:
     gate[str(i)]=dict(frame=n,tick=int(tick),point=[x,y],
         measurement=dict(view=state['view'],parts=marks,firefly=state['firefly'],pitch=state['pitch'],
             terrain=state['terrain'],ground=state['ground'],click=state['click'],guide=state['guide']))
    side[i]+=1;marked+=1
   if n not in anchors:continue
   sub=anchors[n];c=cues[sub['id']-1];template=label(c,sub)
   pic=np.asarray(compose(c,n,template));decoded=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()
   def mae(a,b):return round(float(np.mean(np.abs(a.astype(np.int16)-b))),3)
   mr=mae(decoded[396:1380,48:1032],pic[396:1380,48:1032])
   mt=mae(decoded[:384],pic[:384]);ms=mae(decoded[1480:1720],pic[1920:] if has else pic[1480:1720])
   errs.append([n,mt,mr,ms])
   if n==(sub['end']+sub['start'])//2:
    mids.append(Image.fromarray(decoded).resize((180,320),Image.Resampling.LANCZOS))
    if k=='captioned' and sub['id'] in range(1,68):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score067 import pose,span
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  last=pose(i,span(i)[1])
  assert row['tick']==last['tick']
 assert len(gate)==55
 def sample(i):return gate[str(i)]['measurement']
 def spot(i,key):return sample(i)['parts'][key][:2]
 def gap(i):return spot(i,'sideFloor')[1]-spot(i,'sideBug')[1]
 assert gap(5)<0 and gap(15)<0 and gap(17)>230 and gap(29)<0
 for i in (24,30,43,67):assert spot(i,'sideBug')==spot(i,'sideFlower')
 assert sample(27)['click']==2 and sample(30)['click']==8
 assert 169<=spot(48,'sideBug')[1]-spot(47,'sideBug')[1]<=171
 assert spot(54,'mainBug')==spot(54,'mainFlat') and spot(55,'mainBug')[1]-spot(55,'mainFlat')[1]>100
 assert sample(52)['firefly']==sample(54)['firefly']==sample(55)['firefly']
 assert spot(54,'sideBug')==spot(55,'sideBug')
 assert sample(67)['guide']=='split' and sample(67)['pitch']==90
 assert measured==tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==55
 assert dots==sum(5+(2 if int(pose_rows[ix][0]['view'])in(2,4,5,6,9,10)else 0)for _,_,ix in tests.values())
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
 res=dict(file=sha(file),motionFrames=measured,colorSamples=dots,projectedPixels=entries,projectedSamples=tested,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==1827840]
 assert gameIndex[idx]['id'] in (1,2)
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,758))
 dr=ImageDraw.Draw(cover)
 text(dr,540,582,'리그 오브 레전드에서',66,white,875);text(dr,540,690,'비탈길의 높이는 왜 헷갈릴까?',67,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('B08',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='domisumReplay: Zoe' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #리그오브레전드 #게임수학 #유니티 #인디게임' if ko else 'How steep is that League of Legends path? #LeagueOfLegends #GameDev #Unity #GameMath #IndieDev'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='같은 방향으로 보낸 반딧불이 왜 언덕에 막힐까요? 꽃밭에서 커서를 가까이 뒀다가 멀리 옮겨 보고, 절벽 끝에서 반딧불을 멈춥니다. 똑같은 길이 기울여 보면 꺾여 보이는 이유를 바로 위와 옆에서 확인해 보세요.' if ko else 'Why does a firefly disappear into a hill? Move the cursor closer and farther, then pause the firefly just past a ledge. A view from above and a view from the side show why the same path can look bent.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='리그 오브 레전드 리플레이 여섯 구간은 원속도로 재생하고 원음을 뺐습니다. 아래 확대 화면도 같은 순간입니다. 유니티로 만든 꽃밭에서 경사와 시야를 실험했습니다. 지형 수치와 이동 규칙은 이 실험에만 해당합니다.' if ko else 'Six League of Legends replay excerpts are muted and run at the original speed. The inset enlarges the same moment. All terrain measurements and movement rules refer to our separate Unity flower garden experiment.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nLeague of Legends\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-067'):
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
