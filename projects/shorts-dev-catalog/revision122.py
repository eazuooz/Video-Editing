"""CPU review of retained railway frames only. The raw PNGs and original guide stay untouched."""
from functools import lru_cache
import json
from pathlib import Path
import sys

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

import checks122
import guide122 as original
from guide122 import INK, GOLD, WHITE, MINT, CORAL, text
import score122 as score
from series import P, Q, W, read, sha

KEY = 'railway122-e068818a80937da5'
RAW = W/KEY
DRAFT = P/'drafts/122-pilot.json'
PROOF = Q/'122'/f'{KEY}-check.json'
NATIVE = P/'trials/122-native-sample-review-v1.json'
FIELD = Q/'122/field-d1f662a151cad2cb/frames.json'
PINS = {
    DRAFT: 'a5b946713286c997d51393b5eb6d19727f9ee45e38f2b7211aeba833ebe63f9b',
    PROOF: '5f56302bb1fc60b6c1a7f84260ab15fc96610502b317ea3b041364fb0adc0fa9',
    NATIVE: '42e2f8d78111e837f782fada1dc91f4f8f71e8803dd25923d151b70985ea1305',
    FIELD: '60a0005fae0350eb79aceacee6667792cebc5ffd7da926911dcf6d4de8db24fd',
    original.FONT: 'e8cbc0b2afcc14fb45dfb6086d5102c0b23a96e7b6e708f3122acde1b86c9082',
    P/'score122.py': '47c643df10c9d21002f760c2edf6e8604d191fc7a7a4469dabc7402e3c89ae75',
    P/'guide122.py': '7375aba3ad0c2957df84cd2442413f3ef32a9a0963ef5e81edf5977379911c75',
    P/'platform122.py': 'f78408873525754fcc8750ae179ad5d1a9d11356c4a669a5af1606027eae70f1',
    P/'checks122.py': '51117c72dc3fdd4db218fec9a6fbed5380d16e6988195c26ca94fa900c5d5843',
}

CHANGES = {
    2: ('저 앞에 고가가 가까워지죠.', 'See the bridge getting closer?'),
    3: ('다음 역까지 벌써 다 불러 뒀을까요?', 'Is everything up to the next station loaded?'),
    7: ('선로를 세 구역으로 나눴어요.', 'I split the route into three sections.'),
    8: ('가까운 곳부터 준비할게요.', 'We’ll prepare nearby sections first.'),
    10: ('노란 기차가 숲에 들어갈 때,', 'As our yellow train enters the woods,'),
    11: ('흰 선보다 잠깐 뒤처지죠.', 'it briefly falls behind the white line.'),
    12: ('나무 여섯 그루 때문일까요?', 'Could six trees cause that?'),
    19: ('여섯 그루를 한꺼번에 놓으면 총 이십사 밀리초.', 'All six at once bring the total to 24 ms.'),
    25: ('두 그루만 놓아도 첫 장은 늦네요.', 'Even with two trees, the first frame is late.'),
    26: ('왜 다음 두 장은 괜찮을까요?', 'Why are the next two on time?'),
    27: ('나무의 입체 모양을 담은 데이터,', 'The data describing the tree’s shape'),
    28: ('메시를 처음에 한 번 준비하거든요.', 'is a mesh. We prepare it once at the start.'),
    29: ('두 그루를 놓는 첫 장에', 'For that first pair of trees,'),
    30: ('메시 준비에 칠 밀리초를 더 쓰면,', 'add 7 ms to prepare the mesh.'),
    31: ('첫 장만 이십삼 밀리초가 돼요.', 'Only the first frame takes 23 ms.'),
    32: ('앞서 팔 밀리초만 쓰는 장을 골라요.', 'An earlier frame has just 8 ms of work.'),
    33: ('메시까지 준비해도 십오 밀리초죠.', 'Even with the mesh, that takes 15 ms.'),
    36: ('숲에 다가갔다가 물러나 볼게요.', 'Let’s approach the forest and back up.'),
    37: ('숲 한가운데서 십 미터 안이면 켜고,', 'Show the trees within ten metres of the centre.'),
    38: ('그 선을 벗어나면 바로 꺼요.', 'Hide them as soon as we leave that range.'),
    39: ('다시 아홉 미터, 십일 미터.', 'Try again. Nine metres, then eleven.'),
    45: ('십일 미터에선 남고, 십삼 미터에선 꺼져요.', 'Still on at eleven metres. Off at thirteen.'),
    46: ('숲을 떠나면 나무는 어떻게 할까요?', 'What happens to the trees when we leave?'),
    47: ('숲을 네 번 찾는다고 하죠.', 'Say we visit four times.'),
    48: ('그때마다 여섯 그루씩 새로 만들면,', 'If we make six new trees each time,'),
    49: ('만드는 횟수는 스물네 번이에요.', 'we create trees twenty-four times.'),
    54: ('선로 위 고가를 보세요.', 'Watch the bridge.'),
    55: ('잠깐 그늘이 지죠.', 'A moment in the shade.'),
    56: ('우리 모형에선 더 오래 가려 볼게요.', 'Let’s block the view longer in our model.'),
    57: ('터널 출구에 가림막을 달고,', 'I added a screen at the tunnel exit.'),
    58: ('마을을 한꺼번에 보여 줄 거예요.', 'We’ll reveal the whole village at once.'),
    59: ('한 박자에 한 채씩, 모두 여섯 박자.', 'One house per beat. Six beats in all.'),
    63: ('네 박자 만에 밖으로 나와요.', 'We get out in just four beats.'),
    64: ('두 채가 모자라 마을을 못 보여 줘요.', 'Two houses short, so the village stays hidden.'),
    65: ('두 박자 먼저 준비해 볼게요.', 'Let’s start two beats earlier.'),
    66: ('들어가기 전에 두 채,', 'Two houses before we enter,'),
    67: ('안에서 네 채면 여섯 채가 다 됐죠.', 'four inside. All six are ready.'),
    68: ('이렇게 달리는 동안 다음 풍경을 준비할 수 있어요.', 'Travel time can help prepare the next view.'),
}


def inputs():
    for path, signature in PINS.items():
        if sha(path) != signature:
            raise ValueError(path.name)
    proof, review = read(PROOF), read(NATIVE)
    if (proof['flags'] or proof['inputs']['plan'] != PINS[DRAFT] or
            review['check'] != PINS[PROOF] or review['gameplay']['frames'] != PINS[FIELD] or
            Path(proof['capture']) != RAW or len(proof['frames']) != 168 or
            sha(RAW/'trace.jsonl') != proof['trace']):
        raise ValueError('Wrong retained railway input')
    return proof


def proposal():
    inputs()
    rows = read(DRAFT)['lines']
    if [r['id'] for r in rows] != list(range(1,69)):
        raise ValueError('Cues')
    for row in rows:
        i = row['id']
        expected = f'D{score.VIEWS[i]}' if i in score.VIEWS else ('G1' if i < 4 else 'G2')
        if row['shot'] != expected:
            raise ValueError('Shot')
        if i in CHANGES:
            ko,en = CHANGES[i]
            row.update(ko=ko,en=en)
    return rows


@lru_cache(None)
def glyphs():
    with TTFont(str(original.FONT),lazy=True) as face:
        return frozenset(face.getBestCmap())


@lru_cache(None)
def dimensions(s,size=36,room=862):
    x0,y0,x1,y1 = original.font(size).getbbox(s,anchor='mm')
    if set(map(ord,s))-glyphs() or x1-x0 > room or min(y0,-y1) < -27:
        raise ValueError(('Check phone label',s,x0,y0,x1,y1))
    return x1-x0,y1-y0


def titles(row,lang='ko'):
    if lang not in ('ko','en'):
        raise ValueError(lang)
    q = score.expected(row)
    v,i,k = row['view'],row['id'],row['index']
    def tr(ko,en):
        return ko if lang=='ko' else en
    a,b = original.titles(row,lang)
    if v == 3:
        a = tr('모형  ·  흰 선과 노란 기차 앞을 비교','Model  ·  White line vs. train nose')
        b = tr('흰 선보다 늦은 시간','Delay behind the line') + f"   {q['lateMs']:.1f} ms"
    if v == 7:
        a = tr('예시  ·  왜 첫 장만 늦을까?', 'Example  ·  Why is only frame one late?')
        b = tr(f"두 그루씩   ·   {k+1}번째 장", f"Two trees each   ·   Frame {k+1}")
    if v == 8:
        a = tr('처음 한 번  ·  나무의 모양을 준비','Prepare the tree mesh once')
        if i <= 28:
            b = tr('삼각형으로 만든 나무 모양','Tree shape made of triangles')
        elif i == 29:
            b = tr('기본 12 + 두 그루 4 = 16 ms','Base 12 + two trees 4 = 16 ms')
    if v == 9 and k == 0:
        b = tr('한가한 장   ·   8 + 7 = 15 ms','Lighter frame   ·   8 + 7 = 15 ms')
    if 10 <= v <= 12:
        state = tr('켜짐','on') if q['active'] else tr('꺼짐','off')
        b = tr(f"숲 중심까지 {-q['front']:g} m    {state}    전환 {q['changes']}회",
               f"Centre {-q['front']:g} m away    Trees {state}    Changes {q['changes']}")
    if v == 17 and q['missing']:
        a = tr('2×   ·   두 채 부족해 마을은 숨김','2×   ·   Two short, village hidden')
    if v == 18 and q['showNext']:
        a = tr('2×   ·   여섯 채 모두 공개','2×   ·   All six houses in view')
    dimensions(a)
    dimensions(b)
    return a,b


def upright(rgb):
    """Retained camera order is correct. Only image rows within each camera need reversal."""
    if rgb.size != (1080,1080) or rgb.mode != 'RGB':
        raise ValueError('Expected original 1080 px RGB')
    return tuple(rgb.crop((0,y,1080,y+540)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                 for y in (0,540))


def bar(d,row,q,lang):
    """Budget lives below the map. The timeline, on empty ground, never covers a tree."""
    v,i,k = row['view'],row['id'],row['index']
    if v == 8 and i <= 28:
        return
    if v == 4:
        for j in range(60):
            h = 41 if j == 0 else 29 if j%10 == 0 else 18
            x = 164+11*j
            d.rectangle((x,883-h,x+7,883),INK if j else GOLD)
    if v in (6,7,9):
        prices = score.RUNS[row['mode']]
        for j,c in enumerate(prices):
            x = 492+(j-(len(prices)-1)*.5)*158
            text(d,x,856,f"{c['ms']} ms",CORAL if c['late'] else MINT,33,135)
            if j == k:
                d.line((x-53,886,x+53,886),INK,width=6)
    # Keep the assumed total, but do not label the extra cost before its explanation.
    parts = [(q['base'],'#65aff2')]+[(2,MINT)]*q['placed']
    if v == 7:
        parts = [(q['total'],CORAL if q['late'] else MINT)]
    elif not (v == 8 and i == 29):
        parts.append((q['mesh'],GOLD))
    x = 100
    for cost,color in parts:
        if cost:
            d.rectangle((x,946,x+cost*32.5-4,974),color)
            x += cost*32.5
    limit = 100+32.5*1000/60
    d.line((limit,940,limit,979),INK,width=10)
    d.line((limit,940,limit,979),WHITE,width=4)
    text(d,limit,921,'16.7 ms',WHITE,32,170,False)
    if x > limit:
        text(d,234,921,'시간 초과' if lang=='ko' else 'Over budget',CORAL,32,247,False)
    if v == 8 and i >= 30:
        text(d,767,779,'메시' if lang=='ko' else 'Mesh',GOLD,34,155)
        text(d,767,832,'+7 ms',GOLD,34,155)


def panel(rgb,row,logs,lang='ko'):
    if len(logs) != 2:
        raise ValueError('Need both panels')
    _,issues = checks122.assess(row,logs[0]['frame'],logs)
    if issues:
        raise ValueError(issues)
    v,k = row['view'],row['index']
    q = score.expected(row)
    a,b = titles(row,lang)
    out = Image.new('RGB',(984,984),INK)
    d = ImageDraw.Draw(out)
    top,lower = upright(rgb)
    def tr(ko,en):
        return ko if lang=='ko' else en
    out.paste(top.resize((864,432),Image.Resampling.LANCZOS),(60,60))
    text(d,492,28,a,WHITE,36,862,False)
    text(d,492,520,b,WHITE,36,862,False)
    if 4 <= v <= 9:
        out.paste(lower.resize((704,352),Image.Resampling.LANCZOS),(140,552))
        bar(d,row,q,lang)
        return out
    out.paste(lower.resize((864,432),Image.Resampling.LANCZOS),(60,552))
    nose,ref,center,near,far,ab,bc,exit_x,early = (60+.8*x for x in logs[1]['marks'])
    def vertical(x,y1,y2,color):
        d.line((x,y1,x,y2),INK,width=9)
        d.line((x,y1,x,y2),color,width=4)
    def nose_pointer():
        d.polygon([(nose,797),(nose-17,832),(nose+17,832)],fill=GOLD,outline=INK,width=3)
    if v <= 2:
        for x in (ab,bc):
            vertical(x,581,891,WHITE)
        for x,s in ((2*ab-center,'A'),(center,'B'),(2*bc-center,'C')):
            text(d,x,926,s,GOLD if s==q['zone'] else WHITE,40)
        nose_pointer()
    elif v == 3:
        vertical(ref,727,889,WHITE)
        nose_pointer()
        text(d,492,929,tr('흰 선은 일정하게','White line at constant speed'),WHITE,34)
    elif v <= 12:
        # The distance ruler is separate from trees and wheels.
        for x in (near,center):
            vertical(x,809,885,MINT if x==near else WHITE)
        if v == 12:
            vertical(far,809,885,CORAL)
            text(d,far-48,927,'12 m',CORAL,33)
        text(d,near+42,927,'10 m',MINT,33)
        text(d,center,927,tr('중심','Centre'),WHITE,33)
        d.line((nose,859,center,859),INK,width=11)
        d.line((nose,859,center,859),GOLD,width=5)
        nose_pointer()
        if v == 12 and k == 7:
            text(d,778,927,'6 → 2',MINT,36)
    elif v <= 14:
        wait = q['stored'] > 0
        color = GOLD if wait else MINT
        text(d,492,839,tr('보관한 나무 번호','Stored tree IDs') if wait else
             tr('나무 번호','Tree IDs'),color,34)
        d.rounded_rectangle((144,877,840,965),17,fill=INK,outline=color,width=5)
        for j,n in enumerate(q['ids']):
            text(d,222+j*108,918,str(n+1),color,40,82,False)
    else:
        if row['id'] >= 57:
            vertical(center,848,900,GOLD)
            vertical(exit_x,848,900,WHITE)
        if v >= 16:
            for j in range(row['hidden']):
                width = (exit_x-center)/row['hidden']
                x = center+j*width
                d.rectangle((x+3,858,x+width-3,888),GOLD if j<k else INK,outline=INK,width=3)
            if v == 18:
                vertical(early,848,900,MINT)
                for j in range(2):
                    x = early+j*(center-early)/2
                    d.rectangle((x+3,858,x+(center-early)/2-3,888),MINT if j<k+2 else INK,
                                outline=INK,width=3)
            for j in range(6):
                x = 318+j*70
                color = MINT if j<q['completed'] else CORAL if q['missing'] else '#697783'
                d.rounded_rectangle((x-30,912,x+30,963),9,fill=color,outline=INK,width=4)
        nose_pointer()
    return out


def retained():
    proof = inputs()
    logs = [json.loads(s) for s in (RAW/'trace.jsonl').read_bytes().splitlines()]
    rows = list(score.pilot())
    if len(logs) != 2*len(rows) or len(rows) != len(proof['frames']):
        raise ValueError('Missing sample')
    for j,row in enumerate(rows):
        pair = logs[2*j:2*j+2]
        data,issues = checks122.assess(row,j,pair)
        if issues or any(proof['checks'][j][key] != value for key,value in data.items()):
            raise ValueError(('Changed pilot state',j))
        yield j,row,pair


def samples(lang,ids):
    ids = tuple(ids)
    wanted = set(ids)
    proof = inputs()
    cells = []
    for j,row,logs in retained():
        if (row['id'],row['tick']) not in wanted:
            continue
        p = RAW/f'{j:05}.png'
        if sha(p) != proof['frames'][p.name]:
            raise ValueError(('Changed sample',j))
        with Image.open(p) as src:
            cells.append(panel(src.convert('RGB'),row,logs,lang))
    if len(cells) != len(ids):
        raise ValueError('Duplicate or missing requested frame')
    return original.contact_sheet(cells)


def check():
    proposal()
    count = sum(1 for _ in retained())
    layouts = sum(bool(titles(score.pose(i,t),lang))
                  for i in score.VIEWS for t in range(61) for lang in ('ko','en'))
    return dict(poses=count, layouts=layouts)


def save_samples():
    """New, content-scoped contact sheets only. Refuse to overwrite any earlier review."""
    stats = check()
    proof = inputs()
    program = sha(Path(__file__))
    out = Q/'122'/f'guide-v2-{program[:16]}'
    out.mkdir(exist_ok=False)
    receipt = dict(n=122,implementation=program,check=PINS[PROOF],reading=PINS[NATIVE],
                   trace=proof['trace'],orientation='Y within each half before any labels',
                   cellPx=375,columns=4,**stats,sheets={},pilotOnly=True,humanApproved=False,
                   gameplayIncluded=False,fullPlayback=False,finalCapture=False)
    rows = list(score.pilot())
    focus = sorted(set(proof['guideFrames']) |
                   {5,8,9,12,20,23,39,40,52,58,66,69,71,82,83,84,92,107,110,129,145,154,157})
    for lang in ('ko','en'):
        groups = [(f'sheet-{j//12:02}',list(range(j,j+12))) for j in range(0,len(rows),12)]
        groups.extend((f'guide-{j//16:02}',focus[j:j+16]) for j in range(0,len(focus),16))
        for name,frames in groups:
            ids = [(rows[j]['id'],rows[j]['tick']) for j in frames]
            sheet = samples(lang,ids)
            p = out/f'{lang}-{name}.png'
            with p.open('xb') as f:
                sheet.save(f,'PNG',compress_level=2)
            receipt['sheets'][p.name] = dict(sha=sha(p),frames=frames,cues=ids)
    target = out/'receipt.json'
    with target.open('x',encoding='utf-8') as file:
        json.dump(receipt,file,indent=2)
    return target


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        print(check())
    elif sys.argv[1:] == ['samples']:
        print(save_samples())
    else:
        raise SystemExit('Use check or samples')
