"""New voice over the sound that is left after the Korean voice was taken out, as loud as the Korean voice was.
Goes video by video through all given languages, so finished videos can be uploaded while the rest is still being mixed.
usage: mix.py <lang,lang | levels> [episodes] [bedsDir] [outDir]"""
import json,subprocess,sys,hashlib
from pathlib import Path
import numpy as np, soundfile as sf
O=Path('E:/YamyamProduction/dub-tracks/shorts50'); SR=48000; only=set(sys.argv[2].split(',')) if len(sys.argv)>2 and sys.argv[2] else None
B=Path(sys.argv[3]) if len(sys.argv)>3 else O/'beds'; OUT=Path(sys.argv[4]) if len(sys.argv)>4 else O/'output'
def ff(*a): subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y',*map(str,a)],check=True)
def lufs(p):
    t=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-map','0:a:0','-af','aformat=channel_layouts=stereo,ebur128=peak=true','-f','null','-'],capture_output=True).stderr.decode('utf8','ignore'); s=t[t.rindex('Summary:'):]; return float(s.split('I:')[1].split('LUFS')[0]),float(s.split('Peak:')[1].split('dBFS')[0])
def level(e,i):   # loudness of the video and of the Korean voice in it
    p=B/f'{i}.level.json'
    if p.exists(): return json.loads(p.read_text())
    a,_=sf.read(B/f'{i}.master.wav',dtype='float32'); b,_=sf.read(B/f'{i}.bed.wav',dtype='float32'); n=min(len(a),len(b)); t=O/f'temp/{i}.korean.wav'; sf.write(t,a[:n]-b[:n],SR,subtype='FLOAT')
    r=dict(master=lufs(B/f'{i}.master.wav')[0],korean=lufs(t)[0],bed=lufs(B/f'{i}.bed.wav')[0]); t.unlink(); p.write_text(json.dumps(r)); return r
if sys.argv[1]=='levels':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as x: print(len(list(x.map(lambda f:level(None,f.name[:11]),sorted(B.glob('*.bed.wav'))))),'levels'); sys.exit()
K={}
for l in sys.argv[1].split(','):
    J=json.load(open(O/f'jobs/{l}.json',encoding='utf8')); V,r=sf.read(str(O/f'work/{l}.voice.wav'),dtype='float32'); out=OUT/l; out.mkdir(parents=True,exist_ok=True); rp=OUT/f'mix-{l}.json'; rep=json.loads(rp.read_text()) if rp.exists() else {}; K[l]=(J,V,r,out,rp,rep)
for e in sorted({E['episode'] for k in K.values() for E in k[0]['episodes']}):
    for l,(J,V,r,out,rp,rep) in K.items():
        E=next((E for E in J['episodes'] if E['episode']==e),None)
        if not E: continue
        i=E['id']
        if (only and e not in only) or not (B/f'{i}.bed.wav').exists(): continue
        L=level(e,i); bed,_=sf.read(B/f'{i}.bed.wav',dtype='float32'); n=len(bed); vf=O/f'temp/{l}-{e}.voice.wav'; sf.write(vf,V[int(round(E['offset']*r)):int(round((E['offset']+E['duration'])*r))],r,subtype='FLOAT')
        g=L['korean']-lufs(vf)[0]; raw=O/f'temp/{l}-{e}.mix.wav'
        ff('-i',vf,'-i',B/f'{i}.bed.wav','-filter_complex',f'[0:a]aresample={SR},aformat=channel_layouts=stereo,volume={g}dB,apad=whole_len={n}[v];[v][1:a]amix=inputs=2:normalize=0:duration=longest,atrim=end_sample={n}[o]','-map','[o]','-c:a','pcm_f32le',raw)
        t=L['master']; gain=t-lufs(raw)[0]; ceil=-2.0; f=out/f'{e}-{i}.{l}.mp3'
        for _ in range(3):
            ff('-i',raw,'-af',f'volume={gain:.3f}dB,aresample=192000,alimiter=limit={10**(ceil/20):.6f}:level=false:latency=true,aresample={SR}','-c:a','libmp3lame','-b:a','192k',f); I,P=lufs(f)
            if abs(I-t)<.7 and P<-1: break
            gain+=t-I; ceil-=max(0,P+1.3)
        s=sf.info(str(f)).duration; assert abs(s-n/SR)<.1,(e,s,n/SR); rep[e]=dict(id=i,file=f.name,seconds=round(s,3),video=round(n/SR,3),lufs=I,master=t,korean=L['korean'],bed=L['bed'],peak=P,voiceGainDb=round(g,1),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()); vf.unlink(); raw.unlink()
for l,(J,V,r,out,rp,rep) in K.items():
    rp.write_text(json.dumps(rep,indent=0)); q=list(rep.values()); print(l,len(q),'files; LUFS against the video',[round(a['lufs']-a['master'],1) for a in q],'peak',max((a['peak'] for a in q),default=None))
