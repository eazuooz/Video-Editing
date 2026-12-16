import pilot089 as driver
from pilot089 import *
import narrate, grid089
import math
tested='mist089-7458eea4205aa785'
pre='8348c57b4836f10432fee73b4bab75e9180a7b8ad8cd92ecfb7505686895c7c9'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='37623535d61fb271ee4a5f5787872b8940f59d52a4c17817632b5a3ff66cdbd9'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/089-input-v2.json')=='a3f8e7f18ec9893530e36ae1df69e212a2ada119c12ed1cc0992427fbc0b7099'
    assert all(sha(P/k)==v for k,v in read(P/'trials/089-input-v2.json')['inputPins'].items())
    assert cfg['model']==sha(P/'mist089.py') and cfg['route']==sha(P/'farm089.py') and cfg['motion']==sha(P/'score089.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogMist089.cs.txt')
    assert cfg['shader']==sha(editor/'Mist089.shader')==sha(P/'Mist089.shader.txt')
    assert cfg['driver']==sha(P/'pilot089.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==375 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid089.py')=='95175bf5f2b144a452f722a4d411225a4f16119c65a03aee657e2bf4987d5d6b'
    state=root/'mist-guide-3762353595175bf5bec5dff0/frames.json'
    assert sha(state)=='5d27407eece539709376dd55fdac85fd385e1347267414a0df571c92e7a66bca'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid089.py')
    assert gallery['reviewer']==sha(P/'guide089.py') and gallery['selected']==375
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==11 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from score089 import TICKS,pose
    stats=read(root/(tested+'-record.json'))['stats']
    assert stats['checks']==2250 and stats['worst']<.0001 and stats['minMargin']>=126
    lit=stats['transmittedRGB']
    assert lit['27'][0]>lit['29'][0]>lit['31'][0] and lit['31']==lit['32']
    transmission=[math.exp(-.5*i) for i in range(3)]
    assert [round(100*t) for t in transmission]==[100,61,37]
    return dict(unity=stats,transmission=transmission,
        interpretation='화면의 색에는 안개 자체의 색도 섞인다. 밝기 표시는 등에서 직접 오는 빛의 비율이다.')














def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(89)
    draft=P/'drafts/089-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/089-input-v2.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/yDpw9_oe1Eg/evidence.json')
    from select089 import check_windows
    meta=read(P/'trials/089-scout.json')
    events=root/'motion-6377c125bad00c03/study.json'
    assert sha(events)=='f63becae7854a9e935557c3ee53a6b8dcfeb7dafc93c204cf8e578bd94f4128d'
    check_windows(meta,[t//1001 for v in study['shots'].values() for t in v['pts']])
    assert sha(D/'game/yDpw9_oe1Eg/game.mp4')==source['sha256']=='7fca948f2dcb234a3bc7b94bedb6f41bb3c828bed1d52cc74ecd05ceeb65ef9b'
    selection={}
    occupied=set();seen=set()
    assert study['scale']==60000 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*60000)<=pts<round(z*60000)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        row,=[r for r in info['timing'] if r['shot']==k]
        assert (seq[0],seq[-1],len(seq))==(row['firstPts'],row['lastPts'],row['sourceFrames'])
        assert len(seq)==row['stop']-row['first']
        import timing089
        timing089.validate(seq,timing089.expand(seq))
        assert seq[0]==timing089.stamp(row['first'])
        assert row['frames']==len(timing089.expand(seq))==v['frames']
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
    assert len(occupied)==948 and sum(r['frames']for r in info['timing'])==948
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[3, '벽 바로 뒤엔 파란 등이,', 'Just behind the wall, a blue light.'], [4, '저쪽 문 옆엔 노란 등이 있죠.', 'By the door, a yellow one.'], [5, '어느 쪽이 먼저 흐려질까요?', 'Which will fade first?'], [16, '이런 안개를 그리려면,', 'To draw mist like this,'], [19, '그 안개가 빛을 얼마나 가릴까?', 'How much light will it block?'], [20, '빛부터 따라가 볼게요.', "Let's trace the light."], [24, '선을 따라 한 걸음씩 가며,', 'Step along the line.'], [29, '백 중에 예순하나쯤 남아요.', 'About 61 out of 100 remain.'], [31, '남은 빛이 또 줄어들죠.', 'The remaining light dims again.'], [32, '서른일곱쯤 남네요.', 'About 37 remain.'], [34, '가장 가까운 칸만 읽으면,', 'Use only the nearest cell,'], [38, '위아래와 앞뒤도 섞으면,', 'Blend along all three axes.'], [43, '안개가 일렁여요.', 'The mist ripples.'], [48, '출발점은 영 점,', 'Start at zero.'], [49, '옆으로 한 칸에 이 점,', 'Two points per horizontal step.'], [50, '위아래로는 삼 점씩 줘요.', 'Three per vertical step.'], [52, '한 걸음마다 점수를 더해요.', 'Add the cost of each step.'], [55, '더 싼 길을 찾으면 값을 바꿔요.', 'Update any cheaper route.'], [58, '우리 모형에선 벽이 막혀서,', 'Our model blocks the wall.'], [61, '두 점씩 더하면 열네 점이죠.', 'Two each makes fourteen.'], [64, '그래서 먼 등이 먼저 흐려져요.', 'The farther light fades first.'], [67, '각각 이백사십 칸만 채워요.', 'Fill 240 cells in each space.'], [78, '그 주변만 둥글게 비워요.', 'Clear a radius around it.'], [80, '어디에 얼마나 남느냐에 따라,', 'Where and how much mist remains'], [81, '보이는 빛도 달라져요.', 'changes how much light gets through.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['천장까지 벽이 올라오자 아래 평면에서 벽이 한 줄로 이어진다.', '파란 등은 벽 바로 너머에 있고 노란 등은 열린 문 옆에 있다.', '두 색 고리를 남긴 채 분무기와 두 등의 위치가 평면에 드러난다.', '밑의 작은 상자들이 늘어날수록 위쪽 화분 뒤 유리가 뿌옇게 가려진다.', '확대한 한 칸의 밑에서 위로 밝은 부분이 차며 농도가 1이 된다.', '안개가 벽의 왼쪽에 차도 오른쪽은 비어 있다.', '문 너머에 흰 칸이 생기고 노란 등이 파란 등보다 먼저 흐려진다.', '아래의 덩어리 한가운데에 구멍이 열리며 꽃이 보인다.', '잎과 줄기가 틈 안에 보이고 양옆은 흐리다.', '온실은 뿌옇게 보이지만 밑에서는 낱개의 상자가 구분된다.', '아래에는 칸의 배열이, 위에는 그 너머로 보이는 꽃이 남는다.', '위쪽 등 중심을 잡고 아래에 눈과 화면 면을 따로 보인다.', '하늘색 선이 눈에서 화면을 지나 노란 등까지 연결된다.', '점이 안개 구간을 통과하면서 위의 등이 어두워진다.', '표본을 찍는 곳이 오른쪽으로 옮겨가고 등에서 오는 빛이 줄어든다.', '등이 밝고 남은 빛은 100이다.', '아래쪽 얇은 한 칸이 다 차자 값이 61에 멎는다.', '두 번째 칸이 더해지며 61에서 37로 줄어든다.', '두 칸을 다 지나온 밝기가 처음의 37퍼센트 정도다.', '작은 육면체를 쌓은 것처럼 흰 윤곽에 턱이 보인다.', '선 양끝의 두 점 사이에서 중간값을 가리킨다.', '여덟 점이 잡히며 위쪽 흰 턱들이 부드러워진다.', '아래쪽 면에는 밝기 변화가 적고 위에는 매끈한 안개가 보인다.', '흰 상자들 사이에 더 짙은 칸이 생기며 꽃이 부분적으로 드러난다.', '밝고 어두운 무늬가 옮겨가며 해바라기의 선명도가 달라진다.', '온실 칸막이와 두 등이 처음 자리로 돌아온다.', '짧은 선은 벽을 가로질러 파란 등으로 이어진다.', '출발 칸에서 옆 칸으로 화살표가 한 번 움직인다.', '같은 출발점 위에 세로 방향 화살표가 생긴다.', '벽 쪽으로는 밝아지지 않고 옆으로 두 칸을 지난 합이 4가 된다.', '옆 칸부터 빛이 번지며 위쪽 후보도 구분된다.', '같은 칸까지 바로 가는 한 걸음과 돌아가는 세 걸음의 차이가 보인다.', '아래 흰 영역이 벽을 따라 커지다 문턱을 건넌다.', '출발점부터 노란 등까지 연결되는 순간 비용은 14다.', '문 뒤에서 파란 등 쪽으로 흰 칸이 더해진다.', '비용이 22에 이르면 파란 등까지 하얀 칸이 닿는다.', '문 쪽 노란 등 뒤로 안개가 먼저 들어올 때 파란 등 부근은 맑다.', '위쪽 넓은 공간과 아래쪽 좁은 공간 모두 열두 칸에서 비교한다.', '두 공간의 칸 수가 함께 늘어 240에서 멈춘다.', '위에서는 위아래와 좌우 모두에 밝은 칸이 붙는다.', '위쪽 가로 끝에 고리가 찍히고 여섯 칸으로 표시된다.', '아래에서는 두 긴 벽 사이에만 밝은 칸이 남는다.', '둘 다 240칸인데 아래 끝의 고리가 더 멀고 수치는 열 칸이다.', '안개에 가려진 등이 흰 칸들 뒤로 흐리게 남는다.', '가운데 줄이 없어지자 양옆으로 길게 열린 틈에서 등이 보인다.', '왼쪽 송풍기가 보이고 격자는 아직 채워져 있다.', '한 점 주위에 둥근 틈이 열리고 해바라기와 등이 드러난다.', '가운데 빈자리가 메워지며 다시 등이 흐릿해진다.', '두 선이 지나간 칸 수가 달라 위에서도 밝기 차이가 보인다.', '같은 온실에서 문 옆 등과 벽 뒤 등의 서로 다른 선명도가 다시 보인다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogMist089.Run · 1080×1080 · sampled teaching poses',
                 settings='온실과 같은 시각의 격자 또는 광선 단면을 함께 촬영했다. 실황에서 발헤임의 구현을 추정하지 않는다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(89,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/089.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(89)
    evidence=read(root/cap['path'])
    prior=root/'mist089-7948e075033ee58e-record.json'
    assert sha(prior)=='6239c716eeb2596a082d4efc26a6552f5f4577272c7a1e88d8abdb63f7b006b3'











    rec=dict(n=89,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot089.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid089.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score089.TICKS[m['id']] and m['id'] in {l['id']for l in p['lines']if l['shot'].startswith('D')}},
       extra=[dict(path=f,sha256=v,title='온실의 안개 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='두 번째 촬영의 375개 표본과 11장 시트를 대조했다. 길게 열린 틈과 둥근 틈 너머의 등, 막힌 벽과 통로, 빛의 감소, 덩어리의 잘림과 점 표시를 확인했다.',
       previous=dict(capture=sha(prior),changes=info['changes']),
       guide=dict(driver=sha(P/'grid089.py'),samples=375),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/089.json',rec);print(h)
if __name__=='__main__':lock()
