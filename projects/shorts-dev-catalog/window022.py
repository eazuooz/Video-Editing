"""Check the mining animation, fuel, outlet and chest separately in the actual Factorio tutorial."""
from candidate_windows import *
# x,y,size after viewing six grids in the independent clip. Each interval has spare frames before the next panel.
view=[
 ('G1',77400,89500,726,323,435,'68'),
 ('G2',478100,487850,906,284,455,'446'),
 ('G3',504900,515400,690,240,560,'446'),
 ('G4a',550740,558400,713,297,482,'446'),
 ('G4b',559000,571800,878,304,415,'446')]
def probe():
 base=Q/'022';survey=base/'footage-f81d547ff9c37712.json'
 assert sha(survey)=='bcbda830969dc64c35bd82cc8f9828b755e731788af61b5de327ceb51e89b8a2'
 data=read(survey);h=data['header']
 assert all(sha(base/p)==d for p,d in data['sheets'].items())
 assert sha(P/'scan022_023.py')==h['driver'] and sha(P/'trials/022-input.json')==h['input']
 assert sha(base/'reference-survey.json')==h['referenceSurvey']
 folder=D/'game'/'SozuVdkxdE8';meta=folder/'evidence.json';m=read(meta)
 file=folder/m['name']
 assert sha(meta)==h['metadata'] and sha(file)==m['sha256']==h['source']
 config=dict(header=h,survey=sha(survey),source=sha(Path(__file__)),helper=sha(P/'candidate_windows.py'))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 path=base/f'windows-{key}.json';pic=path.with_suffix('.jpg')
 if path.exists():
  assert read(path)['config']==config and sha(pic)==read(path)['photo'];print(path,sha(path));return
 with reserve('022-mining-squares'):
  assert not path.exists() and not pic.exists()
  sheet=Image.new('RGB',(1284,238*len(view)),'#101725')
  with av.open(str(file))as f:
   s=f.streams.video[0];s.thread_count=2
   assert not f.streams.audio and (s.width,s.height)==(1920,1080) and s.time_base==Fraction(1,15360)
   items=[inspect_cut(f,s,q,sheet,i)for i,q in enumerate(view)]
   ticks=[p for row in items for p in row['pts']]
   assert ticks==sorted(set(ticks))
   for row in items:
    src=next(w for w in data['windows']if str(w['start'])==row['survey'])
    a,b=row['rangeMs']
    assert row['pts']==[p for p in src['pts'] if a*15360<=p*1000<b*15360]
    assert all(t-u==256 for u,t in zip(row['pts'],row['pts'][1:]))
  sheet.save(pic,quality=97)
  store(path,dict(config=config,items=items,photo=sha(pic),scale='1/15360',locked=False,fullPlayback=False,publicApproval=False))
  print(path,sha(path),[(z['shot'],len(z['pts']),z['adjacentEqual'])for z in items])
if __name__=='__main__':probe()
