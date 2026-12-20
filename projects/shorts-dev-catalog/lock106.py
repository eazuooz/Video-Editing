"""Bind 106's silent, observed game windows to the independent two-camera trial."""
import sys
from pathlib import Path

import dashboard
import narrate
import guide106 as guide
import pilot106 as pilot
import select106 as select
from decisions import check, inventory, planpath
from lock103 import digest
from series import P, Q, R, W, read, sha, store

ROOT = Q/'106'
ARCHIVE = P/'drafts/106-preflight.json'
STUDY = P/'trials/106-observation-v2.json'
STUDY_SHA = '70678cd9d49543b2ff4f320ada1f2709fc18c40df626a8f468a281ea8fce505c'
NOTES = [
    '세 대의 출발 각도가 같다. 성공 표시가 모두 켜진 뒤 화물 색으로 똑바로 선 한 대를 찾는다.',
    '바닥과 받침은 고정된다. 아래 눈금에서 왼쪽 20 cm와 오른쪽 40 cm를 읽는다.',
    '한쪽에서 세 가지씩 고른다. 아래 격자는 아홉 칸이며 선택한 화살표가 달라진다.',
    '수평 보상과 움직임 비용을 분리해 보여 준다. 두 지지대가 25 cm와 35 cm에 이른다.',
    '수평에 도달한 마지막 행동의 표가 먼저 바뀐다. 앞 단계에는 그 값의 일부가 반영된다.',
    '30 cm와 30 cm에서 상판이 수평으로 멈춘다. 높이 조건은 없다.',
    '30 cm와 50 cm의 가운데는 40 cm다. 수평을 요구하지 않아 기울기가 약 18도 남는다.',
    '두 조건을 함께 적용하면 상판이 수평을 이루고 양쪽 모두 40 cm까지 올라온다.',
    '양쪽 기계의 왼쪽 지지대를 10 cm씩 낮췄다. 왼쪽 화면의 기계는 같은 명령을 재생해 30 cm와 40 cm가 된다.',
    '오른쪽 기계는 다시 읽은 길이로 표를 조회한다. 두 지지대 모두 40 cm에 도달한다.',
    '연구 개념도에서 몸을 돌린 뒤 네 발로 짚고 다리를 편다. 이어지는 걸음에서 두 발이 번갈아 들린다.',
    '대각선 발을 번갈아 디딜 때와 한꺼번에 뛸 때 바닥에 닿는 발의 수가 다르다. 끝 거리는 둘 다 48 cm다.',
    '걷기와 뛰기의 현재 접촉과 한 틱 전 접촉을 두 줄로 놓았다. 연속 자세를 비교하는 이유를 보여 주는 개념도다.',
    '처음 세 검사대로 돌아온다. 순서대로 수평만, 높이만, 두 조건 모두를 요구했을 때의 차이가 보인다.'
]
# Keep the same fourteen experiments. Speak the numbers shown on the panel,
# distinguish replay from state feedback, and separate research from the game.
READINGS = {
    3: ('여기 똑같이 기울어진 화물대 세 대가 있어요.', 'Three platforms start at the same tilt.'),
    7: ('왼쪽 받침은 이십 센티미터,', 'Left support, twenty centimeters.'),
    8: ('오른쪽은 사십 센티미터예요.', 'Right, forty centimeters.'),
    12: ('각각 늘리거나, 줄이거나,', 'Each can rise, lower,'),
    13: ('그대로 두는 아홉 가지 조합을 써요.', 'or stay. Nine combinations.'),
    15: ('수평을 맞추면 십이 점을 주고,', 'Level earns twelve points.'),
    19: ('왼쪽은 오 센티미터 올리고 오른쪽은 그만큼 내리면,', 'Left up five, right down five.'),
    20: ('수평이 되면서 점수를 받죠.', 'Now it is level. Score!'),
    21: ('그 점수를 표에 적어 두면,', 'Store a share of that in a table.'),
    22: ('바로 앞 행동에도 일부를 나눠 줄 수 있어요.', 'An earlier move gets credit too.'),
    36: ('두 기계 모두 왼쪽 받침을 십 센티미터 낮춰 볼게요.', 'Drop each left support ten centimeters.'),
    39: ('오른쪽 기계는 매번 받침 길이를 읽어요.', 'The other reads both lengths.'),
    49: ('같은 거리라도 걸음은 다를 수 있어요.', 'Same distance. Same gait?'),
    52: ('그래서 본보기 걸음을 익힌 판별기에,', 'Train a judge on example walks.'),
    53: ('연속된 두 자세를 보여 주고,', 'Show it two poses in a row.'),
    54: ('걸음이 얼마나 닮았는지도 점수에 넣어요.', 'Reward similar movement too.')
}


def source_cuts(study, plan):
    detail = study['frameReview']
    path = ROOT/detail['path']
    assert sha(path) == detail['sha256']
    record = read(path)
    evidence = read(select.survey.EVIDENCE)
    assert study['clip'] == plan['clip'] == evidence['id']
    assert record['method'] == sha(P/'select106.py')
    assert record['source'] == study['source'] == evidence['sha256']
    assert record['evidence'] == study['evidence'] == sha(select.survey.EVIDENCE)
    assert record['study'] == study['study'] == sha(select.STUDY)
    assert record['plan'] == study['draft'] and record['scale'] == detail['ticksPerSecond'] == 1000
    assert not evidence['publicUseConfirmed'] and study['localReviewOnly']
    assert not study['humanApproved'] and not record['continuousPlayback']
    select.verify(path.parent, {}, select.prepare())
    assert all(sha(path.parent/k)==v for k,v in detail['sheets'].items())
    cuts = {}
    for key, count in zip(('G1','G2','G3'), (180,150,432)):
        window = record['shots'][key]
        notes = detail['shots'][key]
        pts = window['pts']
        assert len(pts) == count and all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
        assert all(window[a]==notes[b] for a,b in (
            ('first','first'),('stop','stop'),('startPts','beginPts'),('stopPts','endPts'),
            ('viewport','crop'),('adjacentEqualCrops','adjacentEqual')))
        assert all(pts[t['index']]==t['pts'] for t in notes['anchors'])
        assert window['cues']==[r['id'] for r in plan['lines'] if r['shot']==key]
        # Preserve the source's own duplicate. Do not retime the 1000 Hz packet clock.
        assert window['adjacentEqualCrops']==([80] if key=='G1' else [])
        part = dict(window=key,pts=pts,viewport=window['viewport'],anchors=notes['anchors'])
        cuts[key] = dict(clip=plan['clip'],sha256=study['source'],start=window['start'],
            end=window['end'],frames=count,cuts=[part],observation=notes['observation'],
            limits=notes['scope'],localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    return cuts


def proposal():
    if not __debug__:
        raise RuntimeError('Source checks must be enabled')
    pilot.active()
    assert sha(STUDY)==STUDY_SHA
    study, plan = read(STUDY),read(pilot.draft)
    assert study['n']==plan['n']==106 and plan['status']=='draft'
    assert study['draft']==sha(pilot.draft)==guide.CAPTURE_PLAN
    assert study['reference']==sha(P/'trials/106-reference-listening.json')
    assert len(plan['lines'])==62
    shots = source_cuts(study,plan)
    del plan['gameCandidates']
    plan.update(status='locked',priorPlanSha=study['draft'],contactStudy=STUDY_SHA,
                trialComplete=True,gameShots=shots,credit=study['credit'])
    for row in study['proposedLines']:
        line=plan['lines'][row['id']-1]
        assert line['shot']==row['shot'] and line['shot'].startswith('G')
        line.update(row)
    for idx,(ko,en) in READINGS.items():
        line=plan['lines'][idx-1]
        assert line['shot'].startswith('D')
        line.update(ko=ko,en=en)
    plan['refmap']['B52'][0]='0~8.28초 · G1, D1, D11. 관절이 많은 다리에서 시작한다. 서로 다른 세 가지 성공 결과를 보여 주고 후반에 뒤집힌 경우를 살펴본다.'
    plan['notes'][-1]='게임 장면 세 곳은 시간 순서로 이어지지 않는다. 섬광 뒤 몸을 어떻게 회복했는지 추론하지 않는다. 공개 범위는 미확인이며 로컬 검수에 한정한다.'
    engine=inventory()
    for j,(test,note) in enumerate(zip(plan['experiments'],NOTES,strict=True),1):
        assert test['shot']==f'D{j}' and test['engine']=='Unity'
        test.update(pilot=note,result=note,engineVersion=engine['Unity']['version'],
                    recording='Yamyam106.RecoveryLab106.Run · 1080×1080',
                    settings='위아래 두 시점, 각 1080×540. 높이와 기울기, 발 접촉은 같은 시각의 상태를 쓴다.')
    assert all(v['inputsFound']for v in check(106,plan,engine))
    return plan

def documents():
    plan=proposal()
    review=read(guide.REVIEW)
    folder=W/guide.STEM
    cfg=pilot.inputs('pilot',pilot.frames('pilot'))[0]
    attempt=ROOT/(guide.STEM+'-attempt.json')
    assert read(attempt)==review['config']==cfg
    assert not review['flags'] and not review['finalCapture']
    assert sha(folder/'trace.csv')==review['trace'] and sha(folder/'mesh.csv')==review['assetReport']
    assert len(review['images'])==288 and len(review['sheets'])==18
    assert all(sha(folder/key)==value for lib in ('images','sheets') for key,value in review[lib].items())
    report=guide.verify_overview()
    assert sha(report)==read(P/'trials/106-voice-source-v1.json')['guide']
    overview=read(report)
    assert len(overview['frames'])==32 and not overview['humanApproved']
    asset=read(pilot.receipt)['asset']
    cfg['assets']={asset['path']:asset['sha256'],asset['path']+'.meta':asset['meta']}
    proof=dict(inputs=cfg,capture=folder.as_posix(),frames=review['images'],
               report=guide.CHECK_SHA,attempt=sha(attempt),labels=sha(report),
               guide=report.relative_to(ROOT).as_posix(),contactStudy=STUDY_SHA,
               sampledOnly=True,humanApproved=False,finalCapture=False)
    name=guide.STEM+'.json'
    target=dict(path=name,sha256=digest(proof))
    experiments={x['shot']:dict(engine='Unity',observation=x['pilot'],matchesExplanation=True,
                   capture=target, diagnostics=target) for x in plan['experiments']}
    pilot_doc=dict(planSha=digest(plan),originalPilotPlan=guide.CAPTURE_PLAN,experiments=experiments)
    extra=[dict(path=report.with_suffix('.png').relative_to(ROOT).as_posix(),
                sha256=overview['sheet'],title='폭 375픽셀에서 본 실험 32장')]
    frames=read(STUDY)['frameReview']
    for shot in plan['gameShots']:
        for kind, label in [('detail','세부 장면'),('wide','전체 구도'),('review','연속 표본')]:
            key=f'{shot}-{kind}.jpg'
            extra.append(dict(path=(Path(frames['path']).parent/key).as_posix(),
                              sha256=frames['sheets'][key],title=shot+' · '+label))
    samples={f"{r['frame']:05}.png":f"D{r['view']} · {r['labels'][0]} · {r['frame']}"
             for r in overview['frames']}
    trial=dict(n=106,plan=guide.CAPTURE_PLAN,lockedPlan=digest(plan),proof=name,sha256=digest(proof),
               pilotSha=digest(pilot_doc),samples=samples,extra=extra,
               observation='무음 원본 세 구간과 두 시점의 시험 촬영 288장, 폭 375픽셀 구도 32장을 확인했다. 동일한 출발 상태에서 목표와 명령이 결말에 미치는 영향을 비교한다.',
               remaining='발화·촬영·편집과 완성본 재생 검수 전이다.',localOnly=True,humanApproved=False,fullFilm=False)
    return {ROOT/name:proof, ROOT/'pilot.json':pilot_doc, P/'trials/106.json':trial,planpath(106):plan}


def lock():
    # Publish the plan last. Only the guarded voice job calls this method.
    docs=documents()
    if ARCHIVE.exists() and sha(ARCHIVE)!=guide.CAPTURE_PLAN:
        raise FileExistsError(ARCHIVE)
    for path,value in docs.items():
        if path.exists() and sha(path)!=digest(value):
            raise FileExistsError(path)
    if not ARCHIVE.exists():
        with ARCHIVE.open('xb') as out:
            out.write(pilot.draft.read_bytes())
    assert sha(ARCHIVE)==guide.CAPTURE_PLAN
    for path,value in docs.items():
        if not path.exists():
            store(path,value)
        assert sha(path)==digest(value)
    plan,key=narrate.locked(106)
    assert key==docs[ROOT/'pilot.json']['planSha']
    assert dashboard.samples(dict(draft=plan,sha256=key))
    print('106',key)


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('Read-only. Launch the locked plan through voice106.')
    print('Plan',digest(proposal()))
    if guide.manifest_path().is_file():
        print('Proof',digest(documents()[ROOT/'pilot.json']))
