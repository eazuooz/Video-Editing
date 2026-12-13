"""Balatro. Keep the hand, the draw and the card selection in the same native square."""
from candidate_windows import *
name='QA1nTTxS46w'
sample='8860e85a434a'
view=[
 ('G1',16400,22700,500,0,1080,sample),
 ('G2',23700,33100,500,0,1080,sample),
 ('G3',49300,55600,500,0,1080,sample)]
def probe():
 base=Q/'026';folder=D/'game'/name;meta=folder/'evidence.json';game=read(meta)
 survey=base/f'survey-{name}-{sample}.json';a=read(survey)
 assert sha(survey)=='24756cb46685971b1d303310b76de38fa7f960f100e95882b6ce950766abc9d1'
 assert sha(survey.with_suffix('.jpg'))==a['sheet'] and len(a['times'])==30
 src=P/'trials/026-reference-listening.json'
 assert sha(src)=='88397422dd1cf3f748c5e7b790e8399f1429a18be9a988cd6ec82ce34683cc8a'
 assert game['license']=='Creative Commons Attribution license (reuse allowed)'
 assert game['sha256']==a['file']==sha(folder/game['name'])=='09a74a9fa239c48251baed7e1c06120e75486f745321738c7cb14601fd51c44e'
 h=dict(input=sha(src),metadata=sha(meta),video=game['sha256'],survey=sha(survey),driver=sha(Path(__file__)),helper=sha(P/'candidate_windows.py'),reference=sha(base/'reference-survey.json'))
 key=hashlib.sha256(json.dumps(h,sort_keys=True).encode()).hexdigest()[:16]
 dst=base/('windows-'+key+'.json');photo=dst.with_suffix('.jpg')
 if dst.exists():
  assert read(dst)['header']==h and sha(photo)==read(dst)['photo'];print(dst,sha(dst));return
 with reserve('balatro-026'):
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
