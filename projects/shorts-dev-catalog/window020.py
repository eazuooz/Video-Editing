"""Check VFR source intervals directly without changing or re-encoding the commercial footage."""
from candidate_windows import *
queries=[
 ('G1',1042500,1056200,548,0,1028,'3343324cc0bf'),
 ('G2a',1122200,1126100,550,0,1020,'3343324cc0bf'),
 ('G2b',1128800,1132400,420,0,1080,'3343324cc0bf'),
 ('G3',1677600,1682200,566,0,1014,'dd32b94700ff')]
def check():
 evidence=read(P/'trials/020-game.json');source=evidence['gameCandidate']
 folder=D/'game'/source['id'];file=folder/source['name']
 assert file.resolve().is_relative_to(folder.resolve())
 assert sha(file)==source['sha256'] and sha(P/'plans/020.json')==evidence['planSha']
 for ent in evidence['surveys']:
  survey=Q/'020'/ent['path']
  assert sha(survey)==ent['sha256'] and sha(survey.with_suffix('.jpg'))==ent['sheet']
 cfg=dict(tool=sha(Path(__file__)),window=sha(P/'candidate_windows.py'),game=sha(P/'trials/020-game.json'),video=source['sha256'],plan=evidence['planSha'])
 key=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()[:16]
 path=Q/'020'/('windows-'+key+'.json');pic=path.with_suffix('.jpg')
 if path.exists():
  assert read(path)['header']==cfg and sha(pic)==read(path)['photo']
  print(path,sha(path));return
 with reserve('020-square-pts'):
  assert not path.exists() and not pic.exists()
  panel=Image.new('RGB',(1284,238*len(queries)),'#101725')
  with av.open(str(file)) as f:
   s=f.streams.video[0];s.thread_count=2
   assert not f.streams.audio and (s.width,s.height)==(1920,1080) and s.time_base==Fraction(1,1000)
   items=[inspect_cut(f,s,q,panel,i)for i,q in enumerate(queries)]
   stamps=[t for r in items for t in r['pts']];assert stamps==sorted(set(stamps))
   for item in items:
    t=item['pts']
    item['diffMS']=sorted(set(b-a for a,b in zip(t,t[1:])))
    assert {16,17}.issuperset(item['diffMS'])
  panel.save(pic,quality=94)
  store(path,dict(header=cfg,scale='1/1000',items=items,photo=sha(pic),fullPlayback=False,locked=False,publicApproval=False))
  print(path,sha(path),[(s['shot'],len(s['pts']),s['adjacentEqual'])for s in items])
if __name__=='__main__':check()
