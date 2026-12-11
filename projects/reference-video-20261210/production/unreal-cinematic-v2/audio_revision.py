"""Measure every spoken paragraph; level and compress without changing timing."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, subprocess, hashlib
import numpy as np
import soundfile as sf

W=Path('D:/YamyamProduction/reference-video-20261210/unreal-cinematic-v2')
OLD=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1')
OUT=W/'audio';OUT.mkdir(parents=True,exist_ok=True)
def save(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def ff(args):
    p=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-y','-threads','2','-filter_threads','1',*map(str,args)],capture_output=True,text=True,encoding='utf8',errors='replace')
    if p.returncode:raise RuntimeError(p.stderr[-2400:])
    return p.stderr
def measure(path,start=None,duration=None):
    args=[]
    if start is not None:args+=['-ss',str(start)]
    args+=['-i',path]
    if duration is not None:args+=['-t',str(duration)]
    text=ff([*args,'-vn','-af','loudnorm=I=-18:TP=-1.5:LRA=5:print_format=json','-f','null','NUL'])
    return json.loads(text[text.rfind('{'):text.rfind('}')+1])
def run():
    timing=json.loads((OLD/'voice/narration.timing.json').read_text('utf8'))
    final=OLD/'delivery/shader-journey.captioned.mp4'
    def audit(e):
        sid=e['scene_id'];dur=e['end']-e['start'];p=OLD/'voice/chunks'/(sid+'-scene.wav')
        return {'scene':sid,'start':2+e['start'],'duration':dur,'source':measure(p),'oldEncoded':measure(final,2+e['start'],dur)}
    with ThreadPoolExecutor(max_workers=2) as pool:before=list(pool.map(audit,timing['entries']))
    save(OUT/'before.json',{'paragraphs':before,'encodedLUFSRange':[min(float(x['oldEncoded']['input_i'])for x in before),max(float(x['oldEncoded']['input_i'])for x in before)],'humanListening':False})
    print('BEFORE',[(x['scene'],x['oldEncoded']['input_i'],x['oldEncoded']['input_tp'])for x in before],flush=True)
    parts=[];reports=[];rate=48000
    for row,e in zip(before,timing['entries'],strict=True):
        sid=row['scene'];src=OLD/'voice/chunks'/(sid+'-scene.wav');compressed=OUT/(sid+'.compressed.wav')
        # All sources are float PCM. Preserve headroom before a gentle compressor;
        # original paragraphs can exceed 0dBFS before the old global limiter.
        pregain=-23-float(row['source']['input_i'])
        ff(['-i',src,'-af',f'volume={pregain}dB,acompressor=threshold=0.1:ratio=2.5:attack=12:release=180:knee=4:makeup=1','-ar',rate,'-ac','1','-c:a','pcm_f32le',compressed])
        m=measure(compressed);gain=-18-float(m['input_i'])
        target=OUT/(sid+'.leveled.wav')
        ff(['-i',compressed,'-af',f'volume={gain}dB,aresample=192000,alimiter=limit=0.841395:attack=5:release=90:level=false:latency=true,aresample=48000','-ar',rate,'-ac','1','-c:a','pcm_f32le',target])
        data,sr=sf.read(target,dtype='float32');expected=round(row['duration']*rate)
        assert abs(len(data)-expected)<=2,(sid,len(data),expected)
        data=np.pad(data,(0,max(0,expected-len(data))))[:expected]
        parts.append((round(e['start']*rate),data))
        reports.append({'scene':sid,'preGainDb':pregain,'postGainDb':gain,'after':measure(target),'frames':len(data),'originalTimingPreserved':True})
        print('LEVELED',sid,reports[-1]['after']['input_i'],reports[-1]['after']['input_tp'],flush=True)
    audio=np.zeros(round(timing['duration_seconds']*rate),np.float32)
    for start,data in parts:audio[start:start+len(data)]=data
    sf.write(OUT/'narration.wav',audio,rate,subtype='FLOAT')
    save(OUT/'repair.json',{'paragraphs':reports,'narration':measure(OUT/'narration.wav'),'narrationSha256':hashlib.sha256((OUT/'narration.wav').read_bytes()).hexdigest(),'samples':len(audio),'sampleRate':rate,'paragraphLufsRange':[min(float(x['after']['input_i'])for x in reports),max(float(x['after']['input_i'])for x in reports)],'pitchAndSpeedUnchanged':True,'humanListening':False,'finalAACVerificationPending':True})
    print('AUDIO_REVISION_READY',flush=True)

if __name__=='__main__':run()
