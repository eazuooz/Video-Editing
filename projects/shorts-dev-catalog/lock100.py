"""Bind reviewed frames, game footage and narration to the same mail van experiment."""
from series import P, O, Q, W, D, R, sha, read, store
from decisions import planpath, inventory, check
from production_scope import excluded
from pathlib import Path
import pilot100
import timing100
import narrate

root=Q/'100'
stem='van100-af797288a9d5fac9'
old='van100-6a4dcae2b1c30bee'
folder=W/stem
guide=root/'guide-0b737f0e1e36e43ad9cd38dd'
focus=root/'focus-5d8df2ba5c791a28'
draft=P/'drafts/100-pilot.json'


def once(path, value):
    if not path.exists():
        store(path,value)
    if read(path)!=value:
        raise ValueError('Review the existing artifact '+str(path))
    return dict(path=path.name,sha256=sha(path))


def source_cuts(spec):
    study=read(P/'trials/100-shot-study.json')
    log=root/'contact-11fe706e77afbdbf/frames.json'
    close=focus/'report.json'
    assert sha(close)=='f001e67bd19095ede7bc34556bdb7a55c94927b95997a68c54988df665fbea28'
    panels=read(close)
    assert panels['method']==sha(P/'vanfocus100.py')
    assert study['plan']==sha(draft) and sha(log)==study['fullFrameLog']==panels['contact']
    video=D/'game'/spec['clip']
    ev=read(video/'evidence.json')
    windows=read(log)
    assert sha(video/ev['name'])==windows['source']==ev['sha256']
    assert windows['scale']==1000
    cuts={}
    unique=set()
    for k,v in spec.pop('gameCandidates').items():
        window=windows['shots'][k]
        assert sha(log.parent/window['review'])==window['sheet']
        assert sha(focus/(k+'.jpg'))==panels['sheets'][k]
        lo,hi=window['firstFrame'],window['endExclusive']
        pts=window['pts']
        assert pts==list(timing100.observed()[lo:hi])
        assert len(pts)==len(set(window['pixels']))==102
        unique.update(window['fullFrameHashes'])
        timing100.validate(pts,timing100.expand(pts))
        assert len(timing100.expand(pts))==v['frames']==204
        start,stop=v['rangeSeconds']
        assert round(start*1000)==pts[0] and round(stop*1000)>pts[-1]
        cuts[k]=dict(clip=ev['id'],sha256=ev['sha256'],start=pts[0]/1000,end=timing100.stamp(hi)/1000,
             cuts=[dict(window=k,pts=pts,viewport=window['viewport'])],frames=204,
             observation=v['observation'],localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(cuts)==8 and len(unique)==816
    return cuts


def experiment():
    attempt=root/(stem+'-attempt.json')
    report=root/(stem+'-review.json')
    assert sha(report)=='0b737f0e20d5b2072b5629f7d15091f50f4d29730a59f4c5b88cdf292f49ea9f'
    cfg=read(attempt)
    prior=read(root/(old+'-attempt.json'))
    assert {k for k in cfg if cfg[k]!=prior[k]}=={'source'}
    assert sha(pilot100.editor/pilot100.file)==cfg['source']==pilot100.digest(pilot100.stage_source())
    rows=pilot100.frames('pilot')
    assert pilot100.inputs('pilot',rows,pilot100.file+'.txt')[0]==cfg
    results=read(report)
    assert results['config']==cfg and not results['flags'] and results['minEdge']>47
    assert sha(folder/'trace.csv')==results['trace']
    assert sha(folder.with_suffix('.jsonl'))==cfg['score']
    assert len(results['images'])==len(rows)==239
    assert all([r['id'],r['view'],r['tick']]==k for r,k in zip(rows,results['keyframes'],strict=True))
    frames={f'{i:05}.png':h for i,h in enumerate(results['images'])}
    assert all(sha(folder/k)==h for k,h in frames.items())
    file=guide/'frames.json'
    labels=read(file)
    assert labels['inputs']==sha(report) and labels['driver']==sha(P/'guide100.py')
    assert labels['reviewer']==sha(P/'gallery100.py') and labels['selected']==239
    assert len(labels['sheetHashes'])==20 and all(sha(guide/k)==h for k,h in labels['sheetHashes'].items())
    assert set(r['view'] for r in rows)==set(range(1,41))
    assert all({k:v for k,v in a.items() if k not in ('id','hideWheels')}==
               {k:v for k,v in b.items() if k not in ('id','hideWheels')} and not a['hideWheels'] and b['hideWheels']
               for a,b in zip(rows[:5],rows[5:10],strict=True))
    asset=read(P/'trials/100-van.json')
    inputs=dict(cfg,assets={asset['path']:cfg['asset'],asset['path']+'.meta':cfg['meta']})
    return dict(inputs=inputs,frames=frames,capture=folder.as_posix(),trace=results['trace'],report=sha(report),
                labels=sha(file),prior=sha(root/(old+'-review.json')),minEdge=results['minEdge'],humanApproved=False),labels


observations = """뒤에서 비스듬히 본 우편차의 두 바퀴가 보였다가 같은 주행에서 사라진다. 아래에는 두 앞축이 남고 같은 시점에 오른쪽이 올라간다.
불투명한 차체를 걷어 낸 자리에 네 점이 보인다. 아래에는 노란 쪽의 높은 턱이 보인다.
오른쪽 앞바퀴 중심을 지나는 노란 선이 바닥에 닿는다.
위에서 비스듬히 보자 흰 지붕 선 아래에 네 바퀴의 측정 위치가 순서대로 드러난다.
앞쪽의 파랑과 노랑 스프링이 양쪽 지지대를 잇는다.
오른쪽에만 노란 단이 생기며 높이가 0에서 8 cm가 된다.
오른쪽의 눌림은 20.3 cm, 왼쪽은 12.3 cm다.
오른쪽 힘이 4863 N일 때 왼쪽은 2943 N이다. 이어서 흰 선의 오른쪽이 올라간다.
양쪽에 같은 턱을 두면 옆으로 기운 각도는 0도에 머문다.
턱을 지나도 흰 막대가 오른쪽 위와 아래로 계속 기운다.
빨간 화살표가 위아래로 바뀌고 차가 다시 수평에 가까워진다.
둥근 테두리가 먼저 턱 모서리에 닿는다.
테두리가 턱에 닿았는데 아래 바퀴의 파란 선은 여전히 낮은 바닥을 짚는다.
위 바퀴가 올라가는 동안 아래는 턱과 겹친다. 가운데가 지나면 두 높이 모두 8 cm가 된다.
위 바퀴의 표시는 회전하고 아래 노란 표시는 고정된다. 축 높이는 같다.
한 바퀴의 네 지점과 회전량을 함께 보여 준다.
윗바퀴 한 바퀴마다 아래 막대가 2 m씩 늘어난다.
표시 여섯 개가 채워졌을 때 예상 거리는 12 m다.
실제 이동 표시가 10 m에 멈춘다. 12 m 예상선과의 간격은 2 m다.
오른쪽 앞바퀴에서 파란 화살표가 곧게 뻗고 그 아래 바퀴를 확대한다.
노란 이동 화살표가 파란 방향의 오른쪽으로 벌어진다.
노란 화살표가 오른쪽에 있을 때 초록색 힘은 왼쪽을 향한다.
아래 그래프가 8도에서 꼭대기에 도달한다.
16도까지 벌리자 점의 높이가 최대치의 60%로 낮아진다.
처음엔 두 차의 지붕이 같은 각도로 기운다.
아래 차에만 힘의 화살표가 길어지고 기울기가 작아진다.
기본 차는 15도, 아래는 5도다.
두 차 모두 초속 10 m에서 6 m로 줄어든다.
위는 6 m/s, 아래는 8 m/s가 된다.
지붕 양 끝의 두 점은 차체와 함께 기울고 선은 그대로다.
외피가 투명해지고 차 앞쪽과 지붕 모서리의 점이 드러난다.
연결부 오른쪽에 외력이 가해지면서 이웃 점을 향한 힘도 보인다.
둘레의 점 24개와 중심부가 연결돼 있다.
눌러 주자 접점이 하나에서 다섯으로 늘어나고 바닥이 평평해진다.
힘을 1 kN까지 줬다가 놓으면 95 cm에서 100 cm로 돌아온다.
2 kN을 지나자 연결 색이 바뀐다.
3 kN에서 현재 길이는 75 cm, 힘을 뺀 뒤의 기준 길이는 90 cm다.
힘을 빼도 두 점 사이는 90 cm에 머문다.
단단한 지붕은 기울기만 바뀌고 두 점 사이 거리는 일정하다.
앞부분이 처음에는 25 cm 줄었다가 힘을 빼면 10 cm가 남는다. 점선은 본래 윤곽이다.""".splitlines()


def lock():
    assert 100 not in excluded() and 100 in read(O/'status.json')['remaining']
    assert not (D.parents[1]/'shorts-dev-claude/v1/output/100').exists()
    assert not (P.parent/'shorts-dev-claude/records/100.json').exists()
    assert not (P/'delivery/100.json').exists()
    evidence,labels=experiment()
    details=once(root/(stem+'.json'),evidence)
    plan=read(draft)
    shots=source_cuts(plan)
    plan.update(gameShots=shots,status='locked',trialComplete=True,priorPlanSha=sha(draft))
    # The revised pilot shows the two runs sequentially from the same angle.
    revisions={1:'같은 우편차를 뒤쪽 사선에서 두 번 보며 두 번째에만 바퀴를 숨긴다.',
               2:'차체를 반투명하게 바꾸어 측정 위치를 드러낸다.',
               4:'비스듬한 위쪽 시점에서 네 지점을 순서대로 보여 준다.',
               7:'앞 스프링의 눌린 길이를 양쪽에 표시한다.',
               10:'감쇠를 끄고 뒷바퀴가 턱을 떠난 뒤 기울기가 어떻게 바뀌는지 본다.',
               27:'뒤에서 위아래 차체의 지붕을 수평선과 비교한다.'}
    experiments={}
    for i,(test,note) in enumerate(zip(plan['experiments'],observations,strict=True),1):
        assert test['shot']==f'D{i}'
        if i in revisions:
            test.update(change=revisions[i],result=note)
        test.update(pilot=note,engineVersion=evidence['inputs']['engine']['version'],
                    recording='Yamyam100.VanLab100.Run · 1080×1080',
                    settings='우편차를 두 시점에서 비교한다. 아래 앞축 도해의 수직 변위는 4배다. 측정값은 직접 만든 모형에만 해당한다.')
        experiments[test['shot']]=dict(engine='Unity',observation=note,matchesExplanation=True,
                                        capture=details,diagnostics=details)
    # Clarify the direction of the damping force and the limits of the beam model.
    changes={5:('유니티의 휠 콜라이더를 예로 볼게요.','This models Unity’s Wheel Collider.'),
             20:('댐퍼는 움직임에 반대로 힘을 줘요.','A damper resists motion.'),
             41:('이 모형에선 팔 도일 때 가장 세요.','Our model peaks at 8°.'),
             47:('같은 각도에서 세 배 더 세게 밀게 했어요.','Triple the restoring stiffness.'),
             48:('같은 힘에 십오 도가 오 도로 줄었죠.','Same load. 15° drops to 5°.'),
             63:('이번엔 힘을 더 줘서 빨간 선을 넘기면,','Push past the red line.'),
             69:('어디가 얼마나 찌그러졌는지 보려면,','To track a dent,'),
             70:('차체 안의 점 사이 거리도 봐야 해요.','watch the distances inside, too.')}
    for idx,(ko,en) in changes.items():
        line=plan['lines'][idx-1]
        assert line['id']==idx
        line.update(ko=ko,en=en)
    assert all(v['inputsFound']for v in check(100,plan,inventory()))
    once(planpath(100),plan)
    report=once(root/'pilot.json',dict(planSha=sha(planpath(100)),originalPilotPlan=sha(draft),experiments=experiments))
    _,locked=narrate.locked(100)
    samples={}
    for entry in labels['frames']:
        if entry['tick']==60:
            samples[f"{entry['frame']:05}.png"]=entry['labels'][0]
    assert len(samples)==62
    once(P/'trials/100.json',dict(n=100,plan=sha(draft),lockedPlan=locked,proof=details['path'],
        sha256=details['sha256'],pilotSha=report['sha256'],samples=samples,
        extra=[dict(path=guide.name+'/'+name,sha256=digest,title='우편차 비교 '+str(i))
               for i,(name,digest)in enumerate(labels['sheetHashes'].items(),1)],
        observation='차체 색과 카메라 각도 수정 후 239장, 478개 화면의 위치와 40개 시연을 대조했다. 게임 발췌 8곳은 원속도다.',
        remaining='음성 검수와 본촬영, 편집 및 최종 검수 전이다.',localOnly=True,humanApproved=False,fullFilm=False))
    print('Narration plan',locked)


if __name__=='__main__':
    lock()
