"""Independent landscape footage. Observe a continuous path without inferring cave contents from the surface."""
from candidate_windows import *
name='n-K89JlUang'
sample='aa2c6a0b2b50'
view=[
 ('G1',8050,19150,694,0,1080,sample),
 ('G2',32250,42900,460,0,1080,sample),
 ('G3',52700,60700,630,0,1080,sample),
 ('G4',66400,77700,408,0,1080,sample)]
def probe():
 base=Q/'024';folder=D/'game'/name;meta=folder/'evidence.json';game=read(meta)
 survey=base/f'survey-{name}-{sample}.json';a=read(survey)
 assert sha(survey)=='8694ae39e4eace51b819b6d42a4e738c9f5b3f2e29f184006ec080289eb5d656'
 assert sha(survey.with_suffix('.jpg'))==a['sheet'] and len(a['times'])==64
 src=P/'trials/024-input.json';p=read(src)
 assert sha(src)=='2d960d495f88a13e1edf92735eebe747b0601f05d74d23677961a3e5559007e7'
 draft=P/'plans/024.json'
 if sha(draft)!=p['planSha']:draft=P/'drafts/024-preflight.json'
 assert sha(draft)==p['planSha'] and read(draft)['clip']==name
 assert game==p['gameCandidate'] and game['license']=='Creative Commons Attribution license (reuse allowed)'
 assert game['sha256']==a['file']==sha(folder/game['name'])
 h=dict(plan=sha(draft),input=sha(src),metadata=sha(meta),video=game['sha256'],survey=sha(survey),driver=sha(Path(__file__)),helper=sha(P/'candidate_windows.py'),reference=sha(base/'reference-survey.json'))
 key=hashlib.sha256(json.dumps(h,sort_keys=True).encode()).hexdigest()[:16]
 dst=base/('windows-'+key+'.json');photo=dst.with_suffix('.jpg')
 if dst.exists():
  assert read(dst)['header']==h and sha(photo)==read(dst)['photo'];print(dst,sha(dst));return
 with reserve('landscape-024'):
  assert not dst.exists() and not photo.exists()
  sheet=Image.new('RGB',(1284,len(view)*238),'#101725')
  with av.open(str(folder/game['name']))as f:
   s=f.streams.video[0];s.thread_count=2
   assert not f.streams.audio and (s.width,s.height)==(1920,1080) and str(s.time_base)==a['scale']=='1/15360'
   items=[inspect_cut(f,s,cut,sheet,i)for i,cut in enumerate(view)]
   pts=[q for item in items for q in item['pts']]
   assert pts==sorted(set(pts))
   assert all(b-a==256 for item in items for a,b in zip(item['pts'],item['pts'][1:]))
  sheet.save(photo,quality=96)
  store(dst,dict(header=h,items=items,photo=sha(photo),scale=a['scale'],locked=False,fullPlayback=False,publicApproval=False))
  print(dst,sha(dst),[(s['shot'],len(s['pts']),s['adjacentEqual'])for s in items])
if __name__=='__main__':probe()
