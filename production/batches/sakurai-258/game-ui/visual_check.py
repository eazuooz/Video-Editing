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


NEXT_CUTS=[
 ('J06', '04', 10, ('창밖이 우주라면 어떨까요?', '같은 말을 쓴 메뉴를 하나 더 놓았습니다.', '색과 테두리, 글자 모양을 비교해 보세요.', '어느 쪽이 더 신나는 게임처럼 보이나요?')),
 ('J06', '07', 12, ('왼쪽 작은 카드 두 장을 보세요.', '빛이 옆으로 넘어갑니다.', '어느 칸이 열렸는지 알 수 있죠.', '제단으로 돌아가면 비슷한 빛이 남아 있어요.')),
 ('J07', '03', 10, ('오른쪽 위 파란 칸을 골랐어요.', '다음 화면도 온통 파랗습니다.', '두 화면을 나란히 두면 더 잘 보여요.', '처음 누른 칸의 색이 남아 있죠.')),
 ('J07', '10', 10, ('어떤 소리를 줄이려던 걸까요?', '이번엔 색을 빼 볼게요.', '구름과 빗소리라는 이름이 남았습니다.', '음악은 그대로 두고 빗소리만 줄였어요.')),
 ('J08', '03', 10, ('버튼 오른쪽 끝을 누릅니다.', '반응이 없네요.', '실제로 눌리는 곳은 빨간 선 안쪽입니다.', '입력 범위를 키우면 같은 자리에서 눌립니다.')),
 ('J08', '08', 12, ('오른쪽 위의 단어 끝이 잘렸어요.', '글자만 줄이면 옆 칸보다 작아집니다.', '두 줄로 놓고 글씨 크기를 되돌렸어요.', '옆 칸을 넓히는 방법도 있습니다.')),
 ('J09', '05', 12, ('위쪽 돌기와 바퀴의 홈을 보세요.', '돌기가 다음 홈으로 넘어갑니다.', '노래도 딱 한 칸 움직입니다.', '한 칸만 되돌리면 다시 빗소리 골목이에요.')),
 ('J09', '06', 12, ('오른쪽 아래를 보세요.', '맨 오른쪽 동료의 체력이 거의 바닥났어요.', '회복 기술은 세 개 중 맨 아래에 있습니다.', '옆에 바로 고를 수 있는 버튼 표시가 있죠.')),
 ('J10', '08', 14, ('두 기사가 함께 뛰어오릅니다.', '오른쪽만 일시정지를 눌렀어요.', '왼쪽은 착지했고 오른쪽은 떠 있습니다.', '남은 동작을 이어서 볼 수 있죠.')),
 ('J10', '09', 12, ('노란 선은 멈췄을 때 발끝의 높이예요.', '여기서부터 이어집니다.', '대사가 있다면 목소리와 자막도 멈춰야겠죠.', '문장 중간에서도 함께 움직이는지 확인하세요.')),
]


LAST_CUTS=[
 ('J11', '07', 10, ('아래 버튼에 점프를 넣었어요.', '이제 두 곳에서 점프할 수 있습니다.', '오른쪽에서 빠진 동작을 찾으셨나요?', '공격을 누를 곳이 사라졌습니다.')),
 ('J11', '08', 16, ('오른쪽을 공격으로 바꿨어요.', '아래로 점프하고 이어서 오른쪽으로 공격합니다.', '원하는 동작이 나오는지 확인하세요.', '여울의 이름으로 이 배치를 저장했어요.')),
 ('J12', '05', 10, ('글자가 나오는 도중입니다.', '지금 줄의 끝까지 먼저 보여 줍니다.', '읽고 손을 뗐다가', '다시 누르면 다음 줄로 넘어가요.')),
 ('J12', '08', 12, ('문을 향해 걸어갑니다.', '모퉁이에서는 위로 움직여요.', '오른쪽 문이 보이시죠?', '캐릭터가 걸어가는 동안에도 안내를 받습니다.')),
 ('J13', '03', 10, ('정비가 무슨 뜻인지 궁금해요.', '그 단어를 가려 보죠.', '무슨 화면이 열릴까요?', '배터리와 도구를 바꿀 수 있는 곳이었어요.')),
 ('J13', '06', 10, ('장비를 바로 만들 수 있을까요?', '필요한 재료 열 개가 없어요.', '가진 돈은 250이고 비용은 450이에요.', '재료와 함께 돈도 200 더 모아야 합니다.')),
 ('J14', '02', 10, ('메뉴의 글자를 가렸습니다.', '게임을 하려면 어느 쪽을 누를까요?', '오른쪽 책은 무엇을 뜻할까요?', '놀기, 소리, 도움말이었습니다.')),
 ('J14', '09', 12, ('일찍 뛰어서 턱에 걸렸어요.', '이번엔 땅에 짧은 표시를 추가했습니다.', '표시 근처에서 뛰면 발판을 넘어요.', '마침내 빨간 보석에 도착했네요.')),
 ('J15', '07', 10, ('두 표시의 차이를 찾아보세요.', '오른쪽 무늬가 움직이기 시작합니다.', '배경을 읽는 위치를 옮기고 있어요.', '숫자와 얼굴은 같은 자리에 있습니다.')),
 ('J15', '08', 12, ('연료 창을 왼쪽으로 옮깁니다.', '표시 뒤로 비행기가 숨었어요.', '겹치는 동안에만 반투명하게 합니다.', '겹치지 않을 때는 원래대로 돌아옵니다.')),
]


def main(dest,group='01-05'):
    cuts={'01-05':CUTS,'06-10':NEXT_CUTS,'11-15':LAST_CUTS}[group]
    render_examples(dest, 'ui', group, cuts)


def render_examples(dest, series, group, cuts):
    dest.mkdir(parents=True,exist_ok=False)
    video=dest/f'{series}-{group}.mp4'
    modules={code:media(code) for code in sorted({r[0] for r in cuts})}
    total=60*sum(x[2] for x in cuts)
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-n','-threads','2','-filter_threads','2',
         '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','pipe:0','-an',
         '-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads:v','4',
         '-preset','veryfast','-crf','16','-g','60','-colorspace','bt709','-color_primaries','bt709',
         '-color_trc','bt709','-movflags','+faststart',str(video)]
    count=0
    records=[]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS) as ff:
        for code,sid,secs,lines in cuts:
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
    save(dest/'proof.json',dict(kind=f'silent-{series}-examples-only',frames=total,cuts=records,sha256=sha(video)))
    print('Decoded',total,video,flush=True)


if __name__=='__main__':main(Path(sys.argv[1]),*sys.argv[2:])
