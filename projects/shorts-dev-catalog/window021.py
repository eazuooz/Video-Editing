"""Check 60 fps source intervals directly without changing or re-encoding the commercial footage."""
from candidate_windows import *
queries=[
 ('G1a',54000,64000,614,114,712,'9370b12698f5'),
 ('G1b',103000,115000,614,114,712,'9370b12698f5'),
 ('G2',218000,228000,604,126,710,'9370b12698f5'),
 ('G3a',281000,290000,596,126,710,'9370b12698f5'),
 ('G3b',328000,336000,596,126,710,'9370b12698f5'),
 ('G4',376000,386000,618,95,742,'9370b12698f5')]
def check():
 evidence=read(P/'trials/021-game.json');source=evidence['gameCandidate']
 folder=D/'game'/source['id'];file=folder/source['name']
 assert file.resolve().is_relative_to(folder.resolve())
 assert sha(file)==source['sha256'] and sha(P/'plans/021.json')==evidence['planSha']
 for ent in evidence['surveys']:
  survey=Q/'021'/ent['path']
  assert sha(survey)==ent['sha256'] and sha(survey.with_suffix('.jpg'))==ent['sheet']
 cfg=dict(tool=sha(Path(__file__)),window=sha(P/'candidate_windows.py'),game=sha(P/'trials/021-game.json'),video=source['sha256'],plan=evidence['planSha'])
 key=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()[:16]
 path=Q/'021'/('windows-'+key+'.json');pic=path.with_suffix('.jpg')
 if path.exists():
  assert read(path)['header']==cfg and sha(pic)==read(path)['photo']
  print(path,sha(path));return
 with reserve('021-square-pts'):
  assert not path.exists() and not pic.exists()
  panel=Image.new('RGB',(1284,238*len(queries)),'#101725')
  with av.open(str(file)) as f:
   s=f.streams.video[0];s.thread_count=2
   assert not f.streams.audio and (s.width,s.height)==(1920,1080) and s.time_base==Fraction(1,15360)
   items=[inspect_cut(f,s,q,panel,i)for i,q in enumerate(queries)]
   stamps=[t for r in items for t in r['pts']];assert stamps==sorted(set(stamps))
   for item in items:
    t=item['pts']
    item['diffTicks']=sorted(set(b-a for a,b in zip(t,t[1:])))
    assert item['diffTicks']==[256]
  panel.save(pic,quality=94)
  store(path,dict(header=cfg,scale='1/15360',items=items,photo=sha(pic),fullPlayback=False,locked=False,publicApproval=False))
  print(path,sha(path),[(s['shot'],len(s['pts']),s['adjacentEqual'])for s in items])
if __name__=='__main__':check()
