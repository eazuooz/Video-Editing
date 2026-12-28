"""Render native-speed examples before voice synthesis. Never treat these as full deliveries."""
from pathlib import Path
import sys,subprocess
import av
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from inventory import save,HERE
sys.path.append(str(HERE/'game-audio'))
from listening_reel import media,label
from lesson_video import open_media,sha

# Equal comparison clocks for matching shots, independent of eventual line durations.
CUTS=[
 ('J01','03',10,('회복을 찾아보세요.','막대와 글자 사이가 멀어요.','이제 한 칸 위로 올라갑니다.','같은 장면에 표시를 더해 볼게요.')),
 ('J01','04',10,('같은 커서에 삼각형을 붙였습니다.','글자 옆을 보세요.','회복에서 빠른 탄으로 이동합니다.','이름과 선택을 한곳에서 확인할 수 있어요.')),
 ('J02','05',12,('저장 버튼을 영어와 프랑스어로 썼습니다.','긴 말이 밖으로 튀어나왔죠.','모두 줄이면 영어까지 작아집니다.','이번에는 버튼만 넓혔어요.')),
 ('J02','07',10,('큰 글자를 골랐습니다.','창의 높이가 그대로라 두 번째 줄이 잘리죠.','줄 수에 맞춰 창을 키워 봅니다.','닫기 버튼도 함께 내려갑니다.')),
 ('J03','07',10,('길 위에 가방을 놓았습니다.','어디 있는지 찾으셨나요?','배경색을 누르고 물건을 밝게 띄웠어요.','오른쪽 벽 아래, 같은 위치입니다.')),
 ('J03','32',12,('같은 화살을 나란히 놓았어요.','오른쪽은 모든 그림을 보여 줍니다.','왼쪽은 여섯 장마다 한 번씩 보여 줍니다.','화살촉이 지나간 점 사이의 간격을 비교하세요.')),
 ('J04','08',14,('두 문이 열리는 순간을 보세요.','오른쪽 캐릭터가 먼저 움직입니다.','왼쪽만 입력을 잠가 뒀어요. 다시 볼게요.','다음 행동까지가 기다리는 시간입니다.')),
 ('J05','10',10,('로봇의 눈과 자세는 그대로입니다.','말풍선과 기호를 바꿨습니다.','오른쪽은 글자도 굵어져요.','어느 쪽이 더 화난 것처럼 보이나요?')),
 ('J05','06',10,('바닥을 조심해!','영어에선 강조할 단어가 뒤로 갑니다.','첫 두 자를 기억했다가 칠해 봤습니다.','이러면 엉뚱한 곳에 색이 들어가죠.')),
 ('J05','07',10,('강조하는 구간을 표시했습니다.','표시 사이의 단어를 보세요.','번역할 때 표시도 같이 옮기면','같은 뜻의 단어에 강조가 따라갑니다.')),
]


def main(dest):
    dest.mkdir(parents=True,exist_ok=False)
    video=dest/'ui-01-05.mp4'
    modules={code:media(code) for code in sorted({r[0] for r in CUTS})}
    total=60*sum(x[2] for x in CUTS)
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-n','-threads','2','-filter_threads','2',
         '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','pipe:0','-an',
         '-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads:v','4',
         '-preset','veryfast','-crf','16','-g','60','-colorspace','bt709','-color_primaries','bt709',
         '-color_trc','bt709','-movflags','+faststart',str(video)]
    count=0
    records=[]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS) as ff:
        for code,sid,secs,lines in CUTS:
            mod,paths=modules[code]
            frames=secs*60
            print(code,sid,count,flush=True)
            mod.REFERENCE_SECONDS[sid]=secs
            mod.CUE_FRAMES[sid]=[i*frames//4 for i in range(4)]
            records.append(dict(code=code,sid=sid,at=count,frames=frames,title=mod.TITLES[int(sid)-1]))
            with open_media(paths) as grab:
                for t in range(frames):
                    im=mod.render(sid,t/frames,grab)
                    k=t*4//frames
                    ff.stdin.write(label(im,code,lines[k],k==3,(count+1)/total))
                    count+=1
        ff.stdin.close()
        assert ff.wait()==0
    assert count==total
    with av.open(str(video)) as v:
        stream=v.streams.video[0]
        assert stream.average_rate==60 and (stream.width,stream.height)==(1920,1080)
        assert not v.streams.audio
        for j,fr in enumerate(v.decode(stream)):
            assert abs(j/60-fr.time)<.0001
        assert j+1==count
    save(dest/'proof.json',dict(kind='silent-ui-examples-only',frames=total,cuts=records,sha256=sha(video)))
    print('Decoded',total,video,flush=True)


if __name__=='__main__':main(Path(sys.argv[1]))
