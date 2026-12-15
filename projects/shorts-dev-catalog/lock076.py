import pilot076 as driver
from pilot076 import *
import narrate,grid076
import math
tested='pond076-6ad435f72cf40a2b'
pre='34bdebfde7733864084d44f457c3cd632e17e411d9240c3004c195e85f553ce8'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='4391383e02b03875645561b547498445ff4768551478246395971c2a3af70759'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/076-input-v3.json')=='e7ef6cf2200971b6356dcb75d855f2042c3db3524093a166ebf845bb9b95ee48'
    assert cfg['model']==sha(P/'flock076.py') and cfg['route']==sha(P/'pond076.py') and cfg['motion']==sha(P/'score076.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogPond076.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot076.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==686 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid076.py')=='87e04c9ab3505e30b3b4353cdd265516bfcf8db0cfc100a7aad15ea5e4587d0c'
    state=root/'pond-guide-4391383e87e04c9a52ef65c9/frames.json'
    assert sha(state)=='8e8c172a5a19b590bed8bceb84a61c9bf2636ce2d40b22a1fbdbbd8167745aa6'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid076.py')
    assert gallery['reviewer']==sha(P/'guide076.py') and gallery['selected']==686
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==20 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import score076 as m
    items=pilot_rows()
    source=[r for r, in grid076.trace(W/tested)]
    stats=validate_points(source,items)
    assert stats['centres']==sum(len(list(witnesses(s))) for s in items)
    end={p['id']:p for p in items if p['tick']==m.TICKS[p['id']]}
    assert set(end)==set(m.TICKS) and len(end)==80
    def data(i):return end[i]['stats']
    assert data(10)[-1]==306 and data(15)==[5000,200,5,5]
    assert data(28)==[3,3,5,5]
    assert [data(i)[0]for i in (36,37,38,39)]==[0,1,3,16]
    assert data(39)[1]==73 and data(40)==[72,72]
    assert data(43)==[8,8.,4.,8.] and data(44)[2:]==[4.,3.]
    assert data(46)==[12,12.,4.,8.]
    assert data(49)==data(51) and data(55)[0]==3
    assert data(75)[1]==18
    assert all(data(i)[:2]==[0,0]for i in (5,6,80,81,82,89,90))
    assert data(85)[:2]==[1,0] and data(86)[:2]==[1,6]
    assert data(87)[2:]==[3.,8.] and data(92)==data(87)
    return dict(points=stats,orderedChecks=data(10)[-1],nearby=data(55)[0],
                cells=data(39)[1],arrows=data(40)[0],steps=[data(i)[0]for i in (43,46)],
                turns=[data(i) for i in (80,82,85,86,87,92)])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(76)
    draft=P/'drafts/076-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/076-input-v3.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/a9eExkaP04g/evidence.json')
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
        assert len(seq)==row['stop']-row['first']==v['frames']
        assert seq==[i*256 for i in range(row['first'],row['stop'])]
        assert row['frames']==len(seq)
        assert len(coords['fullFrameHashes'])==360
        repeats=[i for i,pixel in enumerate(coords['fullFrameHashes']) if i and pixel==coords['fullFrameHashes'][i-1]]
        assert repeats==([14]if k=='G2' else [])
        assert len(set(coords['fullFrameHashes']))==360-len(repeats)
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)
        assert len(set(pixels))==len(seq)
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1786 and sum(r['frames']for r in info['timing'])==1786
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[3, '연못에서 오리로 실험해 볼게요.', "Let's try it with ducks."], [4, '줄을 잘 따라오던 노란 오리,', 'Watch the yellow duck.'], [7, '오리 열여덟 마리가 있어요.', 'There are 18 ducks.'], [8, '한 마리씩 나머지를 살피면,', 'Check all the others.'], [10, '다 합쳐 삼백여섯 번이죠.', '306 checks per update.'], [11, '여기에 날갯짓과 길 찾기까지,', 'Now add flapping and routes.'], [12, '매번 따로 계산하면 느려지겠죠?', 'Doing it all adds up.'], [13, '한 개발자의 좀비 실험에선,', 'In one zombie demo,'], [14, '오천 마리에 한 장이 이백 밀리초.', '5,000 took 200 ms per frame.'], [15, '일 초에 다섯 장밖에 못 그려요.', 'Just five frames per second.'], [16, '각자 길을 찾는 건 백 마리까지만,', 'Up to 100 plan routes.'], [17, '이십 미터 안에서 골랐어요.', 'Pick within 20 metres.'], [18, '거리와 수를 함께 제한한 거죠.', 'Limit both range and count.'], [20, '맨 뒤도 벌써 방향을 바꿨나요?', 'Has the back turned yet?'], [22, '두 칸 안에 세 마리가 와도,', 'Three ducks get close.'], [23, '자리를 받은 두 마리만,', 'Only two have a spot.'], [24, '따로 길을 찾게 했어요.', 'Only they plan routes.'], [26, '한 칸에 한 점씩 세고,', 'One step costs one.'], [27, '남은 가로 칸과 세로 칸도 더해요.', 'Add steps across and up.'], [28, '이 합이 작을수록 먼저 살펴요.', 'Try lower totals first.'], [29, '이게 여기서 쓴 에이 스타예요.', 'That is A-star.'], [30, '그럼 뒤쪽 오리들은요?', 'What about the rest?'], [32, '길 안내판 한 장이면 돼요.', 'Share one map.'], [34, '바닥에 뭐가 생겼나요?', 'What appeared there?'], [37, '바로 옆 칸엔 일.', 'One step away, write 1.'], [38, '두 칸엔 이, 세 칸엔 삼.', 'Then 2, then 3.'], [39, '바위가 있으면 돌아서 세요.', 'Count around the rocks.'], [40, '하나 작은 쪽으로 화살표를 그리면,', 'Point to a number one lower.'], [41, '모두 이 길을 따라갈 수 있죠.', 'Any duck can follow it.'], [43, '곧장 가면 여덟 칸인데,', 'A straight line takes eight.'], [45, '화살표를 따라 틈으로 돌면,', 'Go through the gap.'], [49, '두 마리가 같은 칸에 오면,', 'Two ducks share a cell.'], [51, '그래서 겹친 채로 가요.', 'They keep overlapping.'], [53, '파란 원 안에 있는,', 'Inside the blue circle,'], [57, '오른쪽 오리와 붙었으니,', 'Too close on the right?'], [59, '둘째, 이웃들이 가는 방향을 보고,', 'Second, watch the others.'], [60, '그 평균에 맞춰 고개를 돌려요.', 'Face their average direction.'], [61, '셋째, 무리에서 멀어지지 않게,', 'Third, stay with the group.'], [62, '가운데로 살짝 다가가요.', 'Move a bit toward its centre.'], [63, '이 세 힘을 섞어 움직이는 게,', 'Combine these three rules.'], [64, '바로 보이드예요.', 'This is Boids.'], [65, '갈 길은 파란 화살표를 보고,', 'Follow the blue arrow.'], [66, '비킬 쪽은 이웃을 보고 정하죠.', 'Steer around neighbours.'], [69, '맨 뒤에선 이웃 계산도 빼 볼게요.', 'Skip those checks far back.'], [70, '좀비 실험에선 처음에,', 'That zombie demo used'], [71, '곡선 아흔 개를 미리 그렸어요.', '90 preset curves.'], [72, '여기선 세 개만 그릴게요.', 'We will draw three.'], [73, '한 줄에 여섯 마리씩,', 'Six ducks per curve.'], [74, '시차를 두고 출발시키면,', 'Stagger their starts.'], [75, '길을 안 찾아도 줄을 따라오죠.', 'No route search needed.'], [78, '거기서부터 화살표를 읽고,', 'Read the local arrow.'], [79, '옆 오리를 피해 헤엄쳐요.', 'Swim around the neighbour.'], [80, '이제 다리까지 두 칸.', 'Two steps to the dock.'], [85, '연못에선 왼쪽 자리가 비자,', 'The left spot opens.'], [88, '도착해서 날개를 펴죠.', 'It spreads its wings.'], [89, '처음에 왜 돌았는지 보이죠?', 'So why did it circle?'], [91, '자리까지 비어야,', 'It needs a free spot'], [92, '자기 길을 찾을 차례가 오니까요.', 'to plan its own route.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['노란 오리에 표식이 붙고 가운데 줄을 따라가다 다리 밑에서 방향을 한 바퀴 바꾼다.', '세 줄에 여섯 마리씩 있다. 노란 원에서 열일곱 선이 뻗고 기준점이 옮겨가며 총 306까지 올라간다.', '날갯짓과 함께 아래에 200밀리초를 한 칸씩 놓는다. 다섯 칸에 1초다. 수치는 참고 영상의 예다.', '원 안팎의 오리와 다리 옆 두 자리를 함께 본다. 백 마리와 이십 미터는 앞의 좀비 사례에만 붙였다.', '두 원에 화살표가 붙은 흰 오리 둘만 다가가고 노란 오리에는 자리가 없다.', '네 방향에서 이미 온 한 칸에 남은 가로와 세로를 더하면 3, 3, 5, 5다. 동점 중 왼쪽을 먼저 골라 세 칸을 간다.', '네 마리가 같은 지도에서 각자 있는 칸의 흰 화살표를 따라간다.', '위 중앙 0에서 숫자가 퍼져 73칸을 채운다. 회색 띠를 넘어가기 위해 틈을 돌아 센다.', '도착 칸을 뺀 72칸에서 숫자가 하나 줄어드는 쪽으로 흰 화살표가 생긴다.', '직선 여덟 칸, 바위에 막힌 빨간 선, 왼쪽 틈으로 돌아간 열두 칸을 비교한다.', '두 마리가 분리된 상태로 출발해 같은 칸에 모이면 두 몸이 일부 겹친다. 한 화살표를 따르면 간격이 바뀌지 않는다.', '파란 원 안의 세 마리에만 초록 고리가 나타나고 가장 오른쪽 한 마리는 원 밖에 있다.', '오른쪽에 붙은 흰 오리를 피해 빨간 화살표가 가리키는 왼쪽으로 노란 오리가 이동한다.', '이웃들의 흰 방향을 평균 낸 민트색을 따라 고개를 돌린다. 이어 이웃의 중심에 작은 노란 표시가 생기고 살짝 끌린다.', '파란 화살표는 위를 향하며 이웃의 영향을 받은 노란 화살표는 그보다 왼쪽을 향한다. 노란 오리가 그쪽으로 비킨다.', '가운데와 양옆에 세 곡선이 그려진다. 위쪽 설명에 아흔 줄은 참고작으로 구분했다.', '가운데 줄에서 첫 오리와 두 번째 오리의 출발이 다르고 뒤이어 세 줄 여섯 마리씩 보인다.', '가운데 줄의 노란 오리를 따라 곡선 끝에서 연못 입구로 바꾼다. 흰 오리를 지나 왼쪽 틈을 돈다.', '두 칸 거리에서 두 개의 빨간 원이 보인다. 노란 오리가 회전하고 진입하지 못한다.', '왼쪽 흰 오리가 떠나면 초록 원이 비고 길이 나타난다. 왼쪽 한 칸, 앞으로 두 칸 이동한 뒤 양 날개를 펼친다.', '다시 같은 위치에서 비교했다. 자리가 꽉 차 있으면 머물고, 왼쪽 자리가 생기면 개별 경로가 열린다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogPond076.Run · 1080×1080 · sampled teaching poses',
                 settings='개별 경로 탐색과 공통 방향, 이웃과의 거리, 곡선에서 빠져나와 빈자리를 찾는 과정')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(76,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/076.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(76)
    evidence=read(root/cap['path'])
    probe=root/'pond076-c339c174729bf58d-record.json'
    assert sha(probe)=='74d16ebea20b8dbf9144a8231cf3764b512db4d84803237ad0ef92b6d1fd4267' and read(probe)['geometry']==evidence['geometry']
    index={ (m['id'],m['tick']):i for i,m in enumerate(pilot_rows()) }
    for j,m in enumerate(probe_rows()):
        key=m['id'],m['tick']
        if key in index:assert read(probe)['frames'][j]==evidence['frames'][f'{index[key]:05}.png']
    rec=dict(n=76,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot076.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid076.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score076.TICKS[m['id']] and m['id'] in (3,5,6,10,14,16,18,22,24,28,29,35,37,39,40,43,44,46,49,51,55,58,62,66,71,73,75,77,78,80,82,85,86,87,88,92)},
       extra=[dict(path=f,sha256=v,title='오리 무리와 연못 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 시험에서는 몸통이 검고 52~66번 카메라가 마지막 이웃의 방향으로 돌았다. 팔레트 참조와 카메라 각도를 고쳤다. 다시 보니 49~51번의 두 오리가 한 몸으로 보여 첫 간격을 0.98칸, 겹친 뒤를 0.44칸으로 바꿨다. 앞뒤 시험에서 이 세 장만 달라졌다. 최종 시험 686장에서 21개 시연의 변화와 방향을 확인했다. 휴머니티는 실제 줄의 움직임만 예로 들었다. 탐색 방식과 거리 및 자리 규칙은 자체 연못 모형이다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),guide='d8005e621f0b39a75ee5d47e8938e5444576bbdb60deadcc3bcee4d8d3bdb6ed'),
       guide=dict(driver=sha(P/'grid076.py'),samples=686),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/076.json',rec);print(h)
if __name__=='__main__':lock()
