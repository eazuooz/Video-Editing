"""118, skribbl.io, local v3 picture assembly only.

Composer(job, game=reader).pair(n) -> RGB 1080x2160 with a separate caption strip.
reader(shot, pts) must supply a verified silent 1080 square using the tight b crop.
The caller owns audio verification, the game reader, resource checks and encoding.
All cues use the locked phrase as changes/anchorFrame. Cues 32 and 35 also need
resultChange/resultFrame for the predicate. All frame numbers are global except
the ordered 0..60 model ticks. No guessing word times or repeating a game frame.
"""
from bisect import bisect_right
from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw

import bind118 as binding
import catalog_edit as cut
import guide_inset118_v2 as inset
import guide_overlap118 as overlap
import prep118 as states
import table118 as desk
from scene_windows import require
from series import D, P, sha


PLAN = '493fb1f7217a0b6979fc526aed7bc15ed3598964bf0ee61f93f744896aa52785'
PILOT = '623c6fc2c980998f70e4d710de019f9063257c890d6fb4007a249c7c713f7086'
REPORT = '0152d8ff51137795ea28e36113ede507a4c5ac1c640bb728086efa25bc67249f'
Q = binding.Q
SOURCES = {
    'catalog_edit.py':'443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'guide_inset118_v2.py':'7327b05519c6c4f74fbc5534839d9b5d82fd54c6293779b192ccb8503cf6a450',
    'guide_overlap118.py':'5102866fec15e2821bd7c5bb4ce0b50cbd4318bddc24e13c33fbbb654b346c99',
    'trials/118-revised-inset-reading-v1.json':'ffe2331d82c13603d1db137437a9fa52d91d0b9a755c9c8961fb51ad20747e9c',
    'trials/118-overlap-reading-v1.json':'2245fba805543cfb7cb321b65e2e007f113e4e9e01207418fea77676de772dcb',
}
PROOFS = {
    'revised-inset':('inset118-8ba015843dc00333','d208dd8a8d55019d14fdb53cd3e2ce0e5f98d31b9e7fa7d390959528879cbb44'),
    'overlap':('overlap118-1f8192a68607d9a8','35a6bde341af86dd7cc77e23aa9086c8c8d6bd87615b9a7be1803cac099e8d3c'),
}
PANEL = (48,396,1032,1380)
TILE = (0,1920,1080,2160)
CLEAN = (0,0,1080,1920)
TITLE = ('스크리블에서 선 하나','그을 때마다 그림 전체를 보낼까?')
FLASHBACK = '버튼을 그리기 전 · 같은 바탕 · 같은 규칙'
FLASHBACK_EN = 'Before the button · Same canvas · same rules'
PROMPTS = {i:binding.QUESTIONS[v-1][0] for i,v in desk.VIEWS.items()}
PROMPTS.update({1:'실제 게임 · 파란 부분의 선을 보세요',2:'실제 게임 · 고리가 닫혔나요?',
                29:'실제 게임 · 선 끝을 따라가요',30:'모형의 연에서는 어떻게 될까요?',
                66:FLASHBACK,67:FLASHBACK})
BREAKS = {53:'열두 번째 점까지'}
REACTIONS = {1:'puzzled',4:'puzzled',12:'realize',24:'realize',28:'relief',30:'puzzled',
             39:'puzzled',47:'realize',51:'relief',52:'puzzled',56:'realize',65:'relief'}
PAPER, DARK, LEFT, RIGHT = overlap.PAPER,overlap.DARK,overlap.LEFT,overlap.RIGHT


def layout(plan):
    back = plan['gameShots']['G3']['overlay']
    require(plan['title'].split(' #')[0]==' '.join(TITLE)
            and FLASHBACK==back['ko']+' · '+back['conditionsKo'] and back['fromFirstFrame']
            and back['untilCut'] and FLASHBACK_EN==back['en']+' · '+back['conditionsEn'],'Check flashback')
    widths = [cut.font(z).getlength(t) for z,t in zip((60,51),TITLE,strict=True)]
    longest = max(cut.font(40).getlength(FLASHBACK_EN),*(cut.font(41).getlength(s) for s in PROMPTS.values()))
    require(max(*widths,longest)<=884,'Check heading width')
    captions = {}
    for cue in plan['lines']:
        i = cue['id']
        lines,z,half = cut.subtitle_lines(cue['ko'],BREAKS.get(i))
        require(' '.join(lines)==cue['ko'] and z==49 and half<=419 and i in PROMPTS
                and (len(lines)==1 or lines[0]==BREAKS.get(i)),f'Check caption {i}')
        captions[i] = lines
    return widths,longest,captions


def label(cue):
    i = cue['id']
    layer = cut.label(TITLE,PROMPTS[i],cue['ko'],BREAKS.get(i),REACTIONS.get(i))
    if cue['shot']=='G3':
        # Both conditions and the time jump stay above the game, even in subtitle gaps.
        layer.paste('black',(0,285,1080,396))
        draw = ImageDraw.Draw(layer)
        cut.text(draw,540,316,FLASHBACK,41,cut.mint,884)
        cut.text(draw,540,365,FLASHBACK_EN,40,cut.white,884)
    return layer


def _bytes(path,pin):
    raw = binding.local(path,P if path.is_relative_to(P) else D).read_bytes()
    require(sha256(raw).hexdigest()==pin,'Changed evidence '+path.name)
    return raw


def _json(path,pin):
    return json.loads(_bytes(path,pin))


def _mark(c,mark,frame,phrase):
    require(isinstance(mark,dict) and type(frame) is int and mark['phrase']==phrase
            and all(type(mark[k]) is int for k in ('start48','end48','frame','firstWord','afterWord'))
            and c['start48']<=mark['start48']<mark['end48']<=c['end48']
            and 0<=c['firstWord']<=mark['firstWord']<mark['afterWord']<=c['afterWord']
            and len(mark['words'])==mark['afterWord']-mark['firstWord']
            and all(isinstance(w,str) and w.strip() for w in mark['words'])
            and phrase.replace(' ','') in ''.join(mark['words']).replace(' ','')
            and frame==mark['frame']==(mark['start48']+799)//800<(mark['end48']+799)//800,
            f"Check whole-word marker at {c['id']}")


def _game(c,source,prior):
    window, = source['cuts']
    anchor, = source['anchors']
    pts = c['sourcePts']
    first,stop = window['sourceFrames']
    require('clockFrames' not in c and len(pts)==c['count'] and all(type(t) is int for t in pts)
            and c.get('viewport',window['viewport'])==window['viewport']
            and c.get('window',window['window'])==window['window']==c['shot']+'b'
            and c.get('sourceSha',source['sha256'])==source['sha256']
            and window['timeBase']==[1,60000] and window['pts']==list(range(first*1001,stop*1001,1001))
            and first*1001<=pts[0]<=pts[-1]<stop*1001 and pts[0]%1001==0
            and pts==list(range(pts[0],pts[-1]+1001,1001))
            and (prior is None or pts[0]==prior+1001),'Discontinuous game window '+c['shot'])
    pos = pts[c['anchorFrame']-c['start']]
    require(c.get('sourceFrame',pos//1001)==pos//1001,'Changed source frame')
    if c['id']==anchor['id']:
        require(c['changes']['phrase']==anchor['spokenKo'] and pos==anchor['sourcePts'],
                'Missed game event '+c['shot'])
    if c['id']==2:
        require(pts[-1]>=source['closedRingSample']*1001,'G1 must include the closed ring')
    return pts[-1]


def _demo(c):
    i = c['id']
    ticks = c['clockFrames']
    require('sourcePts' not in c and len(ticks)==c['count']
            and all(type(t) is int and 0<=t<=60 for t in ticks) and ticks==sorted(ticks)
            and c['tick'] in ticks and (i not in desk.MOTION or (ticks[0],ticks[-1])==(0,60)),
            f'Incomplete or reversed model sweep at {i}')
    if c['tick']==30:
        hit = c['anchorFrame']-c['start']
        require(ticks[hit]==30 and all(t<30 for t in ticks[:hit]),f'Check mid-action word at {i}')


def _validate(job):
    plan = _json(binding.PLAN,PLAN)
    gate = job['gate']
    require(job['n']==118 and job['plan']==PLAN and job['fps']==60 and job.get('rate',48000)==48000
            and job.get('paddingSamples',0)==0 and job['sourceAudio'] is False and job['localReviewOnly'] is True
            and gate.get('n')==118 and gate.get('plan')==PLAN and gate.get('reviewed')==list(range(1,68))
            and gate['acceptedRaw'] is True and gate['listened'] is True and gate['holds']==[]
            and type(job['samples48']) is int and type(job['frames']) is int
            and job['frames']==(job['samples48']+799)//800,'Expected the reviewed #118 timeline')
    start = last = 0
    prior = None
    for c,line in zip(job['cues'],plan['lines'],strict=True):
        i = line['id']
        require(all(c[k]==v for k,v in line.items()) and c.get('sourceAudio',False) is False
                and all(type(c[k]) is int for k in ('id','start','count','start48','end48','firstWord',
                                                    'afterWord','captionStart','captionEnd','anchorFrame'))
                and c['start']==start and last<=c['start48']<c['end48']<=job['samples48']
                and (c['captionStart'],c['captionEnd'])==((c['start48']+799)//800,(c['end48']+799)//800)
                and start<=c['captionStart']<=c['anchorFrame']<c['captionEnd']<=start+c['count'],
                f'Edited text or invalid caption at {i}')
        _mark(c,c.get('changes'),c['anchorFrame'],line['spokenKo'])
        if i in inset.PREDICATE:
            _mark(c,c.get('resultChange'),c.get('resultFrame'),inset.PREDICATE[i])
            require(c['anchorFrame']<c['resultFrame'] and c['changes']['end48']<=c['resultChange']['start48']
                    and c['changes']['afterWord']<=c['resultChange']['firstWord'],f'Merged noun and result at {i}')
        else:
            require(c.get('resultChange') is None and c.get('resultFrame') is None,'Unexpected predicate')
        if c['shot'] in plan['gameShots']:
            prior = _game(c,plan['gameShots'][c['shot']],prior)
        else:
            _demo(c)
            prior = None
        start += c['count']
        last = c['end48']
    require(start==job['frames'],'Incomplete picture coverage')
    return plan


@dataclass(frozen=True)
class Native:
    path: Path
    digest: str
    trace: dict

    def read(self):
        raw = _bytes(self.path,self.digest)
        with Image.open(BytesIO(raw)) as src:
            require(src.format=='PNG' and src.size==(1080,1080),'Incorrect desk capture')
            return src.convert('RGB')


def _proofs():
    for pins in (SOURCES,cut.SHARED):
        require(all(sha(P/k)==v for k,v in pins.items()),'Changed v3 or guide source')
    for key,(folder,pin) in PROOFS.items():
        review = f'trials/118-{key}-reading-v1.json'
        evidence = _json(P/review,SOURCES[review])['evidence']
        path = Q/folder/'proof.json'
        doc = _json(path,pin)
        info = doc['inputs']
        require(Path(evidence['proof'])==path and evidence['proofSha']==pin
                and evidence['sheets']==doc['sheets'] and info['plan']==PLAN
                and info['pilot']==binding.studies.PROOF[118] and info['font']==sha(overlap.FONT)
                and all(sha(P/k)==v for k,v in info['sources'].items()),'Changed guide evidence')
        if key=='overlap':
            require(info['audit']==REPORT and doc['correctedCellsPass'] and not doc['originalAuditPassed']
                    and not doc['flags'] and [j for j,_ in doc['originalFlags']]==list(overlap.FLAGGED),
                    'D12 needs the corrected fixed windows')
        else:
            require(doc['uniqueNativeFrames']==36 and info['displayGates']==
                    {str(i):[list(p) for p in inset.marks(i)] for i in range(31,40)},'Review D8/D9 labels')


def resolve():
    """Bind each requested tick to a verified, same-cue original. No PNGs opened."""
    _proofs()
    plan = _json(binding.PLAN,PLAN)
    pilot = _json(binding.PILOT,PILOT)
    docs = overlap.documents()
    raw,extra = docs['pilot'],docs['extra']
    cfg = extra['inputs']
    folder = overlap.EXTRA
    require(extra['newStates']==698 and overlap.AUDIT==REPORT and pilot['planSha']==PLAN
            and pilot['rawPilot']['sha256']==cfg['pilot'] and plan['story']==pilot['lessonSha']==cfg['draft']
            and all(sha(Q/(folder.name+'-'+k+'.json'))==extra[k] for k in ('attempt','child','exit'))
            and all(sha(folder/name)==pin for name,pin in {**cfg['checks'],'done.txt':extra['done']}.items())
            and all(sha(folder.with_suffix(k))==pin for k,pin in cfg['settings'].items()),
            'Changed capture or lesson')
    def rows(path,pin):
        return [json.loads(s) for s in _bytes(path,pin).decode('utf-8-sig').splitlines()]
    traces = {k:rows(Path(doc['capture'])/'trace.jsonl',doc['trace']) for k,doc in docs.items()}
    pilot_score = rows(overlap.PILOT.with_suffix('.jsonl'),raw['inputs']['score'])
    model = states.budget(states.pilot_index(raw,pilot_score,traces['pilot']))
    require(model['missing']==698 and sha256(binding.studies.compact(model['bindings'])).hexdigest()==cfg['route']
            and traces['extra'][0]==traces['pilot'][0] and extra['frames']['00000.png']==raw['frames']['00000.png'],
            'Changed pose route or calibration')
    bank = {}
    for name,doc in docs.items():
        score = pilot_score if name=='pilot' else [pilot_score[0],*[desk.pose(i,t) for i,t in model['toFilm']]]
        require(len(score)==len(doc['frames']),'Changed native frame inventory')
        for j,(pose,row,check) in enumerate(zip(score,traces[name],doc['checks'],strict=True)):
            measured = overlap.native.desk.match(pose,j,row)
            require(check.get('frame',check.get('serial'))==j and all(check[k]==pose[k] for k in ('id','view','tick'))
                    and all(check[k]==measured[k] for k in ('diff','boards','readback')),'Changed desk trace')
            if name=='extra' and j==0:
                continue  # Control image. Never part of the cut.
            file = f'{j:05}.png'
            bank[name,j] = Native(Path(doc['capture'])/file,doc['frames'][file],row)
    routes = {}
    for i,slots in model['bindings'].items():
        for t,(name,j) in enumerate(slots):
            key = ('extra',j+1) if name=='missing' else (name,j)
            trace = bank[key].trace
            require(trace['id']==i and states.state(desk.pose(i,t))==states.state(desk.pose(i,trace['tick'])),
                    'Changed held pose')
            if desk.VIEWS[i]==12:
                require((*key,trace['tick'])==overlap.address(i,t),'Mismatched D12 route')
            elif desk.VIEWS[i] in (8,9):
                inset.base.inset.bind(i,t,trace)
            routes[i,t] = key
    require({routes[50,t][1] for t in range(61) if routes[50,t][0]=='extra'}>=set(overlap.FLAGGED)
            and all(bank['extra',j].trace['id']==50 for j in overlap.FLAGGED),'Uncorrected desk flags')
    return routes,bank


# Keep the filmed clipboards. Restore only these native details after
# clearing the old counters, English abbreviations and early answers.
DETAILS = {
    1:(0,748,1080,932), 2:(92,715,372,985), 4:(72,716,358,1001),
    5:(0,700,1080,971), 7:(0,788,1080,889), 10:(0,705,1080,969),
    13:(0,705,1080,969), 15:(0,752,1080,1035),
}


def notes(trace,i,t,arrived=False,lang='ko'):
    """Guide placement in native pixels. No word or result inferred from tick alone."""
    v = desk.VIEWS[i]
    require(v not in (8,9,12) and lang in ('ko','en') and type(arrived) is bool,'Wrong guide')
    s = desk.pose(i,t)
    require(trace['id']==i and states.state(s)==states.state(desk.pose(i,trace['tick'])),'Wrong paper')
    a,b = trace['boards']
    diff = trace['diff']
    words = []
    def tr(ko,en):
        return ko if lang=='ko' else en
    def add(y,text,x=540,width=1016,tint=PAPER):
        words.append((x,y,width,text,tint))
    def sides(y,one,two):
        for x,text,tint in zip((266,814),(one,two),(LEFT,RIGHT)):
            add(y,text,x,504,tint)
    add(588,tr('우리 모형 · 순서대로 도착','Model · in order'),tint=LEFT)
    if v==1:
        add(681,tr('그림 한 장씩 복사해요','Copy one picture at a time'))
        if arrived and s['stack']==6:
            add(1014,tr('6장 합계 · 393,216바이트','6 copies · 393,216 bytes'),tint=RIGHT)
        else:
            add(1014,tr(f"받은 그림 {s['stack']}장",f"Copies received: {s['stack']}"))
    elif v==2:
        add(660,tr('왼쪽 위를 확대해요','Top left, enlarged'))
        add(1024,'(0, 0)',232,340,RIGHT)
        add(773,tr('그림판 한 장','One canvas'),713,636)
        if i==7 and arrived:
            add(861,'128 × 128',713,636,RIGHT)
            add(949,tr('16,384칸','16,384 cells'),713,636)
    elif v in (3,6):
        colour = tr(('빨강','초록','파랑'),('Red','Green','Blue'))
        if v==3:
            keys = (*colour,tr('불투명도','Opacity'))
            values = (*desk.ink.INK,255)
            count = 4 if i>9 or (i==9 and arrived) else 3 if i>8 or arrived else 0
            add(677,tr('한 칸의 색과 불투명도','One cell') if count==4 else tr('한 칸의 색','Colour of one cell'))
            if i>=11 or (i==10 and arrived):
                add(1013,tr('128 × 128 × 4 = 65,536바이트','128 × 128 × 4 = 65,536 bytes')
                    if i==12 and arrived else tr('1칸 · 1바이트씩 4개','One cell · 4 × 1 byte'),tint=RIGHT)
        else:
            keys = (*tr(('가로','세로'),('X','Y')),*colour,tr('굵기','Width'))
            values = a['last']
            count = (0,2,5,6,6)[i-21+int(arrived)]
            add(677,tr('이번에 보낼 점','Point to send'))
            if i==24 and arrived:
                add(1013,tr('2 + 3 + 1 = 6바이트','2 + 3 + 1 = 6 bytes'),tint=RIGHT)
        step = 1044//len(keys)
        for k,(key,value) in enumerate(zip(keys,values,strict=True)):
            x = 18+step//2+k*step
            if k<count:
                add(795,key,x,step-12,LEFT)
                add(883,str(value),x,step-12)
    elif v==4:
        add(660,tr('왼쪽 그림에서','On the left canvas'))
        if i==13:
            if arrived:
                add(820,tr(f'바뀐 칸 {diff}개',f'{diff} cells changed'),690,656,RIGHT)
        elif i>14 or arrived:
            add(781,tr('그대로인 흰 칸','White cells'),690,656)
            add(868,f"{16384-a['ink']:,} / 16,384",690,656,RIGHT)
            if i>15 or i==15 and arrived:
                add(958,tr('같은 바탕이라면?','Same canvas?'),690,656)
    elif v==5:
        add(656,tr('왼쪽 위에서 출발','Start at the top left'))
        if i>=19 or i==18 and arrived:
            add(1020,tr('붓자국 · 3 × 3칸','Mark · 3 × 3 cells') if i==20 and arrived
                else '(64, 12)',tint=RIGHT)
        elif i==18 or arrived:
            add(1020,tr('오른쪽 64칸','64 cells right'),tint=RIGHT)
    elif v==7:
        sides(678,tr('보낸 쪽','Sender'),tr('받은 쪽','Receiver'))
        add(984,tr('같은 연이 완성됐어요','Both kites match') if i==28 and arrived else
            tr(f"받은 점 {b['bytes']//6}개",f"Points received: {b['bytes']//6}"),tint=RIGHT)
    elif v==10:
        add(656,tr('새 실험 · 같은 점 찍기','New test · same points') if i==40 and not arrived
            else tr('양쪽 모두 (10, 10) → (12, 11)','Both (10, 10) → (12, 11)'))
        if i>=41:
            if i==43 and arrived:
                add(1020,tr('가운데 (11, 10.5) · 두 칸 사이','Middle (11, 10.5) · between cells'),tint=RIGHT)
            else:
                add(1020,tr('점선은 보조선','Dashes are a guide') if i==41 and not arrived else
                    tr('한 칸 붓 · 점선은 보조선','1-cell pen · dashes are a guide'))
    elif v==11:
        left = tr('위 칸','Upper cell') if i>44 or arrived else tr('왼쪽','Left')
        right = tr('아래 칸','Lower cell') if i>45 or i==45 and arrived else tr('오른쪽','Right')
        if i>46 or i==46 and arrived:
            left = tr('버림 · 10','Round down · 10')
        if i==47 and arrived:
            right = tr('반올림 · 11','Round up · 11')
        sides(656,left,right)
        add(1020,tr(f'다른 칸 {diff}개',f'{diff} cells differ') if i==47 and arrived else
            tr('가운데 높이 10.5','Middle height 10.5'),tint=RIGHT)
    elif v==13:
        if i>=55 or i==54 and arrived:
            sides(656,tr('그림만','Image only'),tr('그림과 펜 위치','Image and pen'))
        else:
            sides(656,tr('원래 그림','Original'),tr('늦게 들어온 친구','New player'))
        if i==53 and arrived:
            add(1020,tr('12번째 점까지 저장','Saved through point 12'))
        if i==54 and arrived or i==55 and not arrived:
            add(1020,tr('오른쪽 펜 위치 (64, 16)','Right pen (64, 16)'))
        if i==55 and arrived or i==56:
            add(1020,tr(f'다른 칸 {diff}개',f'{diff} cells differ') if i==56 and arrived else
                tr('13번째 점 (64, 41) · 왼쪽 선이 끊겨요','Point 13 (64, 41) · gap on left'),tint=RIGHT)
    elif v==14:
        require(a['content']==b['content'] and len(a['content'])==64 and
                not a['hit'] and b['hit'] and not diff,'Check saved image identities')
        sides(665,tr('처음 받기','First copy'),tr('저장본 있음','Already saved'))
        if i>=60 or i==59 and arrived:
            tag = a['content'][:8].upper()
            add(750,tr(f'같은 해시 · 앞자리 {tag}…',f'Same hash · starts {tag}…'))
        elif i==59 or i==58 and arrived:
            add(750,tr('그림에 붙인 이름표','Image ID'))
        if i==61 or i==60 and arrived:
            def payload(board):
                size = board['imageBytes']
                return tr(f'그림 {size:,}바이트',f'Image {size:,} bytes')
            sides(841,payload(a),payload(b))
        add(941,tr('양쪽 모두 새 점 8개 · 48바이트','Both add 8 points · 48 bytes') if i==61 and arrived
            else tr('12번째 점과 펜 위치를 복원해요','Restore point 12 and the pen'),tint=RIGHT)
    elif v==15:
        if i==65 and arrived:
            require(a['bytes']==120 and b['imageBytes']==65536 and b['laterBytes']==48
                    and a['image']==b['image'] and not diff,'Incomplete replay')
            sides(650,tr('처음부터 20점','Replay 20 points'),tr('그림과 새 점 8개','Image and 8 points'))
            sides(712,tr('120바이트','120 bytes'),tr('65,584바이트','65,584 bytes'))
        elif i==64 and arrived or i==65:
            sides(650,tr('처음부터','From scratch'),tr('저장한 그림부터','From a saved image'))
            sides(712,tr('점 20개','20 points'),tr('그림 65,536바이트','Image 65,536 bytes'))
        elif i==64:
            sides(678,tr('처음부터','From scratch'),tr('저장한 그림부터','From a saved image'))
        else:
            add(678,tr('처음부터 그려 볼까요?','Start at the beginning?'))
    else:
        raise ValueError('Missing desk guide')
    return words


def _rounding(out,draw,trace,pose):
    # The old D11 right-hand border identifies the answer even while that cell is
    # empty. Use the same 5x4 crop as D12 and only outline a measured inked cell.
    for j,(cx,board) in enumerate(zip(desk.BOARD,pose['boards'],strict=True)):
        raw,stats = desk.raster(**board)
        require(sha256(raw).hexdigest()==stats['image']==trace['readback'][j],'Wrong D11 texture')
        patch = Image.frombytes('RGBA',(128,128),raw).crop(overlap.CROP).convert('RGB')
        x,y = int(cx)-159,709
        tint = (LEFT,RIGHT)[j]
        out.paste(tint,(x-5,y-5,x+323,y+259))
        out.paste(patch.resize((318,254),Image.Resampling.NEAREST),(x,y))
        for u in range(1,5):
            k = x+round(318*u/5)
            draw.line((k,y,k,y+253),fill='#8ea1b4',width=2)
        for u in range(1,4):
            k = y+round(254*u/4)
            draw.line((x,k,x+317,k),fill='#8ea1b4',width=2)
        if stats['ink']==3:
            k = y+round(254*(1+j)/4)
            draw.rectangle((x+127,k,x+190,k+63),outline='#d54428',width=5)


def panel(rgb,trace,c,t,arrived=(),lang='ko'):
    i = c['id']
    require(rgb.mode=='RGB' and rgb.size==(1080,1080),'Expected native RGB desk')
    if i in range(31,40):
        return inset.panel(rgb,trace,i,t,arrived,lang)
    if i in overlap.GATES:
        return overlap.panel(rgb,trace,i,t,arrived,lang)
    require(arrived in ((),(c['spokenKo'],)),'Wrong display word')
    words = notes(trace,i,t,bool(arrived) and t>=c['tick'],lang)
    view = desk.VIEWS[i]
    out = rgb.copy()
    out.paste(DARK,(0,552,1080,1080))
    if view in DETAILS:
        box = DETAILS[view]
        out.paste(rgb.crop(box),box)
    draw = ImageDraw.Draw(out)
    if view==11:
        _rounding(out,draw,trace,desk.pose(i,t))
    # Replace the small row numbers. Leave the cell windows and dashes intact.
    if view in (10,11):
        for j,cx in enumerate(desk.BOARD):
            x = int(cx)-204
            out.paste(DARK,(x-41,710,x+41,962))
            for y in (10,11):
                words.append((x,desk.detail(desk.pose(i,t),j,11,y)[1],76,str(y),(LEFT,RIGHT)[j]))
    for x,y,width,word,tint in words:
        u,v = inset.base._box(word,width)
        draw.text((round(x-u),round(y-v)),word,fill=tint,font=overlap.font(43))
    return out.resize((984,984),Image.Resampling.LANCZOS)


class Composer:
    def __init__(self,job,*,game):
        plan = _validate(job)
        self.metrics = layout(plan)
        self._routes,self._bank = resolve()
        self._game = game
        self._cues = deepcopy(job['cues'])
        self._starts = [c['start'] for c in self._cues]
        self._total = job['frames']
        self._current = self._tile_key = self._last = None

    def _panel(self,c,n):
        j = n-c['start']
        if c['shot'].startswith('G'):
            rgb = self._game(c['shot'],c['sourcePts'][j])
            require(rgb.mode=='RGB' and rgb.size==(1080,1080),'Expected 1080 game viewport')
            return rgb.resize((984,984),Image.Resampling.LANCZOS)
        i,t = c['id'],c['clockFrames'][j]
        arrived = (c['spokenKo'],) if n>=c['anchorFrame'] else ()
        if i in inset.PREDICATE and n>=c['resultFrame']:
            arrived += (inset.PREDICATE[i],)
        slot = self._routes[i,t]
        # A static pose may hold across the word, or across the display tick.
        key = (slot,arrived,t>=c['tick'])
        if self._tile_key!=key:
            native = self._bank[slot]
            if self._last!=slot:
                self._rgb = native.read()
                self._last = slot
            tile = panel(self._rgb,native.trace,c,t,arrived)
            require(tile.mode=='RGB' and tile.size==(984,984),'Incorrect annotated panel')
            self._tile_key,self._tile = key,tile
        return self._tile

    def pair(self,n):
        require(type(n) is int and 0<=n<self._total,'Frame out of range')
        c = self._cues[bisect_right(self._starts,n)-1]
        if self._current!=c['id']:
            self._base = label(c)
            self._current = c['id']
        result = self._base.copy()
        if not c['captionStart']<=n<c['captionEnd']:
            result.paste('black',TILE)
        result.paste(self._panel(c,n),PANEL)
        return result

    def frame(self,n,*,captioned=True):
        require(type(captioned) is bool,'Choose a captioned or clean frame')
        stack = self.pair(n)
        return cut.captioned(stack) if captioned else stack.crop(CLEAN)
