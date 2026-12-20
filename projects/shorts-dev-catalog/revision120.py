"""Cue replacements and screen cards for the checked two-panel Unity pilot."""
from copy import deepcopy
from functools import lru_cache
import sys

from PIL import Image
from fontTools.ttLib import TTFont

import guide120 as original
import score120 as score
from series import P, Q, W, sha, read

DRAFT = P/'drafts/120-pilot.json'
PROOF = Q/'120/token120-8ed76d75caea7771-check.json'
FIRST = P/'trials/120-sample-review-v1.json'
NATIVE = P/'trials/120-native-sample-review-v1.json'
PINS = {
    DRAFT:'a1ccdf06ba9d9c14afa2bd529b994f09905561f65b2d89d67c95da6f6476a72b',
    PROOF:'ff482ae30f04d518957053ea02af33de62f5e8c7a09de56e1a69ad7878d5a01d',
    FIRST:'184828304f9a0323185a688a411137aad2e493d3307bfc6e6f9b5ac4292797d6',
    NATIVE:'f8c423cdf0e0012f20a89fccdf0587b6a63829f38ff20e5907203a9e0c897d5e',
    P/'score120.py':'2a28c420541216413f8d24655aef2391bc330ee8f61f6e64606e1dcfe56e3d55',
    P/'guide120.py':'da07dc743dfac1f69c7fdd077d7246f528d1dad6586f99edb33c8dcc620c960e'
}

CHANGES = {
    4: ('윗줄이 주머니 안이라고 할게요.', 'The top row is inside our bag.'),
    5: ('일 번부터 칠 번까지 하나씩 넣어요.', 'Put in one token of each number.'),
    39: ('그럼 세 번 연속도 될까요?', 'Could we draw a third one?'),
    40: ('둘째 묶음의 일 번은 이미 나왔죠.', 'We already used the second bag’s 1.'),
    42: ('일 번을 반대쪽 끝으로 옮겨 보죠.', 'Move each 1 to the opposite end.'),
    54: ('치명타가 떴죠? 다음은 다시 십 퍼센트예요.', 'A hit! The next chance resets to 10%.'),
    65: ('두 번 더 뜰 확률이 전의 칠 분의 일쯤이에요.', 'Two more hits are about a seventh as likely.'),
    66: ('한 묶음에 막대를 하나씩 넣으면,', 'With one bar in each bag,'),
    67: ('막대 사이에 끼는 다른 조각은', 'the number of pieces between bars'),
    68: ('많아야 열두 개예요.', 'can never exceed twelve.'),
}


def proposal():
    for path,signature in PINS.items():
        if sha(path)!=signature:
            raise ValueError(path.name)
    proof=read(PROOF)
    if proof['flags'] or len(proof['frames'])!=232 or proof['inputs']['plan']!=PINS[DRAFT]:
        raise ValueError('Unexpected source pilot')
    rows=deepcopy(read(DRAFT)['lines'])
    if [r['id'] for r in rows]!=list(range(1,len(rows)+1)):
        raise ValueError('Nonsequential cues')
    for prev in read(FIRST)['changes']:
        r=rows[prev['id']-1]
        if r['shot']!=prev['shot']:
            raise ValueError('Shot mismatch')
        r.update(ko=prev['ko'],en=prev['en'])
    for i,(ko,en) in CHANGES.items():
        rows[i-1].update(ko=ko,en=en)
    return rows


@lru_cache(None)
def glyphs():
    with TTFont(str(original.FONT),lazy=True) as face:
        return frozenset(face.getBestCmap())


@lru_cache(None)
def dimensions(word):
    if set(map(ord,word))-glyphs():
        raise ValueError(word)
    a,b,c,d=original.font(43).getbbox(word)
    if c-a>1020 or d-b>53:
        raise ValueError(word)
    return c-a,d-b


def labels(scene,lang='ko'):
    i,t=scene['id'],scene['tick']
    if lang not in ('ko','en'):
        raise ValueError('language')
    if scene!=score.scene(i,t,0):
        raise ValueError('Need the original top camera')
    top,bottom=original.labels(scene)
    if i in (8,9,10):
        if i==8:
            top='방금 뽑은 3번을 다시 넣어요'
        if i==10:
            top='직전은 3번  ·  다음은?' if t<20 else '직전도 3번  ·  이번에도 3번'
    if i==39:
        top='두 번 나왔는데 세 번도 될까요?'
    if i==42:
        top='두 줄의 1번을 반대쪽 끝으로'
    if i==54:
        if t<12:
            top,bottom='다음에는 맞을까요?', '두 번 실패  ·  이번 기회 28%'
        elif t<24:
            top,bottom='28%에서 성공!', '세 번째 시도  ·  별이 성공 표시예요'
        else:
            top,bottom='성공 뒤 첫 번째 기회', '다음 한 번  ·  다시 10%'
    if i==65:
        top,bottom='한 번 성공한 뒤 두 번 더 성공할 확률', '고정 6.99%  →  직접 만든 규칙 1%'
    if lang=='en':
        top,bottom=english(scene)
    dimensions(top)
    dimensions(bottom)
    return top,bottom


def english(s):
    i,t=s['id'],s['tick']
    def count(kind,side=0):
        return sum(a['kind']==kind and a['group']==side for a in s['items'])
    if i<=12 or 28<=i<=34:
        a,b=count('token'),count('token',1)
        titles={4:'Top row inside the bag',5:'One token of each number',6:'Yellow 1 stands for the bar',
                7:'Draw a 3',8:'Put the 3 back and shuffle',9:'Last draw was 3',
                10:'Last draw 3  ·  Next?' if t<20 else 'Last draw 3  ·  Another 3',
                11:'All seven tokens are back',12:'Chance of another 3',
                28:'Draw a 3',29:'Leave it outside',30:'Six tokens left',31:'Drawn tokens stay out',
                32:'Draw the rest',33:'Only 1 remains',34:'Refill and shuffle after all seven'}
        lower=f'Top {a} inside   ·   Bottom {b} out'
        if a+b<7:
            lower+='   ·   1 moving'
        return titles[i], ('Next draw is 3  ·  1 in 7' if i in (11,12) else lower)
    if i<=16:
        return f"Misses   ·   Left {count('miss')}   Right {count('miss',1)}", 'Both have a 1 in 7 chance next'
    if i<=25:
        a=score.start(i,t/60)+1
        return {17:'One dot per draw',18:'Yellow dots are 1s',19:'Count only the dots between',
                20:'10 + 10 + 10 + 1  =  31',21:'A run of 31 misses',22:'Across 1,000 draws',
                23:'Any run of 31 misses or more?',24:'At least one run  ·  70.43%',
                25:'970 places to start a run of 31'}[i], f'Example   ·   Draws {a} to {a+30}'
    if i<=47 or i>=66:
        title={35:'First bag on top',36:'Where two bags meet',37:'Last of the first bag',
               38:'First of the new bag',39:'Could we get a third 1?',40:'Bag two has used its 1',
               41:'How far apart can they be?',42:'Move each 1 to the opposite end',
               43:'First of bag one',44:'Last of bag two',45:'Count the other tokens',
               46:'6 + 6  =  12',47:'At most twelve others',66:'One bar in each bag',
               67:'Other tokens between the bars',68:'At most twelve'}[i]
        lower='Top row  →       Bottom row  ←'
        if i in (45,46,47,67,68):
            a,b=count('bar'),count('bar',1)
            lower=f'{a} above + {b} below = {a+b} between'
        if i==38 and t>=18 or i in (39,40):
            lower='Two in a row across the join'
        return title,lower
    if i<=49:
        return 'New test  ·  Critical hits',f"Misses  ·  {count('miss')}"
    if i==54:
        if t<12:
            return 'Will this one hit?', 'Two misses  ·  28% this time'
        if t<24:
            return 'A hit at 28%!', 'Third try  ·  A star means a hit'
        return 'First chance after a hit', 'Next attempt  ·  Back to 10%'
    if i<=56:
        title={50:'Our own rule',51:'Start at ten squares',52:'Add nine after each miss',
               53:'10%  →  19%  →  28%',55:'Next chance vs. long-run rate',
               56:'About 3.78 tries per hit'}[i]
        lower=f'Next  ·  {score.chance(i,t/60)}%'
        if i>=55:
            lower+='     Long-run rate  ·  26.44%'
        elif i in (52,53):
            lower+=f"    Misses  ·  {count('miss')}"
        return title,lower
    return {57:'Both average 26.44%',58:'Both just scored one hit',
            59:'What are the odds of two more?',60:'Fixed  ·  26.44% × 26.44%',
            61:'Right side resets on each hit',62:'Back to 10%',63:'10% × 10%  =  1%',
            64:'Two more hits after a hit',65:'Chance of both following hits'}[i],(
            'Fixed 6.99%   →   Our rule 1%' if i>=63 else 'Fixed left  ·  Rises on misses right')


def samples(lang,ids):
    proof=read(PROOF)
    selected=[]
    for j,(i,t) in enumerate(score.pilot()):
        if (i,t) not in ids:
            continue
        p=W/'token120-8ed76d75caea7771'/f'{j:05}.png'
        if sha(p)!=proof['frames'][p.name]:
            raise ValueError('Changed image')
        s=score.scene(i,t,0)
        with Image.open(p) as im:
            selected.append((j,s,original.panel(im.convert('RGB'),labels(s,lang))))
    if len(ids)!=len(selected):
        raise ValueError('Missing sample')
    return original.sheet(selected)


if __name__=='__main__':
    if sys.argv[1:]!=['check']:
        raise SystemExit('Use check to validate only')
    print(len(proposal()),sum(len(labels(score.scene(i,t,0),lang)) for i in score.VIEWS
            for t in range(61) for lang in ('ko','en')))
