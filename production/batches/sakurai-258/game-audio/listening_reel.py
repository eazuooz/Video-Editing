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
from lesson_sound import _excerpt, SPF, RATE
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
FOLLOW_UP=[
    ('I07',['01'],'음악이 시작 신호보다 먼저 들린 건 어느 쪽일까요?',648,'첫 버전에는 준비 중에 들리는 전주가 1초 더 있어요.'),
    ('I07',['04'],'팔이 더 빨리 뻗는 듯 느껴졌나요?',703,'두 영상은 같은 속도예요. 뒤쪽 음악만 1.2배로 바꿨어요.'),
    ('I08',['06'],'처음에 어떤 소리가 앞으로 나왔나요?',709,'먼저 낮은 쪽을, 다음에는 높은 쪽을 강조했어요.'),
    ('I08',['10'],'어느 쪽이 물방울과 동시에 들리나요?',809,'처음엔 동시에, 다음에는 한 박의 절반인 0.25초 뒤에 납니다.'),
    ('I09',['04'],'두 번째는 망치 소리를 미리 틀었을까요?',424,'둘 다 닿을 때 소리를 틀었어요. 두 번째가 더 빨리 커져요.'),
    ('I09',['08'],'각각 몇 번 쳤는지 맞혀 보세요.',491,'두 번 다 다섯 번입니다. 두 번째는 잔향이 작아 틈이 생겨요.'),
    ('I09',['11'],'다시 움직일 때 쇳소리가 더 크게 남은 쪽은요?',440,'첫 번째입니다. 두 번 다 같은 자세를 10프레임 더 붙잡았어요.'),
    ('I10',['01'],'같은 주문을 듣고 만든 두 효과음입니다.',348,'‘세게’라는 말에서 한쪽은 무게를, 다른 쪽은 선명함을 떠올렸죠.'),
    ('I10',['12'],'배경이 달라질 때 소리도 바뀌었나요?',352,'같은 소리를 두 번 썼어요. 명중하는 순간도 같아요.')]
FINALE=[
    ('I11',['03'],'장작, 비, 바람은 어떤 순서로 들리나요?',1598,'장작이 갈라지고, 창에 비가 오고, 낮은 바람이 남아요.'),
    ('I11',['05'],'저장 확인음을 키운 건 어느 쪽일까요?',569,'두 번 다 같은 크기예요. 두 번째는 주변 소리만 줄였어요.'),
    ('I12',['01'],'어느 쪽이 여유로운 밤낚시에 어울리나요?',1521,'같은 낚시예요. 여유와 긴장 중 어떤 느낌을 살릴지 골라 보세요.'),
    ('I12',['05'],'코너를 빠져나갈 때 어느 곡이 가장 신나나요?',950,'세 곡의 평균 제곱근 음량을 맞추고 같은 코너를 반복했어요.'),
    ('I13',['05'],'세 소리의 높이는 같을까요?',526,'높이는 같아요. 여덟 칸 중 위에 머문 길이가 한 칸, 두 칸, 네 칸이에요.'),
    ('I13',['11'],'같은 말을 두 번째에는 어떻게 저장했을까요?',668,'작은 계단을 한 번에 한 칸씩 오르내리며 목소리를 따라갔어요.'),
    ('I13',['09'],'동전이 나올 때 낮은 음이 계속 나는 쪽은요?',899,'두 번째예요. 첫 번째에서는 낮은 음이 반 초 동안 쉬었어요.'),
    ('I14',['01','08'],'먼저 소리로 떠올려 보고 장면을 맞춰 보세요.',1304,'망치, 마법 화살, 비 오는 방의 저장 신호 순서예요.'),
    ('I14',['11'],'처음 4초는 무음입니다. 몇 번 저장한 걸까요?',816,'각각 두 번입니다. 화면의 체크 표시와 소리를 함께 비교해 보세요.')]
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


def main(dest,series='01-06'):
    cases={'01-06':CASES,'07-10':FOLLOW_UP,'11-14':FINALE}[series]
    if dest.drive.upper() not in ('D:','E:') or dest.exists():
        raise ValueError(dest)
    dest.mkdir(parents=True)
    inputs={k:media(k) for k in sorted(set(x[0] for x in cases))}
    waves=[]
    cuts=[]
    frames=0
    for code,scenes,ask,reveal,answer in cases:
        module,paths=inputs[code]
        for sid in scenes:
            [(key,a,b,x,y)]=module.audio_windows(sid)
            size=round(module.REFERENCE_SECONDS[sid]*60)
            length=round(b*size)
            assert a==0 and length>0
            wave=_excerpt(module,sid,paths[key],x,y,length,solo=True)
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
    video=dest/f'audio-{series}.mp4'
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
    template='listening_reel.html' if series=='01-06' else 'listening_'+series.replace('-', '_')+'.html'
    (dest/'index.html').write_bytes(Path(__file__).with_name(template).read_bytes())
    print(video,frames)


if __name__=='__main__':
    main(Path(sys.argv[1]),*sys.argv[2:])
