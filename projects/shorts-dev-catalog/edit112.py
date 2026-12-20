"""Native dual-camera mine with word-timed annotations and reviewed Vintage Story inserts."""
from functools import lru_cache
import json
from pathlib import Path
from PIL import Image

import catalog_edit as cut
import film112 as film
import verify112 as native
import rush112 as rush
import pointers112 as focus
from film112 import ROOT,close,f,require
from series import P,read,sha

N=112
GATE=f.GATE
CAPTURE=native.REPORT
CAPTURE_SHA='39d367c569944c525cf8f14c5466dcd351882cfa3da1a79bed8fe29e14841622'
GAME_SHA='4ac01bca74e1c7f432476bec9986696c12fbad1649d71e52e7ed115a7c4478fa'
OBSERVED='6c329de9427780cb3520baf7aea3fc0bd236f017b01530bfb7c63aa24ff19008'
SCRIPTS=(*film.SOURCES,'guide112.py','verify112.py','test_verify112.py','rush112.py','test_rush112.py',
         'pointers112.py','edit112.py','test_edit112.py','inspect112.py','flight106.py','cue100.py',
         'MineLab112.cs.txt','MineWorld112.cs.txt','trials/112-native-and-game-review.json')
TITLE=('빈티지 스토리의 구리 한 칸,','먼 산속 돌까지 불러와야 할까?')
QUESTIONS={
    'G1':'풀밭 너머 뾰족한 산이 보이세요?',
    'D1':'아래 지도에서 광부는 어디에 있죠?',
    'D2':'지도를 줄이면 위쪽 광석도 달라질까요?',
    'D3':'돌 세 칸을 짧게 적으려면?',
    'D4':'곡괭이가 닿은 칸만 보세요',
    'D5':'떨어지는 자갈은 어느 칸에 있죠?',
    'D6':'수거함 위에는 자갈이 쌓일까요?',
    'G2':'바닥을 한 칸 파내면?',
    'D7':'붙은 돌 사이까지 그려야 할까요?',
    'D8':'앞면 하나가 사라진 자리를 보세요',
    'D9':'같은 구멍을 옆에서 보면?',
    'D10':'광산을 떠나면 구멍은 사라질까요?',
    'D11':'구역을 빼기 전에 뭘 남겨야 할까요?',
    'D12':'돌아왔을 때 광석이 있을까요?',
    'G3':'저 멀리 보이는 곳까지 읽어야 할까요?',
}
DETAILS={
    4:'다섯 구역을 A부터 E까지 표시했어요',5:'광부가 서 있는 B가 한 청크예요',
    8:'광부 옆의 두 구역은 어디죠?',9:'D와 E를 읽지 않아도 될까요?',
    10:'위쪽 노란 고리 안을 보세요',12:'세 칸의 이름을 번호로 바꿔 볼게요',
    14:'돌은 1, 빈칸은 0이에요',17:'양옆의 돌은 그대로 남았어요',
    18:'받침 위에 있는 자갈을 보세요',22:'아래쪽 노란 선은 현재 높이예요',
    23:'바닥 위 칸에 몇 번을 쓸까요?',26:'주울 조각과 바닥 칸은 따로 세요',
    28:'선택한 돌의 붉은 점을 보세요',30:'구멍 안쪽도 보여야 하죠?',
    32:'돌 하나에 여섯 면씩 있어요',34:'맞닿은 두 면은 보이지 않죠',
    36:'아래는 드러난 면만 따로 펼친 모습',38:'구멍 안쪽을 펼쳐 세어 볼게요',
    40:'새로 보인 5면에서 사라진 1면을 빼요',
    41:'구멍 주변에서 B 구역 전체로',42:'B 구역에서 그릴 면을 전부 세면?',
    45:'아래 삼각형이 광부를 따라가요',46:'앞을 읽고 나서 뒤를 비워요',
    47:'광산 전체에서 바꾼 칸만 저장해요',48:'B를 비워도 저장한 기록은 남아요',
    50:'처음의 B 구역을 먼저 볼까요?',51:'저장한 기록을 적용하면?',
    52:'이번에도 노란 고리 안을 보세요',55:'모형에서 채굴할 때는 A, B, C만!',
}
REACTIONS={3:'puzzled',30:'puzzled',55:'relief'}
BREAKS={4:'광산 모형을',8:'광부가 선 구역과',45:'아래 지도를 보세요.',52:'돌아와도'}
SHORT={
    'To mine a single copper block…':'For one copper block,',
    'even that mountain?':'that peak too?',
    'Now, from the same spot,':'From the same spot,',
    'Spelling out rock in every cell?':'Write “rock” in every cell?',
    'We use zero for empty space.':'Zero means empty.',
    'Drop it from the same height.':'Same drop height.',
    'See the red flecks in the rock?':'See those red flecks?',
    'Will there be fewer faces to draw?':'Fewer faces to draw?',
    'Drop the far one and three chunks remain.':'Drop the far one. Three remain.',
    'The original below still shows the ore.':'The original below has ore.',
    'In Vintage Story, too,':'Vintage Story, too,',
    'specific areas can be loaded.':'can load selected areas.',
    'Our mine needed just three of the five chunks.':'We mined with 3 of 5 chunks loaded.',
}


def label(c,sub):
    i=c['id']
    return cut.label(TITLE,DETAILS.get(i,QUESTIONS[c['shot']]),sub['ko'],BREAKS.get(i),REACTIONS.get(i))


def samples(cues):
    out=[]
    for c in cues:
        i=c['id']
        pick={0,c['count']-1,c['count']//2}
        if 'sourcePts' in c:
            key=c['window']
            a=rush.WINDOWS[key][0]
            pick.update(j for j in range(c['count']) if (j+c['sourceOffset'])%2==0 and
                        rush.selected(key,a+(j+c['sourceOffset'])//2))
        else:
            if c['changes']:
                j=c['changes']['frame']
                pick.update((j-1,j))
            if i in focus.WORDS:
                pick.update(a for a,kind in marks()[str(i)])
            if i in (19,20,21,22,25,31,33,38,39,41,42,45,48,51,52,55):
                pick.update(c['clockFrames'].index(t)for t in (15,45))
        out.extend([i,j+c['start']]for j in sorted(pick)if 0<=j<c['count'])
    return out


@lru_cache(maxsize=1)
def marks():
    clock=f.checked(ROOT/read(GATE)['timingPath'],read(GATE)['timing'])
    return focus.timing(clock['cues'],ROOT/('blind-'+f.VOICE[:20]))


def capture():
    data=f.checked(CAPTURE,CAPTURE_SHA)
    spec,path,settings,raw,code,origins=film.prepare()
    require(data['spec']==spec and not data['flags'] and data['driver']==sha(P/'verify112.py')
            and len(data['frames'])==1547 and data['trace']==sha(path/'trace.jsonl')
            and data['pilotTrace']==sha(close.guide.SOURCE/'trace.jsonl')
            and all(sha(ROOT/k)==h for k,h in data['sheets'].items()),'Native camera changes')
    data['traces']={tag:[json.loads(x) for x in (folder/'trace.jsonl').read_text('utf-8-sig').splitlines()]
                    for tag,folder in [('new',path),('pilot',close.guide.SOURCE)]}
    for origin,frame in zip(origins,data['frames'],strict=True):
        p,_=native.read_pair(origin,data['traces'])
        require(frame['source']==list(origin) and sha(p)==frame['sha256'],'Camera source mismatch')
    return data


def inputs():
    scripts=cut.check_sources(N,SCRIPTS)
    plan=read(P/'plans/112.json')
    job=film.review()
    engine=capture()
    root,file,meta,rows,_=rush.prepare()
    game=rush.verify(root,file,meta,rows)
    study=f.checked(P/'trials/112-native-and-game-review.json',OBSERVED)
    gate=f.checked(GATE,film.GATE_SHA)
    require(sha(file)==GAME_SHA==study['game'] and study['capture']==CAPTURE_SHA
            and ' '.join(TITLE)==plan['title'].split(' #')[0]
            and {l['shot']for l in plan['lines']}==set(QUESTIONS)
            and game['timing']==gate['timing']==study['timing']==engine['spec']['timing']
            and job['engineFrames']+len(rows)==job['frames']==6340,'Changed edit')
    moves=focus.timing(job['cues'],ROOT/('blind-'+f.VOICE[:20]))
    require(moves==marks(),'Word marks changed')
    pins=dict(n=N,plan=f.PLAN,voice=f.VOICE,timing=gate['timing'],capture=CAPTURE_SHA,panels=GAME_SHA,
              voiceGate=film.GATE_SHA,listening=gate,music=sha(cut.M),sources=scripts,marks=moves)
    return plan,job,engine,game,pins


def material(edition,c,n):
    j=n-c['start']
    require(0<=j<c['count'],'Cue index')
    if 'sourcePts' in c:
        row=edition.gameIndex[n]
        require(row['id']==c['id'] and row['shot']==c['shot'] and row['sourcePts']==c['sourcePts'][j],
                'Game changed')
        p=Path(edition.game['base'])/row['file']
        require(sha(p)==row['sha256'],'Changed game input')
        with Image.open(p) as src:
            return focus.game(src.convert('RGB'),row)
    shot,slot,index=c['views'][j]
    rec=edition.engine['frames'][index]
    pose=edition.poses[index]
    require(shot==c['shot'] and slot==j and rec['shot']==[c['id'],c['clockFrames'][j]]
            and tuple(rec['shot'])==close.key(pose),'Wrong native view')
    p,pair=native.read_pair(rec['source'],edition.engine['traces'])
    require(sha(p)==rec['sha256'],'Changed camera image')
    with Image.open(p) as image:
        panel=close.panel(image.convert('RGB'),pose,pair)
    return focus.engine(panel,c,j,pair,edition.pins['marks'])
