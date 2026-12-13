"""Crop only verified source intervals. Keep initial proof and expose all changes in a separate record."""
from candidate_windows import *
revisions={22:('windows-b9a460e605f609a9','b74aa1696c1a838989b2e0594dd4f4101ac5cace8b099a0e839487a7e61ff5f6',[
 ('G1',77400,88800,726,323,435,'68'),
 ('G2',478450,487200,921,266,500,'446'),
 ('G3',504900,514950,690,240,560,'446'),
 ('G4a',551100,557960,680,271,565,'446'),
 ('G4b',559000,571300,936,252,486,'446')]),
 23:('windows-4a5616b079ff27fa','acad4c55f3fb24812e091bd97afbbc4afa80fb5821086b8912b12ed0a319be2b',[
 ('G1',93600,104500,550,258,820,'60'),
 ('G2b',149800,157900,550,258,820,'60'),
 ('G3',194300,198800,550,258,820,'60'),
 ('G4',226300,235000,550,258,820,'60')])}
def test(n):
 base=Q/f'{n:03}';name,pin,view=revisions[n]
 report=base/(name+'.json');d=read(report);cfg=d['config'];h=cfg['header']
 assert sha(report)==pin and d['photo']==sha(report.with_suffix('.jpg'))
 assert sha(P/f'window{n:03}.py')==cfg['source'] and sha(P/'candidate_windows.py')==cfg['helper']
 assert sha(P/f'trials/{n:03}-input.json')==h['input']
 src=read(P/f'trials/{n:03}-input.json')
 game=src['gameLead'] if n==22 else src['game']['url']
 folder=D/'game'/game.split('v=')[-1]
 file=folder/'game.mp4'
 assert sha(folder/'evidence.json')==h['metadata'] and sha(file)==h['source']
 config=dict(survey=cfg['survey'],header=h,initial=pin,driver=sha(Path(__file__)))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 path=base/f'reframe-{key}.json';pic=path.with_suffix('.jpg')
 if path.exists():
  assert read(path)['config']==config and sha(pic)==read(path)['photo'];print(path,sha(path));return
 with reserve(f'{n:03}-framing-fix'):
  assert not path.exists() and not pic.exists()
  sheet=Image.new('RGB',(1284,238*len(view)),'#101725')
  with av.open(str(file))as f:
   s=f.streams.video[0];s.thread_count=2
   assert not f.streams.audio and (s.width,s.height)==(1920,1080) and str(s.time_base)==d['scale']
   items=[inspect_cut(f,s,q,sheet,i)for i,q in enumerate(view)]
   ticks=[p for row in items for p in row['pts']]
   assert ticks==sorted(set(ticks))
   for row in items:
    raw=next(k for k in d['items'] if k['shot']==row['shot'])
    a,b=row['rangeMs']
    assert row['pts']==[p for p in raw['pts'] if a<=p*s.time_base*1000<b]
    row['first']=float(row['pts'][0]*s.time_base);row['last']=float(row['pts'][-1]*s.time_base)
  sheet.save(pic,quality=97)
  store(path,dict(config=config,items=items,photo=sha(pic),scale=d['scale'],locked=False,fullPlayback=False,publicApproval=False))
  print(path,sha(path),[(z['shot'],len(z['pts']),z['adjacentEqual'])for z in items])
if __name__=='__main__':test(int(sys.argv[1]))
