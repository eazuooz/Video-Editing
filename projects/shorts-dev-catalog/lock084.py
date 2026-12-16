import pilot084 as driver
from pilot084 import *
import narrate, grid084
import math
tested='rewind084-80c6c429f1c317f6'
pre='136b4901a7cd9f1cd0a3f0bee619f4d6f5d856bf4f3f4f2f662a7988d62396e0'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='a6a45bf32d82d7c2f08ab559f7e91323733e62c911aa73846daf1fe9ffed116a'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/084-input-v2.json')=='54c1ec06b5440fbc6073b772b4625be63b56aaf7e274efd55c12d44fe80e6f6e'
    assert all(sha(P/k)==v for k,v in read(P/'trials/084-input-v2.json')['inputPins'].items())
    assert cfg['model']==sha(P/'rebound084.py') and cfg['route']==sha(P/'rewind084.py') and cfg['motion']==sha(P/'score084.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogRewind084.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot084.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==390 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid084.py')=='f42d784142954ceb020b37f49a61ca893e50df4ebbce2329aeb8a441a9ad7a70'
    state=root/'rewind-guide-a6a45bf3f42d784185d2bc3d/frames.json'
    assert sha(state)=='4600cd79de9061ad0c5260c9523e2a858c2b6d79c475a3d1e13d4596025eb997'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid084.py')
    assert gallery['reviewer']==sha(P/'guide084.py') and gallery['selected']==390
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==11 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from rebound084 import audit
    import score084 as m
    data=read(root/(tested+'-record.json'))['stats']
    assert data['centres']==1754 and data['balls']==425 and data['frames']==390
    assert data['stateError']<=.00001
    experiment=audit()
    assert (experiment['hit'],experiment['full'],experiment['packed'],experiment['exactTicks'])==(57,3620,2634,181)
    assert experiment==read(P/'drafts/084-shot-study.json')['experiment']
    assert {m.pose(65,k)['step'] for k in range(m.TICKS[65]+1)}=={0,71}
    assert m.pose(80,m.TICKS[80])['state']==[-4800,480,0,0,-1]
    return dict(native=data,experiment=experiment)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(84)
    draft=P/'drafts/084-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/084-input-v2.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/8A-Y5vXm0R0/evidence.json')
    selection={}
    occupied=set()
    assert study['scale']==1000 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*1000)<=pts<round(z*1000)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        row,=[r for r in info['timing'] if r['shot']==k]
        assert (seq[0],seq[-1],len(seq))==(row['firstPts'],row['lastPts'],row['sourceFrames'])
        assert len(seq)==row['stop']-row['first']
        import timing084
        timing084.validate(seq,timing084.expand(seq))
        assert seq[0]==timing084.stamp(row['first'])
        assert row['frames']==len(timing084.expand(seq))==v['frames']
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
    assert len(occupied)==864 and sum(r['frames']for r in info['timing'])==864
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[
        (1,'떨어졌는데, 다시 위로?','Fall, then rise again?'),
        (2,'브레이드에선 시간을 되감고,','Rewind in Braid.'),
        (3,'다시 점프할 수 있죠.','Then jump again.'),
        (5,'점프를 바꿀 수 있을까요?','Could you change the jump?'),
        (7,'공의 중심이 고리에 닿으면,','The centre hits the ring.'),
        (10,'이 두 점을 보세요.','Look at these two points.'),
        (11,'오를 때와 내려올 때,','On the way up and down,'),
        (12,'뭐가 다를까요?','what changes?'),
        (14,'속도의 방향을 보면,','Look at velocity.'),
        (15,'올라가는지 내려가는지 알죠.','It tells us up or down.'),
        (19,'이 기록을 거꾸로 읽으면,','Read the log backwards.'),
        (21,'그런데 일 초에 예순 번씩,','Sixty times a second,'),
        (24,'점프 버튼만 기록하면요?','Log just the jump input?'),
        (25,'처음 상태와 계산이 같다면,','Same start and same maths,'),
        (27,'그런데 업데이트로,','Suppose an update'),
        (28,'점프가 약해졌다면요?','weakens the jump.'),
        (32,'발이 닿는 순간을 보세요.','Watch the feet touch.'),
        (33,'공이 날아가는 동안,','As the ball flies,'),
        (34,'이 두 점만 남겨 볼게요.','keep just these two points.'),
        (37,'원래는 위로 휘어서,','The real path curves up'),
        (39,'직선으로는 그걸 놓치니까,','The line misses it,'),
        (40,'문이 안 열리는 거예요.','so the door stays shut.'),
        (42,'문이 열리는 도중이라도,','Even as the door opens,'),
        (43,'그 순간을 되살려야 해요.','restore that exact moment.'),
        (46,'처음에 한 번만 두면,','Place it once.'),
        (47,'또 적을 필요가 없죠.','No need to log it again.'),
        (48,'고리에서 튄 불꽃은요?','What about the sparks?'),
        (49,'열두 개를 다 적어야 할까요?','Log all twelve?'),
        (50,'방향과 빠르기를 뽑는 계산을,','Pick speeds and angles'),
        (51,'같은 숫자로 다시 시작해요.','with the same seed.'),
        (52,'그 뒤로 몇 칸 지났는지 알면,','Count the ticks since then'),
        (55,'브레이드도 기준을 정해 놓고,','Braid sets a baseline'),
        (56,'거기서 바뀐 걸 기록했어요.','and records the changes.'),
        (57,'우리 공은 이 초마다,','Every 2 s in our test,'),
        (58,'다섯 값을 다 적어요.','we store all five values.'),
        (59,'그사이엔 바로 앞이 아니라,','Between those checkpoints,'),
        (60,'기준이 된 칸과 비교해요.','compare to the baseline.'),
        (64,'돌아갈 땐 기준값을 꺼내,','To restore, load the base.'),
        (65,'달라진 값만 덮어쓰죠.','Apply just the changes.'),
        (66,'공이 멈춘 때를 기준으로 잡으면,','Use the landing as a base.'),
        (67,'그 뒤엔 바뀐 값이 없죠.','Nothing changes after it.'),
        (69,'이 실험에선 기록 크기가,','In this test the log shrank'),
        (70,'사분의 일 정도 줄었어요.','by about a quarter.'),
        (79,'사다리로 돌아왔죠?','Back to the ladder.'),
        (80,'점프를 고르기 전으로 돌아가서,','Back to before the jump.'),
        (83,'그 순간을 되살렸으니까,','With that moment restored,'),
        (84,'다른 결말도 고를 수 있죠.','choose a different ending.')]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['오른쪽 문 앞에서 왼쪽 출발대로 돌아가자 돌문도 닫힌다. 다시 뛰면 푸른 공이 고리를 지나며 문이 열린다.', '영상 재생 표식 아래로 같은 공이 같은 선을 따라 왕복했다.', '공 중심과 금빛 고리가 겹치는 순간 초록색으로 변하고 문짝이 갈라진다.', '공은 가로선 왼쪽과 오른쪽을 한 번씩 지난다.', '두 공에서 각각 오른쪽 위와 오른쪽 아래를 향한 화살표를 봤다.', '가로와 높이, 두 속도에 이어 첫 접촉 57이 남는다.', '문이 반쯤 닫히고 첫 접촉이 없음으로 돌아간다.', '처음 한 칸에서 시작해 3초에 181칸이 찬다.', '같은 버튼과 계산 조건에서 원래 자취 위를 지나 문을 연다.', '위쪽 속도를 6에서 5로 내리자 붉은 공이 이전 자취 아래에 있다.', '붉은 공이 고리 밑을 지나며 문이 끝까지 닫혀 있다.', '중간 자취를 지우면 30칸과 90칸의 점이 남는다.', '높이 2.65의 붉은 직선이 3.40의 고리 밑을 지난다.', '직선 위 궤적은 고리에 닿아 빛이 번진다. 다시 직선으로 바꾸자 문이 닫힌다.', '처음 위치까지 가지 않고 복원한 72칸에서 두 문짝 사이에 틈이 있다.', '왼쪽 돌기둥 옆에 노란 기준선이 서 있다.', '공은 돌아가고 기둥은 기준과 함께 남는다.', '공이 고리를 지나자 노란 불꽃이 흩어진다.', '첫 접촉에서 19칸 지난 두 번의 빛이 같은 방향으로 퍼졌다.', '경과 시간을 뒤로 돌렸다가 같은 수만큼 보내자 같은 위치로 돌아왔다.', '기준에서 바뀐 값만 노랗게 보인다.', '0칸과 120칸의 눈금을 표시하고 착지 때 다시 모두 흰색으로 보인다.', '비교하는 끝점이 64칸에서 0칸으로 바로 간다.', '가로 속도 4는 흰색인 채로 남고 높이가 바뀌며 노랗게 변한다.', '기준을 꺼낸 후 재생하지 않고 71칸의 열린 틈으로 한 번에 간다.', '120칸 이후 시간 눈금은 움직이고 다섯 값이 그대로다.', '181칸 전체와 색인을 포함한 기록을 각각 길이로 비교했다.', '개발자의 두 사례에서 긴 쪽이 짧은 쪽의 두 배까지 찬다.', '다른 위치의 공 세 개와 하나를 비교하며 매번 전부 적을 때의 크기를 나란히 봤다.', '문 앞에서 입력 전까지 돌아와 멈췄다.', '낮게 뛰자 문에 못 미쳐 착지했다.', '출발대로 돌아가 높은 쪽을 선택했다. 두 길이 겹치고 문이 열린다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogRewind084.Run · 1080×1080 · sampled teaching poses',
                 settings='초당 예순 칸, 120칸마다 기준을 기록하고 공 중심이 고리 안에 드는 첫 순간을 기억한다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(84,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/084.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(84)
    evidence=read(root/cap['path'])
    probe=root/'rewind084-9d67a5f03957877f-record.json'
    assert sha(probe)=='6bce969002018f6264f2c3b3f00c1caed40b451be554a69330416a121b577c36'
    assert read(probe)['geometry']==evidence['geometry']
    previous=root/'rewind-guide-6bce96906350766485d2bc3d/frames.json'
    assert sha(previous)=='e7a8e4e9c18447dec78c063cc1dfd7f3ca8ded8fc3a43a02e1eaf3bead4927f3'
    assert read(previous)['inputs']==sha(probe)
    rec=dict(n=84,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot084.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid084.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score084.TICKS[m['id']] and m['id'] in score084.ENDS},
       extra=[dict(path=f,sha256=v,title='공과 돌문 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 촬영 156장과 시험 390장을 봤다. 높이가 같은 두 점에 화살표와 방향을 표시했다. 기준 상태에서 목표 칸으로 한 번에 이동한다. 공 셋의 출발을 엇갈리게 해 겹침을 줄였다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),guide=sha(previous)),
       guide=dict(driver=sha(P/'grid084.py'),samples=390),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/084.json',rec);print(h)
if __name__=='__main__':lock()
