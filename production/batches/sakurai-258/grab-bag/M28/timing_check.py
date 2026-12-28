"""Local timing exercise. No narration, no music. Reuses the real plates and mix decoder."""
from pathlib import Path
import subprocess
import sys

import av
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'game-audio'))
from listening_reel import label, media
from lesson_video import open_media, sha
from lesson_sound import _excerpt, windows
from inventory import save

SHOTS = [
    ('10', 3.5, '하나   ·   첫 소리와 섬광이 같이 오나요?'),
    ('11', 3.5, '둘   ·   이번엔 발사만 1초 늦췄습니다.'),
    ('13', 3.5, '셋   ·   표적에 맞을 때 소리가 나게 해 볼게요.'),
]


def main(dest):
    assert dest.is_absolute() and dest.drive.upper() in ('D:', 'E:')
    module, paths = media('M28')
    frames = 630
    audio = np.zeros((frames*800,2), dtype='<i2')
    cuts = []
    head = 120
    for sid,sec,_ in SHOTS:
        module.REFERENCE_SECONDS[sid] = sec
        end = head + 210
        cuts.append(dict(id=sid,startFrame=head, actionEndFrameExclusive=end, endFrameExclusive=end))
        head = end
    plan = list(windows(module,dict(scenes=cuts,bodyFrames=frames)))
    assert [a-120 for _,_,a,b,x,y in plan] == [45,255,525]
    for sid,key,a,b,x,y in plan:
        audio[(a-120)*800:(b-120)*800] = _excerpt(module,sid,paths[key],x,y,b-a,solo=True)
    dest.mkdir(parents=True,exist_ok=False)
    source=dest/'six-knocks.wav'
    sf.write(source,audio,48000,subtype='PCM_16')
    video = dest/'flash-and-knock.mp4'
    cmd = ['ffmpeg','-nostdin','-n','-v','error','-xerror','-filter_threads','2','-f','rawvideo',
           '-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','pipe:0','-i',str(source),
           '-c:v','libx264','-preset','veryfast','-threads:v','4','-crf','16','-g','60',
           '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709',
           '-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k',
           '-movflags','+faststart',str(video)]
    total = 0
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS) as enc:
        for sid,sec,caption in SHOTS:
            with open_media(paths) as grab:
                for t in range(210):
                    frame = module.render(sid,t/210,grab)
                    total += 1
                    enc.stdin.write(label(frame,'M28',caption,t>=150,total/frames))
        enc.stdin.close()
        assert enc.wait() == 0
    with av.open(str(video)) as v:
        st=v.streams.video[0]
        assert (st.width,st.height,st.average_rate)==(1920,1080,60)
        assert v.streams.audio[0].rate==48000
        count=0
        for frame in v.decode(st):
            assert abs(frame.time-count/60)<.00001
            count+=1
        assert count==frames
    # Locate all six transients again after AAC encoding, to within one frame.
    raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(video),'-vn','-ac','1','-ar','48000','-f','f32le','-'])
    wave=np.frombuffer(raw,dtype='<f4')[:frames*800]
    level=np.abs(wave.reshape(frames,800)).max(axis=1)
    assert level[:74].max()<.01 and level.max()<.8
    edges=[]
    for onset in (75,88,285,298,555,568):
        i=onset-2+int(np.argmax(level[onset-2:onset+4]>.07))
        assert abs(i-onset)<=1,(onset,i)
        edges.append(i)
    print('Decoded',count,'frames. First audible frames',edges)
    save(dest/'proof.json',dict(kind='M28-timing-exercise',frames=count,
         contactFrames=[75,345,555],audibleFrames=edges,sha256=sha(video)))


if __name__=='__main__':
    main(Path(sys.argv[1]))
