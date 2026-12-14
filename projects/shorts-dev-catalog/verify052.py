"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit052 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit052.py') and doc['annotation']==sha(P/'grid052.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid052 import trace,grid
 from score052 import pose,span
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
    assert int(r['frame'])==idx
    for field in ('px','py','other','progress','clock','jumped','ready','boost','left','right','blocked','cleared'):
     assert abs(float(r[field])-state[field])<.00006,(i,j,field)
    labels=['center']
    if state['view']==1:
     labels+=['lastTile']
    elif state['view']<=3:
     labels+=['leftTile','rightTile']
    elif 5<=state['view']<=7:
     labels+=['yellow','blue','gap']
    else:
     labels+=['feet']+['first','second'][:state['count']]
    spots=[]
    for q,tag in enumerate(labels):
     x,y=[round(float(r[a+str(q)])*902/1080) for a in ('x','y')]
     spots.append((tag,x,y))
    for tag,x,y in spots:
     assert 0<x<902 and 92<y<827,(i,j,tag,x,y)
     radius=108
     box=np.s_[max(92,y-radius):min(827,y+radius),max(0,x-radius):min(902,x+radius)]
     ref_part=ref[box];zone=rgb[box]
     err=float(np.abs(zone-ref_part).mean())
     a=ref_part.mean(2);a-=a.mean()
     z=zone.mean(2);z-=z.mean()
     # Include adjoining floor space for a flat patch.
     if a.std()<5:
      box=np.s_[max(92,y-175):min(827,y+175),max(0,x-175):min(902,x+175)]
      a=ref[box].mean(2);a-=a.mean()
      z=rgb[box].mean(2);z-=z.mean()
     assert a.std()>1 and z.std()>1,(i,j,tag,x,y)
     corr=float((a*z).sum()/math.sqrt((a*a).sum()*(z*z).sum()))
     assert corr>.94 and err<13,(i,j,idx,tag,x,y,err,corr)
     lid=f'{i}-{tag}'
     if lid not in entries or entries[lid][1]<err:entries[lid]=[n,err,x,y,corr]
     tested+=1
    if j==cues[i-1]['count']-1:
     gate[str(i)]=dict(frame=n,**{k:float(r[k]) for k in ('tick','px','py','other','progress','left','right','clock','jumped','ready','boost','cleared','blocked')})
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
    if k=='captioned' and sub['id'] in range(1,48):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score052 import pose,span
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  last=pose(i,span(i)[1])
  assert row['tick']==last['tick']
 assert [(gate[str(i)]['left'],gate[str(i)]['right']) for i in (6,11,12,15,16)]==[(0,0),(50,60),(0,20),(60,61),(20,22)]
 assert [gate[str(i)]['progress']for i in (26,29,30,31,33)]==[6,4,2,2,-3]
 assert [gate[str(i)]['blocked'] for i in (39,40,42,44)]==[2,2,0,2]
 assert gate['42']['cleared']==2 and not gate['42']['py']
 assert gate['40']['clock']-gate['44']['clock']==30
 assert tested==22777 and tested>marked and {'16-rightTile','31-gap','33-blue','39-second','42-feet','44-second'}<=entries.keys()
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
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==585*15360]
 assert gameIndex[idx]['id']==1
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'하데스는 자꾸 지면',63,white,875);text(dr,540,635,'정말 쉬워질까?',67,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A47',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='Cosmy' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #난이도조절 #유니티 #인디게임 #하데스' if ko else 'Does losing make Hades easier? #GameDev #GameDesign #Unity #IndieGame #Hades'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='체력이 두 점 남은 순간, 다음 판에 달라지는 건 뭘까요? 하데스의 갓 모드와 장애물 달리기를 비교해 실수 뒤에 한 번 더 배울 기회를 어떻게 주는지 살펴봅니다.' if ko else 'Down to two health. What changes on the next run? Compare God Mode in Hades with a hurdle race to see how a small adjustment can give you one more chance to learn.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='하데스 1편 실황 여섯 구간을 원래 속도로 발췌하고 원음을 뺐습니다. 체력 표시를 확대해 원래 장면과 함께 보여 줍니다. 영상만으로 갓 모드 선택 여부는 알 수 없습니다. 갓 모드는 처음에 피해 저항 20%를 주며 켠 상태에서 쓰러지면 2%포인트씩 최대 80%까지 늘어납니다. 100칸 계산과 두 주자, 장애물 간격 비교는 설명을 위해 직접 만든 Unity 실험입니다.' if ko else 'Six excerpts from the first Hades play at original speed without game audio, with a close-up of the health display. This footage does not establish whether God Mode was enabled. It starts at 20% damage resistance and gains two percentage points per death while active, up to 80%. The 100 tiles, two runners and hurdle spacing are independent Unity experiments.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nHades\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-052'):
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
