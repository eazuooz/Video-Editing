from board import *
import deliver,check,master,shutil,audit
# Keep both previous versions and the complete fresh verification on D.
k='04'
def set_heading():
 seq=H/'timeline-04.json';old=read(seq)
 assert old['top']=='벽에 몰리면 왜'
 if old['bot']=='얼굴만 보일까?':
  d=W/'before-heading-04';d.mkdir()
  for f in [seq,H/'qa-04.json',H/'delivery.json',H/'script.json',Q/'mobile-04.png',Q/'encoded-04.jpg']:
   shutil.copy2(f,d/f.name)
  shutil.copytree(O/k,d/'output')
  old['bot']='등만 보일까?'
  save(seq,old)
 script=read(H/'script.json');assert script['scenes'][3]['id']==k
 assert old['bot']=='등만 보일까?'
 script['scenes'][3]['title']=old['top']+' '+old['bot'];save(H/'script.json',script)
def run():
 assert len(read(H/'delivery.json'))==12
 stage=W/'heading-04'
 assert not (stage/k/'player.html').exists()
 (stage/k).mkdir(exist_ok=True,parents=True)
 for file in ['ko.srt','en.srt']:shutil.copy2(O/k/file,stage/k/file)
 set_heading()
 master.O=check.O=deliver.O=audit.O=stage
 before=read(W/'before-heading-04/qa-04.json')
 if not (stage/k/'captioned.mp4').exists():
  with reserve('encode-04-title'):
   master.movie(k)
 with reserve('qa-04-title'):check.verify(k)
 after=read(H/'qa-04.json')
 assert all(before[v]['audio']==after[v]['audio'] and before[v]['frames']==after[v]['frames'] for v in before)
 rec=deliver.package(k)
 ledger=read(H/'delivery.json')
 assert set(rec['files'])==set(ledger[k]['files'])
 for name,digest in rec['files'].items():
  assert sha(O/k/name)==ledger[k]['files'][name] and sha(stage/k/name)==digest
 for name,digest in rec['files'].items():
  if sha(O/k/name)!=digest:
   path=O/k/(name+'.pending')
   shutil.copy2(stage/k/name,path)
   assert sha(path)==digest
   path.replace(O/k/name)
 ledger[k]=rec;save(H/'delivery.json',ledger);sheet()
if __name__=='__main__':run()
