"""Take the Korean voice out of the downloaded Shorts. usage: unmix.py [cpu|cuda]
download/<any name>.mp4 -> beds/<id>.master.wav (sound of the video) and beds/<id>.bed.wav (the same without the voice), 48 kHz.
With cuda the separation itself waits for the shared graphics card turn; reading and writing the sound happens outside that turn.
A file belongs to a Short when its name starts with the video id or map.json names it; the length must agree within 1 s."""
import json,subprocess,sys,shutil,contextlib
from pathlib import Path
O=Path('E:/YamyamProduction/dub-tracks/shorts50'); T=Path('E:/YamyamProduction/tools/demucs'); dev=sys.argv[1] if len(sys.argv)>1 else 'cpu'
S={s['id']:s for s in (json.load(open(f,encoding='utf8')) for f in (O/'src').glob('*.json'))}; M=json.load(open(O/'map.json',encoding='utf8')) if (O/'map.json').exists() else {}
ff=lambda *a:subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y',*map(str,a)],check=True); todo=[]
for f in sorted((O/'download').iterdir()):
    i=M.get(f.name) or next((k for k in S if f.name.startswith(k)),None)
    if not i: print('unknown file',f.name); continue
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)],capture_output=True,text=True).stdout)
    if abs(d-S[i]['duration'])>1.05: print('LENGTH DIFFERS',i,d,S[i]['duration']); continue
    if not (O/f'beds/{i}.bed.wav').exists(): ff('-i',f,'-map','0:a:0','-ac',2,'-ar',48000,'-c:a','pcm_f32le',O/f'beds/{i}.master.wav'); ff('-i',O/f'beds/{i}.master.wav','-ar',44100,O/f'temp/{i}.wav'); todo.append(i)
print(len(todo),'to separate')
if todo:
    turn=contextlib.nullcontext()
    if dev=='cuda': sys.path.insert(0,'D:/Github/VideoEditing/production/batches/dub-tracks-20261226'); from dub_voice import Lease; turn=Lease('dub-tracks',7200)
    with turn: subprocess.run([str(T/'venv/Scripts/python.exe'),'-I','-m','demucs','-n','955717e8','--repo',str(T/'model'),'--two-stems','vocals','--float32','-d',dev,'-o',str(O/'temp/sep'),*[str(O/f'temp/{i}.wav') for i in todo]],check=True)
    for i in todo: ff('-i',O/f'temp/sep/955717e8/{i}/no_vocals.wav','-ar',48000,'-c:a','pcm_f32le',O/f'beds/{i}.bed.wav'); shutil.rmtree(O/f'temp/sep/955717e8/{i}'); (O/f'temp/{i}.wav').unlink()
print(len(list((O/'beds').glob('*.bed.wav'))),'beds ready')
