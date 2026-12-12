"""Recheck the exact start and out points of the draft narration cutaways on both sides."""
from candidate_windows import *
cuts={
 17:('99549be8e93faf','f17d7d084b1f9457152a8d705d652292623b030c32219b35b156068c230b374b',
     [(15000,16480),(18500,22100),(193100,196150),(201500,204330)]),
 18:('2d60b72863738d','cd940da4ee95c3e5a5e3004b35c0e283e0540452f9fc292f3e177c69b84388b7',
     [(295550,302700),(318700,322550),(330250,332720),(1065250,1068100)])}
def audit(n):
 key,pin,ranges=cuts[n]
 root=Q/f'{n:03}';first=root/f'windows-{key}.json'
 old=read(first);hdr=old['header']
 assert pin==sha(first) and sha(first.with_suffix('.jpg'))==old['photo']
 assert hdr['tool']==sha(P/'candidate_windows.py') and hdr['plan']==sha(P/f'plans/{n:03}.json')
 folder=D/'game'/specs[n][0];meta=folder/'evidence.json'
 assert hdr['metadata']==sha(meta)
 src=folder/read(meta)['name']
 assert sha(src)==hdr['video']
 tb=Fraction(old['scale'])
 tool=sha(Path(__file__));ident=hashlib.sha256((pin+tool).encode()).hexdigest()[:12]
 out=root/f'framing-{ident}.json';pic=out.with_suffix('.jpg')
 if out.exists():
  assert read(out)['sheet']==sha(pic) and read(out)['tool']==tool
  print(out,sha(out));return
 frames=[];lookup={}
 for item,(start,end) in zip(old['items'],ranges,strict=True):
  seq=[pts for pts in item['pts'] if start<=pts*tb*1000<end]
  assert len(seq)>60 and item['rangeMs'][0]<=start<end<=item['rangeMs'][1]
  assert 0<=seq[0]*tb*1000-start<20 and 0<end-seq[-1]*tb*1000<=20
  chosen=[seq[i]for i in (0,5,len(seq)//2,-6,-1)]
  lookup.update({val:(len(frames),x)for x,val in enumerate(chosen)})
  frames.append(dict(shot=item['shot'],square=item['square'],ms=[start,end],count=len(seq),pts=seq,inspect=chosen))
 with reserve('check-edges-'+str(n)):
  assert not out.exists() and not pic.exists()
  sheet=Image.new('RGB',(5*240,len(frames)*261),'#14161d')
  seen=set()
  with av.open(str(src)) as f:
   stream=f.streams.video[0];stream.thread_count=2
   assert stream.time_base==tb
   for row in frames:
    x,y,side=row['square']
    f.seek(row['pts'][0],stream=stream)
    for frame in f.decode(stream):
     if frame.pts>row['pts'][-1]:break
     if frame.pts not in row['inspect']:continue
     assert frame.pts not in seen;seen.add(frame.pts)
     a,b=lookup[frame.pts]
     thumb=frame.to_image().crop((x,y,x+side,y+side)).resize((238,238),Image.Resampling.LANCZOS)
     sheet.paste(thumb,(b*240,a*261))
     ImageDraw.Draw(sheet).text((b*240+3,a*261+240),f'{row["shot"]}  {frame.time:.5f}s')
  assert seen==set(lookup)
  sheet.save(pic,quality=96)
  store(out,dict(n=n,tool=tool,selection=pin,source=hdr['video'],draft=hdr['plan'],sheet=sha(pic),timebase=str(tb),items=frames,locked=False,publicApproved=False,playback=False))
  print(out,sha(out),len(seen))
if __name__=='__main__':audit(int(sys.argv[1]))
