import pilot083 as driver
from pilot083 import *
import narrate, grid083
import math
tested='gems083-5479f2c1dc3bae1f'
pre='856c28a6b5317436ea7b86151d8da5005a8f806d90e6bfd6444d5dac5e3420be'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='0004b801dc5874e27f6c994b89c24d09ae2554f5e1b4eb43a749648cbca593d2'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/083-input-v3.json')=='9e3b1e3a51c0849c57032534079a88ae048cca74042d5104957ad9fad445c57f'
    assert all(sha(P/k)==v for k,v in read(P/'trials/083-input-v3.json')['inputPins'].items())
    assert cfg['model']==sha(P/'gems083.py') and cfg['route']==sha(P/'pouch083.py') and cfg['motion']==sha(P/'score083.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogGems083.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot083.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==325 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid083.py')=='c43fdbff8b1e12b0a1bfd7f9e57ce9509261a80395aa1a756573b9cffa4cf7b4'
    state=root/'gems-guide-0004b801c43fdbff330c6432/frames.json'
    assert sha(state)=='837d3f02743cf50574990b151500e9cabc96ffb9aa39cf688f38400865a6ca0f'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid083.py')
    assert gallery['reviewer']==sha(P/'guide083.py') and gallery['selected']==325
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==10 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from gems083 import levels,intervals
    import score083 as m
    data=read(root/(tested+'-record.json'))['stats']
    assert data['centres']==2087 and data['gems']==278 and data['frames']==325
    assert data['curveError']<=.00001
    assert [round(v,2)for v in intervals()]==[2.57,2.85,2.85,2.57]
    assert m.pose(39,52)['check']==[round(v,6)for v in levels(.35)[-1][0]]
    return dict(native=data,distances=intervals(),ratio35=[list(p)for row in levels(.35) for p in row])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(83)
    draft=P/'drafts/083-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/083-input-v3.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/znHjJzFMT-I/evidence.json')
    selection={}
    occupied=set()
    assert study['scale']==12800 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*12800)<=pts<round(z*12800)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        row,=[r for r in info['timing'] if r['shot']==k]
        assert (seq[0],seq[-1],len(seq))==(row['firstPts'],row['lastPts'],row['sourceFrames'])
        assert len(seq)==row['stop']-row['first']
        import timing083
        timing083.validate(seq,timing083.expand(seq))
        assert seq[0]//512==row['first']
        assert row['frames']==len(timing083.expand(seq))==v['frames']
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
    assert len(occupied)==340 and sum(r['frames']for r in info['timing'])==816
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[
        (2,'보석도 한곳으로 모으되,','Can three gems converge'),
        (3,'가는 길만 다르게 하려면요?','along different paths?'),
        (7,'길을 일일이 그려야 할까요?','Draw every path by hand?'),
        (14,'길을 휘는 손잡이죠.','These handles bend the path.'),
        (23,'절반보다 덜 가 볼까요?','Try less than halfway.'),
        (24,'처음부터 삼십오 퍼센트.','Go thirty-five percent.'),
        (28,'선이 두 배로 길어지면,','Double the length,'),
        (29,'가는 거리도 두 배죠.','double the distance.'),
        (33,'똑같이 삼십오 퍼센트.','The same 35 percent.'),
        (41,'양쪽에서 오네요.','From both sides.'),
        (44,'비율을 영으로 돌리면,','Set it to zero.'),
        (45,'상자에서 출발해서,','It leaves the chest.'),
        (48,'시간을 똑같이 넷으로 나눠도,','Split time into quarters.'),
        (49,'가운데 간격이 더 넓죠?','Wider gaps in the middle.'),
        (51,'네 점을 한 점으로 줄이는,','Reducing four points to one'),
        (52,'이 계산 방법을,','is a method called'),
        (53,'드 카스텔조 알고리즘이라 해요.',"de Casteljau's algorithm."),
        (65,'도중에 바꾸면 위치가 튀죠.','Change them midair? A jump.'),
        (66,'울타리도 모이죠?','Even fences gather.')]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['상자에서 분홍, 하늘, 주황 보석이 서로 다른 높이로 움직인다.', '세 개를 흩어 보여 주고 출발점에 겹친 뒤 하나의 호를 따라간다.', '양끝 사이에 흰 점이 두 개 더 나타난다.', '상자 바로 위와 주머니의 검은 구멍 위에 각각 흰 점이 있다.', '흰 점 두 개가 올라간다. 금빛 호는 두 점에 못 미친다.', '상자 바로 위 세로선 절반에 파란 점을 둔다.', '왼쪽 세로선, 가로선, 오른쪽 세로선 순으로 이어진다.', '같은 시각에 세 중점까지 밝은 파란색으로 채워진다.', '세 곳 모두 절반에서 35%로 옮기고 다시 각 선분의 처음부터 따로 움직인다.', '4의 35%는 1.4, 8의 35%는 2.8이다. 두 길이를 화면 아래에서 비교한다.', '오른쪽 위로 향하는 첫 선과 오른쪽 아래로 기우는 다음 선에 초록 점을 찍는다.', '초록 점 사이에 선이 하나 생기며 금빛 점이 첫 초록 점에서 출발한다.', '이전 점을 가리던 표식 대신 금빛 고리 안으로 분홍 보석이 들어온다.', '진행률이 0에 이르자 분홍 보석이 왼쪽 상자에 돌아온다.', '진행률을 100%로 올리자 주머니 위로 간다.', '곡선을 4등분한 시각마다 남긴 표식의 직선 간격이 중앙에서 더 넓다.', '파랑 셋, 초록 둘, 금빛 하나의 순서대로 겹쳐서 보여 준다.', '작은 흰 점들이 호 형태로 놓이며 금빛 선으로 연결된다.', '각각 다른 높이로 벌어지는 보석과 손잡이를 함께 본다.', '카메라가 위로 올라가며 앞뒤로 벌어진 길이 보인다.', '고정된 손잡이와 이동 도중에 다시 고르는 예에서 흰 점과 보석의 위치를 비교했다.', '중간 시점을 먼저 보여 주고 상자에서 한 번에 출발해 세 갈래로 간다.', '세 자취가 한 구멍에서 만난다. 보석이 사라지고 주머니가 반동한다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogGems083.Run · 1080×1080 · sampled teaching poses',
                 settings='출발과 도착은 8칸 거리, 35%와 50%로 계산한 뒤 세 보석을 동시에 날린다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(83,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/083.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(83)
    evidence=read(root/cap['path'])
    probe=root/'gems083-6f5fa7c528185a8a-record.json'
    assert sha(probe)=='19a32f3c99ce18175dea30df55d63eba3185a495a4f735ef02989f58bb64d2e5'
    assert read(probe)['geometry']==evidence['geometry']
    previous=root/'gems-guide-19a32f3c324cc1b8330c6432/frames.json'
    assert sha(previous)=='58dd2bccc0d7a19a480fbc6b62c361d0fe1be925b3598ecf4af4c40e94a4fb92'
    assert read(previous)['inputs']==sha(probe)
    rec=dict(n=83,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot083.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid083.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score083.TICKS[m['id']] and m['id'] in score083.ENDS},
       extra=[dict(path=f,sha256=v,title='보석 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 촬영 130장과 실제 시연 325장을 확인했다. 겹친 점에 보석을 보이게 하고 첫 보석 세 개의 구별 시간을 늘렸다. 출발과 도착 표시는 받침 밖으로 내렸다. 경로 높이를 바꿀 때 좌우는 고정했다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),guide=sha(previous)),
       guide=dict(driver=sha(P/'grid083.py'),samples=325),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/083.json',rec);print(h)
if __name__=='__main__':lock()
