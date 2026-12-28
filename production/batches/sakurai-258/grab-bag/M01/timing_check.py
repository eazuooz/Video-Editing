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
    ('01', 8, ('점프 신호를 보세요.', '어느 쪽이 나중에 뜰까요?', '같은 동작을 나란히 놓았습니다.', '오른쪽만 6프레임 늦췄습니다.')),
    ('17', 8, ('첫 발이 떨어지는 순간입니다.', '초당 60장으로 볼게요.', '여섯 장이면 0.1초입니다.', '다음 장면은 소리를 켜 주세요.')),
    ('12', 8, ('막대와 소리가 동시에 닿나요?', '두 번째도 들어 보세요.', '이번엔 소리가 0.25초 늦습니다.', '소리만 늦을 때는 스피커도 비교해 보세요.')),
]


def main(dest):
    assert dest.is_absolute() and dest.drive.upper() in ('D:', 'E:')
    module, paths = media('M01')
    time = np.array([module.moments(t, 1) for t in range(126)])
    for event in (91, 125, 160):
        assert np.argmax(time >= event, axis=0).tolist() == [event-61, event-55]

    frames = sum(sec*60 for _,sec,_ in SHOTS)
    audio = np.zeros((frames*800,2), dtype='<i2')
    cuts = []
    head = 120
    for sid,sec,_ in SHOTS:
        module.REFERENCE_SECONDS[sid] = sec
        module.CUE_FRAMES[sid] = [i*sec*15 for i in range(4)]
        end = head + sec*60
        cuts.append(dict(id=sid,startFrame=head, actionEndFrameExclusive=end, endFrameExclusive=end))
        head = end
    plan = list(windows(module,dict(scenes=cuts,bodyFrames=frames)))
    assert [a-120 for _,_,a,b,x,y in plan] == [960,1071]
    for sid,key,a,b,x,y in plan:
        audio[(a-120)*800:(b-120)*800] = _excerpt(module,sid,paths[key],x,y,b-a,solo=True)
    dest.mkdir(parents=True,exist_ok=False)
    source=dest/'two-knocks.wav'
    sf.write(source,audio,48000,subtype='PCM_16')
    video = dest/'jump-and-knock.mp4'
    cmd = ['ffmpeg','-nostdin','-n','-v','error','-xerror','-filter_threads','2','-f','rawvideo',
           '-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','pipe:0','-i',str(source),
           '-c:v','libx264','-preset','veryfast','-threads:v','4','-crf','16','-g','60',
           '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709',
           '-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k',
           '-movflags','+faststart',str(video)]
    total = 0
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS) as enc:
        for sid,sec,lines in SHOTS:
            with open_media(paths) as grab:
                for t in range(sec*60):
                    frame = module.render(sid,t/(sec*60),grab)
                    k=t//(sec*15)
                    total += 1
                    enc.stdin.write(label(frame,'M01',lines[k],k==3,total/frames))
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
    # Locate all four transients again after AAC encoding, to within one frame.
    raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(video),'-vn','-ac','1','-ar','48000','-f','f32le','-'])
    wave=np.frombuffer(raw,dtype='<f4')[:frames*800]
    level=np.abs(wave.reshape(frames,800)).max(axis=1)
    assert level[:989].max()<.01 and level.max()<.8
    edges=[]
    for onset in (990,1003,1101,1114):
        i=onset-2+int(np.argmax(level[onset-2:onset+4]>.07))
        assert abs(i-onset)<=1,(onset,i)
        edges.append(i)
    print('Decoded',count,'frames. First audible frames',edges)
    save(dest/'proof.json',dict(kind='M01-timing-exercise',frames=count,
         contactFrames=[990,1003,1086,1099],audibleFrames=edges,sha256=sha(video)))


if __name__=='__main__':
    main(Path(sys.argv[1]))
