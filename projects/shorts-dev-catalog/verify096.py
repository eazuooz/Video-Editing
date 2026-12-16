"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit096 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit096.py') and doc['annotation']==sha(P/'grid096.py') and doc['simulation']==sha(P/'rail096.py')==rec['simulation']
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
 from score096 import project,markers
 from grid096 import scale,small
 assert len(parts)==2
 out=[]
 for j,(row,cam) in enumerate(zip(parts,[state['above'],state['below']],strict=True)):
  assert int(row['frame'])==idx and int(row['panel'])==j
  assert all(int(row[k])==state[k] for k in ('view','id','tick','step'))
  assert all(abs(float(row[k])-state[k])<.0001 for k in ('angle','travel','x'))
  for field,point in zip('pqr',markers(state,j),strict=True):
   xy=project(cam,point,j)
   x,y=float(row[field+'X']),float(row[field+'Y'])
   assert math.hypot(x-xy[0],y-xy[1])<.01
   a,b=(round(x*scale),round(y*scale)) if j else (round(x*small+61),round(y*small+58))
   if j and state['dual']:a,b=round(x*small+61),round((y-540)*small+509)
   assert ((16<a<886 and 466<b<886) if j else (78<a<824 and 75<b<432)),(state['id'],a,b)
   out.append((a,b))
 return np.array(out,dtype=int)

def report_state(state):
 keys=('view','step','x','other','travel','heading','angle','rear','front','head','tail','lift','force','mass')
 return {k:state[k] for k in keys}


def test_movie(k,segments):
 from grid096 import trace
 from score096 import TICKS
 from score096 import pose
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
         measurement=dict(markers=len(centres),centres=centres.tolist(),worstLocal=max(local),**report_state(state)))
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
    if k=='captioned' and sub['id'] in range(1,77):
     small=Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS)
     name=qa/f'encoded-{n}.png'
     if name.exists():
      with Image.open(name) as prior:assert prior.size==small.size and prior.tobytes()==small.tobytes()
     else:small.save(name)
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score096 import TICKS
 from score096 import pose
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  assert row['tick']==TICKS[i]
 def sample(i):return gate[str(i)]['measurement']
 assert sample(2)['angle']==sample(3)['angle'] and sample(2)['x']<sample(3)['x']
 assert sample(6)['x']==sample(6)['other']
 assert abs(sample(27)['angle']-math.tau)<1e-7
 assert sample(41)['front']>sample(41)['head'] and sample(54)['rear']==0
 assert sample(57)['lift']>.4 and sample(57)['travel']==0
 assert sample(63)['x']==sample(63)['other']
 for cue_id in (67,68,69,74):
  assert sample(cue_id)['force']==100 and sample(cue_id)['travel']==4 and sample(cue_id)['other']+1.92==2
 assert sample(76)['angle']==0
 assert measured==tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==70
 assert set(entries)=={f'{i}-centre' for i in side} and set(range(1,77))-set(side)=={1,7,18,28,43,70}
 assert [c['shot'] for c in cues if c['id'] not in side]==['G1','G2','G3','G4','G5','G6']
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
 f=dest/'clean.mp4';idx=min(j for j,r in gameIndex.items() if r['sourcePts']==1304303)
 assert gameIndex[idx]['id'] ==1
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,758))
 dr=ImageDraw.Draw(cover)
 text(dr,540,582,'바퀴가 멈춰도',60,white,875);text(dr,540,690,'기차는 계속 달릴까?',51,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('B41',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='Brunswick Steam Zocker' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #트레인시뮬레이터 #게임개발 #유니티 #게임물리 #인디게임' if ko else 'Can a Train Move With Frozen Wheels? #TrainSimulator #GameDev #Unity #Physics #IndieGame'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='두 수레 중 한쪽의 바퀴를 숨겼는데 도착 시간은 똑같습니다. 그럼 짐을 실어 전체 질량이 두 배가 되면 어떨까요? 트레인 시뮬레이터의 기차를 보며 바퀴의 회전과 수레의 위치를 나눠 봅니다. 속도를 정할 때와 같은 힘으로 밀 때, 짐을 실은 수레가 어디까지 가는지 비교해 보세요.' if ko else 'Hide one cart’s wheels and both carts still arrive together. What if loading a cart doubles its mass? Follow a train in Train Simulator, then watch two carts. Set equal speeds first. Now apply the same force to both and compare their distances.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  credit+=' · Train Simulator'
  assert all(cr[k] in plan['notes'][0]for k in ('author','title','url','license'))
  assert plan['clip'] in credit
  note='트레인 시뮬레이터에서 촬영한 여섯 구간을 발췌했습니다. 원래 속도는 유지하고 소리를 뺐습니다. 같은 순간을 확대한 화면과 표식, 해설, 자막을 더했습니다. 별도로 만든 유니티 수레 실험에서 평지의 수평 힘과 질량을 비교합니다. 게임의 내부 구현이나 실제 철도에서 측정한 수치는 아닙니다.' if ko else 'Six Train Simulator excerpts at their original speed with sound removed. We added synchronized close-ups, markers, narration and subtitles. The separate Unity cart model compares horizontal force and mass on level ground. These numbers describe the model only.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-096'):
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
