import pilot091 as driver
from pilot091 import *
import narrate, grid091
import math
tested='stride091-9b480a2bf8ce6742'
pre='2dce743384b7ec5d38ebc117e407fd93f4736f3e32ca63e33f35bac39b98302e'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='24185037c3900f2a531b5ba50dbef9c37ba861382c663557f9ed7c6390d800e2'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/091-input-v1.json')=='0dd4daf7f059bca94fce6fdfaae88cceae25d071565346a6d73fe89ee2417c0e'
    assert all(sha(P/k)==v for k,v in read(P/'trials/091-input-v1.json')['inputPins'].items())
    assert cfg['model']==sha(P/'match091.py') and cfg['route']==sha(P/'hingemesh088.py') and cfg['motion']==sha(P/'score091.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogStride091.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert cfg['driver']==sha(P/'pilot091.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==494 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid091.py')=='7d09d1c15923d7fc4053f23218b62dadbb8260debd18b9fbaf30e5f97c77deff'
    state=root/'stride-guide-241850377d09d1c1a890ae34/frames.json'
    assert sha(state)=='7814b81e9803d3128a3dd18c4c2b504373c1e97c196fc7ca2d9735a78af4942d'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid091.py')
    assert gallery['reviewer']==sha(P/'guide091.py') and gallery['selected']==494
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==14 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from score091 import TICKS,pose
    stats=read(root/(tested+'-record.json'))['stats']
    from score091 import COST,BEST
    from match091 import choose,sample,align
    assert stats['centres']==8892 and stats['feet']==1976 and stats['maxError']<.001
    assert stats['minimumShoeMarkerPixels']>=2300 and stats['ikError']<.00001
    assert len(COST)==72 and BEST==('B',24)
    costs=[round(COST[x,0]*100) for x in 'ABC']+[round(COST[BEST]*100)]
    assert costs==[75,44,14,11] and choose(COST,('C',0))==('C',0)
    delta=math.dist(sample('A',0).right[:3],align(*BEST,0).right[:3])
    assert .088<delta<.089
    planted=pose(87,0)['left']
    assert all(math.dist(planted,pose(87,j)['left'])<1e-6 for j in range(TICKS[87]+1))
    return dict(unity=stats,scores=costs,rightFootDeltaMeters=delta,planted=planted,
        interpretation='원하는 길과 발 자세를 따로 비교했다. 0.4초 뒤부터 이어서 왼발을 고정하고 0.2초간 섞었다.')

















def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(91)
    draft=P/'drafts/091-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/091-input-v1.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/FZysTBC5850/evidence.json')
    from select091 import check_windows
    meta=read(P/'trials/091-scout.json')
    events=root/'motion-59d2155d9285e7e8/study.json'
    assert sha(events)=='94bd09557c28557256004a544bf1da7b4175247889e7e008903ea17f33e47211'
    check_windows(meta,[t//1001 for v in study['shots'].values() for t in v['pts']])
    assert sha(D/'game/FZysTBC5850/game.mp4')==source['sha256']=='dc829752f458f4cfa3824e96aa17c333661cf6321d25a99128ec518da7a8d82b'
    selection={}
    occupied=set();seen=set()
    assert study['scale']==30000 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*30000)<=pts<round(z*30000)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        row,=[r for r in info['timing'] if r['shot']==k]
        assert (seq[0],seq[-1],len(seq))==(row['firstPts'],row['lastPts'],row['sourceFrames'])
        assert len(seq)==row['stop']-row['first']
        import timing091
        timing091.validate(seq,timing091.expand(seq))
        assert seq[0]==timing091.stamp(row['first'])
        assert row['frames']==len(timing091.expand(seq))==v['frames']
        assert len(coords['fullFrameHashes'])==len(seq)
        repeats=[i for i,pixel in enumerate(coords['fullFrameHashes']) if i and pixel==coords['fullFrameHashes'][i-1]]
        assert not repeats
        assert len(set(coords['fullFrameHashes']))==len(seq)-len(repeats)
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)
        assert len(set(pixels))==len(pixels)
        assert not seen.intersection(coords['fullFrameHashes']);seen.update(coords['fullFrameHashes'])
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==492 and sum(r['frames']for r in info['timing'])==984
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[1, '방향을 틀 때, 발은요?', 'And the feet when turning?'], [2, '회전 방향만 보고 이었더니,', 'Just matching the turn…'], [13, '이렇게 화살표로 이어요.', 'Link the boxes with arrows.'], [19, '오른쪽으로 돌 때도 발을 따지면,', 'Split right turns by foot,'], [20, '연결할 선이 더 필요해요.', 'and we need more links.'], [23, '지금 두 발과 가려는 길을 보고,', 'Use both feet and our path.'], [27, '각도가 다른 두 회전을,', 'and two different turns.'], [28, '사진처럼 나눠 볼게요.', 'Mark possible starts.'], [29, '일 초에 서른 장씩 찍으면,', 'At 30 frames a second,'], [30, '영 점 팔 초에 스물네 장이에요.', '0.8 seconds gives 24.'], [31, '세 동작이면 일흔두 장이죠.', 'Three moves give us 72.'], [33, '몸에서 발이 얼마나 떨어졌고,', 'How far from the body?'], [38, '위치와 보는 방향도 적어요.', 'Log position and facing.'], [47, '갈 길은 어떻게 알죠?', 'How can we know the path?'], [48, '지금 입력을 유지한다고 보고,', 'Assume the same input.'], [50, '두 발과 예상 경로를,', 'Take both feet and that path.'], [55, '제곱근에 백을 곱하면,', 'Scale the square root by 100.'], [56, '비교가 쉬운 점수가 돼요.', 'Now compare the scores.'], [69, '조금 지나니 왼발이 닿죠?', 'Later, the left foot is down.'], [70, '길도 맞고 십일 점으로 더 낮죠.', 'Right path and just 11.'], [71, '위치와 방향을 맞추고,', 'Align position and facing.'], [74, '아직 구 센티쯤 차이가 나죠?', 'Still about 9 cm apart.'], [76, '영 점 이 초 동안 섞으면,', 'Blend for 0.2 seconds.'], [80, '바꿔도 겨우 삼 점 줄어요.', 'Switching saves about 3.'], [81, '사 점 넘게 줄 때만 바꾸면,', 'Require a gain over 4.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['몸이 길을 따라 걸을 때 아래 화면에서 두 발이 번갈아 든다.', '방향을 맞춘 직후 노란 원이 점선으로 바뀌고 파란 원이 남는다.', '회전선은 같아도 바닥에 닿는 발이 왼쪽에서 오른쪽으로 갑자기 바뀐다.', '발 높이에서 두 신발의 앞뒤 위치가 뒤집힌다.', '정지 칸에 불이 켜지고 아래에 두 발이 보인다.', '발을 내디디면서 첫걸음 다음 걷기 칸으로 넘어간다.', '몸이 멈추자 뒷발이 따라와 나란히 선다.', '두 발을 위에서 본 화면 위에 네 가지 동작을 표시했다.', '네 칸을 잇는 세 화살표가 보인다.', '앞으로 밀 때 첫걸음과 걷기가 차례로 켜진다.', '놓기 표시 뒤 마지막 칸이 켜지고 두 발이 모인다.', '뒤에서 본 왼발과 오른발의 바닥 표시가 번갈아 켜진다.', '우회전에서 양쪽으로 화살표가 갈라져 왼발과 오른발을 가리킨다.', '위 카메라가 발을 내려다보도록 올라가고 아래에 굽은 길이 보인다.', '현재 두 발 앞쪽에 민트색 길이 늘어난다.', '발을 번갈아 내디디며 목표에 가까운 곡선을 따라간다.', '위에서 보면 두 표식이 곧은 선의 양옆을 따라간다.', '초당 90도와 75도 회전을 차례로 보니 끝점이 다르다.', '한 줄에서 노란 테두리가 지나간 자리에 24칸이 채워진다.', '직진부터 셋째까지 세 줄이 차례로 찬다.', '한 자세를 두 방향에서 멈춰서 본다.', '아래 화면에서 발 옆 화살표와 작은 원이 다르다.', '반 초 뒤 점과 일 초 뒤 점이 경로 위에 차례로 나타난다.', '시간 점 두 곳에서 짧은 흰 화살표가 다른 방향을 가리킨다.', '노란색은 발, 파란색은 이동 경로로 한 줄에 나란히 놓인다.', '아래쪽에는 열두 칸과 여덟 칸을 합한 수가 표시된다.', '현재의 발 앞에 오른쪽으로 휘는 목표 경로가 나타난다.', '왼발 아래 노란 원이 실선이고 오른발은 떠 있다.', '아래에서 두 발 위치만 보인다.', '두 표식 앞에 굽은 선이 자라나 끝에 점이 두 개 생긴다.', '양발과 경로를 저장했던 순서대로 그래프가 나뉜다.', '예상 경로 아래에 직진과 두 회전 후보가 놓였다.', '직진과 비교하니 발의 차이는 0이고 오른쪽 경로 칸들에 막대가 생긴다.', '직진 75점, 둘째 44점, 셋째 14점이 보인다.', '같은 눈금으로 나타내니 노란색 막대가 가장 짧다.', '노란색 직선이 민트색 곡선과 점점 멀어진다.', '곡선은 겹치지만 첫 순간 파란 오른발이 닿는다.', '세 번째 회전을 보며 첫 장의 점수가 셋 중 가장 작은 것을 확인한다.', '둘째 줄에서 시각이 바뀌면서 발이 바뀐다.', '각 후보의 막대 높이가 다른 세 줄을 모두 훑는다.', '둘째 줄 열두 칸 뒤에서 노란 왼발이 다시 바닥에 닿는다.', '0.4초에 선택된 칸이 셋째 첫 장보다 낮다.', '두 발이 회전선의 출발점에 맞춰졌다.', '그 자리에서 출발해 곡선을 따라 돌아간다.', '발 높이에서 오른발의 이전 위치와 다음 위치에 두 원이 보인다.', '자세를 한 번에 바꾸니 오른발이 갑자기 움직인다.', '아래 막대가 0에서 100퍼센트까지 차면서 새 자세로 넘어간다.', '셋째 동작의 노란 길과 목표선이 비슷하게 휜다.', '14점과 11점의 두 막대가 보인다.', '4점보다 작은 차이라 셋째 표시가 남고 그대로 돈다.', '처음처럼 지지하는 발이 노란색에서 파란색으로 튄다.', '이번에는 같은 자리에 노란 왼발이 남고 오른발만 앞으로 나간다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogStride091.Run · 1080×1080 · sampled teaching poses',
                  settings='상체와 두 발의 동작을 후방, 측면, 위쪽에서 비교한다. 수치와 실험은 자체 모형에만 해당한다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(91,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/091.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(91)
    evidence=read(root/cap['path'])
    prior=root/'stride-guide-2418503739392298a890ae34/frames.json'
    assert sha(prior)=='275020ccc45e9a5a0e3c808bcf21a21a047b93c599bf55dc1ab7cc930e9a5836'

    rec=dict(n=91,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot091.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid091.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score091.TICKS[m['id']] and m['id'] in {l['id']for l in p['lines']if l['shot'].startswith('D')}},
       extra=[dict(path=f,sha256=v,title='걸음과 회전 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='494표본을 14장으로 대조했다. 순서표가 신발을 덮던 위치를 바꾸고 회전 가지와 점수 막대를 수정했다. 변경된 11장을 다시 확인하고 나머지 3장은 바이트 일치를 확인했다.',
       previous=dict(guide=sha(prior),changes=['동작 칸을 위로 옮김','우회전 두 가지 표시','비교표 배경 통일','탐색 시각을 후보 간격에 맞춤']),
       guide=dict(driver=sha(P/'grid091.py'),samples=494),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/091.json',rec);print(h)
if __name__=='__main__':lock()
