import pilot069 as driver
from pilot069 import *
import narrate,grid069
import math
tested='catch069-a3e0a68db522515d'
pre='58fdde3d9ca8996fedda7df56bbd9366b8e860d3cbd7806f2d579433808005b0'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='3c922981ffc04cd3911067f1145c5404282d18a5dfeea61296cc08c9720729dd'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/069-input.json')=='89e97bf7c908c3ede4d4686a1028b7d6204ddadd4e203bf43f98212f917c246c'
    assert cfg['model']==sha(P/'catch069.py') and cfg['motion']==sha(P/'score069.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogCatch069.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot069.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==603 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid069.py')=='e6657ae54d7fc7c08f9733d2cef23f1472b5973637bada98c42f47d36d353a0a'
    state=root/'catch-guide-3c922981e6657ae51a85f806/frames.json'
    assert sha(state)=='a911dbcddca83b334c0046a8641698cde3238f2ffbdf29032affab17713230e5'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid069.py')
    assert gallery['reviewer']==sha(P/'guide069.py') and gallery['selected']==603
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==17 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import catch069 as drill
    items=pilot_rows()
    trace=[r for r, in grid069.trace(W/tested)]
    stats=validate_points(trace,items)
    assert stats['centers']==len(items)*len(POINTS)
    finish={p['id']:p for p in items if p['tick']==score069.TICKS[p['id']]}
    assert set(finish)==set(score069.TICKS)
    by_id={(s['id'],s['tick']):r for s,r in zip(items,trace,strict=True)}
    def gap(i):
        record=by_id[i,score069.TICKS[i]]
        wx,wy,wz=at(record,'LWrist')
        bx,by,bz=at(record,'ball')
        return math.hypot(bx-wx-drill.RADIUS,by-wy-.043)
    assert finish[5]['status']=='got' and not finish[5]['linked'] and gap(5)>.15
    assert finish[12]['opening']==10 and finish[14]['closing']==17
    assert finish[15]['clock']==16 and finish[18]['clock']==20
    assert abs(gap(15)-gap(5))<.001 and finish[18]['weight']==1
    assert finish[23]['clock']==16 and finish[23]['status']=='early' and finish[23]['opening']==20
    assert math.dist(finish[23]['wrist'],finish[5]['wrist'])<1e-7
    assert finish[24]['live'] and not finish[24]['visible'] and finish[25]['status']=='early'
    assert finish[28]['clock']==17 and finish[28]['linked'] and finish[28]['status']=='got'
    assert finish[29]['clock']==18 and not finish[29]['linked'] and finish[29]['status']=='late'
    assert score069.pose(33,14)['weight']==0 and score069.pose(33,15)['weight']==1
    assert all(abs(gap(i)-.19)<.001 for i in (37,38))
    assert [score069.pose(47,t)['lane']for t in (0,30,60)]==[0,1,2]
    assert finish[49]['guess']==2
    step=[drill.hands(t,drill.Flight(),'blend')[2] for t in range(10,17)]
    assert 0<step[1]<step[3]==.5<step[5]<step[6]==1 and step[3]-step[2]>step[1]
    assert finish[54]['arrival']-finish[54]['clock']==6
    assert finish[56]['linked'] and finish[56]['status']=='got' and gap(56)<.001
    assert finish[62]['clock']==16 and gap(64)>.15 and gap(67)<.001
    assert finish[67]['linked'] and finish[67]['clock']==22
    return dict(native=stats,start=10,acceptLast=17,ready=20,arrival=16,
        wristTargetErrorByShot={str(i):gap(i) for i in (5,15,23,28,37,38,56,64,67)},
        units='scene units, target offset from wrist in side plane',weights=step)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(69)
    draft=P/'drafts/069-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/069-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/8_5rN5jNrFw/evidence.json')
    selection={}
    occupied=set()
    assert study['scale']==60000 and study['source']==source['sha256']
    for timing in info['timing']:
        k=timing['shot']
        v=p['gameCandidates'][k]
        a,z=v['rangeSeconds']
        coords=study['shots'][k]
        assert sha(win.parent/coords['review'])==coords['sheet']
        seq=list(range(timing['firstPts'],timing['lastPts']+1,1001))
        offset=timing['sourceOffset']
        length=v['frames']
        assert seq==coords['pts'][offset:offset+length]
        assert len(seq)==length==timing['frames'] and len(set(seq))==length
        assert not occupied.intersection(seq)
        assert round(a*60000)==seq[0] and round(z*60000)==seq[-1]+1001
        assert len(set(coords['pixels'][offset:offset+length]))==length
        assert (length-1)/60000<.0051
        occupied.update(seq)
        cuts=[dict(window=k,viewport=coords['viewport'],pts=seq)]
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1590 and set(selection)==set(p['gameCandidates'])
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    p['title']='스트리트 파이터 6 패리, 화면만 보고 누른 순간을 알 수 있을까?'

    for num,ko,en in [
        (2,'누른 건 언제일까요?', 'When was the button pressed?'),
        (7,'스트리트 파이터 식스에서,','In Street Fighter 6,'),
        (8,'패리 버튼을 누른 때가 보이세요?', 'can you see the exact input for a parry?'),
        (24,'이번엔 스무 번째부터 받아 줘요.', 'This time the window opens at tick twenty.'),
        (34,'이번엔 미리 조금씩 움직여 볼게요.', 'Let’s start early and move gradually.'),
        (37,'높은 공은 위로 지나가요.', 'lets a high ball pass above the hands.'),
        (50,'한 번에 자세를 바꾸지 않고,', 'Instead of jumping straight to that pose,'),
        (51,'처음엔 조금만 움직여요.', 'move just a little at first.'),
        (52,'중간에 더 빠르게 다가가고,', 'Speed up through the middle,'),
        (53,'끝에서 부드럽게 멈춰요.', 'then ease to a stop.')]:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    # Keep the game as a visual question. Only the drill supplies exact timings.
    observations=[
        '위로 향하는 손을 확대했다. 주황색 공이 선에 왔을 때 손목이 목표에 도착하기 전인데도 성공이 먼저 켜진다.',
        '한 칸은 1/60초다. 입력한 10번째부터 17번째까지 여덟 칸을 표시하고 16번째 공의 도착 위치를 대조했다.',
        '16번째에서 공과 손의 간격을 살펴본 뒤 20번째에야 손을 올리는 동작이 끝나는 것을 보여 준다.',
        '누른 때와 공이 들어온 때는 같다. 손 준비가 끝나는 20번째부터 기회를 주면 공이 이미 선을 지났다.',
        '입력 때로 기회를 되돌리고 17번째에 받는 공과 18번째에 놓치는 공을 비교한다.',
        '입력 순간에 손을 다 올리면 중간 자세가 사라진다. 같은 시각부터 손을 나눠 움직이는 경우와 비교한다.',
        '항상 가운데로만 손을 내밀면 높은 공과 낮은 공이 도착한 때 손 목표와 각각 19cm씩 어긋난다.',
        '0.48m를 초속 4.8m로 이동하는 시간은 0.1초다. 위로 가는 속도와 중력으로 0.1초 뒤의 높이를 예상한다.',
        '낮게, 가운데, 높게 세 자세를 같은 시점으로 비교한다. 공의 도착 예상 높이와 가장 가까운 자세를 고른다.',
        '손목의 목표까지 6칸을 쓰되 처음과 끝보다 중간에 더 많이 움직이게 했다. 절반이 지나면 절반만큼 움직인다.',
        '10번째에 움직이기 시작해 16번째에 공과 손을 맞춘다. 받는 규칙은 같은 여덟 칸을 쓴다.',
        '입력, 기회, 도착을 따로 강조해 다시 보인다. 셋만 있어도 성공 여부를 계산할 수 있다.',
        '처음과 마지막을 확대해 대조한다. 손이 준비되기 전 성공하던 모습과 달리 이번엔 도착한 공과 두 손이 함께 내려간다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogCatch069.Run · 1080×1080 · sampled teaching poses',
                 settings='1초 60칸 기준의 시간 비교, 입력 10, 기본 도착 16, 양손과 공의 위치, 옆모습과 확대')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(69,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/069.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(69)
    evidence=read(root/cap['path'])
    probe=root/'catch069-50fa3f152902c692-record.json'
    early=root/'catch069-d9565505424ca3a6-record.json'
    assert sha(probe)=='cdc161b26ee8285d25abafe747c39f48ee1657b3e8794a2da720a291a43f867e'
    assert sha(early)=='4921cc16a7f950efde8c2478e80e4209aed472696efebee4ba3404fb60b963a2'
    assert read(early)['geometry']==read(probe)['geometry']==evidence['geometry']
    index={ (m['id'],m['tick']):i for i,m in enumerate(pilot_rows()) }
    for j,m in enumerate(probe_rows()):
        key=m['id'],m['tick']
        if key in index:assert read(probe)['frames'][j]==evidence['frames'][f'{index[key]:05}.png']
    rec=dict(n=69,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot069.py'),observations=observations,measurements=metrics,
       samples={f'{n:05}.png':label for n,label in [(6,'받는 선'),(38,'입력 기준의 성공'),(45,'손과 공 사이'),(73,'입력한 때'),(104,'아직 들고 있는 손'),(129,'20번째의 준비'),(168,'같은 공, 다른 규칙'),(175,'지나간 뒤'),(221,'17번째는 허용'),(246,'18번째는 늦음'),(278,'순간 이동'),(324,'높은 공'),(349,'낮은 공'),(361,'걸리는 시간'),(378,'중력과 높이'),(410,'세 가지 자세'),(424,'가장 가까운 높이'),(479,'중간의 이동량'),(523,'도착 시각 맞추기'),(551,'도착 눈금'),(563,'앞선 장면 다시 보기'),(602,'공과 손의 동행')]},
       extra=[dict(path=f,sha256=v,title='손과 공의 위치 및 허용 시간 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 30장에서는 시선이 공보다 아래로 갔다. 목에서 눈까지 본래 각도를 보존하고 공 높이에 맞추었다. 거리 안내는 현재 위치에 따라 바뀌고 높이가 어긋나면 시간상 성공과 구분한다. 다시 30장과 시험 자세 603장을 살폈다. 본편 검사는 별도다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),earlier=sha(early)),
       guide=dict(driver=sha(P/'grid069.py'),samples=603),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/069.json',rec);print(h)
if __name__=='__main__':lock()
