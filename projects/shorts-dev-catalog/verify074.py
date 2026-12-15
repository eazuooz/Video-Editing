"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit074 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit074.py') and doc['annotation']==sha(P/'grid074.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid074 import trace
 from score074 import TICKS
 from score074 import pose
 last_idx=-1;tested=0;measured=0;dots=0
 pose_rows=trace(engine['folder'])
 side={c['id']:0 for c in cues if c['shot'].startswith('D')}
 entries={};gate={};worst=(0.,-1)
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
    from pilot074 import projections,witnesses
    assert int(r['frame'])==idx and int(r['count'])==len(list(witnesses(state)))
    assert int(r['flags'])==state['flags'] and int(r['step'])==state['step']
    measured+=1
    values=list(map(float,[r['centres'],*r[None]]))
    coords=np.asarray(values).reshape(-1,2)
    target=np.array(list(projections(state)))
    assert len(coords)==int(r['count']) and np.max(np.linalg.norm(coords-target,axis=1))<.01
    centres=np.rint(coords*(902/1080)).astype(int)
    assert centres[:,0].min()>7 and centres[:,0].max()<894
    assert centres[:,1].min()>75 and centres[:,1].max()<817
    local=[float(np.abs(rgb[y-12:y+13,x-12:x+13]-ref[y-12:y+13,x-12:x+13]).mean()) for x,y in centres]
    assert len(local)==len(centres) and max(local)<17,(i,n,tick,max(local))
    worst=max(worst,(max(local),n))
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
          step=state['step'],flags=state['flags'],pitch=state['pitch'],
          triangles=len(state['faces'])//10,stats=state['stats'],worstLocal=max(local)))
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
    if k=='captioned' and sub['id'] in range(1,93):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score074 import TICKS
 from score074 import pose
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  assert row['tick']==TICKS[i]
 def sample(i):return gate[str(i)]['measurement']
 def data(i):return sample(i)['stats']
 assert data(22)==[-.52,1.56,1.56]
 assert [data(i)for i in (29,30,31,32)]==[[1,0],[1,1],[1,2],[1,2]]
 assert data(37)==[1,3,4] and data(39)==[.5,1.] and data(42)==[.25,.5]
 assert abs(data(45)[0]-math.sqrt(.52))<1.e-7 and data(46)==[1.]
 assert data(59)==[10,5] and [data(i)for i in (60,64,65,66)]==[[0,10],[1,9],[7,3],[8,0]]
 assert data(70)==[8,10] and data(71)==[18,10] and data(74)==[2]
 assert [data(i)for i in (82,84,86,88)]==[[1,120,21],[1,120,-1],[1,120,14],[8,120,-1]]
 assert data(92)==[20,0]
 assert measured==tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==80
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
 res=dict(worstPatch=worst,file=sha(file),motionFrames=measured,colorSamples=dots,projectedPixels=entries,projectedSamples=tested,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx=min(j for j,r in gameIndex.items() if r['sourcePts']==4371200)
 assert gameIndex[idx]['id'] in (1,2)
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,758))
 dr=ImageDraw.Draw(cover)
 text(dr,540,582,'타이니 앤 빅에서 돌을 자르면',62,white,875);text(dr,540,690,'속은 누가 채울까?',64,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('B15',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='BANG! Pudding Muffin' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #타이니앤빅 #3D그래픽 #유니티 #인디게임' if ko else 'Who fills the cut rocks in Tiny and Big? #TinyAndBig #GameDev #3DGraphics #Unity #IndieDev'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='돌을 아무 데나 잘라도 속이 꽉 차 보이는 건 왜일까요? 속이 빈 별 모양 케이크를 잘라 양쪽에 새 면을 만듭니다. 줄무늬가 꺾이거나, 멀쩡한 틈에서 공이 멈추는 이유도 살펴봅니다.' if ko else 'Why do the rocks look solid wherever you cut them? We slice a hollow star-shaped cake and fill each opening. Watch what bends the stripes and why a ball can get stuck in an empty gap.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  credit+='\nhttps://www.youtube.com/channel/UCGGEPjqFt1Knpklzq9hR2lg'
  assert credit in plan['notes'] and plan['clip'] in credit
  note='타이니 앤 빅의 실제 플레이 여섯 구간을 무음으로 발췌해 같은 순간의 확대 화면, 해설과 자막을 넣었습니다. 별 모양 케이크와 공은 별도로 만든 유니티 예시입니다. 게임에서 어떤 방법으로 구현했는지는 이 실험으로 단정할 수 없습니다.' if ko else 'The six muted gameplay excerpts include a synchronized detail view, narration and captions. Our cake and ball demonstrate one technique in Unity. The game may implement its cuts differently.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nTiny and Big\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-074'):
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
