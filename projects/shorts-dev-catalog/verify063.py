"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit063 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit063.py') and doc['annotation']==sha(P/'grid063.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid063 import trace,grid
 from score063 import pose,span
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
    r=pose_rows[idx];tick=float(r['tick'])
    rgb=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[478:1380,89:991].astype(np.int16)
    state=pose(i,int(tick))
    if idx!=last_idx:
     ref=np.array(grid(cues[i-1],j,engine),dtype=np.int16);last_idx=idx
    assert int(r['view'])==state['view'] and int(r['id'])==i
    assert int(r['frame'])==idx
    assert int(r['tick'])==state['tick']
    assert abs(float(r['angle'])-state['heading'])<.00006
    measured+=1
    for a,b in [('fraction','f'),('x','x'),('y','y'),('linear','linear'),('curved','curved')]:
     assert abs(float(r[a])-state[b])<.00006,(i,j,a,r[a],state[b])
    ctrl=np.reshape(state['controls'],(-1,2))
    p=len(ctrl)-1;ratio=state['f']
    out=sum(math.comb(p,a)*ratio**a*(1-ratio)**(p-a)*point for a,point in enumerate(ctrl))
    assert np.max(abs(out-[state['x'],state['y']]))<1e-7
    def inspect_point(x,y,tone):
     cx,cy=round(x*902/1080),round(y*902/1080)
     area=rgb[cy-4:cy+5,cx-4:cx+5]
     R,G,B=(area[:,:,v] for v in range(3))
     hits={'red':(R>178)&(R-G>49)&(R-B>49),'white':(R>182)&(G>182)&(B>182),
           'blue':(B>175)&(B-R>62)&(G>104),'gold':(R>171)&(G>125)&(B<170)&(R-B>63)}
     assert hits[tone].sum()>=5,(i,j,n,x,y,tone,int(hits[tone].sum()))
    x,y=451,451
    if i in (5,6,7,8):
     inspect_point(632,536,'gold');dots+=1
    if i in (29,36,41,42,44,52) or 37<=i<=38 or 53<=i<=54:
     x,y=180+90*state['x'],903-76*state['y']
     inspect_point(x,y,'red');dots+=1
    if i==29:
     inspect_point(540,295,'gold');inspect_point(360,599,'blue');inspect_point(720,594,'blue');dots+=3
    if i>=72:
     for y,pos in zip((785,936),(state['linear'],state['curved'])):
      x=157+49*pos
      inspect_point(x,y,'white');dots+=1
    box=np.s_[84:825:3,8:895:3]
    # The pen has not touched the canvas for the first five frames of the letter.
    # Compare every flat RGB pixel directly and use the full annotated panel for correlation.
    if i==62 and j<5:
     interior=np.s_[84:825,8:895]
     assert np.all(ref[interior]==(17,40,62))
     assert np.max(np.abs(rgb[interior]-ref[interior]))<=3
     box=np.s_[0:902:3,0:902:3]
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
         measurement={v:state[v] for v in ('view','heading','x','y','linear','curved','height','controls')})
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
    if k=='captioned' and sub['id'] in range(1,80):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score063 import pose,span
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  last=pose(i,span(i)[1])
  assert row['tick']==last['tick']
 assert len(gate)==67
 def sample(i):return gate[str(i)]['measurement']
 assert (sample(29)['x'],sample(29)['y'])==(4,4) and (sample(36)['x'],sample(36)['y'])==(2,3)
 assert sample(41)['y']==5 and sample(45)['y']==0
 assert sample(60)['heading']<sample(58)['heading']
 assert (sample(74)['linear'],sample(74)['curved'])==(4,2.5)
 assert sample(77)['linear']==sample(77)['curved']==16
 assert measured==tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==67
 assert dots>3500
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
 res=dict(file=sha(file),motionFrames=measured,colorSamples=dots,projectedPixels=entries,projectedSamples=tested,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==1082880]
 assert gameIndex[idx]['id'] in (1,2)
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'오스의 구불구불한 길',63,white,875);text(dr,540,635,'점 몇 개로 그리는 법',67,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A65',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='DragonDeiZ' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #오스 #유니티 #인디게임 #베지에곡선' if ko else 'How a few points shape a curved path in osu! #osu #GameDev #Unity #Bezier #IndieGame'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='오스의 구불구불한 길은 어떻게 그릴까요? 자동차 앞유리와 지붕이 만나는 모서리에서 시작합니다. 파란 구슬 두 개 사이에 빨간 구슬을 놓고 꼭대기를 지나지 않는 곡선을 그려 봅니다. 마지막에는 같은 길을 달리는 두 차의 속도를 비교해 보세요.' if ko else 'How can a few points form a curved path in osu!? Start with the sharp corner between a windshield and a roof. Find the point halfway between two blue beads and see why the curve misses the tip. Then compare two cars on the same road.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='실황 여섯 구간은 소리를 뺀 원래 속도의 영상입니다. 아래 확대창은 같은 순간의 일부입니다. 오스에는 여러 경로 형식이 있으며 화면만 보고 특정 경로의 형식을 단정할 수 없습니다. 차체, 구슬, 글자와 시간 그래프는 Unity로 만든 설명용 예시입니다.' if ko else 'Six muted excerpts run at original speed. The lower detail is cropped from the same moment. The game supports several path types. Appearance alone cannot identify the type of any particular slider. Car, bead, letter and timing examples were made in Unity for this explanation.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nosu!\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-063'):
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
