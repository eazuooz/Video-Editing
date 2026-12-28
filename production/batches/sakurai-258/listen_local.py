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


def ui_check(group='01-05'):
    dest=BASE/'review'/f'ui-{group}-v1'
    proof=load(dest/'proof.json')
    movie=dest/f'ui-{group}.mp4'
    if proof['kind']!='silent-ui-examples-only' or proof['sha256']!=sha256(movie.read_bytes()).hexdigest():
        raise ValueError('Check UI examples before serving')
    page=(HERE/'game-ui'/'visual_check.html').read_text('utf8')
    cuts=proof['cuts']
    at=0
    for cut in cuts:
        if cut['at']!=at or at%60 or cut['frames']<=0:
            raise ValueError('Check UI segment timings')
        at+=cut['frames']
    name,details,titles=UI_GROUPS[group]
    if len(cuts)!=len(titles) or proof['frames']!=at or at%60:
        raise ValueError('UI example index changed')
    items=[[c['at']//60,c['code'][1:]+'　'+title] for c,title in zip(cuts,titles)]
    minutes,seconds=divmod(at//60,60)
    links='　'.join(f'<a href="/{key}"'+(' aria-current="page"' if key==group else '')+
                    f'>UI {UI_GROUPS[key][0]}편</a>' for key in sorted(UI_GROUPS))
    fields=dict(episode=name,number=len(items),first=cuts[0]['code'],movie='/'+movie.name,links=links,
                duration=f'{minutes}분 {seconds}초',details=details,
                items=json.dumps(items,ensure_ascii=False))
    for key,value in fields.items():
        page=page.replace('@'+key+'@',str(value))
    return {'/':page.encode()},{'/'+movie.name:movie}


def ui_pages(start):
    pages,movies={},{}
    for key in UI_GROUPS:
        chapter,videos=ui_check(key)
        pages['/'+key]=chapter['/']
        movies.update(videos)
    pages['/']=pages['/'+start]
    return pages,movies


if __name__ == '__main__':
    if sys.argv[1:2]==['--ui']:
        group=sys.argv[2] if len(sys.argv)>2 else '01-05'
        pages,movies=ui_pages(group)
        port={'01-05':9368,'06-10':9369,'11-15':9370}[group]
    else:
        pages,movies=checked_pages()
        port=9367
    ThreadingHTTPServer(('127.0.0.1',port),Listen).serve_forever()
