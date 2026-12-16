import pilot080 as driver
from pilot080 import *
import narrate,grid080
import math
tested='fountain080-e86a9dee65add2fb'
pre='b7c895eeaa726f9fa2bd97e12e309354164ae3ea336ea7721ce85e679b83ad23'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='2204fd8a6f816faad7b30285a963cd2514bf0f7486812bfca169920a47b21f93'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/080-input-v2.json')=='370cf740cdf15597b7c9bf472a9ad9080c6eddf8c6dd5995a7f6b42490099187'
    assert all(sha(P/k)==v for k,v in read(P/'trials/080-input-v2.json')['inputPins'].items())
    assert cfg['model']==sha(P/'show080.py') and cfg['route']==sha(P/'snackmesh078.py') and cfg['motion']==sha(P/'score080.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogFountain080.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot080.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==425 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid080.py')=='a402e98e9bebb8b6f69d9aa42665b45853b0cc800992d68335336815433e0ce3'
    state=root/'fountain-guide-2204fd8aa402e98e7f6a81e9/frames.json'
    assert sha(state)=='2151403716a7f73e1c8f3d5ac43167661df99ef10558b985e91561ef9198ab36'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid080.py')
    assert gallery['reviewer']==sha(P/'guide080.py') and gallery['selected']==425
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==12 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import score080 as m
    items=pilot_rows()
    source=[r for r, in grid080.trace(W/tested)]
    stats=validate_points(source,items)
    assert stats['centres']==sum(len(list(witnesses(s))) for s in items)
    end={p['id']:p for p in items if p['tick']==m.TICKS[p['id']]}
    assert set(end)==set(m.TICKS) and len(end)==85
    assert stats['centres']==641
    proof=driver.validate_samples(W/tested)
    assert proof['rows']==482 and proof['maxDelta']<.00002
    assert end[5]['marks']==end[40]['marks']==[0,2,0,.43,1,0]
    assert end[87]['marks']==[0,2.25,0,.43,2.25,0]
    assert end[92]['flags']&4 and not end[91]['flags']&4
    assert end[63]['stats'][1]-end[63]['stats'][3]==.25
    assert [round(n,1)for n in end[80]['stats'][-2:]]==[29.6,5.1]
    return dict(points=stats,unityCurve=proof,held=end[40]['stats'],together=end[87]['stats'],
                worstFrames=[list(x)for x in m.WORST],edgeLight=end[93]['marks'])


def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(80)
    draft=P/'drafts/080-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/080-input-v2.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/nrKDqyKMtUc/evidence.json')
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
        assert len(seq)==row['stop']-row['first']==v['frames']
        import frames080
        frames080.validate(seq,seq)
        assert round(seq[0]*60/1001)==row['first']
        assert row['frames']==len(seq)
        assert len(coords['fullFrameHashes'])==360
        repeats=[i for i,pixel in enumerate(coords['fullFrameHashes']) if i and pixel==coords['fullFrameHashes'][i-1]]
        assert not repeats
        assert len(set(coords['fullFrameHashes']))==360-len(repeats)
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)
        assert len(set(pixels))==len(seq)
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1407 and sum(r['frames']for r in info['timing'])==1407
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[
        (14,"같은 시간마다 똑같이,","If we add the same amount"),
        (15,"높이면 직선이 되죠.","at equal times, we get a line."),
        (16,"분홍 선을 보세요.","Look at the pink curve."),
        (17,"꼭대기로 갈수록 느려지죠?","It slows near the top."),
        (27,"일 초 간격으로,","we log one height"),
        (28,"높이를 적어 뒀어요.","every second."),
        (41,"그럼 앞뒤를 이으면요?","What if we join the two points?"),
        (45,"높이 차는 이 미터죠.","The difference is two metres."),
        (46,"그 절반을 더하면,","Add half the difference."),
        (56,"처음에 그렸던 곡선을,","Take our original curve."),
        (57,"다시 겹쳐 볼게요.","Lay it over the line."),
        (74,"여기선 차이가 없는데,","Here the gap is zero."),
        (76,"사 초 동안 매초 예순 번,","60 times per second for 4 s,"),
        (91,"물이 다시 내려오다,","The water descends."),
        (92,"사 초에 처음 높이가 되면,","At four seconds it returns to zero."),
        (93,"테두리도 켜져요.","The rim lights up too.")]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['출발한 파란 물 끝이 1.5초에 2m에 닿고 금빛 고리는 1m에 남는다.', '표의 1초와 2초 사이에 노란 점이 왔을 때 아래 파란 막대가 더 길다.', '불빛을 숨겼다. 물기둥이 솟아도 시작 높이를 알 수 있도록 오른쪽에 눈금을 남겼다.', '같은 시간 동안 흰 직선과 달리 분홍 곡선 끝의 기울기가 작아진다.', '가로축에서 옮기던 점을 위로 올려 세로 눈금에 맞췄다.', '2초, 3m에서 둥글게 돌아 4초에 0m가 된다.', '곡선에 닿은 선 위로 0초부터 4초까지 초록 칸을 채운다.', '1초와 2초 칸에 차례로 색이 들고 1.5초에 둘 다 꺼진다.', '노란 점이 1m에 머물다 2초에 3m로 옮겨간다.', '금색 괄호로 실제 물 끝과 불빛 사이의 1m 차이를 짚었다.', '가로축 중간부터 위로 이동해 파란 직선까지 닿는다.', '높이 차의 반만큼 왼쪽 막대를 채웠다. 출발 1m에 1m를 더했다.', '1.25초 점에서 왼쪽으로 이으면 1.5m다. 흰 점을 더해 네 구간을 구별했다.', '두 점 사이 파란 직선을 따라 노란 점이 올라간다.', '두 끝에서 겹치는 선을 분홍과 파랑으로 벌려 보였다.', '1.5초에 멈춘 노란 점과 원래 높이 사이를 흰 괄호로 짚었다. 두 높이는 25cm 차이다.', '긴 선을 흐리게 남겨 짧은 선이 분홍색에 더 가깝다는 것을 비교했다.', '같은 가로 폭을 넷으로 나눴다. 점의 높이는 분홍 곡선에서 읽었다.', '양 끝을 포함한 17개 위치에 민트색 점이 놓였다. 1.5초도 새 표에 들어온다.', '두 점이 겹친 뒤 다른 시각에 차이가 생겼다. 마지막에 가장 큰 차이가 나는 시각을 보여 줬다.', '두 막대를 같은 눈금으로 나란히 비교했다. 29.6cm와 5.1cm가 다른 줄에 나타난다.', '물과 빛에 같은 높이를 줬다. 두 수치가 같은 속도로 증가한다.', '1.5초의 2.25m에서 함께 멈췄다 내려와도 금빛 고리가 물 끝을 감싼다.', '3.98초 화면에선 꺼진 가장자리의 전등이 4초 화면에서 노랗게 켜진다.', '촘촘한 선을 따라가는 점에 금색 원을 더했다. 표 간격과 같은 값 공유의 효과를 구분했다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogFountain080.Run · 1080×1080 · sampled teaching poses',
                 settings='4초 분수 쇼, 1초와 0.25초 간격의 두 표, 초당 60회 241시각 대조, 가장자리의 점등 시각')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(80,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/080.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(80)
    evidence=read(root/cap['path'])
    probe=root/'fountain080-e4b6de1f0bffafa8-record.json'
    assert sha(probe)=='c66362f9c82ad8de7aee54fbc211b25d87fb09e9ccbd551eced311ba2a922e95' and read(probe)['geometry']==evidence['geometry']
    import json
    prior=W/'fountain080-e4b6de1f0bffafa8.jsonl'
    assert sha(prior)==read(probe)['config']['score']
    index={(m['id'],m['tick']):i for i,m in enumerate(pilot_rows())}
    current=pilot_rows()
    same=0
    for j,row in enumerate(prior.read_text().splitlines()):
        old=json.loads(row)
        pos=index[old['id'],old['tick']]
        # Graph marks were enlarged for the smaller screen in the second shoot.
        edited = old['view'] in {4,5,6,11,12,13,14,15,16,17,18,19,20,25}
        assert (old!=current[pos])==edited
        if old['id'] not in (41,66,67,68,77):
            assert old['marks']==current[pos]['marks']
        if not edited:
            assert read(probe)['frames'][j]==evidence['frames'][f'{pos:05}.png']
            same+=1
    assert len(read(probe)["frames"])==170 and same==68
    assert sha(root/'signs-a402e98e.jpg')=='334c1b65d84293b0fc09c5cf1bcfe4a7ac0690c161ce6daeb831b4847e6ada20'
    metrics['identicalProbeFrames']=same
    rec=dict(n=80,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot080.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid080.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score080.TICKS[m['id']] and m['id'] in score080.ENDS},
       extra=[dict(path=f,sha256=v,title='분수 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 시험 170장 검토 후 2초와 4초가 되기 직전임을 표기하고 오차 라벨을 띄웠다. 25cm를 가리키는 괄호를 붙이고 곡선을 다시 읽는 과정을 다듬었다. 두 번째 시험 425장과 주요 장면 확대 12장을 따로 대조했다.',
       details=dict(file='signs-a402e98e.jpg',sha256='334c1b65d84293b0fc09c5cf1bcfe4a7ac0690c161ce6daeb831b4847e6ada20'),
       previous=dict(probe=probe.name,probeSha=sha(probe),guide='a56b298909746b9959ec6bb78ec754f4706e052abacaf26dabec35c9a8d5d0a2'),
       guide=dict(driver=sha(P/'grid080.py'),samples=425),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/080.json',rec);print(h)
if __name__=='__main__':lock()
