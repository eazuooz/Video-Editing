"""Prepare or run the same approved local voice; --run requires the coordinated GPU slot."""
from pathlib import Path
import argparse,builtins,copy,hashlib,json,os,re,sys

P=Path(__file__).resolve().parents[1];R=P.parents[1]
W=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1')
RAW=P/'production/local/audio-v1'
ap=argparse.ArgumentParser();ap.add_argument('--run',action='store_true');args=ap.parse_args()
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(path,value):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

script=read(P/'script/narration.ko.json');locked=sha(P/'script/narration.ko.json')
derived={'scenes':[{'id':s['id'],'title':s['chapter'],'lines':[s['text']]} for s in script['segments']]}
save(P/'production/narration.spoken-ko.json',derived)
base=read(R/'projects/gemini-live2d-wave/project.json')
manifest={'slug':P.name,'paths':{'script':str(P/'production/narration.spoken-ko.json')},'editing':{'narrationPlacement':'continuous-across-example-and-explanation'},'tts':copy.deepcopy(base['tts'])}
manifest['tts'].update(outputDir=RAW.relative_to(R).as_posix(),filenameStem='narration',renderMode='scene',gpuProfileReason='One paragraph per scene, same approved 1.7B voice; parent coordinates non-overlapping Unity/TTS GPU use. Existing worker requires repository-local D-drive raw takes; final PCM remains in the external D-drive work root.')
save(P/'production/tts-manifest.json',manifest)
save(P/'production/voice-preflight.json',{'narrationSha256':locked,'paragraphCount':len(derived['scenes']),'voiceReference':manifest['tts']['reference'],'model':manifest['tts']['model'],'gpuStarted':False,'pending':'Whole spoken narration ASR and listening after generation; approved slot before --run.'})
if not args.run:print('Prepared',len(derived['scenes']),'paragraphs. GPU not started.');raise SystemExit

temp=W/'temp';temp.mkdir(exist_ok=True);os.environ['TMP']=str(temp);os.environ['TEMP']=str(temp);os.environ['OMP_NUM_THREADS']='2';os.environ['MKL_NUM_THREADS']='2'
sys.path.insert(0,str(R/'qwen3-tts'));import render_narration as worker
sys.argv=['render_narration.py','--project',P.name,'--manifest',str(P/'production/tts-manifest.json'),'--batch-size','1','--device','cuda:0']
ledger_path=RAW/'input-ledger.json';ledger=read(ledger_path) if ledger_path.exists() else {'takes':{}}
hashes={s['id']:hashlib.sha256(s['lines'][0].encode('utf-8')).hexdigest() for s in derived['scenes']};forced=[]
for key,digest in hashes.items():
 raw=RAW/'chunks'/(key+'-scene.wav');old=ledger['takes'].get(key,{})
 if raw.exists() and (old.get('textSha256')!=digest or old.get('audioSha256')!=sha(raw)):forced.append(key)
if forced:sys.argv.extend(['--force-scenes',','.join(forced)])
old_print=builtins.print
def record(*values,**options):
 old_print(*values,**options);match=re.match(r'^Rendered (.+)-scene \((.*)\):',' '.join(str(v) for v in values))
 if not match:return
 key=match.group(1);assert sha(P/'script/narration.ko.json')==locked and key in hashes
 ledger['takes'][key]={'textSha256':hashes[key],'audioSha256':sha(RAW/'chunks'/(key+'-scene.wav')),'renderStatus':match.group(2)};save(ledger_path,ledger)
try:builtins.print=record;worker.main()
finally:builtins.print=old_print
assert sha(P/'script/narration.ko.json')==locked
for key,digest in hashes.items():
 raw=RAW/'chunks'/(key+'-scene.wav');assert raw.is_file()
 ledger['takes'][key]={'textSha256':digest,'audioSha256':sha(raw),'renderStatus':ledger['takes'].get(key,{}).get('renderStatus','worker-completed')}
save(ledger_path,ledger)
import numpy as np,soundfile as sf
parts=[];entries=[];levels=[];position=0;rate=None;voice=W/'voice';(voice/'chunks').mkdir(parents=True,exist_ok=True)
for index,s in enumerate(derived['scenes']):
 raw=worker.CHUNK_DIR/(s['id']+'-scene.wav');a,sr=sf.read(raw,dtype='float32');rate=rate or sr;assert sr==rate and a.ndim==1
 n=round(sr*.05);frames=a[:len(a)//n*n].reshape(-1,n);db=20*np.log10(np.maximum(np.sqrt(np.mean(frames*frames,axis=1)),1e-10));active=db[db>db.max()-25];before=float(np.median(active));gain=max(-12,min(12,-22-before));a*=10**(gain/20)
 sf.write(voice/'chunks'/(s['id']+'-scene.wav'),a,sr,subtype='FLOAT')
 entries.append({'scene_id':s['id'],'text':s['lines'][0],'start':position,'end':position+len(a)/sr});position+=len(a)/sr;parts.append(a)
 levels.append({'scene':s['id'],'beforeDbfs':before,'gainDb':gain,'afterDbfs':before+gain,'rawSha256':sha(raw),'peak':float(abs(a).max())})
 if index<len(derived['scenes'])-1:gap=np.zeros(round(sr*.28),np.float32);parts.append(gap);position+=len(gap)/sr
sf.write(voice/'narration.wav',np.concatenate(parts),rate,subtype='FLOAT')
save(voice/'narration.timing.json',{'sample_rate':rate,'duration_seconds':position,'render_mode':'measured-paragraph-takes','entries':entries})
save(voice/'line-levels.json',{'targetMedianDbfs':-22,'lines':levels})
save(voice/'narration-receipt.json',{'narrationSha256':locked,'durationSeconds':position,'audioSha256':sha(voice/'narration.wav'),'humanListening':False,'wholeASR':False})
save(P/'production/voice-preflight.json',{'narrationSha256':locked,'paragraphCount':len(derived['scenes']),'voiceReference':manifest['tts']['reference'],'model':manifest['tts']['model'],'gpuStarted':True,'gpuGenerationCompleted':True,'durationSeconds':position,'pending':'ASR of the complete normalized and final encoded audio; human playback remains a review stage.'})
print('Assembled',position,'seconds from',len(parts),'pieces',flush=True)
