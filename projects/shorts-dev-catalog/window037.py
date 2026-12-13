"""New Trackmania passages. Preserve the 16/17 ms source intervals and avoid the lap transitions."""
from candidate_windows import *
record=P/'trials/037-game-survey.json'
assert sha(record)=='41050c37242bdff54704fd50657a0d7189c927decc8eb600ba0dd8f20cea0024'
survey37=read(record)
view=[(tag,a,b,490,108,900,'60') for tag,a,b in survey37['windowsMs']]
def probe():
 base=Q/'037';survey=Q/'023'/'footage-a64de00c835d3763.json'
 assert sha(survey)=='bc597e3927b9453a20efb39f05c245c605e5453908d2416514c86ee0c1d99225'
 data=read(survey);h=data['header']
 assert all(sha(survey.parent/p)==d for p,d in data['sheets'].items())
 assert sha(P/'scan022_023.py')==h['driver'] and sha(P/'trials/023-input.json')==h['input']
 assert sha(survey.parent/'reference-survey.json')==h['referenceSurvey']
 folder=D/'game'/'g8ijyQu_6ao';meta=folder/'evidence.json';m=read(meta)
 file=folder/m['name']
 assert sha(meta)==h['metadata'] and sha(file)==m['sha256']==h['source']
 assert sha(P/'trials/037-reference-listening.json')==survey37['reference']
 for name,old in survey37['prior'].items():
  assert sha(P/'plans'/(name+'.json'))==old['planSha']
  assert all(b<=x or a>=y for _,a,b,*_ in view for x,y in old['ranges'])
 config=dict(header=h,survey=sha(survey),source=sha(Path(__file__)),helper=sha(P/'candidate_windows.py'))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 path=base/f'windows-{key}.json';pic=path.with_suffix('.jpg')
 if path.exists():
  assert read(path)['config']==config and sha(pic)==read(path)['photo'];print(path,sha(path));return
 with reserve('037-race-squares'):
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
