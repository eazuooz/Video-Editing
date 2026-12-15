import pilot074 as driver
from pilot074 import *
import narrate,grid074
import math
tested='cake074-8a2679ec860cc43c'
pre='c8221125bdbd3e5c449df38459bbb7c6fd5339cecfa5aebb3617db438cf3b8a9'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='8f9ff167e6c3d5f4e4c24194c58d686852f0e73a0d3624093f93dacda41211ef'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/074-input.json')=='a14b4ea00a7cb1b68f355db66d74e65f6a3fd6e0e69af043f4680e93ae8e1cff'
    assert cfg['model']==sha(P/'cake074.py') and cfg['motion']==sha(P/'score074.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogCake074.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot074.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==620 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid074.py')=='f1e692245f89b8ec615818dc056488a145929c40c53be4889bba99f424341862'
    state=root/'cake-guide-8f9ff167f1e69224e16b3ebe/frames.json'
    assert sha(state)=='a03a7b9fea59d097177da1487f3d57378d80889891dae2c422c3389dafc251b7'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid074.py')
    assert gallery['reviewer']==sha(P/'guide074.py') and gallery['selected']==620
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==18 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import score074 as m
    items=pilot_rows()
    source=[r for r, in grid074.trace(W/tested)]
    stats=validate_points(source,items)
    assert stats['centres']==sum(len(list(witnesses(s))) for s in items)
    end={p['id']:p for p in items if p['tick']==m.TICKS[p['id']]}
    assert set(end)==set(m.TICKS) and len(end)==80
    def data(i):return end[i]['stats']
    assert data(22)==[-.52,1.56,1.56]
    assert [data(i)for i in (29,30,31,32)]==[[1,0],[1,1],[1,2],[1,2]]
    assert data(37)==[1,3,4] and data(39)==[.5,1.] and data(42)==[.25,.5]
    assert abs(data(45)[0]-math.sqrt(.52))<1.e-7 and data(46)==[1.]
    assert data(59)==[10,5] and [data(i)for i in (60,64,65,66)]==[[0,10],[1,9],[7,3],[8,0]]
    assert data(70)==[8,10] and data(71)==[18,10] and data(74)==[2]
    impacts=[data(i)for i in (82,84,86,88)]
    assert impacts==[[1,120,21],[1,120,-1],[1,120,14],[8,120,-1]]
    assert data(92)==[20,0]
    return dict(points=stats,ratio=[1,4],normal=[data(45)[0],data(46)[0]],blockedPoint=5,
                outlineCorners=10,base=8,stitched=18,unpairedEdges=data(92),impacts=impacts)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(74)
    draft=P/'drafts/074-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/074-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/Tq-l_4J9cuc/evidence.json')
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
        assert len(set(coords['fullFrameHashes']))==360
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)
        assert len(set(pixels))==len(seq)
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1783 and sum(r['frames']for r in info['timing'])==1783
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[(8, '미리 두 조각으로 나눠 두면 돼요.', 'We can prepare two pieces in advance.'), (18, '한 장만 골라서 잘라 볼게요.', 'Let’s pick one triangle and cut it.'), (19, '판보다 높은 점은 양수,', 'Give points above the plane a positive sign,'), (20, '낮은 점은 음수로 표시해요.', 'and those below a negative sign.'), (27, '만나는 곳에 점을 찍어요.', 'Mark both intersections.'), (30, '위쪽엔 사각형이 남아요.', 'A four-sided patch stays above.'), (39, '새 점에 무늬의 한가운데를 붙이면,', 'Map the middle of the pattern to that point.'), (40, '쭉 뻗던 줄이 꺾이죠.', 'A straight stripe bends.'), (45, '파랑 셋에 주황 하나를 섞고,', 'Mix three parts blue to one part orange.'), (46, '화살표 끝을 원까지 늘려요.', 'Extend the tip back to the unit circle.'), (47, '길이는 다시 같고, 방향만 달라지죠.', 'Same length again, but a new direction.'), (53, '바닥이 보이는 테두리를 따라가면,', 'Trace the rim above the visible base.'), (59, '이러면 빈 홈까지 덮어 버려요.', 'That would cover the notch too.'), (61, '안에 다른 점이 없는 삼각형을 찾아요.', 'Find a triangle with no other corner inside.'), (71, '이 점을 지나는 선을 더 그으면,', 'Split the rim triangles at those points.'), (81, '자르기 전 모양을 그대로 쓰면,', 'Keep the original shape,'), (88, '여덟 덩어리를 따로 감싸면 돼요.', 'Here we can wrap eight convex pieces.'), (92, '자르는 순간 새 면을 만들었거든요.', 'created at the instant of the cut.')]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['회전하면서 보이는 별의 줄무늬가 두 층으로 벌어지고 빈 입구가 드러난다.', '미리 나눈 곳에 단면이 있고 자르는 높이를 올리면 선이 갈라진 자리와 어긋난다.', '노란 선이 내려오고 하늘색 격자가 케이크 왼쪽으로 들어와 오른쪽으로 빠져나온다.', '옆면을 돌려 대각선이 든 부분을 확대한 뒤 두 삼각형 중 붉은 한 장을 남긴다.', '판의 기준선이 변하면서 왼쪽 아래 부호가 양에서 음으로 달라진다.', '두 교점을 이으면 아래 작은 삼각형 하나와 위 사각형이 생긴다. 위쪽에 대각선을 그으면 세 개다.', '아래 한 칸과 위 세 칸을 눈금으로 보고 새 점까지의 비율을 계산한다.', '절반의 무늬를 붙일 때 꺾인 선이 사분의 일에서 다시 곧아진다.', '노란 화살표의 길이가 약 0.72로 줄고 같은 방향을 따라 원 둘레까지 뻗어 다시 1이 된다.', '바닥까지 보이는 각도로 올라와 노란 경계선을 따라 움직이는 점이 출발점에 도착한다.', '위 꼭짓점에서 택한 빨간 삼각형 안에 홈의 끝점이 들어 있어 빈 곳이 막힌다.', '왼쪽 초록 귀를 잘라 남은 꼭짓점이 아홉 개로 바뀌고 마지막 세 점으로 좁혀진다.', '여덟 조각으로 별의 오목한 홈을 남긴 채 단면만 덮는다.', '옆면의 교점 열 개에 맞춰 열여덟 삼각형으로 나눈다. 오른쪽 조각을 뒤집어 두 단면의 방향을 비교한다.', '옆면과 같은 줄무늬를 빵 무늬로 바꾸면서 잘린 면이 구분된다.', '남아 있는 외곽선에 공이 멈추고 위아래를 따로 감싼 화면에서는 오른쪽으로 빠져나간다.', '팽팽한 외곽선은 홈을 가로막는다. 여덟 기둥으로 감싸면 공이 홈을 통과한다.', '같은 각도의 벌어진 별 조각에 나타난 빵 무늬를 열린 테두리와 비교한다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogCake074.Run · 1080×1080 · sampled teaching poses',
                 settings='케이크 단면의 교점, 무늬와 법선, 오목한 홈, 막힌 가장자리 수와 구체의 이동')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(74,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/074.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(74)
    evidence=read(root/cap['path'])
    probe=root/'cake074-9e9891220c8e3024-record.json'
    assert sha(probe)=='38635e76aaa89b0c030390cd04eadeb4269ec04641bc3b63dda9327a25149c9b' and read(probe)['geometry']==evidence['geometry']
    index={ (m['id'],m['tick']):i for i,m in enumerate(pilot_rows()) }
    for j,m in enumerate(probe_rows()):
        key=m['id'],m['tick']
        if key in index:assert read(probe)['frames'][j]==evidence['frames'][f'{index[key]:05}.png']
    rec=dict(n=74,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot074.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid074.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score074.TICKS[m['id']] and m['id'] in (3,5,6,8,13,16,18,22,27,29,32,37,39,42,45,46,50,54,57,59,63,65,67,70,71,74,79,82,84,86,88,92)},
       extra=[dict(path=f,sha256=v,title='별 모양 케이크 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='53장으로 방향과 위치를 먼저 보고 620장을 대조했다. 바닥이 보이는 곳과 새 면의 위치를 가리키는 선을 넣었다. 홈의 공을 놓치지 않도록 테두리를 더했다. 실제 게임에서 본 움직임과 자체 모형의 계산을 구분한다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),guide='2a088697ba5e754f244b0ecf0fec76e8f5f706b31bcc07738e1032513d92b452'),
       guide=dict(driver=sha(P/'grid074.py'),samples=620),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/074.json',rec);print(h)
if __name__=='__main__':lock()
