"""The real float is an observation. Only the original shell experiment displays test positions."""
from pathlib import Path
from PIL import Image

import catalog_edit as cut
import labels114 as labels
import pickup114
import rush114 as rush
from rush114 import clock, native, ROOT, require
from series import P,W,read,sha


N=114
GATE=clock.REPORT
CAPTURE=labels.BEFORE
CAPTURE_SHA=labels.CHECK
GAME_SHA='dfb5082d22fc2c360b76bc737e67a5145bd615a1e8f36514b44a673dc81faf70'
OBSERVED='1ef2b3d26375a6e625804e7f1d2eb671a8af5db027bf57f20574872b0455d854'
STUDY=P/'trials/114-native-and-game-review.json'
PLAN=clock.source.pinned(P/'plans/114.json',clock.PLAN)
TITLE=tuple(PLAN['header'])
QUESTIONS=PLAN['questions']
BREAKS={int(k):v for k,v in PLAN['breaks'].items()}
SHORT={**PLAN['short'],'See that float?':'See a float?'}
SCRIPTS=tuple(sorted(set((*read(P/'trials/114-voice-source-v1.json')['programs'],*pickup114.INPUTS,
    *native.film.PROGRAMS,'recover_film114.py','readback114.py','test_readback114.py','rush114.py',
    'test_rush114.py','labels114.py','test_labels114.py','shell114.py','edit114.py','test_edit114.py',
    'trials/114-camera-source-v1.json','trials/114-native-and-game-review.json',
    'trials/114-observation-v3.json','trials/114-original-listening.json','trials/114-voice-edit-1.json'))))
DETAILS={
    1:'아래 확대 화면에서 찌를 보세요',2:'찌가 물에 닿는 순간을 어떻게 알죠?',
    3:'직접 만든 수조에서 해 볼게요',4:'빨간 판에 구슬 중심이 닿아야 켜져요',
    7:'위는 공중, 아래는 물속이에요',8:'한 번 계산할 때 얼마나 움직일까요?',
    11:'한 걸음에 네 칸에서 한 칸으로',12:'차이만큼만 빼면 어떻게 될까요?',
    13:'차이보다 조금 더 빼면?',15:'차이의 두 배를 빼면?',
    18:'빼는 양에 한도를 두면 어떨까요?',19:'이제 방향도 속도도 맞아요',
    20:'수면 위 한 칸에서 시작해요',22:'어디까지 살펴야 판에 닿을까요?',
    24:'수면까지 한 칸 가는 데 걸린 시간은?',25:'남은 시간은 얼마나 될까요?',
    26:'물속에서는 한 걸음에 한 칸이에요',27:'두 번째 걸음 끝의 깊이는?',
    28:'다음 끝점은 벌써 판 아래예요',30:'두 끝점을 선으로 이으면?',
    31:'구슬 중심이 판에 닿는 순간을 보세요',33:'물속 세 칸까지 살피면?',
    34:'물속 한 칸까지만 살피면?',36:'아래 세 수조에 동시에 떨어뜨려요',
    38:'다시 실제 낚시찌를 보세요',39:'확대하면 판정 위치까지 보일까요?',
    41:'흰 점과 노란 구슬을 비교해 보세요',42:'그림을 한 걸음 늦게 보여 주면?',
    43:'흰 점이 빨간 판에 닿았어요',44:'그림도 같은 시각으로 맞춰 볼게요',
    46:'물보라가 생기는 순간을 보세요',47:'불이 켜지는 순간은 언제인가요?',
}
REACTIONS={6:'puzzled',29:'puzzled',40:'puzzled',45:'relief'}


def label(c,sub):
    i=c['id']
    return cut.label(TITLE,DETAILS.get(i,QUESTIONS[c['shot']]),sub['ko'],BREAKS.get(i),REACTIONS.get(i))


def samples(cues):
    out=[]
    for c in cues:
        i=c['id']
        keys={0,c['count']//2,c['count']-1}
        if 'sourcePts' in c:
            name=c['shot']
            a=clock.CUTS[name][0]
            left,right=rush.RINGS[name]
            for j in range(c['count']):
                k=a+(j+c['sourceOffset'])//2
                if k in (left-1,left,right-1,right) or j%12==0:
                    keys.add(j)
        else:
            ticks=c['clockFrames']
            for k in sorted({15,30,45,*native.film.score.EXTRA.get(i,())}):
                if k in ticks:
                    keys.add(ticks.index(k))
            if c['changes']:
                j=c['changes']['frame']
                keys.update((j-1,j,j+1))
        out.extend([i,c['start']+j] for j in sorted(keys) if 0<=j<c['count'])
    return out


def inputs():
    scripts=cut.check_sources(N,SCRIPTS)
    study=clock.source.pinned(STUDY,OBSERVED)
    meta,job,rows,_,mapping=native.inputs()
    report=clock.source.pinned(CAPTURE,CAPTURE_SHA)
    require(not report['flags'] and study['passed'] and study['capture']==CAPTURE_SHA
            and report['timing']==meta['timing']==study['timing'] and len(report['probes'])==1663,
            'Review the 114 screen check')
    signs=clock.source.pinned(ROOT/study['correctedPath'],study['correctedSigns'])
    require(signs['source']==sha(P/'labels114.py') and signs['review']==CAPTURE_SHA
            and signs['negativeByView']=={'5':61,'8':19},'Check signed labels')
    for i,((path,hashes,pair),entry,row) in enumerate(zip(mapping,report['probes'],rows,strict=True)):
        require(entry['index']==i and entry['source']==meta['layout'][i] and entry['id']==row['id']
                and entry['tick']==row['tick'] and sha(path)==entry['sha256']==hashes[path.name],
                'Changed Unity source')
    root,path,details,slots,_,_=rush.prepare()
    game=rush.verify(root,path,details,slots)
    require(sha(path)==GAME_SHA==study['gameReceipt'] and game['timing']==study['timing']
            and job['frames']==6005 and job['engineFrames']==5685 and len(slots)==320,
            'Wrong game timing')
    job=dict(job,score='tank114-combined-'+job['scoreSha'][:16]+'.jsonl')
    require(sha(W/job['score'])==job['scoreSha'],'Combined pose list')
    gate=clock.source.pinned(GATE,clock.GATE)
    pins=dict(n=N,plan=clock.PLAN,voice=clock.VOICE,timing=meta['timing'],capture=CAPTURE_SHA,panels=GAME_SHA,
              voiceGate=clock.GATE,listening=gate,music=sha(cut.M),sources=scripts,signs=study['correctedSigns'])
    return PLAN,job,mapping,game,pins


def material(edition,c,n):
    j=n-c['start']
    require(0<=j<c['count'],'Wrong frame')
    if 'sourcePts' in c:
        r=edition.gameIndex[n]
        require((r['id'],r['shot'],r['sourcePts'])==(c['id'],c['shot'],c['sourcePts'][j]),'Wrong fishing insert')
        path=Path(edition.game['base'])/r['file']
        require(sha(path)==r['sha256'],'Game panel changed')
        with Image.open(path) as source:
            return source.convert('RGB')
    shot,slot,index=c['views'][j]
    row=edition.poses[index]
    require(shot==c['shot'] and slot==j and row['id']==c['id'] and row['tick']==c['clockFrames'][j],
            'Pose does not match the cue')
    path,hashes,pair=edition.engine[index]
    require(sha(path)==hashes[path.name],'Camera changed')
    with Image.open(path) as raw:
        rgb=labels.view.screen(raw,pair)
    return labels.panel(rgb,row,pair)
