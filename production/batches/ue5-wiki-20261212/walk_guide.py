"""The current narration, not the archived first-pass text, in learning order."""
from walk_cut import *
from html import escape as e
PATHS={
'5.4':('캐릭터 프리뷰를 열고 멈춘 자세에서 출발합니다.','속도를 바꿀 때 걷기와 대기가 오가면 성공입니다. 손으로 바꾼 값을 이제 이벤트로 바꿔 봅니다.'),
'6.1':('기본 레벨을 MyMap4로 저장하고 공과 카메라를 놓습니다.','Play를 다시 누를 때만 문구가 뜨면 맞습니다. BeginPlay 아래의 Tick을 다음 편에서 쓸 거예요.'),
'6.2':('방금 저장한 MyMap4와 같은 레벨 블루프린트를 엽니다.','공을 옮길 때와 카메라를 옮길 때 바닥 타일이 어떻게 달라지는지 확인하고 입력 연결을 남겨 둡니다.'),
'6.3':('같은 카메라와 방향키 설정에 위젯을 붙입니다.','바닥이 움직여도 글자가 화면에 남으면 성공입니다. 글자에 넣을 내용을 다음 편에서 숫자로 바꿉니다.'),
'6.4':('MyMap4의 공이 지나갈 곳에 트리거를 놓고 앞서 만든 위젯에 횟수를 보냅니다.','구역 안에서 계속 움직여도 한 번만 세고, 나갔다가 돌아올 때 한 번 더 세는지 확인합니다.'),
'7.1':('여기서 프로젝트가 바뀝니다. 삼인칭 템플릿을 열고 My3rdPerson에 캐릭터가 나타나는 지점을 확인합니다.','출발지에서 길이 보이는지 확인하고 물체가 떨어질 자리를 남겨 둡니다.'),
'7.2':('그 길 앞에 구를 놓고 물리 시뮬레이션을 켭니다.','구가 바닥에 떨어진 뒤 캐릭터를 따라오면 충돌 이벤트를 준비합니다.'),
'7.3':('구가 부딪힐 때와 원뿔을 통과할 때를 따로 처리합니다.','사라진 물체가 길을 막지 않는지 확인합니다. 두 구의 동일한 처리를 다음 편에서 함수로 묶습니다.'),
'7.4':('앞에서 연결한 획득 이벤트를 정리하고 시간과 개수를 같은 위젯에 표시합니다.','마지막 아이템을 얻는 순간에만 결과가 바뀌는지 확인합니다. 원뿔을 하나 더 놓고 목표도 하나 늘려 보세요.'),
'2.3':('독립 실습입니다. 에셋을 레벨에 놓고 의자 둘이 서로 마주 보게 돌립니다.','저장한 레벨과 다른 PC에 보낼 패키지 폴더를 구별합니다. 실행 파일 구성은 도해로 설명합니다.')}
def build():
    assert set(PATHS)==set(ALL)
    book=catalog()
    out=REVIEW/'course-preflight'
    html=['''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>얌얌코딩 · @@BOOK@@</title><style>
*{box-sizing:border-box}body{background:#f7f7f2;color:#102e2b;font:17px/1.7 Pretendard,"Malgun Gothic",sans-serif;max-width:850px;margin:24px auto;padding:0 5%;word-break:keep-all;overflow-wrap:anywhere}
a{color:#075c51;text-underline-offset:4px}nav{position:sticky;top:0;display:flex;gap:8px 18px;flex-wrap:wrap;background:#f7f7f2;padding:10px 0;border-bottom:1px solid #a4b5ad;z-index:1}h1,h2{letter-spacing:-.04em;line-height:1.35}h1{font-size:clamp(28px,5vw,42px)}h2{font-size:25px;margin:8px 0 14px}h3{font-size:16px;color:#1a6556}section{scroll-margin-top:120px;padding:28px 0;border-bottom:1px solid #a4b5ad}p{margin:7px 0 14px}summary{cursor:pointer;font-weight:bold}details{background:white;margin-top:16px;padding:14px 20px}article{border-top:1px solid #dfebe4;margin-top:12px}small{font-size:15px;color:#47655b}b{color:#146958}details details{padding:0;font-size:15px;font-weight:400}details details summary{font-weight:400;color:#526763}
</style><a href="../../course.html">← 검수실</a><h1>@@BOOK@@</h1>
<p>한 단계가 끝나면 화면에서 무엇이 달라졌는지 확인한 뒤 다음 조작을 따라 해 보세요. 6장은 공과 카메라가 있는 레벨을 이어 쓰고, 7장은 삼인칭 프로젝트에서 시작합니다.</p>
<a href="https://www.youtube.com/watch?v=W1s_Om_5FU4&amp;t=256s">5.3 캐릭터와 애니메이션</a>　<a href="walk-61.mp4">6.1 노드 연결 미리보기</a><nav>''']
    html[0]=html[0].replace('@@BOOK@@',e(book['bookTitle']))
    html.extend(f'<a href="#lab-{k}">{k}</a>' for k in book['sections'])
    html.append('</nav>')
    for k in book['sections']:
        start,end=PATHS[k]
        obj=current(k);scenes=obj['scenes']
        title=obj['title']
        assert (out/(k+'-walk.jpg')).exists()
        html.append(f'<section id="lab-{k}"><small>{e(obj["chapter"])}</small><h2>{e(title)}</h2><p>{e(start)}</p><p><b>확인할 점　</b>{e(end)}</p><a href="{k}-walk.jpg">장면 모음</a>　<a href="../../course.html#{k}">검수실에서 진행 상태 보기</a><details><summary>실습 대본　{len(scenes)}장면</summary>')
        for n,s in enumerate(scenes,1):
            html.append(f'<article><h3>{n:02}　{e(s["label"])}</h3><p>{e(s["ko"])}</p><details><summary>영어 자막</summary>{e(s["en"])}</details></article>')
        html.append('</details></section>')
    save(out/'guide.html',''.join(html)+'</html>')
if __name__=='__main__':rootcheck();build()
