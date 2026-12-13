"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit039 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit039.py') and doc['annotation']==sha(P/'grid039.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid039 import trace
 pose_rows=trace(engine['folder'])
 side={i:0 for i in [7,8,10,13,15,18,20,23,24,26,29,30,32,33,35]}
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
    red,green,blue=np.moveaxis(rgb,-1,0)
    lanes=int(r['view']) in (2,3,4)
    for name in ('rt' if i==10 else 'rst' if lanes else 'r'):
     x,y=[round(float(r[name+axis])*902/1080) for axis in 'xy']
     zone=rgb[y-17:y+18,x-17:x+18]
     rr,gg,bb=np.moveaxis(zone,-1,0)
     count=int(((rr>158)&(gg>121)&(bb<112)).sum())
     assert count>100,(i,j,tick,name,x,y,count)
     if str(i) not in entries or entries[str(i)][1]>count:entries[str(i)]=[n,count,x,y]
    if i==15:gate.setdefault('clocks',[round(float(r[p+'x']),2) for p in 'rst'])
    if i in (20,24,33) and tick==100:gate.setdefault(str(i),[n,int(r['result'])])
    if i==29 and int(tick) in (19,20,21,99,100):gate.setdefault('wall'+str(int(tick)),[n,int(r['occluded']),int(r['result'])])
    if i==32 and int(tick) in (66,67):gate.setdefault('late'+str(int(tick)),[n,int(r['serverMs'])])
    if i in (23,24,26,30,33,35):
     xx,yy=(328,441) if lanes else (565 if i==33 else 394,525 if i==33 else 480)
     rr,gg,bb=np.moveaxis(rgb[yy-22:yy+23,xx-22:xx+23],-1,0)
     previous=int(((rr>158)&(gg>121)&(bb<112)).sum())
     assert previous>120,(i,j,tick,'past',previous)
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
    if k=='captioned' and sub['id'] in range(1,36):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 assert gate['clocks']==[652.32,565.92,393.12]
 assert [gate[str(i)][1] for i in (20,24,33)]==[0,1,0]
 assert [gate['wall'+str(i)][1:] for i in (19,20,21,99,100)]==[[0,-1],[0,-1],[1,-1],[1,-1],[1,1]]
 assert gate['late66'][1]==199 and gate['late67'][1]==200
 print('Bell positions, corner, late input',gate)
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
 res=dict(file=sha(file),bellPixels=entries,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==1384*256]
 assert gameIndex[idx]['id']==2
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'폴가이즈에서 벌써 멀어졌는데',63,white,875);text(dr,540,635,'왜 꼬리를 뺏겼을까?',76,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A34',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='SmolPPboi' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #인디게임 #유니티 #폴가이즈 #멀티플레이' if ko else "How did I lose my tail from so far away? #FallGuys #GameDev #IndieDev #Unity #Netcode"
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='나는 이미 달아났는데, 술래 화면에는 아직 원 안에 있다면? 같은 순간에 버튼을 눌러도 어떤 위치를 비교하느냐에 따라 결과가 달라집니다. 직접 만든 술래잡기에서 방울을 따라가 봅니다.' if ko else "You have already escaped, but the other player still sees you inside the circle. Follow one bell through a game of tag and see how the same tap can yield two different results."
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=read(P/'trials/039-game-survey.json')['credit']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='폴가이즈 화면 네 구간을 원속도로 발췌해 원음을 빼고 정사각형으로 잘라 설명을 더했습니다. 화면에 뜬 꼬리 알림이 출발점입니다. 방울과 시간 차이는 지연 보상을 설명하기 위한 자체 Unity 실험입니다. 실제 판정 원인은 한쪽 화면만으로 알 수 없습니다.' if ko else "Four Fall Guys excerpts are cropped to a square, muted and annotated at original speed. The tail notice raises the question. The bell and delays are from an independent Unity model of lag compensation. One view cannot establish the cause of the in-game result."
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nFall Guys\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-039'):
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
