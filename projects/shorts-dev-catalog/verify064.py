"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit064 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit064.py') and doc['annotation']==sha(P/'grid064.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid064 import trace,grid
 from score064 import pose,span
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
    for field in ('source','prior','cached','seconds','light','baseMs','prepMs','drawMs','laneA','laneB'):
     assert abs(float(r[field])-state[field])<.00006,(i,j,field)
    measured+=1
    x,y=540,540
    def hue(a,b,tone,w=5):
     nonlocal dots
     cx,cy=round(a*902/1080),round(b*902/1080)
     area=rgb[cy-w:cy+w+1,cx-w:cx+w+1]
     rr,gg,bb=(area[:,:,k]for k in range(3))
     hits={'yellow':(rr>185)&(gg>125)&(rr-bb>80)&(gg-bb>43),
           'mint':(gg>170)&(bb>124)&(gg-rr>64),
           'orange':(rr>183)&(rr-gg>60)&(rr-bb>80)}
     assert hits[tone].sum()>=5,(i,j,n,a,b,tone,int(hits[tone].sum()))
     dots+=1
    if i==19:
     from puddle064 import height
     for a in [.125,.375,.625]:
      x=540+(a-.25)*540/.456
      y=540-height(a,0,state['seconds'])*math.cos(math.radians(41))*540/.456
      hue(x,y,'yellow')
    if i in (23,25):
     left=int(np.median(rgb[448:455,159:166,1]))
     right=int(np.median(rgb[448:455,737:744,1]))
     assert (left-right if i==23 else right-left)>110,(i,j,left,right)
     dots+=2
    if i in (8,13,33,36,44,48) and tick==span(i)[1]:
     hue(735,314,'mint')
     hue(735,731,'mint' if i==33 else 'yellow')
    if i in (67,68):
     x=747-510*state['t'] if i==67 else 235+512*state['t']
     y=532
     hue(x,y,'mint',24)
    if 59<=i<=72 and i!=64 and i!=65:
     # Both duration bars begin at x=120. The separate indicator at x=92
     # exists only in the cache comparison and switches rows on a miss.
     hue(160,752,'mint')
     hue(160,892,'orange')
     if 66<=i<=70:hue(92,752,'mint')
     if 71<=i<=72:hue(92,892,'orange')
    box=np.s_[84:825:3,8:895:3]
    if i==16 and state['wire']<.22:
     # As the mesh fades in, compare the flat water to the reference and
     # include its fixed legend for a meaningful correlation.
     assert np.abs(rgb[box]-ref[box]).mean()<4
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
         measurement={v:state[v] for v in ('view','prior','cached','light','seconds','laneA','laneB','baseMs','prepMs','drawMs')})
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
    if k=='captioned' and sub['id'] in range(1,75):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score064 import pose,span
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  last=pose(i,span(i)[1])
  assert row['tick']==last['tick']
 assert len(gate)==62
 def sample(i):return gate[str(i)]['measurement']
 assert sample(23)['light']==1 and sample(24)['light']==-1
 assert sample(55)['baseMs']==10 and sample(58)['prepMs']==18 and sample(59)['drawMs']==10
 assert sample(60)['prior']==59 and sample(61)['cached']==61
 assert sample(68)['prepMs']==18 and sample(72)['drawMs']==10
 assert measured==tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==62
 assert dots>3000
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
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==149900]
 assert gameIndex[idx]['id'] in (1,2)
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'몬스터 헌터 와일즈',64,white,875);text(dr,540,635,'설치 후 또 기다리는 이유',67,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('B02',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='Gokuraku Gaming' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #몬스터헌터와일즈 #셰이더 #유니티 #인디게임' if ko else 'Why does Monster Hunter Wilds prepare shaders? #MHWilds #GameDev #Unity #Shaders #PCGaming'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='설치가 끝난 게임이 시작 전에 한 번 더 기다리라고 하는 이유는 뭘까요? 물방울을 두 번 떨어뜨려 봅니다. 같은 물결을 그리는 데 필요한 명령이 카드마다 달라질 수 있어요. 첫 물결이 늦어진 순간부터, 미리 준비한 결과를 다시 쓸 수 있는 조건까지 순서대로 따라가 보세요.' if ko else 'Why can a game keep you waiting after installation? Follow two drops into the same pond. See how two graphics cards can need different instructions for the same ripple, why the first ripple can hitch, and when earlier work can be reused.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='실황 여섯 구간은 원래 속도를 유지하고 소리를 제거했습니다. 아래 창은 같은 순간의 일부를 확대한 화면입니다. 연못과 명령 기호, 10밀리초와 18밀리초를 더한 시간표는 원리를 보여주기 위해 Unity로 구성한 예시입니다. 몬스터 헌터 와일즈의 내부 구현이나 성능을 측정한 값은 아닙니다.' if ko else 'The six muted game excerpts run at original speed. Each inset enlarges part of the same frame. The Unity pond, symbols and 10 + 18 millisecond example illustrate a possible cause of a hitch. They do not measure performance or establish how Monster Hunter Wilds is implemented.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nMonster Hunter Wilds\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-064'):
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
