"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit070 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit070.py') and doc['annotation']==sha(P/'grid070.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid070 import trace
 from score070 import pose,TICKS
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
    from pilot070 import projections
    assert int(r['frame'])==idx and int(r['count'])==len(state['balls'])//6
    assert int(r['grid'])==state['grid'] and int(r['reach'])==state['reach']
    measured+=1
    values=list(map(float,[r['centres'],*r[None]]))
    coords=np.asarray(values).reshape(-1,2)
    target=np.array(list(projections(state)))
    assert len(coords)==int(r['count']) and np.max(np.linalg.norm(coords-target,axis=1))<.01
    centres=np.rint(coords*(902/1080)).astype(int)
    assert centres[:,0].min()>7 and centres[:,0].max()<894
    assert centres[:,1].min()>75 and centres[:,1].max()<817
    # Use per-disc windows in the normal views. In the 256-disc views read
    # every centre from an integral image so overlapping windows can be checked.
    if len(centres)>10:
     dif=np.abs(rgb-ref).mean(2).cumsum(0).cumsum(1)
     xs,ys=centres.T
     sums=dif[ys+7,xs+7]-dif[ys-8,xs+7]-dif[ys+7,xs-8]+dif[ys-8,xs-8]
     local=(sums/225).tolist()
    else:
     local=[float(np.abs(rgb[y-24:y+25,x-24:x+25]-ref[y-24:y+25,x-24:x+25]).mean()) for x,y in centres]
    assert len(local)==len(centres) and max(local)<17,(i,n,tick,max(local))
    dots+=len(centres)
    x,y=centres[0].tolist()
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
         measurement=dict(view=state['view'],count=len(centres),centres=centres.tolist(),
          grid=state['grid'],distance=state['distance'],reach=state['reach'],worstLocal=max(local),
          green=state['balls'][4::6].count(3),purple=state['balls'][4::6].count(2)))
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
    if k=='captioned' and sub['id'] in range(1,81):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score070 import pose,TICKS
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  assert row['tick']==TICKS[i]
 def sample(i):return gate[str(i)]['measurement']
 assert sample(9)['count']==sample(73)['count']==sample(76)['count']==256
 assert sample(13)['purple']==3 and sample(14)['green']==1
 assert round(sample(14)['distance'],2)==.13 and sample(15)['distance']==0
 assert sample(34)['reach']==2 and sample(23)['distance']<.5
 assert [round(sample(i)['distance']*100)for i in (43,44,45)]==[78,50,40]
 assert [sample(i)['green']for i in (50,52,55)]==[5,2,2]
 assert [sample(i)['distance']for i in (60,61,62)]==[1.,1.5,1.75]
 assert sample(77)['distance']>1.3 and sample(80)['distance']==.5
 assert measured==tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==68
 assert dots==sum(int(pose_rows[idx][0]['count'])for _,_,idx in tests.values())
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
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==14376960]
 assert gameIndex[idx]['id'] in (1,2)
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,758))
 dr=ImageDraw.Draw(cover)
 text(dr,540,582,'브로타토처럼 화면이 꽉 차면',62,white,875);text(dr,540,690,'누가 닿았는지 어떻게 알까?',64,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('B11',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='NoCopyrightGameplayVideos' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #브로타토 #게임수학 #유니티 #인디게임' if ko else 'Brotato crowds: Which pairs touch? #Brotato #GameDev #Unity #GameMath #IndieDev'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='공 256개 중 서로 닿은 것만 찾으려면 32,640쌍을 모두 비교해야 할까요? 코트의 칸을 따라 청소 로봇을 움직여 봅니다. 칸 하나를 건너뛴 큰 공과 모서리에 걸린 두 공부터 살펴보세요.' if ko else 'Must we check all 32,640 pairs to find which of 256 balls touch? Follow a cleaning robot across a court. Look for two balls across a corner and a larger ball reaching past an empty cell.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  credit+='\nhttps://www.youtube.com/channel/UCpPmYzw3-FWUotmOfhOyvZg\nhttps://youtu.be/WLAmw0sgN6k'
  assert credit in plan['notes'] and plan['clip'] in credit
  note='브로타토 실황 여섯 구간을 원래 속도로 보여 줍니다. 게임 소리를 빼고 같은 순간의 부분 확대와 해설, 자막을 추가했습니다. 공의 움직임은 직접 만든 유니티 시연입니다. 자체 파이썬 실험에서는 흩어진 공 256개로 접촉한 242쌍을 두 방법에서 똑같이 찾았습니다. 한곳에 모으면 살펴볼 쌍이 줄지 않습니다. 표시한 시간은 칸 만들기와 거리 검사를 포함한 32회 중앙값입니다. 그리기와 물리 반응은 제외했으며 게임 자체의 구현이나 성능을 추정하지 않습니다.' if ko else 'Six muted Brotato excerpts are shown at original speed with synchronized close-ups, commentary and captions. The Unity demonstration is our own. In our Python test both methods found the same 242 touching pairs among 256 scattered balls. Crowding them together left every pair to check. Times are medians of 32 runs including grid construction and distance checks, excluding drawing and collision response. We make no claim about the game’s code or performance.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nBrotato\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-070'):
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
