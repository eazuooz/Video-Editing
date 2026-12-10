"""Resume one authorized episode with paragraph takes and measured equal gain.

The teaching timeline still uses complete scene PCM. Paragraph originals and
input hashes are retained so a restart never repeats a successful take.
"""
import argparse,builtins,copy,hashlib,os,re,sys
from datetime import datetime,timezone
from config import ROOT,REVISION,paths,load,save,sha
ap=argparse.ArgumentParser();ap.add_argument('episode');ap.add_argument('--dry-run',action='store_true');args=ap.parse_args()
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
temp=work/'temp';temp.mkdir(exist_ok=True);os.environ['TMP']=str(temp);os.environ['TEMP']=str(temp);os.environ['OMP_NUM_THREADS']='2';os.environ['MKL_NUM_THREADS']='2'
sys.path.insert(0,str(ROOT/'qwen3-tts'));import render_narration as worker
sys.argv=['render_narration.py','--project',manifest['slug'],'--manifest',str(work/'paragraph-manifest.json'),'--batch-size','1','--device','cuda:0']
if forced:sys.argv.extend(['--force-scenes',','.join(forced)])
if args.dry_run:sys.argv.append('--dry-run')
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
