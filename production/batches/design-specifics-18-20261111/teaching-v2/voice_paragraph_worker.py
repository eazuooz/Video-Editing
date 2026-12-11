"""Resume one authorized episode with paragraph takes and measured equal gain.

The teaching timeline still uses complete scene PCM. Paragraph originals and
input hashes are retained so a restart never repeats a successful take.
"""
import argparse,builtins,copy,hashlib,os,re,sys
from datetime import datetime,timezone
from config import ROOT,HERE,REVISION,paths,load,save,sha
ap=argparse.ArgumentParser();ap.add_argument('episode');ap.add_argument('--dry-run',action='store_true');ap.add_argument('--retake',nargs='+',default=[],help='Exact paragraph IDs for a documented same-script repair; all other ledger-matched takes remain unchanged.');args=ap.parse_args()
handoff=HERE/'local/native-capture-handoff.json'
if not args.dry_run and handoff.exists():
 gate=load(handoff)
 assert gate['owner']=='ds-teaching-v2-current-chat'
 if args.episode in gate['holdEpisodes']:
  print('Native capture handoff requested; no model loaded and no take changed.',flush=True)
  raise SystemExit(86)
source,work,_=paths(args.episode);script=load(source/'narration.json');original=load(work/'tts-manifest.json');locked=sha(source/'narration.json')
assert load(work/'preflight.json')['narrationSha256']==locked
assert args.dry_run or load(REVISION)['currentScreenShareEndedConfirmed'] is True
derived={'scenes':[{'id':f"{s['id']}-{i:02}",'title':s['title'],'lines':[line]}for s in script['scenes']for i,line in enumerate(s['lines'],1)]}
manifest=copy.deepcopy(original);manifest['paths']['script']=(work/'paragraph-script.json').relative_to(ROOT).as_posix();manifest['tts'].update(outputDir=(work/'voice/paragraph-takes').as_posix(),filenameStem='paragraph-takes',renderMode='scene',gpuProfileReason='One paragraph per derived scene, batch1; same approved 1.7B model/reference. No concurrent engine capture or GPU model. Final scene PCM assembled from measured takes.')
save(work/'paragraph-script.json',derived);save(work/'paragraph-manifest.json',manifest)
take_dir=work/'voice/paragraph-takes';ledger_path=take_dir/'input-ledger.json';ledger=load(ledger_path)if ledger_path.exists()else{'takes':{}}
hashes={s['id']:hashlib.sha256(s['lines'][0].encode('utf8')).hexdigest()for s in derived['scenes']};forced=[]
for key,digest in hashes.items():
 p=take_dir/'chunks'/f'{key}-scene.wav';old=ledger['takes'].get(key,{})
 if p.exists()and(old.get('textSha256')!=digest or old.get('audioSha256')!=sha(p)):forced.append(key)
assert len(args.retake)==len(set(args.retake)) and set(args.retake)<=set(hashes),'Unknown or repeated paragraph retake ID'
for key in args.retake:
 if key not in forced:forced.append(key)
if args.retake:print('Explicit same-script paragraph retakes:',','.join(args.retake),flush=True)
temp=work/'temp';temp.mkdir(exist_ok=True);os.environ['TMP']=str(temp);os.environ['TEMP']=str(temp);os.environ['OMP_NUM_THREADS']='2';os.environ['MKL_NUM_THREADS']='2'
sys.path.insert(0,str(ROOT/'qwen3-tts'));import render_narration as worker
sys.argv=['render_narration.py','--project',manifest['slug'],'--manifest',str(work/'paragraph-manifest.json'),'--batch-size','1','--device','cuda:0']
if forced:sys.argv.extend(['--force-scenes',','.join(forced)])
if args.dry_run:sys.argv.append('--dry-run')
# A completed ledger entry is a retained take, including retry-selected endings.
# The generic worker parses hyphenated scene IDs differently and rechecks tail
# quality on every launch. Select exact paragraph IDs here instead, so resuming
# does not silently replace unrelated completed recordings.
retained={p.name:sha(p) for p in (take_dir/'chunks').glob('*-scene.wav')
          if p.stem.removesuffix('-scene') not in forced
          and ledger['takes'].get(p.stem.removesuffix('-scene'),{}).get('audioSha256')==sha(p)}
original_render_chunks=worker.render_chunks
original_needs_render=worker.needs_render
def render_selected(items,batch_size,force_scenes=None):
 selected=[item for item in items if item.key.removesuffix('-scene') in forced
           or item.path.name not in retained]
 for item in selected:
  if item.path.is_file():
   import shutil
   backup=take_dir/'preserved'/f'{item.path.stem}-{sha(item.path)}.wav'
   backup.parent.mkdir(exist_ok=True)
   if not backup.exists():shutil.copy2(item.path,backup)
   assert sha(backup)==sha(item.path)
 try:
  worker.needs_render=lambda path: True
  return original_render_chunks(selected,batch_size,set())
 finally:worker.needs_render=original_needs_render
worker.render_chunks=render_selected
old_print=builtins.print
def record(*values,**options):
 old_print(*values,**options);m=re.match(r'^Rendered (.+)-scene \((.*)\):',' '.join(str(v)for v in values))
 if args.dry_run or not m:return
 key=m.group(1);assert sha(source/'narration.json')==locked and key in hashes
 ledger['takes'][key]={'textSha256':hashes[key],'audioSha256':sha(take_dir/'chunks'/f'{key}-scene.wav'),'renderStatus':m.group(2),'completedUtc':datetime.now(timezone.utc).isoformat()};save(ledger_path,ledger)
try:builtins.print=record;worker.main()
finally:builtins.print=old_print
if args.dry_run:raise SystemExit
assert sha(source/'narration.json')==locked
for name,digest in retained.items():
 assert sha(take_dir/'chunks'/name)==digest,('Completed take changed',name)
# A clean worker return also checkpoints completed retry-selected takes. Their
# status text may contain nested parentheses, so do not depend only on log text.
for key,digest in hashes.items():
 p=take_dir/'chunks'/f'{key}-scene.wav'
 assert p.is_file()
 ledger['takes'][key]=dict(ledger['takes'].get(key,{}),textSha256=digest,audioSha256=sha(p),workerCompleted=True)
save(ledger_path,ledger)
import numpy as np,soundfile as sf
parts=[];entries=[];levels=[];position=0;rate=None;scene_ledger={};voice=work/'voice';(voice/'chunks').mkdir(exist_ok=True)
for si,s in enumerate(script['scenes']):
 chunks=[];local=0
 for j,line in enumerate(s['lines'],1):
  key=f"{s['id']}-{j:02}";p=take_dir/'chunks'/f'{key}-scene.wav';a,sr=sf.read(p,dtype='float32');rate=rate or sr;assert sr==rate and a.ndim==1
  n=round(sr*.05);frames=a[:len(a)//n*n].reshape(-1,n);db=20*np.log10(np.maximum(np.sqrt(np.mean(frames*frames,axis=1)),1e-10));active=db[db>db.max()-25];before=float(np.median(active));gain=max(-12,min(12,-22-before));a*=10**(gain/20)
  if j>1:gap=np.zeros(round(.28*sr),np.float32);chunks.append(gap);local+=len(gap)/sr
  entries.append({'scene_id':s['id'],'line_index':j-1,'text':line,'start':position+local,'end':position+local+len(a)/sr});local+=len(a)/sr;chunks.append(a)
  levels.append({'scene':s['id'],'paragraph':j,'beforeDbfs':before,'gainDb':gain,'afterDbfs':before+gain,'sourceSha256':sha(p)})
 a=np.concatenate(chunks);p=voice/'chunks'/f"{s['id']}-scene.wav";sf.write(p,a,sr,subtype='FLOAT');parts.append(a);position+=len(a)/sr
 scene_ledger[s['id']]={'textSha256':hashlib.sha256(' '.join(s['lines']).encode('utf8')).hexdigest(),'audioSha256':sha(p),'renderStatus':'paragraph-takes-assembled','paragraphCount':len(s['lines'])}
 if si<len(script['scenes'])-1:gap=np.zeros(round(.28*sr),np.float32);parts.append(gap);position+=len(gap)/sr
stem=original['tts']['filenameStem'];sf.write(voice/(stem+'.wav'),np.concatenate(parts),rate,subtype='FLOAT')
save(voice/(stem+'.timing.json'),{'render_mode':'scene','assembly_mode':'measured-paragraph-takes','sample_rate':rate,'duration_seconds':position,'entries':entries})
save(voice/'line-levels.json',{'targetMedianDbfs':-22,'lines':levels});save(voice/'chunk-inputs.json',{'narrationSha256':locked,'device':'cuda:0','manifestSha256':sha(work/'tts-manifest.json'),'scenes':scene_ledger})
print(args.episode,'assembled',position,'seconds from',len(levels),'paragraphs',flush=True)
