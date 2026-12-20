"""Opening timing test. Real-time Unity frames, measured breath edits and quiet channel bed."""
import sys, subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from check_scenes import check
from inventory import load,save
from early import ink,WHITE,Y
from repair import images,sha
from contextlib import ExitStack
import plates
import numpy as np
import soundfile as sf

def main():
    batch=HERE.parents[1]
    check('A01',subtitles=True)
    root=plates.ROOT
    voice=batch/'local/sakurai-we01/4786b0d2a10b89e0/voice/chunks/01-scene.wav'
    assert sha(voice)=='558b20156873f1d3ea412cf92c85d93d157015fa65e850693b74436268aecd65'
    out=Path('D:/YamyamProduction/sakurai-258/we01-pilot/review/intro-v2')
    out.mkdir(parents=True,exist_ok=True)
    music=root/'shared/assets/music/youtube-audio-library/Nimbus-Eveningland.mp3'
    clips={k:root/plates.SOURCE[k]['file'] for k in ['room','sofa','bean']}
    # Source seconds and cumulative lead for the four spoken groups.
    shifts=[(0,2.25,0),(2.25,3.775,1.4),(3.775,6.45,3.15),(6.45,11.52,4.55)]
    samples,sr=sf.read(voice,dtype='float32')
    assert sr==24000 and samples.ndim==1
    frames=996
    mix=np.zeros(frames*sr//60,dtype='float32')
    for x,y,delta in shifts:
        part=samples[round(x*sr):round(y*sr)].copy()
        part[:72]*=np.linspace(0,1,72);part[-72:]*=np.linspace(1,0,72)
        a=round((x+delta)*sr)
        mix[a:a+len(part)]=part
    sf.write(out/'speech.wav',mix,sr)
    pairs=load(HERE/'subtitle-pairs.json')['scenes'][0]['cues']
    timed=[(0,150),(222,346),(404,581),(667,812),(818,988)]
    save(out/'timing.json',dict(shifts=shifts,frames=frames,fps=60,intervals=timed))
    captions=[ink(p['ko'],53, Y if i==4 else WHITE) for i,p in enumerate(pairs)]
    target=out/'WE01-intro.mp4'
    graph=('[1:a]loudnorm=I=-16:LRA=8:TP=-2,aresample=48000,pan=stereo|c0=c0|c1=c0,asetpts=N/SR/TB,asplit[v][side];'
           '[2:a]atrim=duration=16.6,loudnorm=I=-32:LRA=9:TP=-9,aresample=48000,asetpts=N/SR/TB,afade=t=in:d=0.5,afade=t=out:st=15.3:d=1.3[b];'
           '[b][side]sidechaincompress=threshold=0.045:ratio=3:attack=14:release=250[bed];'
           '[v][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.79:level=false:latency=true[mix]')
    cmd=['ffmpeg','-v','error','-y','-threads','1','-filter_threads','1','-filter_complex_threads','1',
         '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','pipe:0',
         '-i',str(out/'speech.wav'),'-i',str(music),'-filter_complex',graph,'-map','0:v','-map','[mix]',
         '-codec:v','libx264','-threads:v','2','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-g','120',
         '-codec:a','aac','-b:a','240k','-ar','48000','-movflags','+faststart',str(target)]
    from PIL import Image
    sheet=Image.new('RGB',(375*3,211*3))
    picks=[71,215,319,440,512,582,727,840,954]
    with ExitStack() as stack:
        readers={k:stack.enter_context(images(p)) for k,p in clips.items()}
        def grab(k,t):return readers[k](t)
        with subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS) as proc:
            for i in range(frames):
                if i<522:frame=plates.opening(i/522*.49,grab)
                elif i<672:frame=plates.opening(.49+(i-522)/150*.16,grab)
                elif i<820:frame=plates.opening(.65+(i-672)/222*.35,grab)
                else:frame=plates.pair(grab,12.5+(i-820)/60,True)
                frame=frame.im
                for j,(a,b) in enumerate(timed):
                    if a<=i<b:
                        glyph=captions[j]
                        frame.paste(glyph,((1920-glyph.width)//2,973-glyph.height//2),glyph)
                proc.stdin.write(frame.tobytes())
                if i in picks:
                    k=picks.index(i);sheet.paste(frame.resize((375,211)),(375*(k%3),211*(k//3)))
            proc.stdin.close()
            if proc.wait()!=0:raise RuntimeError('ffmpeg failed')
    sheet.save(out/'mobile.jpg',quality=94)
    print(target,sha(target))
if __name__=='__main__':main()
