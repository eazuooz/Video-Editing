"""The original sound recipe of each video with the new voice in place of the Korean one.
usage: mix.py <lang,lang> [episodes]   (lang "ko" rebuilds the Korean sound into temp/ to prove the recipe)"""
import json,subprocess,sys,hashlib
from pathlib import Path
import numpy as np, soundfile as sf
O=Path('E:/YamyamProduction/dub-tracks/next6'); J=json.load(open(O/'jobs/all.json',encoding='utf8')); B=json.load(open(O/'beds.json')); SR=48000; Y=Path('E:/YamyamProduction')
M='D:/Github/VideoEditing/shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'; ADA='D:/Github/VideoEditing/projects/gpt-ada-game-dev-claims/production/local/edit/music-stem.wav'
only=set(sys.argv[2].split(',')) if len(sys.argv)>2 and sys.argv[2] else None
def lufs(p):
    t=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-map','0:a:0','-af','aformat=channel_layouts=stereo,ebur128=peak=true','-f','null','-'],capture_output=True).stderr.decode('utf8','ignore'); s=t[t.rindex('Summary:'):]; return float(s.split('I:')[1].split('LUFS')[0]),float(s.split('Peak:')[1].split('dBFS')[0])
def ff(*a): subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y',*map(str,a)],check=True)
for l in sys.argv[1].split(','):
    if l!='ko': V,r=sf.read(str(O/f'work/{l}.voice.wav'),dtype='float32')
    out=O/('temp' if l=='ko' else 'output')/l; out.mkdir(parents=True,exist_ok=True); rp=O/f'work/mix-{l}.json'; rep=json.load(open(rp)) if rp.exists() else {}
    for E in J['episodes']:
        e=E['episode']; b=B[e]
        if only and e not in only: continue
        n=round(E['duration']*SR); d=n/SR; vf=O/f'temp/{l}-{e}.voice.wav'
        if l=='ko': vf=b['voice']
        else: x=V[int(round(E['offset']*r)):int(round((E['offset']+E['duration'])*r))]; sf.write(vf,x,r,subtype='FLOAT')
        g=-16-lufs(vf)[0]; raw=O/f'temp/{l}-{e}.mix.wav'
        if e=='ada':
            graph=f'[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,apad=whole_len={n},asplit=2[vo][side];[1:a][side]sidechaincompress=threshold=0.025:ratio=3:attack=35:release=400[bg];[vo][bg]amix=inputs=2:normalize=0:duration=longest,atrim=end_sample={n},alimiter=limit=0.794:level=false:latency=true[out]'
            ff('-i',vf,'-i',ADA,'-filter_complex',graph,'-map','[out]','-c:a','pcm_f32le',raw)
        else:
            fx=Y/(f'shorts-four-mechanics/v1/audio/{e[1:]}-fx.wav' if e!='gem' else 'shorts-gemini-live2d/v1/audio/accents.wav'); ss=['-stream_loop','-1','-ss',(int(e[1:])-1)*19] if e!='gem' else []
            graph=(f'[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,apad=whole_len={n},asplit=2[vo][key];[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=-15.67dB,atrim=end_sample={n},afade=t=in:d=0.18,afade=t=out:st={d-.75}:d=0.75[bg];'
             f'[bg][key]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=280:makeup=1[duck];[vo][duck][2:a]amix=inputs=3:normalize=0,atrim=end_sample={n},alimiter=limit=0.78:level=false:latency=true[mix]')
            ff('-i',vf,*ss,'-i',M,'-i',fx,'-filter_complex',graph,'-map','[mix]','-c:a','pcm_f32le',raw)
        t=b.setdefault('lufs',lufs(b['master'])[0]); gain=t-lufs(raw)[0]; ceil=-2.0; f=out/f'{e}-{E["id"]}.{l}.mp3'
        for _ in range(3):
            ff('-i',raw,'-af',f'volume={gain:.3f}dB,aresample=192000,alimiter=limit={10**(ceil/20):.6f}:level=false:latency=true,aresample=48000','-c:a','libmp3lame','-b:a','160k' if e=='ada' else '192k',f); I,P=lufs(f)
            if abs(I-t)<.7 and P<-1: break
            gain+=t-I; ceil-=max(0,P+1.3)
        s=sf.info(str(f)).duration; assert abs(s-E['duration'])<.1,(e,s,E['duration'])
        rep[e]=dict(id=E['id'],file=f.name,seconds=round(s,3),video=E['duration'],lufs=I,master=t,peak=P,voiceGainDb=round(g,1),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
        if l!='ko': Path(vf).unlink(); raw.unlink()
    rp.write_text(json.dumps(rep,indent=0)); q=list(rep.values()); print(l,len(q),'files; LUFS against the video',[round(a['lufs']-a['master'],1) for a in q],'peak',max(a['peak'] for a in q),'MB',round(max(a['bytes'] for a in q)/1e6,2))
