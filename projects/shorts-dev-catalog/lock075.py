import pilot075 as driver
from pilot075 import *
import narrate,grid075
import math
tested='aisle075-066918cb740aba4a'
pre='8eb0e3455d41698463027dea1e88125d0d71489a0b021396602790d06953de0c'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='874c611b105fd706d583eb4f73ff05dcf494d43a921c67e1a573e9b695f9fec3'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/075-input.json')=='0d86747d8d577cabb323793c961608282c4e2073b0bcabbe5b7f8eeb0f5cf2fb'
    assert cfg['model']==sha(P/'planner075.py') and cfg['route']==sha(P/'aisle075.py') and cfg['motion']==sha(P/'score075.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogAisle075.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot075.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==629 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid075.py')=='66fbc059bc219348f3c64a308ee15d8778d01d0c51701e09cfd65c76b77f8f01'
    state=root/'aisle-guide-874c611b66fbc0592cc2f8c6/frames.json'
    assert sha(state)=='fb3b92914d9b95b5908676ee6ffa237af60c63d9f633346e5bcccab5d5f8464e'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid075.py')
    assert gallery['reviewer']==sha(P/'guide075.py') and gallery['selected']==629
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==18 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import score075 as m
    items=pilot_rows()
    source=[r for r, in grid075.trace(W/tested)]
    stats=validate_points(source,items)
    assert stats['centres']==sum(len(list(witnesses(s))) for s in items)
    end={p['id']:p for p in items if p['tick']==m.TICKS[p['id']]}
    assert set(end)==set(m.TICKS) and len(end)==85
    def data(i):return end[i]['stats']
    assert data(13)[2:4]==[.82,1.04] and data(14)[2:4]==[1.60,.14]
    assert data(34)[4]==1 and data(37)==[3] and data(39)==[5]
    assert [data(i)for i in (41,42,45,49)]==[[0,1,0],[2,1,0],[2,7,0],[5,7,9]]
    assert data(57)==[5,7,9] and data(58)[:2]==[0,-1.74]
    assert data(68)[2::3]==[1.6,1.2] and data(75)[-1]==11.99
    assert data(76)[2:4]==[.82,1.04] and data(79)==data(82)==[12]
    assert data(87)[2::3]==[1.,1.2] and data(90)[-1]==3.93
    assert data(92)==[10] and data(93)[2::3]==[1.,.99]
    assert data(94)[-1]==11.99 and data(97)[-1]==3.93
    return dict(points=stats,frontCosts=data(49),fullHeight=1.6,reducedHeight=1.,
                rearCost=data(79)[0],shortCost=data(92)[0],gates=[1.2,.99],
                travelled=[data(i)[-1]for i in (75,90,94,97)])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(75)
    draft=P/'drafts/075-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/075-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/Knb-7OSbbKk/evidence.json')
    selection={}
    occupied=set()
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
        assert len(seq)==row['stop']-row['first']==v['frames']
        assert seq==[i*1001 for i in range(row['first'],row['stop'])]
        assert row['frames']==len(seq)*2
        assert len(coords['fullFrameHashes'])==180
        assert len(set(coords['fullFrameHashes']))==180
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)
        assert len(set(pixels))==len(seq)
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==836 and sum(r['frames']for r in info['timing'])==1672
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[3, '그런데 이 로봇, 이상하죠?', 'Odd move by our robot, right?'], [7, '정문이 잠기면 뒤로 가라.', 'If locked, take the rear.'], [8, '이런 명령은 없었어요.', 'We never told it to.'], [14, '가능한 행동도 줍니다.', 'Give it possible actions.'], [16, '밖에서 내려놓으면요?', 'Set it down outside?'], [17, '배달이 안 되죠.', "That won't count."], [19, '내려놓으면 배달이 끝나요.', 'then unloading completes delivery.'], [20, '행동마다 조건과 결과가 있어요.', 'Each action has conditions and effects.'], [21, '끝난 순간부터,', 'Start at the goal.'], [23, '마지막은 내려놓기죠.', 'Unloading comes last.'], [24, '그 직전엔 어디 있어야 하죠?', 'Where must it be before that?'], [26, '안으로 들어가야죠.', 'It must go inside.'], [27, '문은 앞, 옆, 뒤에 있어요.', 'Doors line the front, side and rear.'], [30, '정문을 지나려면,', 'To use the front,'], [31, '문이 열려 있어야죠.', 'the door must be open.'], [32, '문 열기를 앞에 붙여요.', 'Add opening it first.'], [35, '다른 순서도 있다면요?', 'What if there are options?'], [36, '에이 스타로 찾아보죠.', "Let's use A-star."], [37, '정해진 행동의 비용에,', 'Take the chosen actions’ cost.'], [38, '남은 비용의 예상값을 더해요.', 'Add an estimate of the rest.'], [39, '합이 작은 쪽부터 보죠.', 'Check the lowest sum first.'], [40, '수고를 점수로 매겨 볼게요.', "Let's score the effort."], [41, '옆문 버튼은 일 점,', 'Side button, one point.'], [42, '정문 열기는 이 점이에요.', 'Front door, two points.'], [43, '그럼 옆문이 쌀까요?', 'So is the side door cheaper?'], [44, '옆문은 들어가는 데 오 점,', 'Entering that way costs five.'], [45, '내려놓는 데 일 점.', 'One to unload.'], [49, '뒷길은 팔 점에 일 점, 구 점이죠.', 'Rear costs eight plus one, nine.'], [51, '행동을 이어 붙여요.', 'Chain actions to reach it.'], [57, '오 점짜리 정문이 제일 싸요.', 'Front is cheapest at five.'], [58, '손잡이를 돌려 보니,', 'It tries the handle.'], [60, '열릴 거라 믿었는데요.', 'It expected an open door.'], [61, '정문을 열 수 없다고,', 'It cannot open the front.'], [62, '알고 있던 조건을 고쳐요.', 'Update what it knows.'], [64, '정문도 못 지나죠.', 'No way through the front.'], [65, '남은 길을 다시 보죠.', 'Replan.'], [66, '구 점보다 싼 칠 점짜리 옆문.', 'Side costs seven, rear nine.'], [69, '짐을 든 채 통과하려면,', 'To get the load through,'], [70, '입구의 높이도 봐야죠.', 'check the clearance too.'], [71, '셔터 아래는 백이십 센티미터,', 'The gap is 120 centimetres.'], [72, '상자까지 합치면 백육십이에요.', 'With the box it reaches 160.'], [74, '뒷문만 남았죠.', 'Only the rear is left.'], [79, '뒷길로 구 점을 더 써서,', 'Add nine for the rear.'], [81, '목표는 그대로예요.', 'Same goal.'], [82, '달라진 건 우리가 아는 조건이죠.', 'We know more about the doors.'], [85, '셔터 앞에서 다시 해 볼게요.', 'Back to the shutter.'], [87, '짐받이를 낮춰 봅시다.', 'let it lower the tray.'], [88, '높이는 백 센티미터.', "Now it's 100 centimetres."], [89, '셔터 밑으로 들어가겠죠?', 'It fits under the shutter.'], [93, '구십구 센티미터만 열리면요?', 'What if it opens just 99 cm?'], [94, '낮춰도 걸려서 돌아가요.', 'Too tall. It goes around.'], [95, '돌아갈 길을 미리 안 정해도,', 'No preset detour needed.'], [97, '고른 길도 달라져요.', 'and the route changes.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['정문 앞 로봇이 왼쪽으로 돌아 옆문을 지나고, 창고 뒤로 우회해서 안으로 들어온다.', '세 입구에 다른 색의 길이 이어진다. 처음부터 뒷문만 표시하지 않는다.', '안쪽의 갈색 받침대에 노란 상자가 남고 로봇의 받침이 비워진다.', '정문 밖과 안을 구분해 상자를 내릴 위치가 왜 조건인지 보여 준다.', '받침대에서 짐이 다시 올라온다. 완료 상태를 거꾸로 되짚어 배달 직전의 모습을 확인한다.', '들고 들어가는 모습을 본 뒤 세 경로를 한 화면에서 비교할 수 있다.', '파란 문이 옆으로 밀린 다음 로봇이 통과하고 상자를 내려놓는다.', '완료에서 시작해 거꾸로 고른 행동의 비용과 남은 예상 비용을 서로 다른 색으로 보여 준다.', '버튼 한 점에 다섯 점과 한 점이 더해져 옆문은 일곱 점이다. 정문 다섯 점과 뒷문 아홉 점을 함께 볼 수 있다.', '갈 수 있는 길을 표시하고 여는 동작부터 목표 위치에서 짐을 내리기까지 다시 재생한다.', '정문, 옆문, 뒷문의 세 막대를 함께 놓아 제일 짧은 다섯 칸짜리가 정문임을 알 수 있다.', '로봇이 문으로 다가가고 노란 손잡이는 돌아갔다 돌아오지만 파란 문은 열리지 않는다.', '파란 문 위에 주황색 가위표가 붙는다. 위에서 보면 두 우회로만 남는다.', '옆문 버튼에 원이 생기고 옆에서 본 셔터가 중간에서 멈춘다.', '셔터 아래와 상자 위의 높이 차이가 사십 센티미터다. 우회한 뒤 같은 받침대에 상자를 둔다.', '처음에 쓴 두 점과 한 점에 뒷길 아홉 점이 붙어 실제로 쓴 열두 점이 보인다.', '입구 높이는 그대로다. 상자가 내려가면서 전체 높이를 나타내는 하늘색 눈금이 짧아지고 여유가 이십 센티미터 생긴다.', '옆문을 통과해 안으로 간다. 이미 쓴 세 점과 남은 일곱 점을 나눠서 합계 열 점을 확인한다.', '입구만 구십구 센티미터로 낮추면 한 센티미터가 부족하다. 뒷문을 도는 경우와 옆문을 지나는 경우가 번갈아 나온다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogAisle075.Run · 1080×1080 · sampled teaching poses',
                 settings='운반 순서와 행동 조건, 닫힌 정문과 좁은 옆문, 후문 우회와 좁히기 비용 비교')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(75,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/075.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(75)
    evidence=read(root/cap['path'])
    probe=root/'aisle075-ba8d79d35b0df97d-record.json'
    assert sha(probe)=='781c589a8883cb61d4ebde7e0e4368577652a98e53114d605e29090c0086f244' and read(probe)['geometry']==evidence['geometry']
    index={ (m['id'],m['tick']):i for i,m in enumerate(pilot_rows()) }
    for j,m in enumerate(probe_rows()):
        key=m['id'],m['tick']
        if key in index:assert read(probe)['frames'][j]==evidence['frames'][f'{index[key]:05}.png']
    rec=dict(n=75,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot075.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid075.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score075.TICKS[m['id']] and m['id'] in (3,5,6,8,13,15,18,23,26,31,34,37,39,41,42,45,49,51,56,58,64,68,72,75,76,79,82,87,90,92,93,94,97)},
       extra=[dict(path=f,sha256=v,title='이삿짐 운반 모형 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='처음 71장에서 정문의 비용 글씨가 지게차에 가까워 왼쪽으로 옮겼다. 잠긴 정문에는 가위표, 입구와 짐에는 두 높이 눈금, 옆문 버튼에는 원을 추가했다. 629장에서 손잡이와 문의 상태, 40cm 부족과 20cm 여유, 1cm 부족을 대조했다. 실황은 가구 운반을 관찰하는 예시다. 로봇의 행동 계획과 비용은 시연에서 별도로 정했다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),guide='ebb31fc6ad8adb1d8a184532bf0628573cb203ec3da76f49667336733536f68a'),
       guide=dict(driver=sha(P/'grid075.py'),samples=629),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/075.json',rec);print(h)
if __name__=='__main__':lock()
