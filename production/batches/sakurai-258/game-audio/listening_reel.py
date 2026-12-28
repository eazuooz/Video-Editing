"""Render a local listening proof from real lesson frame functions, without new narration."""
from pathlib import Path
import importlib.util
import subprocess
import sys

import numpy as np
import soundfile as sf
from PIL import ImageDraw

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from inventory import load, save
from check_scenes import check, ROOT
from early import ink, G, WHITE, Y, GRID
from lesson_sound import _native, SPF, RATE
from lesson_video import open_media, validate, sha

# Closing frame holds are editorial reading time. They do not enter a lesson clock.
CASES=[
    ('I01',['02','03'],'같은 차가 더 빨리 달리는 것처럼 느껴지나요?',440,'차의 속도는 그대로, 음악만 60에서 120 BPM으로 바꿨어요.'),
    ('I02',['13','14'],'어느 발걸음이 더 자연스럽게 들리나요?',243,'아홉 걸음의 간격은 같아요. 두 번째는 울림과 크기를 바꿨어요.'),
    ('I03',['04'],'낮은 소리가 약해져도 충돌이 들릴까요?',363,'둘 다 저음을 줄였어요. 두 번째에만 짧은 파열음을 보탰어요.'),
    ('I04',['04'],'언제부터 장작 소리가 또렷해지나요?',1140,'불소리는 그대로 두고 음악만 12 dB 낮췄어요.'),
    ('I05',['03'],'두 발차기 중 어느 쪽이 더 세게 느껴지나요?',302,'같은 영상에 가벼운 소리와 묵직한 소리를 입혔어요.'),
    ('I05',['12'],'두 번째 줄에서 소리 하나가 달라집니다. 어느 칸일까요?',1140,'가운데 한 칸만 나무에서 돌로 바꿨어요.'),
    ('I06',['08','09'],'대답이 묻히는 순간을 찾아보세요.',520,'대답은 같은 시각에 나와요. 질문을 줄이니 신호가 들리죠.'),
    ('I06',['16'],'어느 쪽이 검을 피할 시간을 더 많이 줄까요?',510,'두 번째는 검이 움직이기 전에 신호를 줍니다.')]
HOLD=198


def media(code):
    path,_=check(code,files=True,subtitles=True)
    paths={k:ROOT/v['file'] for k,v in load(path.parent/'source-review.json')['media'].items()}
    spec=importlib.util.spec_from_file_location('audition_'+code,path.parent/'plates.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module,paths


def label(frame,code,text,answer,fraction):
    assert frame.size==(1920,1080) and frame.mode=='RGB'
    pen=ImageDraw.Draw(frame)
    pen.rectangle((0,900,1920,1080),fill=(10,22,26))
    pen.line((85,914,1835,914),fill=GRID,width=4)
    pen.line((85,914,85+round(1750*fraction),914),fill=G,width=4)
    key=ink(code,38,G)
    msg=ink(text,42,Y if answer else WHITE)
    assert msg.width<1540
    frame.paste(key,(86,996-key.height//2),key)
    frame.paste(msg,(240,996-msg.height//2),msg)
    return frame.tobytes()


def main(dest):
    if dest.drive.upper() not in ('D:','E:') or dest.exists():
        raise ValueError(dest)
    dest.mkdir(parents=True)
    inputs={k:media(k) for k in sorted(set(x[0] for x in CASES))}
    waves=[]
    cuts=[]
    frames=0
    for code,scenes,ask,reveal,answer in CASES:
        module,paths=inputs[code]
        for sid in scenes:
            [(key,a,b,x,y)]=module.audio_windows(sid)
            size=round(module.REFERENCE_SECONDS[sid]*60)
            length=round(b*size)
            assert a==0 and length>0
            wave=_native(paths[key],x,y,length,solo=True,
                         preserve_dynamics=sid in getattr(module,'PRESERVE_DYNAMICS',()))
            waves.append(wave)
            cuts.append(dict(code=code,sid=sid,at=frames,count=length,span=size,ask=ask))
            frames+=length
        assert reveal<size and reveal>=length
        cuts[-1].update(reveal=reveal,answer=answer)
        waves.append(np.zeros((HOLD*SPF,2),dtype=np.int16))
        frames+=HOLD
    audio=dest/'solo.wav'
    src=np.concatenate(waves)
    sf.write(audio,src,RATE,subtype='PCM_16')
    video=dest/'audio-01-06.mp4'
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-n','-threads','2','-filter_threads','2',
         '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','pipe:0','-i',str(audio),
         '-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:a','aac','-b:a','224k',
         '-c:v','libx264','-threads:v','4','-preset','veryfast','-crf','16','-g','120',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(video)]
    sent=0
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS) as ff:
        for row in cuts:
            code,sid=row['code'],row['sid']
            mod,paths=inputs[code]
            print(code,sid,sent,flush=True)
            assert row['at']==sent
            with open_media(paths) as grab:
                for k in range(row['count']):
                    image=mod.render(sid,k/row['span'],grab)
                    ff.stdin.write(label(image,code,row['ask'],False,(sent+1)/frames))
                    sent+=1
                if 'reveal' in row:
                    image=mod.render(sid,row['reveal']/row['span'],grab)
                    for k in range(HOLD):
                        ff.stdin.write(label(image,code,row['answer'],True,(sent+1)/frames))
                        sent+=1
        ff.stdin.close()
        assert ff.wait()==0
    assert sent==frames
    validate(video,frames)
    decoded=subprocess.check_output(['ffmpeg','-v','error','-i',str(video),'-map','0:a:0','-f','s16le','-'])
    result=np.frombuffer(decoded,'<i2').reshape(-1,2).astype(float)
    for cut in cuts:
        a=cut['at']*SPF
        b=a+cut['count']*SPF
        x,y=src[a:b].astype(float),result[a:b]
        r=np.mean(x*y)/np.sqrt(np.mean(x*x)*np.mean(y*y))
        assert r>.95,(cut,r)
        cut['aacCorrelation']=round(float(r),6)
    save(dest/'proof.json',dict(kind='examples-only',frames=frames,cuts=cuts,sha256=sha(video)))
    (dest/'index.html').write_bytes(Path(__file__).with_suffix('.html').read_bytes())
    print(video,frames)


if __name__=='__main__':
    main(Path(sys.argv[1]))
