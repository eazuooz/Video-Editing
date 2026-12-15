import pilot070 as driver
from pilot070 import *
import narrate,grid070
import math
tested='balls070-01c069c91b2518b7'
pre='8ae71b9ac98f2dfb9c4172c8d92fa82018b1390999248fc10ddf58a4006a7a7f'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='a156d5cd35261f7ad6afae16faf01cd53e53793345ebd632b75092731c427605'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/070-input.json')=='a8d61fc21205e197c40ffa0c82f25d7988151a29370c4d533d42059f3581e780'
    assert cfg['model']==sha(P/'balls070.py') and cfg['motion']==sha(P/'score070.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogCleaner070.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot070.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==608 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid070.py')=='ab80b07a6f2dfbacf284004a6b8f0deb119c82cf149439ca740ff88879e2755d'
    state=root/'balls-guide-a156d5cdab80b07a133b4b32/frames.json'
    assert sha(state)=='bd13b869ac495c70d6258f4650b8462aed240e3cd1044582d6e25ebb769dfe60'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid070.py')
    assert gallery['reviewer']==sha(P/'guide070.py') and gallery['selected']==608
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==17 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import balls070 as model
    items=pilot_rows()
    trace=[r for r, in grid070.trace(W/tested)]
    stats=validate_points(trace,items)
    assert stats['centres']==22289
    end={p['id']:p for p in items if p['tick']==score070.TICKS[p['id']]}
    assert set(end)==set(score070.TICKS)
    def balls(i):
        return [model.Disc(x,z,r) for x,y,z,r,k,ang in grid070.objects(end[i])]
    assert len(balls(3))==256 and len(balls(7))==4
    assert len(end[7]['lines'])==6*5
    assert end[13]['balls'][4::6].count(2)==3 and end[14]['balls'][4::6].count(3)==1
    assert abs(end[14]['distance']-.13)<1e-6 and end[15]['distance']==0
    def cells(i):return [model.address(a,.5) for a in balls(i)]
    assert cells(23)==[(-1,-1),(0,0)] and model.touch(*balls(23))
    assert not model.touch(*balls(31)[:2]) and model.touch(*balls(33)[:2])
    assert cells(34)[1][0]-cells(34)[0][0]==end[34]['reach']==2
    assert len(set(cells(35)))==4 and cells(38)[:2]==[(0,0),(0,0)]
    assert [round(end[i]['distance']*100) for i in range(43,46)]==[78,50,40]
    assert [end[i]['balls'][4::6].count(3) for i in (50,52,55)]==[5,2,2]
    assert end[55]['lines'][2]==end[55]['robot'][0]+end[55]['ring']
    assert end[56]['balls'][-2]==0 and score070.pose(56,30)['balls'][-2]==4
    assert [round(end[i]['distance'],3)for i in (60,61,62)]==[1,1.5,1.75]
    assert [b.x for b in balls(66)]==[-.25,.25]
    for key,i in [('sparse',73),('crowded',76)]:
        r=grid070.bench[key]
        group=balls(i)
        assert all(max(abs(b.x-x),abs(b.z-z),abs(b.r-w))<1e-9 for b,(x,z,w) in zip(group,r['coordinates'],strict=True))
        assert len(group)==r['n']==256 and len(r['measurementsNs'])==32
        assert r['matched'] and len(list(model.candidates(group,.5)))==r['candidates']['cells']
        assert [r['candidates']['cells'],r['exact']]==([676,242] if key=='sparse' else [32640,32640])
    assert end[77]['distance']>.5 and end[80]['distance']==.5
    return dict(samples=len(items),**stats,near=3,touching=1,remaining=0,
                benchmark=sha(grid070.benchfile),timing='32회 중앙값, 공 후보와 거리 검사 및 칸 생성 포함, 렌더 제외',
                planarLimits='두 공을 위에서 내려다봤을 때 바닥 위치가 같아도 높이는 다르다.')

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(70)
    draft=P/'drafts/070-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/070-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/WLAmw0sgN6k/evidence.json')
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
        assert len(seq)==len(set(seq))==v['frames']==round((z-a)*60)
        assert len(set(pixels))==len(seq)
        assert seq==[round((a+i/60)*15360) for i in range(len(seq))]
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1762
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    for num,ko,en in [
        (2,'서로 닿은 쌍만 어떻게 찾을까요?', 'How could we find just the pairs that touch?'),
        (7,'네 개만 남겨도 여섯 쌍이죠.', 'Even four balls give us six pairs.'),
        (13,'주변에서 공 세 개를 골라요.', 'We find three nearby balls.'),
        (14,'그중 하나만 로봇과 겹치죠.', 'Only one overlaps the robot.'),
        (15,'겹친 만큼 그 공을 밀어요.', 'Move that ball out by the overlap.'),
        (19,'하늘색 공의 중심을 보고,','Look at the centre of the blue ball.'),
        (20,'그 칸에 일 번이라고 적어요.', 'Put its number, one, in that cell.'),
        (24,'중심은 다른 칸에 있어요.', 'Their centres are in different cells.'),
        (30,'같은 칸과 이웃 여덟 칸만 봐요.', 'Look in this cell and its eight neighbours.'),
        (37,'가로와 세로 번호를 넣으면,', 'Use the column and row as a key.'),
        (38,'이 칸엔 일 번과 이 번이 있네요.', 'Here we find balls one and two.'),
        (43,'중심 간격이 이보다 크면 벌어지고,', 'If the centres are farther apart, there’s a gap.'),
        (49,'가운데 점이 원 안에 있는 공은,', 'Balls with their centres inside the circle'),
        (50,'뒤에 있어도 골라요.', 'count even if they’re behind us.'),
        (55,'줄을 지나치면 끝점에서 재야 해요.', 'Past the end, measure from the tip.'),
        (56,'줄을 더 그으면 먼 공도 켜지죠.', 'Extend the line and a distant ball lights up too.'),
        (62,'일 미터 가던 공이 반 미터만 가요.', 'One metre in the first second, half that in the next.'),
        (64,'십 센티미터를 어떻게 나눌까요?', 'How do we split ten centimetres?'),
        (65,'양쪽에 오 센티미터씩,', 'Five centimetres on each side.'),
        (66,'그만큼만 움직여도 돼요.', 'That’s enough to separate them.'),
        (69,'제 실험에서 두 방법을 비교했어요.', 'I compared both methods in my experiment.'),
        (70,'어느 쪽이든 이백마흔두 쌍이 닿았어요.', 'Both found the same 242 touching pairs.'),
        (71,'그런데 칸으로 나눠서 검사한 건,', 'But with the grid, we only tested'),
        (73,'검사 시간도 짧아졌어요.', 'The checks took less time, too.'),
        (76,'칸을 만드는 시간까지 들어요.', 'Building the grid now costs extra time.'),
        (77,'위에선 두 공이 겹쳐 보이죠?', 'See how two balls overlap from above?'),
        (78,'옆에서 보니 한참 떨어져 있어요.', 'From the side you can see the gap.'),
        (79,'공이 튀다가 포개지려면,', 'If they need to bounce and stack,'),
        (80,'바닥에서 잰 거리만으론 부족해요.', 'distances along the floor aren’t enough.')]:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=[
        '공 네 개 사이 여섯 선과 256개에서 생기는 전체 후보 수를 비교한다.',
        '로봇이 이동하면 후보 셋 중 실제 겹친 하나를 13 cm만큼 옮긴다.',
        '하늘색 공의 중심으로 한 칸을 찾고 번호표를 붙인다.',
        '모서리 양쪽의 두 공은 대각선 칸에 있지만 닿는다.',
        '가운데 점의 간격이 64 cm인 두 공에서 반지름 합이 50 cm에서 68 cm로 커진다.',
        '가로 번호가 바뀌면서 같은 칸에 1번과 2번이 들어간다.',
        '반지름 합 50 cm 기준으로 틈, 접촉, 겹침을 구별한다.',
        '원 안에서는 다섯 개, 앞 부채꼴 안에서는 두 개의 중심이 선택된다.',
        '선분 옆과 끝점 밖에서 재는 방향을 구별하고 연장선에 있던 공을 제외한다.',
        '초마다 속도를 반으로 줄이면 이동은 1 m, 0.5 m, 0.25 m가 된다.',
        '10 cm 겹친 두 공이 5 cm씩 반대로 이동해 딱 닿는다.',
        '흩어진 256개에서 두 방식으로 같은 242쌍을 찾고 검사 후보를 676쌍으로 줄인다.',
        '몰리면 후보는 32,640쌍이다. 직접 측정한 이 배치에서는 칸 생성까지 해 시간이 늘었다.',
        '내려다볼 때 겹친 공 두 개가 옆에서 분리된다. 위 공이 떨어지고 튀면서 높이가 바뀐다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogCleaner070.Run · 1080×1080 · sampled teaching poses',
                 settings='농구장 모형, 청소 로봇, 반지름 25 cm 기본 공, 직교 카메라, 중심 좌표 추적')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(70,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/070.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(70)
    evidence=read(root/cap['path'])
    probe=root/'balls070-09aeaa29f6dfecbf-record.json'
    assert sha(probe)=='bfe9d1f9f7ad3492dab09b6493c83c2225805cc64930dbc815ae7cf5c7ae805d' and read(probe)['geometry']==evidence['geometry']
    index={ (m['id'],m['tick']):i for i,m in enumerate(pilot_rows()) }
    for j,m in enumerate(probe_rows()):
        key=m['id'],m['tick']
        if key in index:assert read(probe)['frames'][j]==evidence['frames'][f'{index[key]:05}.png']
    rec=dict(n=70,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot070.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid070.instructions[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score070.TICKS[m['id']] and m['id'] in (7,9,14,15,20,25,32,34,38,44,45,50,52,55,61,65,66,73,76,78,80)},
       extra=[dict(path=f,sha256=v,title='공의 중심과 주변 칸 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 시험 32장에서 공 둘레 효과가 접촉점보다 컸고 한곳에 몰린 256개가 한 덩어리로 보였다. 효과를 없앤 두 번째 시험 32장과 시연 608장을 보고 밀집한 중심점을 15배로 확대한 창을 확인했다. 모서리에서 거리가 50 cm를 넘는 동안은 질문을 유지하고 겹칠 때만 제목을 바꿨다. 위에서 하늘색 공이 살짝 비쳐서 개수 대신 겹쳐 보이는 두 공의 간격을 묻는다. 실시간 재생은 최종본에서 따로 검사한다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),earlier=sha(root/'balls070-000705f6a455878e-record.json')),
       guide=dict(driver=sha(P/'grid070.py'),samples=608),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/070.json',rec);print(h)
if __name__=='__main__':lock()
