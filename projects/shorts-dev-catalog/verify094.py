"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit094 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit094.py') and doc['annotation']==sha(P/'grid094.py') and doc['simulation']==sha(P/'slots094.py')==rec['simulation']
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def chroma_reference(rgb):
 # The annotated square begins at x=89, y=478. Align chroma cells with
 # the full master, including the single column before the square.
 assert rgb.shape==(902,902,3)
 padded=np.pad(rgb.astype(np.uint8),((0,0),(1,1),(0,0)),mode='edge')
 frame=av.VideoFrame.from_ndarray(padded,format='rgb24')
 native=frame.reformat(format='yuv420p',dst_colorspace='ITU709')
 return native.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[:,1:903].astype(np.int16)


def patch_errors(rgb,ref,native,centres):
 # Always retain direct RGB error, test brightness against the original,
 # and compare colour on the required 4:2:0 sampling grid at the same point.
 patches=[]
 for x,y in centres:
  roi=np.s_[y-12:y+13,x-12:x+13]
  err=rgb[roi]-ref[roi]
  assert err.shape==(25,25,3)
  raw=float(np.abs(err).mean())
  luma=float(np.abs(err@np.array([.2126,.7152,.0722])).mean())
  colour=float(np.abs(rgb[roi]-native[roi]).mean())
  patches.append((raw,luma,colour))
 return patches


def centres_of(parts,state,idx):
 from score094 import project,markers
 from grid094 import scale,small
 assert len(parts)==2
 out=[]
 for j,(row,cam) in enumerate(zip(parts,[state['above'],state['below']],strict=True)):
  assert int(row['frame'])==idx and int(row['panel'])==j
  assert all(int(row[k])==state[k] for k in ('view','id','tick','step'))
  assert all(abs(float(row[k])-state[k])<.0001 for k in ('food','energy','x'))
  for field,point in zip('pqr',markers(state,j),strict=True):
   xy=project(cam,point,j)
   x,y=float(row[field+'X']),float(row[field+'Y'])
   assert math.hypot(x-xy[0],y-xy[1])<.01
   a,b=(round(x*scale),round(y*scale)) if j else (round(x*small+61),round(y*small+58))
   assert ((16<a<886 and 466<b<886) if j else (78<a<824 and 75<b<432)),(state['id'],a,b)
   out.append((a,b))
 return np.array(out,dtype=int)

def report_state(state):
 keys=('view','step','x','z','yaw','sit','turn','door','spot','hand','bread','blocked','food','energy')
 return {k:state[k] for k in keys}


def test_movie(k,segments):
 from grid094 import trace
 from score094 import TICKS
 from score094 import pose
 last_idx=-1;tested=0;measured=0;dots=0
 pose_rows=trace(engine['folder'])
 side={c['id']:0 for c in cues if c['shot'].startswith('D')}
 entries={};gate={};worst=(0.,-1);worstRaw=(0.,-1);worstLuma=(0.,-1);exceptions=[]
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
     native=chroma_reference(ref)
     last_idx=idx
    centres=centres_of(parts,state,idx)
    assert len(centres)==6
    measured+=1
    patches=patch_errors(rgb,ref,native,centres)
    raw,luma,local=zip(*patches,strict=True)
    assert len(local)==len(centres) and max(local)<13 and max(luma)<10,(i,n,tick,max(local),max(luma))
    worstRaw=max(worstRaw,(max(raw),n))
    worstLuma=max(worstLuma,(max(luma),n))
    if max(raw)>=17:
     exceptions.append([i,n,tick,centres[raw.index(max(raw))].tolist(),max(raw),max(luma),max(local)])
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
         measurement=dict(count=len(centres),centres=centres.tolist(),worstLocal=max(local),**report_state(state)))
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
    if k=='captioned' and sub['id'] in range(1,65):
     small=Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS)
     name=qa/f'encoded-{n}.png'
     if name.exists():
      with Image.open(name) as prior:assert prior.size==small.size and prior.tobytes()==small.tobytes()
     else:small.save(name)
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score094 import TICKS
 from score094 import pose
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  assert row['tick']==TICKS[i]
 def sample(i):return gate[str(i)]['measurement']
 assert sample(3)['spot']==[1,0]
 assert sample(6)['z']<1 and abs(sample(5)['z']-sample(6)['z'])<.001
 assert sample(15)['turn']==sample(17)['turn']==90
 assert sample(15)['spot']==[1,0] and math.dist(sample(17)['spot'],[2,1])<.0001
 assert sample(20)['yaw']==0 and sample(20)['z']==0
 assert sample(22)['door']==sample(25)['door']==1 and sample(26)['door']==0
 assert math.dist(sample(24)['hand'],sample(24)['bread'])>.05
 assert sample(25)['food']==sample(26)['food']==0 and sample(27)['food']==1
 assert math.dist(sample(27)['hand'],sample(27)['bread'])<.0001
 assert sample(30)['spot']==[-1,0] and sample(32)['yaw']==-90
 assert all(sample(i)['x']==-1 and sample(i)['z']==0 for i in (33,35,36,37,38))
 assert math.dist(sample(36)['bread'],sample(37)['bread'])>.2
 assert sample(37)['food']==1 and sample(38)['food']==0
 assert sample(40)['sit']==0 and sample(41)['sit']==1
 assert sample(41)['energy']==0 and sample(42)['energy']==2
 assert all(sample(i)['blocked']==1 and sample(i)['energy']==0 and sample(i)['sit']==0 for i in range(49,52))
 assert sample(52)['blocked']==0 and sample(53)['sit']==1
 assert sample(53)['energy']==0 and sample(54)['energy']==2
 assert measured==tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==58
 assert dots==measured*6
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
 res=dict(directRgb=worstRaw,directLuma=worstLuma,rawFlags=exceptions,verifier=sha(Path(__file__)),worstPatch=worst,file=sha(file),motionFrames=measured,colorSamples=dots,projectedPixels=entries,projectedSamples=tested,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx=min(j for j,r in gameIndex.items() if r['sourcePts']==313344)
 assert gameIndex[idx]['id'] ==1
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,758))
 dr=ImageDraw.Draw(cover)
 text(dr,540,582,'심즈 2에서 처음 본',60,white,875);text(dr,540,690,'냉장고를 어떻게 쓸까?',51,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('B38',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='TheVideoGamingChannel2' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #심즈2 #게임개발 #게임AI #유니티 #인디게임' if ko else 'How Do Sims Know Where to Stand? #TheSims2 #GameAI #GameDev #Unity #IndieGame'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='주민은 처음 보는 냉장고 앞에서도 문을 열 수 있는 자리에 멈춥니다. 그 자리를 바닥에 표시하고 냉장고만 돌리면 어떻게 될까요? 심즈 2의 부엌 장면을 보고, 직접 만든 부엌에서 자리와 동작과 결과를 물건마다 붙여 봅니다. 누군가 의자 앞을 막고 있을 때도 기운이 오를까요?' if ko else 'What happens if we mark the floor and rotate the fridge? Watch a resident in The Sims 2, then try giving each object a spot, an action and a result in a kitchen we built. Can a resident recover energy when someone is in the way?'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  credit+=' · osu!'
  assert all(cr[k] in plan['notes'][0]for k in ('author','title','url','license'))
  assert plan['clip'] in credit
  note='심즈 2 영상 여섯 구간은 원래 속도를 유지하고 소리를 뺀 뒤 같은 순간을 확대한 화면과 해설, 표식, 자막을 추가했습니다. 쪽지, 빵 한 개와 기운 두 칸은 원리를 설명하려고 만든 유니티 실험의 규칙입니다. 게임의 내부 구현은 영상만으로 알 수 없습니다.' if ko else 'Six muted excerpts of The Sims 2 at original speed with synchronized close-ups, commentary, markers and subtitles. The notes, bread count and energy bars are part of our own Unity experiment. The footage alone cannot establish how the game was implemented.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-094'):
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
