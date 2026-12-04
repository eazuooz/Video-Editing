"""Recover unchanged approved PCM from the immutable previous full narration."""
from pathlib import Path
import json,hashlib
import soundfile as sf
P=Path(__file__).resolve().parents[1];L=P/'production/local';A=L/'revisions/before-critical-v3';O=L/'narration/approved-normalized';O.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
timing=read(A/'narration/indie-publishing-trap.timing.json');entries=[e for e in timing['entries'] if e['scene_id']=='25'];e=entries[1]
current=next(s for s in read(P/'script/narration.spoken-ko.json')['scenes'] if s['id']=='25')['lines'][1]
assert e['text']==current
source=A/'narration/indie-publishing-trap.wav';info=sf.info(source)
start,end=round(e['start']*info.samplerate),round(e['end']*info.samplerate)
pcm,sr=sf.read(source,start=start,stop=end,dtype='float32');target=O/'25-02.wav'
assert not target.exists(),'Restoration already recorded'
sf.write(target,pcm,sr,subtype='FLOAT')
record={'paragraph':'25-02','text':current,'file':target.relative_to(P).as_posix(),'source':source.relative_to(P).as_posix(),'sourceStartSample':start,'sourceEndSample':end,'sampleRate':sr,'pcmSha256':hashlib.sha256(pcm.tobytes()).hexdigest(),'alreadyEqualizedAndEdgeFaded':True,'reason':'Restore approved unchanged speech after generic tail heuristic selected the existing raw take.'}
(O/'25-02.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Preserved prior normalized paragraph exactly:',len(pcm)/sr,'seconds',flush=True)
