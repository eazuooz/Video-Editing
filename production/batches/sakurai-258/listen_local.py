"""Private listening check. Use 9367 so the 9357 production review can stay live."""
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit
from review_local import BASE, Review
from inventory import load,HERE
import json,sys
from hashlib import sha256

GROUPS = {'01-06':'1~6편 · 박자와 타격', '07-10':'7~10편 · 음악과 동작', '11-14':'11~14편 · 공간과 단서'}


def checked_pages():
    pages, movies = {}, {}
    for key in GROUPS:
        folder = BASE/'review'/f'audio-{key}-v1'
        movie = folder/f'audio-{key}.mp4'
        proof = load(folder/'proof.json')
        with movie.open('rb') as f:
            digest = sha256()
            for block in iter(lambda:f.read(1048576), b''):
                digest.update(block)
        if proof['kind']!='examples-only' or proof['sha256']!=digest.hexdigest():
            raise ValueError(f'Check this listening reel again: {key}')
        movies['/'+movie.name] = movie
        page = (folder/'index.html').read_text('utf8')
        links = ''.join(f'<a href="/{k}"'+(' aria-current="page"' if key==k else '')+f'>{name}</a>'
                        for k,name in GROUPS.items())
        switch = f'<div class="sets" role="navigation" aria-label="오디오 비교 영상">{links}</div>'
        css = """.sets{display:flex;flex-wrap:wrap;gap:6px 18px;margin:15px 0 0;border-bottom:1px solid #33433e}
.sets a{color:#bbccc4;text-decoration:none;padding:5px 0 8px}
.sets a[aria-current]{border-bottom:3px solid #f1d284;color:#f1d284}
.sets a:hover{text-decoration:underline}"""
        pages['/'+key] = page.replace('</header>','</header>'+switch,1).replace('</style>',css+'</style>',1).encode()
    pages['/'] = pages['/01-06']
    return pages,movies


class Listen(Review):
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        key = urlsplit(self.path).path
        if key in movies:
            return self.send_media(movies[key])
        if key not in pages:
            return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(pages[key])))
        self.end_headers()
        if self.command=='GET':
            self.wfile.write(pages[key])


UI_GROUPS = {
    '11-15':('11~15',
        '기사와 길 안내, 로봇 및 비행 시연은 얌얌코딩 유니티 촬영에 설정과 표시 예시를 더했습니다. '
        '<a href="https://www.youtube.com/watch?v=MGf0VEuAju8">슬라임 랜처 2 · Marie Moonflower / Monomi Park LLC (CC BY)</a> · 원음 제외, 장비 화면 확대.',
        ["점프는 두 곳, 공격은 어디에?","배치를 바꾼 뒤 시험하기","한 번 눌렀을 때의 차이","이동하는 동안 길 안내","이름을 가린 도움말","슬라임 랜처 2의 장비 비용","그림만으로 맞히기","글자 없이 첫 연습까지","숫자는 그대로, 무늬만 이동","연료 표시가 비행기를 가리면"]),
    '01-05':('1~5',
        '얌얌코딩의 유니티 선택 메뉴·화살·문·로봇과 언리얼 야간 골목에 설명용 표시를 더했습니다. 글자와 번역은 자체 예시입니다.',
        ['막대와 글자 사이','글자 옆에 표시하면','네 글자와 열한 글자','큰 글씨와 창 높이','골목에서 가방 찾기',
         '화살이 지나간 자리','문이 열린 뒤의 기다림','표정과 말풍선','잘못 강조한 글자','강조할 단어 옮기기']),
    '06-10':('6~10',
        '유니티 기사와 메뉴는 얌얌코딩 시연입니다. 실황은 원음을 빼고 화면을 확대하거나 설명을 더했습니다. '
        '<a href="https://www.youtube.com/watch?v=NQtB2pZb1l4">하데스 II · ScatterGamez / Supergiant Games (CC BY)</a> · '
        '<a href="https://www.youtube.com/watch?v=oX3RHKcbCnE">대난투 · SpectreBull / LongplayArchive / Nintendo</a> · '
        '<a href="https://www.youtube.com/watch?v=lfrg85f6TyI">33 원정대 · Zutch Korr / Sandfall Interactive (CC BY)</a>',
        ["메뉴의 첫인상","하데스 II의 카드","대난투의 파란 메뉴","흑백으로도 구분될까?","눌러도 반응이 없는 이유","번역한 글자가 잘린다면","손끝으로 한 칸만 돌리기","33 원정대의 기술 선택","한쪽만 멈춘 점프","다시 재생하는 순간"]),
}


TECH_GROUPS = {
    '05-09':('5~9',
        '로봇, 기사와 시점 비교는 얌얌코딩 유니티 시연입니다. 이동 방향과 파일 합치기는 원리도입니다. '
        '<a href="https://www.youtube.com/watch?v=663UvTXbzbM">대난투 얼티밋 · LongplayArchive · Nintendo / HAL Laboratory 외</a> · 원음 제외, 발췌 및 정지.',
        ['속도와 이동 거리는 달라요','손을 뗀 뒤 얼마나 밀릴까?','램프와 풀의 색',
         '두 번째 공격이 빗나간다면','대난투에서 착지한 곳','두 사람이 고친 부분 찾기',
         '민트색이 사라진 이유','손과 몸 사이의 거리','방패 뒤에 숨은 손목','회전할 때 망토가 가리는 곳']),
    '01-04':('1~4',
        '얌얌코딩 유니티 직접 촬영. 파일 이름과 타격 계산, 감속 거리와 연습장 티켓은 설명용 예시입니다.',
        ['엉뚱한 동작이 열렸어요','두 가지 이름순 정렬','미리 보기를 끄고 찾기',
         '표를 바꿨는데 그대로예요','공격력 2가 만든 차이','걷기와 돌진의 갈림길','같은 출발, 다른 정지 거리',
         '재현 절차 남기기','작은 네모의 위치 확인','수정 후 다시 시험하기']),
}


MARKETING_GROUPS = {
    '05-09':('5~9',
        '그림을 오래 붙잡는 시간과 플레이에서 보여 줄 순간을 비교합니다. '
        '<a href="http://127.0.0.1:9357/queue#L05">통합 작업표</a> · '
        '<a href="http://127.0.0.1:9372/">프로그래밍</a> · '
        '<a href="http://127.0.0.1:9370/">UI 시연</a>'
        '<br>기사 시연 · Kay Lousberg / KayKit · 직접 유니티 촬영. 발췌·가감속·정지·자막, 게임 원음 제외. '
        '<a href="https://www.youtube.com/watch?v=URBom7N3t6I">셀레스트 · UltraPita (CC BY)</a> · '
        '<a href="https://www.youtube.com/watch?v=MGf0VEuAju8">슬라임 랜처 2 · Marie Moonflower / Monomi Park (CC BY)</a> · '
        '<a href="https://www.youtube.com/watch?v=p42eilV3Cyk">스트리트 파이터 6 · Capcom France / ©CAPCOM (CC BY)</a> · '
        '<a href="https://www.youtube.com/watch?v=5YfjnU40JWg">ARMS · LongplayArchive / Nintendo</a> · '
        '<a href="https://www.youtube.com/watch?v=lhKsShEradU">별의 커비 · Gameplay For Editors / BradentesGameRoom (CC BY)</a> · '
        '<a href="https://www.youtube.com/watch?v=RHJqAJE_lWs">표적 맞히기 · LongplayArchive / Nintendo</a>',
        ['투구 속 눈을 14프레임과 73프레임','망토에서 검으로','다리가 무너지는 쪽',
         '네 마리가 있던 첫 칸','장기에프가 잡기 직전','상대가 반격하기까지',
         '어린이와 초보자','커비가 기둥을 넘는 법','발판이 잘린 사진','평일 다섯 편과 여섯 언어']),
    '01-04':('1~4',
        '낚시, 문과 점프는 얌얌코딩 유니티 시연입니다. 상점 문구와 체험판 안내는 가상 예시입니다. '
        '<a href="http://127.0.0.1:9372/">프로그래밍 시연</a> · '
        '<a href="http://127.0.0.1:9370/">UI 시연</a> · '
        '<a href="http://127.0.0.1:9367/">오디오 비교</a>'
        '<br>발췌, 정지 및 해설 · 원음 제외. '
        '<a href="https://www.youtube.com/watch?v=i1V8GVqfvEg">거위 · House House / LongplayArchive</a> · '
        '<a href="https://www.youtube.com/watch?v=O4-7-bJWUsc">잉클링 · Nintendo</a> · '
        '<a href="https://www.youtube.com/watch?v=663UvTXbzbM">대전 · Nintendo 외 / LongplayArchive</a>',
        ['두 문장 중 골라 보기','1점, 3점, 0점','상점 그림을 작게 줄이면',
         '열쇠를 가져가기 직전','산책과 장난의 차이','사라지는 자물쇠',
         '첫 방에서 체험 끝내기','뛰는 지점이 다른 두 번의 점프','잉클링 동작 다시 찾기','피해율에서 규칙 찾기']),
}

GRAB_GROUPS = {
    '26-31':('26~31',
        '<a href="/flash-and-knock.mp4">28편 섬광과 노크 3번 비교 · 소리 켜기</a> · '
        '<a href="/21-25">21~25편</a> · <a href="http://127.0.0.1:9357/queue#M26">본편 제작 현황</a>'
        '<br>마지막 점프는 원리를 설명하는 자체 예시입니다. '
        '<a href="https://www.nintendo.com/jp/famicom/software/zelda1/index.html">젤다의 전설</a> · '
        '<a href="https://www.nintendo.com/jp/famicom/software/fmc-met/index.html">메트로이드</a> · '
        '<a href="https://www.youtube.com/watch?v=HGmyQS09VGQ">슈퍼 마리오브라더스 · Gameplay Project / Nintendo · CC BY</a>. '
        '정지, 발췌, 감속 및 해설. 원음 제외.',
        ['동굴과 갈림길','점프 높이와 새 길','선반 뒤의 선들','스위치 영상선 하나','첫 소리와 섬광','문턱을 지나는 순간',
         '승자가 바뀐 이유','버섯을 먹은 순간','두 번에 나눠 그리기','빗살처럼 보이는 공','세 칸에서 다섯 칸','기본값이 들어간 자리']),
    '21-25':('21~25',
        '<a href="/16-20">16~20편으로 돌아가기</a> · '
        '<a href="http://127.0.0.1:9357/queue#M21">본편 제작 현황</a> · '
        '<a href="/jump-and-knock.mp4">점프와 노크 실험</a>'
        '<br>달빛 배달·점프·도트는 자체 유니티 시연입니다. 선물 추첨의 이름과 시간은 예시입니다. '
        '<a href="https://www.youtube.com/watch?v=kjSH8R2fk2c">야생의 숨결 · Archive 64 / NintendoBlackCrisis · Nintendo</a> '
        '등반 구간 일부를 발췌해 속도를 조절하고 정지·표시했습니다. 원음 제외.',
        ['여덟 자리','한 칸을 빼면','점프 한 번','세 장으로 설명하기','불빛의 첫 줄','흰빛 한 칸','한 대와 세 명','0초에 가까운 사람','눈 덮인 턱','첫 시선과 힌트']),
    '16-20':('16~20',
        '<a href="/11-15">11~15편으로 돌아가기</a> · '
        '<a href="http://127.0.0.1:9357/queue#M16">본편 제작 현황</a> · '
        '<a href="/jump-and-knock.mp4">점프와 노크 실험</a>'
        '<br>오락실과 밀려나는 거리는 자체 유니티 시연입니다. 앞판은 설명용 그림입니다. '
        '실황은 짧게 발췌하고 일부 정지·확대·속도 변경, 원음 제외. '
        '<a href="https://www.youtube.com/watch?v=kfiiYm3iuKY">모여봐요 동물의 숲 · LongplayArchive / Nintendo</a> · '
        '<a href="https://www.youtube.com/watch?v=lt1Lal2gh_E">테트리스 · TDC Lost / Tetris Holding · CC BY</a> · '
        '<a href="https://www.nintendo.co.jp/3ds/akdj/mii/">고쇼가와라 축제 기록 · Nintendo</a>',
        ['낚시찌와 객석','메들리 한 줄','마지막 동전','복습과 탐험','시작 피해량','발판을 늘리면','막대가 닿은 뒤','고정 지연 시간','거리의 게임 축제','새 게임기와 옛 앞판']),
    '11-15':('11~15',
        '<a href="/06-10">6~10편으로 돌아가기</a> · '
        '<a href="http://127.0.0.1:9357/queue#M11">본편 제작 현황</a> · '
        '<a href="http://127.0.0.1:9374/">마케팅 시연</a>'
        '<br>정원은 언리얼, 비행기와 로봇은 유니티 시연입니다. 로봇 팀과 비용은 가정한 예입니다. '
        '게임 자료 일부 발췌·정지·크기와 속도 조정·해설, 원음 제외. '
        '<a href="https://www.nintendo.com/jp/famicom/software/hvc-ma/index.html">마리오브라더스 · Nintendo</a> · '
        '<a href="https://www.youtube.com/watch?v=HGmyQS09VGQ">슈퍼 마리오브라더스 · Gameplay Project / Nintendo · CC BY</a> · '
        '<a href="https://www.youtube.com/watch?v=lhKsShEradU">별의 커비 · Gameplay For Editors / BradentesGameRoom · Nintendo / HAL · CC BY</a>',
        ['글자 크기와 몸의 거리','화면에 들어온 반사광','출시할 효과 고르기','게임을 싣고 간 기차','점프할 때 먼저 보는 곳',
         '세 친구의 게임 팩','첫 기둥 앞에서','절벽 위치 바꾸기','로봇의 눈과 빛','지금부터 더 들 돈']),
    '06-10':('6~10',
        '<a href="/01-05">1~5편으로 돌아가기</a> · '
        '<a href="http://127.0.0.1:9357/queue#M06">본편 제작 현황</a> · '
        '<a href="http://127.0.0.1:9374/">마케팅 시연</a>'
        '<br>게임 화면 일부 발췌·정지·확대·명도 비교, 게임 원음 제외. 유니티 방은 얌얌코딩 제작. '
        '<a href="https://www.youtube.com/watch?v=HGmyQS09VGQ">슈퍼 마리오브라더스 · Gameplay Project / Nintendo · CC BY</a> · '
        '<a href="https://www.youtube.com/watch?v=_wH_-1saHnw">오디세이 · Fox - No Copyright Gameplay / Nintendo · CC BY</a> · '
        '<a href="https://www.youtube.com/watch?v=oX3RHKcbCnE">용사 · SpectreBull / LongplayArchive / Nintendo</a> · '
        '<a href="https://www.youtube.com/watch?v=kjSH8R2fk2c">젤다의 전설 · Archive 64 / NintendoBlackCrisis / Nintendo</a> · '
        '<a href="https://www.youtube.com/watch?v=663UvTXbzbM">대전 · LongplayArchive / Nintendo</a> · '
        '<a href="https://www.youtube.com/watch?v=lt1Lal2gh_E">테트리스 · TDC Lost / Tetris Holding · CC BY</a> · '
        '<a href="https://www.youtube.com/watch?v=_kgYAk0B6Ok">뿌요뿌요 피버 · LongplayArchive / SEGA</a>',
        ['숨겨진 버섯 찾기','버섯과 파워문의 차이','난이도와 점수가 함께 바뀌면',
         '출시 직전에 취소되면','보물 상자를 열기 전에','패키지와 다운로드 가격',
         '집에서 일할 자리','같은 순간을 다르게 본다면','네 줄이 사라지는 순간','상대 판에 뜨는 예고']),
    '01-05':('1~5',
        '<a href="/jump-and-knock.mp4#t=16">1편 소리 켜고 노크 비교하기</a> · '
        '<a href="http://127.0.0.1:9374/">마케팅 시연</a> · '
        '<a href="http://127.0.0.1:9372/">프로그래밍 시연</a>'
        '<br>얌얌코딩 유니티 시연과 게임 화면 발췌·확대·해설. 게임 원음 제외. '
        '<a href="https://www.youtube.com/watch?v=kfiiYm3iuKY">동물의 숲 · LongplayArchive / Nintendo</a> · '
        '<a href="https://www.youtube.com/watch?v=xGMXMs1rVns">엘든 링 · Royalty Free Game Clips / Bandai Namco Entertainment · FromSoftware</a> · '
        '<a href="https://www.youtube.com/watch?v=TJ-G3SPMDuU">포르자 호라이즌 5 · C Δ I O / Microsoft · Playground Games · CC BY</a> · '
        '<a href="https://www.youtube.com/watch?v=PPJQfYBL_nM">링 피트 · Marc Ruef / Nintendo · CC BY 4.0</a> · '
        '<a href="https://www.youtube.com/watch?v=pCsbEAwCrTc">데드 셀 · Marrevca / Motion Twin · CC BY</a>',
        ['불빛에 맞춰 뛰면','여섯 프레임의 차이','물고기가 찌에 다가올 때',
         '내 체력과 적 체력','옆 차와 나란히 달릴 때','방망이가 닿는 순간',
         '같은 가격에 두 시간과 서른 시간','능력치가 1에서 2로','방 안에서 삼색이 찾기','등이 올라오는 순간']),
}

VISUAL_SERIES = {
    'grab-bag':(GRAB_GROUPS,'게임 잡학','게임 잡학'),
    'ui':(UI_GROUPS,'게임 UI','UI'),
    'tech':(TECH_GROUPS,'프로그래밍과 기술','프로그래밍'),
    'marketing':(MARKETING_GROUPS,'게임 마케팅','마케팅'),
}


def ui_check(group='01-05', series='ui'):
    groups,title,short=VISUAL_SERIES[series]
    dest=BASE/'review'/f'{series}-{group}-v1'
    proof=load(dest/'proof.json')
    movie=dest/f'{series}-{group}.mp4'
    if proof['kind']!=f'silent-{series}-examples-only' or proof['sha256']!=sha256(movie.read_bytes()).hexdigest():
        raise ValueError('Check UI examples before serving')
    page=(HERE/'game-ui'/'visual_check.html').read_text('utf8')
    cuts=proof['cuts']
    at=0
    for cut in cuts:
        if cut['at']!=at or at%60 or cut['frames']<=0:
            raise ValueError('Check segment timings')
        at+=cut['frames']
    name,details,titles=groups[group]
    if len(cuts)!=len(titles) or proof['frames']!=at or at%60:
        raise ValueError('Example index changed')
    items=[[c['at']//60,c['code'][1:]+'　'+title] for c,title in zip(cuts,titles)]
    minutes,seconds=divmod(at//60,60)
    links='　'.join(f'<a href="/{key}"'+(' aria-current="page"' if key==group else '')+
                    f'>{short} {groups[key][0]}편</a>' for key in sorted(groups))
    fields=dict(title=title,series=short,episode=name,number=len(items),first=cuts[0]['code'],movie='/'+movie.name,links=links,
                duration=f'{minutes}분 {seconds}초',details=details,
                items=json.dumps(items,ensure_ascii=False))
    for key,value in fields.items():
        page=page.replace('@'+key+'@',str(value))
    return {'/':page.encode()},{'/'+movie.name:movie}


def ui_pages(start,series='ui'):
    pages,movies={},{}
    for key in VISUAL_SERIES[series][0]:
        chapter,videos=ui_check(key,series)
        pages['/'+key]=chapter['/']
        movies.update(videos)
    pages['/']=pages['/'+start]
    return pages,movies


if __name__ == '__main__':
    if sys.argv[1:2]==['--grab']:
        group=sys.argv[2] if len(sys.argv)>2 else '01-05'
        pages,movies=ui_pages(group,'grab-bag')
        demo=BASE/'review'/'M01-timing-v1'
        clip=demo/'jump-and-knock.mp4'
        audit=load(demo/'proof.json')
        if audit['kind']!='M01-timing-exercise' or audit['sha256']!=sha256(clip.read_bytes()).hexdigest():
            raise ValueError('Check the jump and knock clip')
        movies['/'+clip.name]=clip
        demo=BASE/'review'/'M28-timing-v1'
        clip=demo/'flash-and-knock.mp4'
        audit=load(demo/'proof.json')
        if audit['kind']!='M28-timing-exercise' or audit['sha256']!=sha256(clip.read_bytes()).hexdigest():
            raise ValueError('Check the target flash and knock clip')
        movies['/'+clip.name]=clip
        port={'01-05':9375,'06-10':9376,'11-15':9377,'16-20':9378,'21-25':9379,'26-31':9380}[group]
    elif sys.argv[1:2]==['--marketing']:
        group=sys.argv[2] if len(sys.argv)>2 else '01-04'
        pages,movies=ui_pages(group,'marketing')
        port={'01-04':9373,'05-09':9374}[group]
    elif sys.argv[1:2]==['--tech']:
        group=sys.argv[2] if len(sys.argv)>2 else '01-04'
        pages,movies=ui_pages(group,'tech')
        port={'01-04':9371,'05-09':9372}[group]
    elif sys.argv[1:2]==['--ui']:
        group=sys.argv[2] if len(sys.argv)>2 else '01-05'
        pages,movies=ui_pages(group)
        port={'01-05':9368,'06-10':9369,'11-15':9370}[group]
    else:
        pages,movies=checked_pages()
        port=9367
    ThreadingHTTPServer(('127.0.0.1',port),Listen).serve_forever()
