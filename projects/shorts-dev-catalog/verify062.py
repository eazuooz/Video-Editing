"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit062 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit062.py') and doc['annotation']==sha(P/'grid062.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid062 import trace,grid
 from score062 import pose,span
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
    x,y=451,451
    if state['view'] in (1,2,6,7,8,9,10):
     measured+=1
    if 10<=i<=12 or 48<=i<=50 or 54<=i<=59 or 62<=i<=65:
     def width(origY,mint=False):
      pos=round(origY*902/1080)
      red,green,blue=np.median(rgb[pos-1:pos+2],axis=0).T
      mark=(green>175)&(red<170)&(blue>145) if mint else (red>182)&(blue<151)&(green>154)
      hits=np.flatnonzero(mark)
      assert len(hits)>1,(i,j,pos)
      return (hits[-1]-hits[0]+1)*1080/902
     if 10<=i<=12:
      expect=10+448*state['scale']
      assert max(abs(width(285,True)-expect),abs(width(660)-expect))<=6,(i,j,expect)
      dots+=2
     elif i<=59:
      assert abs(width(841)+4-2*(59+157*state['near']))<5,(i,j)
      dots+=1
      if i>=54:
       assert abs(width(666)+4-2*(59+13*state['far']))<5,(i,j)
       dots+=1
     else:
      from delivery_map062 import row
      for q in (606,848):
       if .5*state['ink']<(885-q+3)/568:continue
       expected=1728/row(1-(885-q)/568,heading=math.radians(state['heading'])).span[0]
       assert abs(width(q)-expected)<8,(i,j,q,width(q),expected)
       dots+=1
    box=np.s_[84:825:3,8:895:3]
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
         measurement={k:state[k] for k in ('view','heading','ink','nearRow','farRow','scale','pitch','travel','sweep','corners','height')})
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
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score062 import pose,span
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  last=pose(i,span(i)[1])
  assert row['tick']==last['tick']
 assert len(gate)==64
 def sample(i):return gate[str(i)]['measurement']
 assert sample(7)['travel']==7 and sample(12)['scale']==.6
 assert sample(25)['corners'][0:2]==[1.5,1.5] and all(abs(x-y)<=math.ulp(x) for x,y in zip(sample(28)['corners'][:4],sample(29)['corners'][:4],strict=True)) and sample(28)['corners'][4:]!=sample(29)['corners'][4:]
 assert sample(43)['sweep']==6
 assert sample(59)['nearRow']==[-2.,2.,2.,2.] and sample(59)['farRow']==[-6.,6.,6.,6.]
 assert sample(62)['ink']==1 and sample(64)['heading']>0>sample(65)['heading']
 assert sample(69)['height']==0 and sample(74)['height']==1
 assert measured==sum(cnt for i,cnt in side.items() if sample(i)['view'] in (1,2,6,7,8,9,10))>0
 assert dots>202
 assert tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==64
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
 res=dict(file=sha(file),roadFrames=measured,widthSamples=dots,projectedPixels=entries,projectedSamples=tested,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==1652736]
 assert gameIndex[idx]['id'] in (1,2)
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'에프제로의 평평한 도로가',63,white,875);text(dr,540,635,'멀수록 좁아 보이는 이유',67,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A63',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='ティラチャンネル' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #에프제로 #유니티 #인디게임 #컴퓨터그래픽스' if ko else 'How does F-Zero give a flat road depth? #FZero #GameDev #Unity #Mode7 #IndieGame'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='도로 그림을 줄이면 가까운 길까지 좁아져요. 에프제로의 출발선과 코너를 살펴보고 우편차 앞에서 지도 네 칸과 열두 칸을 같은 폭에 펼쳐 봅니다. 점프할 때는 길 아래에도 눈길을 주세요.' if ko else 'Shrinking the whole road makes it narrow even up close. Watch the starting line in F-Zero, then compare four tiles and twelve tiles across the same screen. Look below the track when the craft jumps.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='실제 게임 여섯 구간을 원래 속도로 사용하고 소리를 뺐습니다. 아래에는 같은 순간의 일부를 확대했습니다. 우편차 지도와 수치는 Unity에서 원리를 설명하려고 만든 예입니다. 초기 시연과 배경의 아이디어는 닌텐도 개발자 인터뷰를 참고했습니다.' if ko else 'Six game clips at original speed with audio removed. The detail below magnifies the same moment. The van and tile counts are an independent Unity illustration. The early demo and setting are discussed in Nintendo’s developer interview.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nF-Zero\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-062'):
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
