"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit065 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit065.py') and doc['annotation']==sha(P/'grid065.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid065 import trace,grid,xy
 from score065 import pose,span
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
    assert len(parts)==(2 if state['paired'] else 1)
    measured+=1
    marks=[]
    for part in parts:
     assert int(part['view'])==state['view'] and int(part['id'])==i and int(part['frame'])==idx and int(part['tick'])==tick
     actor=state['second' if int(part['panel'])==1 else 'actor']
     assert float(part['miss'])<.00001
     assert math.dist([float(part['wristW'+axis]) for axis in 'xy'],actor['nearArm'][-2:])<.000003
     expected_gap=actor['target']-actor['grip'][1]
     observed_gap=(float(part['gripY'])-float(part['targetY']))*float(part['width'])/1080
     assert abs(expected_gap-observed_gap)<.00001,(i,tick,expected_gap,observed_gap)
     marker='grip'
     if state['view'] in (7,8,10):marker='knee' if i==49 else 'wrist'
     if i in (68,69):marker='ankle'
     x,y=xy(part,marker)
     assert 0<=x<902 and 0<=y<902
     if i==69:x=244
     a,b=int(np.clip(x,26,875)),int(np.clip(y,26,875))
     area=np.s_[b-26:b+27,a-26:a+27]
     if i==69:area=np.s_[306:min(818,b+26),218:271]
     patch=ref[area]
     # Compare only marker pixels with known high-chroma or white guides.
     rr,gg,bb=patch.transpose(2,0,1)
     marker_pixels=((gg>175)&(bb>130)&(gg-rr>58))|((rr>192)&(gg>190)&(bb>190))|((rr>188)&(gg>147)&(gg-bb>72))
     assert marker_pixels.sum()>=10,(i,tick,x,y)
     patch_error=float(np.abs(rgb[area]-patch)[marker_pixels].mean())
     assert patch_error<44,(i,n,tick,patch_error)
     marks.append(dict(panel=int(part['panel']),xy=[x,y],gapMm=round(observed_gap*1000,3)))
     dots+=1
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
         measurement=dict(view=state['view'],parts=marks,body=state['actor']['body'],miss=state['actor']['miss'],landed=state['actor'].get('landing')))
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
    if k=='captioned' and sub['id'] in range(1,70):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score065 import pose,span
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  last=pose(i,span(i)[1])
  assert row['tick']==last['tick']
 assert len(gate)==57
 def sample(i):return gate[str(i)]['measurement']
 def delta(i,side=0):return sample(i)['parts'][side]['gapMm']
 assert abs(delta(4))<.02 and abs(delta(4,1)-80)<.02
 assert abs(delta(23)-80)<.02 and abs(delta(27)-72)<.02 and abs(delta(27,1))<.02
 assert 80<delta(53)<81 and abs(delta(54))<.02 and abs(delta(57,1))<.02
 assert sample(61)['miss']>.08 and sample(62)['body']==.11 and sample(62)['miss']<.00001
 assert sample(69)['landed']
 assert measured==tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==57
 assert dots==sum(len(pose_rows[idx]) for _,_,idx in tests.values())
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
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==190464]
 assert gameIndex[idx]['id'] in (1,2)
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'GTA 산 안드레아스 사다리 모드',65,white,875);text(dr,540,635,'손이 어떻게 딱 맞을까?',67,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('B03',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='Junior_Djjr - MixMods' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #GTA산안드레아스 #역운동학 #유니티 #인디게임' if ko else 'How do hands find the rungs in a GTA San Andreas mod? #GTA #GameDev #Unity #IK #Animation'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='사다리의 한 칸을 4센티미터만 넓혔는데 손은 왜 8센티미터나 빗나갈까요? 한 손이 두 칸을 오르는 동안 생기는 차이를 재 봅니다. 손이 닿을 곳을 먼저 정하고 어깨와 팔꿈치를 맞추는 역운동학을 두 원으로 풀어 봐요. 마지막 한 장에서 손이 튀지 않게 하는 방법도 나란히 비교합니다.' if ko else 'Increase the gap between rungs by four centimeters and a hand misses by eight. Why? Follow the hand across two rungs. Two circles show how inverse kinematics can find the elbow, then a frame-by-frame comparison shows how to avoid a last-second snap.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='실제 플레이는 GTA 산 안드레아스에 사다리를 추가한 모드입니다. 여섯 구간의 소리를 빼고 원래 속도로 보여 드립니다. 아래쪽은 같은 순간을 확대한 화면입니다. 간격과 체격을 바꾼 실험은 Unity로 직접 만들었습니다. 수치와 역운동학 적용 방식은 이 실험에만 해당합니다.' if ko else 'These gameplay clips show a ladder mod for GTA San Andreas. All six excerpts are muted and run at their original speed. The lower panel enlarges the same frame. We built a separate Unity demonstration. The measurements and the IK implementation refer to this demonstration only.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nGTA San Andreas · Ladders Mod\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-065'):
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
