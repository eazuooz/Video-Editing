"""Sea of Thieves concertina. The rig is our own experiment; the ship footage is observational."""
from functools import lru_cache
from pathlib import Path
from PIL import Image

import catalog_edit as cut
import flight111 as f
import guide111 as guide
import rush111 as rush
from flight111 import ROOT,require
from series import P,read,sha

N=111
GATE=f.GATE
CAPTURE=f.vf.REPORT
CAPTURE_SHA=f.CAMERA
GAME_SHA='61d314537b53aa7976f3e5c3b324494863f73025dd0b8aaa64bcb5ae75da3f2d'
OBSERVED='e3dd14c69a615ea3767d77b87fb61173db3b63abd85cee1a81795acdb55a9185'
SCRIPTS=(*read(P/'trials/111-voice-source-v1.json')['programs'],*f.pickup.INPUTS,
         'clock111.py','flight111.py','test_clock111.py','rush111.py','test_rush111.py',
         'concertina111.py','edit111.py','test_edit111.py','guide111.py','flight106.py','cue100.py',
         'Concertina111.cs.txt','Concertina111V2.cs.txt','ConcertinaRig111.cs.txt',
         'ConcertinaStage111.cs.txt','Concertina111V2.shader.txt','Concertina111.shader.txt',
         'trials/111-native-and-game-review.json','trials/111-original-listening.json')
TITLE=('시 오브 시브즈에서 악기가 줄어도','손이 허공에 뜨지 않는 이유')
QUESTIONS={
    'G1':'화면 오른쪽 손을 보세요',
    'D1':'악기만 작아지면 어떻게 될까요?',
    'D2':'손잡이를 잡을 때 손목은 어디에 있죠?',
    'D3':'어깨에서 손목까지 얼마나 멀어졌죠?',
    'D4':'팔 길이가 같은데 어떻게 더 멀리 닿죠?',
    'D5':'팔꿈치는 어느 쪽으로 굽혀야 할까요?',
    'D6':'손잡이가 움직이면 손목은?',
    'G2':'실제 연주로 돌아가 볼까요?',
    'D7':'팔보다 멀리 있는 손잡이도 잡을까요?',
    'D8':'팔 길이는 그대로 두고 해결하려면?',
    'G3':'다시 오른쪽 손을 보세요',
}
DETAILS={
    2:'직접 만든 모형에서 두 손을 비교해요',3:'손이 미끄러지지 않는 비결은?',
    4:'위는 전체 모습, 아래는 손의 확대 화면',5:'일단 두 손을 맞춰 둡니다',
    7:'처음 손이 있던 자리를 보세요',8:'악기의 한쪽을 기준으로 고정했어요',
    9:'파란 원은 왜 손잡이에서 떨어져 있죠?',12:'손목이 갈 자리를 손잡이와 함께 옮겨요',
    13:'다른 손은 그대로 두고 폭만 바꾸면?',
    16:'팔을 옆에서 보면 어떤 모양일까요?',18:'두 변의 길이는 변하지 않아요',
    19:'주름을 펴면 팔꿈치가 펴져요',21:'같은 악기를 다시 접어 볼게요',
    22:'손목 자리만 정하면 끝일까요?',24:'팔꿈치 각도는 그대로예요',
    26:'팔꿈치 옆에 작은 세모가 보여요',28:'손목 목표와 굽힐 방향을 함께 써요',
    29:'같은 실험에 손목 보정을 켭니다',31:'같은 손잡이를 계속 잡고 있어요',
    32:'악기를 다시 벌려 볼까요?',34:'모형에서 같은 동작을 보면?',
    36:'어깨에서 손목까지 두 길이를 더해요',37:'흰 점과 파란 원을 비교해 보세요',
    38:'손목에서 목표까지 얼마나 남았죠?',39:'악기를 더 작게 만들 필요가 있을까요?',
    40:'주름의 폭은 그대로예요',41:'악기를 다시 연주해 볼까요?',
    43:'우리 모형에서 손이 따라간 이유는?',44:'손목이 닿는 범위 안에 목표를 둬요',
}
REACTIONS={3:'puzzled',25:'puzzled',44:'relief'}
BREAKS={8:'반대편 손은',28:'두 마디를 이렇게 맞추는 게',36:'이 모형의 팔은 다 펴면',
        38:'팔을 다 펴도',41:'주름을 접고 펴도',43:'모형의 손이 손잡이를',44:'목표가 팔이 닿는 곳에'}
SHORT={
    'How does the hand keep its grip?':'How does it keep its grip?',
    'Put the hand outline over the grip.':'Fit the outline to the grip.',
    'The wrist has to reach farther.':'The wrist reaches farther.',
    'Close the bellows and that angle shrinks.':'Fold it. The angle shrinks.',
    'Turn the elbow. Keep the wrist still.':'Fix the wrist. Turn the elbow.',
    'Let’s switch to the smaller instrument again.':'Back to the smaller one.',
    'White is the wrist. Blue is the target.':'White wrist, blue target.',
    'Even as we play, the dot stays in the ring.':'The dot stays inside as we play.',
    'The hand in our demo could follow the grip':'Our model hand followed the grip',
}


def label(c,sub):
    i=c['id']
    return cut.label(TITLE,DETAILS.get(i,QUESTIONS[c['shot']]),sub['ko'],BREAKS.get(i),REACTIONS.get(i))


@lru_cache(maxsize=1)
def marks():
    gate=f.checked(GATE,rush.GATE_SHA)
    timing=f.checked(ROOT/gate['timingPath'],gate['timing'])
    return guide.timing(timing['cues'],ROOT/('blind-'+f.VOICE[:20]))


def samples(cues):
    out=[]
    for c in cues:
        i=c['id']
        pick={0,c['count']-1,c['count']//2}
        if 'sourcePts' in c:
            k,a,b=rush.WINDOWS[c['shot']]
            pick.update(2*(ix-a) for ix in range(a,b) if rush.selected(k,ix))
        else:
            if c['changes']:
                j=c['changes']['frame']
                pick.update((j-1,j))
            if max(c['clockFrames'])>=45:
                pick.update(c['clockFrames'].index(t) for t in (15,45))
        for edge,kind in marks().get(str(i),[]):
            pick.update((edge-1,edge,edge+9))
        out.extend([i,j+c['start']] for j in sorted(pick) if 0<=j<c['count'])
    return out


def file(rec):
    return f.origin(rec['origin'])/f"{rec['indexInOrigin']:05}.png"


def capture():
    report=f.checked(CAPTURE,CAPTURE_SHA)
    require(not report['flags'] and report['method']==sha(P/'verify111.py')
            and len(report['native'])==944 and report['trace']==sha(f.STAGE/'trace.jsonl')
            and all(sha(ROOT/k)==h for k,h in report['sheets'].items()),'Camera evidence changed')
    for j,rec in enumerate(report['native']):
        require(j==rec['frame'] and sha(file(rec))==rec['sha256'],'Changed camera input')
    return report


def inputs():
    scripts=cut.check_sources(N,SCRIPTS)
    plan=f.checked(P/'plans/111.json',f.PLAN)
    engine=capture()
    root,path,meta,rows,_=rush.prepare()
    game=rush.verify(root,path,meta,rows)
    study=f.checked(P/'trials/111-native-and-game-review.json',OBSERVED)
    gate=f.checked(GATE,rush.GATE_SHA)
    job=f.checked(ROOT/gate['timingPath'],gate['timing'])
    require(sha(path)==GAME_SHA==study['gameReceipt'] and study['capture']==CAPTURE_SHA
            and ' '.join(TITLE)==plan['title'].split(' #')[0]
            and {l['shot']for l in plan['lines']}==set(QUESTIONS)
            and game['timing']==gate['timing']==study['timing']
            and job['engineFrames']+len(rows)==job['frames']==5420,'Changed edit')
    moves=guide.timing(job['cues'],ROOT/('blind-'+f.VOICE[:20]))
    require(moves==marks(),'Word marks changed')
    pins=dict(n=N,plan=f.PLAN,voice=f.VOICE,timing=gate['timing'],capture=CAPTURE_SHA,panels=GAME_SHA,
              voiceGate=rush.GATE_SHA,listening=gate,music=sha(cut.M),sources=scripts,marks=moves)
    return plan,job,engine,game,pins


def material(edition,c,n):
    j=n-c['start']
    require(0<=j<c['count'],'Cue index')
    mark=guide.current(edition.pins['marks'],c['id'],j)
    if 'sourcePts' in c:
        row=edition.gameIndex[n]
        require(row['id']==c['id'] and row['shot']==c['shot'] and row['sourcePts']==c['sourcePts'][j],
                'Game changed')
        path=Path(edition.game['base'])/row['file']
        require(sha(path)==row['sha256'],'Changed game input')
        with Image.open(path) as src:
            return guide.game(src.convert('RGB'),row,mark)
    shot,slot,index=c['views'][j]
    rec=edition.engine['native'][index]
    pose=edition.poses[index]
    require(shot==c['shot'] and slot==j and rec['id']==pose['id']==c['id']
            and rec['index']==pose['index'] and rec['view']==pose['view']
            and rec['group']==pose['group'],'Wrong native view')
    path=file(rec)
    require(sha(path)==rec['sha256'],'Changed camera image')
    with Image.open(path) as image:
        panel=image.convert('RGB').resize((984,984),Image.Resampling.LANCZOS)
    return guide.engine(panel,pose,rec,mark)
