"""New Trackmania passages. Preserve the 16/17 ms source intervals and avoid the lap transitions."""
from candidate_windows import *
view=[
 ('G1',93600,104500,500,160,900,'60'),
 ('G2a',114700,124900,500,160,900,'60'),
 ('G2b',149800,157900,500,160,900,'60'),
 ('G3',189500,198800,500,160,900,'60'),
 ('G4',222600,235000,500,160,900,'60')]
def probe():
 base=Q/'023';survey=base/'footage-a64de00c835d3763.json'
 assert sha(survey)=='bc597e3927b9453a20efb39f05c245c605e5453908d2416514c86ee0c1d99225'
 data=read(survey);h=data['header']
 assert all(sha(base/p)==d for p,d in data['sheets'].items())
 assert sha(P/'scan022_023.py')==h['driver'] and sha(P/'trials/023-input.json')==h['input']
 assert sha(base/'reference-survey.json')==h['referenceSurvey']
 folder=D/'game'/'g8ijyQu_6ao';meta=folder/'evidence.json';m=read(meta)
 file=folder/m['name']
 assert sha(meta)==h['metadata'] and sha(file)==m['sha256']==h['source']
 prev=P/'plans/019.json'
 assert sha(prev)==read(P/'trials/023-input.json')['game']['priorEpisode']
 assert 1000*max(k['end']for k in read(prev)['gameShots'].values())<min(x[1]for x in view)
 config=dict(header=h,survey=sha(survey),source=sha(Path(__file__)),helper=sha(P/'candidate_windows.py'))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 path=base/f'windows-{key}.json';pic=path.with_suffix('.jpg')
 if path.exists():
  assert read(path)['config']==config and sha(pic)==read(path)['photo'];print(path,sha(path));return
 with reserve('023-race-squares'):
  assert not path.exists() and not pic.exists()
  sheet=Image.new('RGB',(1284,238*len(view)),'#101725')
  with av.open(str(file))as f:
   s=f.streams.video[0];s.thread_count=2
   assert not f.streams.audio and (s.width,s.height)==(1920,1080) and s.time_base==Fraction(1,1000)
   items=[inspect_cut(f,s,q,sheet,i)for i,q in enumerate(view)]
   ticks=[p for row in items for p in row['pts']]
   assert ticks==sorted(set(ticks))
   w=data['windows'][0]
   for row in items:
    a,b=row['rangeMs']
    assert row['pts']==[p for p in w['pts'] if a<=p<b]
    assert all(t-u in (16,17)for u,t in zip(row['pts'],row['pts'][1:]))
    row['maxChange']=max(d for p,d in zip(w['pts'][1:],w['diff'],strict=True)if a<p<b)
  sheet.save(pic,quality=97)
  store(path,dict(config=config,items=items,photo=sha(pic),scale='1/1000',locked=False,fullPlayback=False,publicApproval=False))
  print(path,sha(path),[(z['shot'],len(z['pts']),z['adjacentEqual'],z['maxChange'])for z in items])
if __name__=='__main__':probe()
