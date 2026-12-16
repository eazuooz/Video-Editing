import pilot088 as driver
from pilot088 import *
import narrate, grid088
import math
tested='hinge088-ba900b701410a2f4'
pre='a0df4013795f74820b6cfb6e6da38b275368f7c6c1f50fb15d6eb8e546605d85'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='b5cdafa5533aad8f35d3cacf688ef06c78882a7c12f7520335c1afd274fd516e'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/088-input-v1.json')=='ebfe2739e9a80dae8cbde515d983bed2f81ce12e1269eb88398906846d74f9b6'
    assert all(sha(P/k)==v for k,v in read(P/'trials/088-input-v1.json')['inputPins'].items())
    assert cfg['model']==sha(P/'swing088.py') and cfg['route']==sha(P/'hingemesh088.py') and cfg['motion']==sha(P/'score088.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogHinge088.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot088.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==380 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid088.py')=='7bc4f8741aa9d8ee56a0d46f7556cd20fa22c745850de14d4f1cd1a8ebc0dcf6'
    state=root/'hinge-guide-b5cdafa57bc4f8743e30e642/frames.json'
    assert sha(state)=='0c1d87a72693eb00ba771aaf2a656724c369e1a9bb59ad1b6f14601f382b56ef'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid088.py')
    assert gallery['reviewer']==sha(P/'guide088.py') and gallery['selected']==380
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==11 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from score088 import TICKS,pose
    stats=read(root/(tested+'-record.json'))['stats']
    assert stats['centres']==9120 and stats['frames']==380 and stats['feet']==1520
    assert stats['aligned']==84 and stats['maxError']<.001 and stats['ikError']<.0002
    gap=pose(9,0)['actor']['error']
    assert .105<gap<.115
    assert pose(12,0)['actor']['free']<0 and pose(60,TICKS[60])['actor']['free']<0
    sample=pose(77,TICKS[77])
    angles=[math.degrees(sample[k]['angle'])for k in ('actor','second')]
    assert [round(x)for x in angles]==[90,73]
    return dict(unity=stats,gapMetres=gap,openingDegreesAtTwoSeconds=angles)





def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(88)
    draft=P/'drafts/088-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/088-input-v1.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/8Hj5lBrMTtM/evidence.json')
    from select088 import check_windows
    meta=read(P/'trials/088-scout.json')
    events=root/'motion-7672ab2ffbdd0116/study.json'
    assert sha(events)=='d2476b06448979dc10662e57b4cc28c9cef3c35d563be03c70f14e5708d5079e'
    check_windows(meta,[t//256 for v in study['shots'].values() for t in v['pts']])
    assert sha(D/'game/8Hj5lBrMTtM/game.mp4')==source['sha256']=='e34887d3e51dcb99351259a8d938ce1a61c10f63dc6b6d8f9679f2e3e28e0b5a'
    selection={}
    occupied=set()
    assert study['scale']==15360 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*15360)<=pts<round(z*15360)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        row,=[r for r in info['timing'] if r['shot']==k]
        assert (seq[0],seq[-1],len(seq))==(row['firstPts'],row['lastPts'],row['sourceFrames'])
        assert len(seq)==row['stop']-row['first']
        import timing088
        timing088.validate(seq,timing088.expand(seq))
        assert seq[0]==timing088.stamp(row['first'])
        assert row['frames']==len(timing088.expand(seq))==v['frames']
        assert len(coords['fullFrameHashes'])==len(seq)
        repeats=[i for i,pixel in enumerate(coords['fullFrameHashes']) if i and pixel==coords['fullFrameHashes'][i-1]]
        assert not repeats
        assert len(set(coords['fullFrameHashes']))==len(seq)-len(repeats)
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)
        assert len(set(pixels))==len(pixels)

        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==984 and sum(r['frames']for r in info['timing'])==984
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[2, '그런데 이 문 하나를 여는 게,', 'Why is opening one door'], [3, '게임에선 왜 이렇게 어렵죠?', 'so hard to animate?'], [7, '팔을 뻗어도 안 닿아요.', 'Even at full reach, we miss.'], [8, '손과 손잡이 사이가,', 'The gap to the knob?'], [9, '거의 십일 센티미터죠.', 'Almost eleven centimetres.'], [12, '몸이 문에 파묻히죠.', 'The body clips into the door.'], [14, '몸은 안 겹치고 손은 닿죠.', 'Clear, and still in reach.'], [16, '손만 제자리에 남네요?', 'The hand stays put!'], [18, '원을 그리며 움직여요.', 'It moves in an arc.'], [20, '곧 팔 길이를 넘어 버리죠.', "It's soon out of reach."], [21, '몸도 따라가야 손이 닿고,', 'Move with it to keep contact,'], [22, '지나갈 틈도 생겨야죠.', 'and leave room to pass.'], [23, '담을 짚는 손을 보세요.', 'Watch the hand on the wall.'], [29, '두 발이 제자리를 찾고,', 'Both feet line up,'], [31, '왼손이 어디로 가죠?', 'Where does the left hand go?'], [37, '뒤로 가고 싶으면요?', 'we try to back away?'], [39, '이동 입력을 무시해요.', 'we ignore movement input.'], [42, '짚고도 계속 가죠?', 'Still moving over the rail.'], [45, '팔 동작만 그 위에 얹어요.', 'Layer on an arm motion.'], [46, '먼저 손이 닿는 거리인지 봐요.', 'First, check the reach.'], [48, '팔꿈치가 굽을 쪽을 정해요.', 'Pick a bend direction.'], [50, '거기 맞춰 관절을 굽혀요.', 'Bend the joints to match.'], [51, '이게 역운동학이에요.', "That's inverse kinematics."], [52, '걷는 속도를 반으로 줄이면,', 'At half the walking speed,'], [53, '팔꿈치를 더 펴야 닿아요.', 'the arm must extend farther.'], [61, '어느 쪽에서 오는지 보고,', 'Check the approach side.'], [65, '이 관은 그대로 있죠?', 'The pipe stays put.'], [68, '얼마나 열릴지도 정해요.', 'Set a swing limit.'], [73, '몸이 문에서 떨어져도,', 'Even after contact ends,'], [75, '회전이 더 빨리 줄어들게 하면요?', 'What if it slows faster?'], [77, '문이 덜 열리죠.', 'It opens less.'], [79, '손끝을 가까이 보여 줄 땐,', 'For a close-up,'], [82, '걸음이 끊기지 않게 해요.', 'keep the feet moving.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['민트색 손과 노란 손잡이가 맞은 뒤 노란 고리만 오른쪽으로 멀어진다.', '발 아래 동그라미 두 개가 번갈아 움직이며 노란 자리에 멈춘다.', '어깨에서 팔을 펴도 민트색 고리가 노란색 왼쪽에 남는다.', '거리 표시가 11 cm에서 고정되고 두 고리 사이에 선이 남는다.', '몸이 문에 파고드는 위치까지 가면 고리는 겹친다.', '위에서 본 파란 몸통 원의 테두리가 빨간 문을 넘어갔다.', '몸이 조금 뒤에 멈추고 손의 고리는 손잡이 안에 들어온다.', '닫혔을 때의 위치에 손이 남고 두 점을 잇는 선이 길어진다.', '벌어진 고리 사이로 노란 곡선이 생긴다.', '도달 거리 53 cm를 넘어가며 손잡이까지의 수치 색이 바뀐다.', '민트색 원이 열리고 있는 문을 따라 오른쪽으로 건너간다.', '손이 멀리 있는 상태에서 멈춰 손잡이까지 틈이 또렷하다.', '다리를 따라 어깨도 오른쪽으로 움직이다가 같이 멈춘다.', '문 앞에 오른발과 왼발의 노란 위치가 엇갈려 있다.', '몸과 발이 차례로 오른쪽으로 가 두 자리 위에 멈춘다.', '발이 서 있는 동안 내려왔던 손이 위로 올라가 겹친다.', '발을 먼저 세우고 손을 맞춰 회전 초반까지 따라간다.', '위에서 본 몸통이 노란 발 위치를 지나 반대편에 닿는다.', '손을 대자 뒤로 향한 주황색 화살표가 나타난다.', '주황 화살표가 왼쪽을 가리키는데 몸통은 예정대로 오른쪽으로 간다.', '동작이 끝나고 나서야 이동 가능 표시로 바뀐다.', '손이 아래쪽으로 움직일 때에도 발목 고리가 서로 앞뒤를 오간다.', '다리는 계속 걸으며 손에서 어깨까지의 선이 손잡이로 뻗는다.', '목표 거리가 최대 거리보다 짧아지는 순간이 있다.', '흰 고리가 어깨와 손을 잇는 직선 아래에 놓인다.', '손은 노란 목표로 이동하고 팔꿈치는 그보다 뒤에 남는다.', '노란 손잡이 안의 작은 원과 팔 관절이 같이 움직인다.', '같은 시각에 아래쪽 느린 보행에서 팔꿈치가 더 크게 펴진다.', '손잡이는 멀어지고 팔은 몸 옆으로 내려온다.', '보행자의 팔은 몸 옆에 있고 문은 닫혀 있다.', '버튼을 누른 뒤 몸이 닿기 전에 문이 오른쪽으로 돌아간다.', '오른쪽에서 들어오는 민트색 원을 향해 문이 기운다.', '반대편 보행자의 원에 빨간 문이 겹친다.', '보행자가 왼쪽으로 움직이고 문도 왼쪽으로 먼저 열린다.', '건너편 주황 원 자리까지 문짝이 지나간다.', '문 위쪽의 회전축은 작은 노란 고리에서 벗어나지 않는다.', '문 끝이 표시된 곡선을 따라 95도 가까이 이동한다.', '버튼 없이 다가가 몸통과 문이 맞닿을 때 비로소 회전한다.', '문을 미는 방향이 변하고 각도 수치가 커진다.', '몸통 원과 문 사이로 틈이 늘어나는 동안에도 각도가 올라간다.', '회전이 점차 느려지며 같은 시간에 움직인 양이 줄어든다.', '같은 출발에서 두 화면의 각도가 약 90도와 73도로 갈린다.', '민트색 손이 노란 손잡이에 도착한 뒤 회전할 때까지 붙어 있다.', '몸통이 문 앞에서 서지 않고 바로 건너간다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogHinge088.Run · 1080×1080 · sampled teaching poses',
                 settings='같은 60 Hz 자세에서 전신과 손, 발 또는 평면을 함께 촬영했다. 실황 속 구현은 추정하지 않는다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(88,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/088.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(88)
    evidence=read(root/cap['path'])
    previous=root/'hinge-guide-b5cdafa5bb6a09c93e30e642/frames.json'
    assert sha(previous)=='9ad0bb1f0a64f46f8c96183735896a7366a729d17bb96ddd73f7cacf407c785d'
    assert read(previous)['inputs']==evidence['report']
    review=root/'revised-marks.jpg'
    assert sha(review)=='ae8dffec56520aa8e5759822e269fac86ba5b32a537261911bc1b071bbc9f5e0'








    rec=dict(n=88,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot088.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid088.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score088.TICKS[m['id']] and m['id'] in score088.ENDS},
       extra=[dict(path=f,sha256=v,title='문 열기 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='380장과 양쪽 시점의 관절 및 문 위치를 대조하고 시트 11장을 확인했다. 뒤로 입력, 접근 방향, 거리 1cm 미만, 접촉 종료와 팔꿈치 표시를 고치고 41개 예를 다시 대조했다.',
       previous=dict(guide=sha(previous),sheet=sha(review)),
       guide=dict(driver=sha(P/'grid088.py'),samples=380),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/088.json',rec);print(h)
if __name__=='__main__':lock()
