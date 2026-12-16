import pilot095 as driver
from pilot095 import *
import narrate, grid095
import math
tested='tiles095-ae1fa516624afca4'
pre='ebfc0709d3f50ebf887a868dfe74f0f65832b695ce1fbdc0217f6c69612e60ab'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='a7d5c942570897f37e73cd30449ba548cfbafc032d5754929069233a9c4e6ee7'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/095-input-v1.json')=='3c407b501a2ca353a90b0c75dfa37932994d15702330dda8d3508234f3ae2f2c'
    assert all(sha(P/k)==v for k,v in read(P/'trials/095-input-v1.json')['inputPins'].items())
    assert cfg['model']==sha(P/'tiles095.py') and cfg['route']==sha(P/'street095.py') and cfg['motion']==sha(P/'score095.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogTiles095.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert cfg['driver']==sha(P/'pilot095.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==320 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid095.py')=='a940b8a5fd614f7ce0fcfb7f7312ebac809d7d6cbad1981f768ab06156b7797a'
    state=root/'tiles-guide-a7d5c942a940b8a5dbfeefa5/frames.json'
    assert sha(state)=='b82f271b6ab11be1380f20a818db6cbfe9c03ad02a44af1bb18458764a830b06'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid095.py')
    assert gallery['reviewer']==sha(P/'guide095.py') and gallery['selected']==320
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==9 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from score095 import TICKS,pose
    stats=read(root/(tested+'-record.json'))['stats']
    assert stats['checks']==1920 and stats['worst']<.001 and stats['minMargin']>70
    def end(k):return pose(k,TICKS[k])
    assert [end(k)['east'][27] for k in (20,21,22)]==[1,2,3]
    assert end(36)['hit']==[0,1,3] and end(38)['hit']==[0,1,3]
    assert [end(k)['count'] for k in (43,44,45,47,48)]==[0,0,16,16,64]
    assert [end(k)['count'] for k in (52,53,58,62)]==[96,64,64,128]
    assert end(52)['east']==end(53)['east']==end(62)['east']
    assert end(64)['east'][27]==2 and end(70)['east'][27]==3
    return dict(unity=stats,point=[1,2,3],fifthTriangle=end(36)['hit'],
        direct=end(52)['count'],tiles=end(53)['count'],twoPictures=end(62)['count'])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(95)
    draft=P/'drafts/095-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/095-input-v1.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/50MIn15K04I/evidence.json')
    from select095 import check_windows
    meta=read(P/'trials/095-scout.json')
    events=root/'motion-54d48d6d35f0f9c8/study.json'
    assert sha(events)=='22b255481c1653db6e8e7ceed9cd3d3fb9edbdf9360ad18317f0f4f71442972c'
    from timing095 import times
    indices={stamp:i for i,stamp in enumerate(times())}
    check_windows(meta,[indices[t] for v in study['shots'].values() for t in v['pts']])
    assert sha(D/'game/50MIn15K04I'/source['name'])==source['sha256']=='964ad8f01b4d4471737d20403f37b1e90a37d94715904c8584b99d4d0f83dfdd'
    selection={}
    occupied=set();seen=set()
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
        import timing095
        timing095.validate(seq,timing095.expand(seq))
        assert seq[0]==timing095.stamp(row['first'])
        assert row['frames']==len(timing095.expand(seq))==v['frames']
        assert len(coords['fullFrameHashes'])==len(seq)
        assert coords['pts']==seq and coords['pixels']==pixels
        unique=dict(G1=80,G2=78,G3=75,G4=75,G5=75,G6=72)
        assert len(set(coords['fullFrameHashes']))==len(set(pixels))==unique[k]
        assert not seen.intersection(coords['fullFrameHashes'])
        seen.update(coords['fullFrameHashes'])
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==455 and len(seen)==455 and sum(r['frames']for r in info['timing'])==910
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[3, '안 보이는 색도 저장해야 할까요?', 'Save that hidden color too?'], [4, '작은 도로로 실험해 볼게요.', 'Try a tiny road.'], [5, '왼쪽은 색이 바뀔 때마다,', 'Left, save every change.'], [6, '오른쪽은 한 구역씩 저장해요.', 'Right, save a tile at a time.'], [8, '몇 번 저장했을까요?', 'How many writes?'], [13, '길과 선, 차를 네모로 그려요.', 'Three boxes for road, line, car.'], [18, '휴대폰 칩이 색을 바꿀 때마다,', 'Each time the chip paints,'], [19, '칩 밖의 메모리에 적어 볼게요.', 'write to external memory.'], [23, '한 점에만 벌써 세 번이죠.', 'Three writes for one pixel.'], [24, '이 점엔 파란색만 남는데요.', 'Only blue remains here.'], [28, '특히 칩 밖으로 멀리 보낼 때요.', 'Especially off the chip.'], [29, '칩 안에 두면 어떨까요?', 'Keep it on the chip?'], [36, '차를 그린 오 번 조각은요?', 'Take triangle five on the car.'], [37, '닿는 구역마다 번호를 적어요.', 'List it in each tile it hits.'], [38, '여기선 세 곳에 적었죠.', 'Three lists this time.'], [41, '이 점이 회색에서 흰색으로,', 'This pixel goes gray, white,'], [42, '다시 파란색으로 바뀌죠.', 'then blue.'], [44, '열여섯 점의 색이 다 정해지면,', 'Once all 16 are ready,'], [45, '마지막 색만 한 번씩 내보내요.', 'write each final color once.'], [54, '그만큼 전기도 덜 쓸까요?', 'Does power drop as much?'], [55, '목록을 만드는 일도 들잖아요.', 'Making lists also costs work.'], [57, '다른 예를 들어 볼게요.', 'Try a different case.'], [58, '도로만 그린 그림도 필요하다면요?', 'Need the road alone too?'], [65, '색을 압축하는 칩도 있으니,', 'Some chips compress colors,'], [66, '실제 전송량은 달라질 수 있어요.', 'so traffic can vary.'], [69, '가려질 색까지 밖에 쓰는지,', 'Do we write hidden colors?'], [70, '그것도 따져 보세요.', 'Count those trips too.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['흰 줄 위 파란 차체와 그 아래 같은 지점의 원 두 개가 보인다.', '차 두 대와 도로가 좌우에 나란히 보인다.', '회색에 흰 선과 파란 네모가 차례로 올라간다.', '오른쪽 네 칸이 위에서 아래로 차례대로 채워진다.', '양쪽 여덟 줄의 흰색과 파란색 위치가 같다.', '차가 오른쪽에서 선을 덮는다. 노란 원 안의 색이 흰색에서 파랑으로 변한다.', '차의 모양을 아래쪽 여덟 줄의 격자에 대응했다.', '가운데 두 열에 흰색이 보이고 네 칸 너비의 차가 가로지른다.', '노란 대각선과 세 층의 네모가 보인다.', '윗면 한 조각에 점이 찍힌다. 아래 오른쪽에 한 줄씩 36점이 쌓인다.', '밖으로 향하는 화살표와 함께 오른쪽 그림이 세 번 달라진다.', '회색 화면을 오른쪽에 적는다.', '가운데 두 열만 흰색이 된다.', '가운데 네모가 파랗게 바뀐다.', '아래 세 색이 나란히 놓이고 가운데에 세 번이 표시된다.', '회색과 흰색을 쓴 기록은 세 색 안에 남고 해당 점은 파랗다.', '계산 표시 다음에 바깥 화살표가 켜진다.', '옮기는 길을 따라 노란 점이 움직인다.', '왼쪽 전체 그림에서 오른쪽으로 일부만 들어간다.', '오른쪽에는 네 줄에 네 점씩 보인다.', '연두색 경계로 나뉜 그림에서 노란 사각형이 이동한다.', '파란 네모가 네 구역의 한가운데에 걸친다.', '차 모양의 삼각형 반쪽에 노란 점이 박히고 세 구역에 5가 뜬다.', '왼쪽 아래를 제외한 세 구역에서 같은 번호를 번갈아 강조한다.', '왼쪽 위 열여섯 점이 왼편에 크게 보인다.', '여섯 번호와 대각선이 보인다. 왼쪽 위 구역에는 여섯 조각이 모두 닿는다.', '선택한 칸의 회색이 흰색과 파란색으로 덮인다.', '바깥쪽 그림은 비고 숫자는 영이다.', '왼쪽은 열여섯 점의 색이 다 정해졌고 오른쪽은 아직 비었다.', '합계가 열여섯으로 오르고 표시한 점에는 파란색만 도착한다.', '왼쪽 그림이 비었다 다시 차고 오른쪽에는 첫 구역이 남아 있다.', '아래 두 구역까지 채워지고 예순네 번이 된다.', '파란 차를 위에서 보면서 오른쪽 네 구역의 차 모양이 이어진다.', '회색과 흰색과 파랑 순서대로 숫자가 오른다.', '맨 아래에 세 수의 합이 나오고 두 그림이 같다.', '구역을 따라 기록하면 합계가 예순네 번에 멈춘다.', '완성 그림 옆에 따로 번호를 적은 삼각형의 칸들이 보인다.', '흰 선만 보이는 도로를 먼저 저장한다.', '왼쪽 도로에는 선이 남고 오른쪽에 파란 차가 들어온다.', '두 그림을 다 저장한 횟수는 백스물여덟 번이다.', '차가 오른쪽으로 가고 노란 원에 흰 선이 드러난다.', '회색이 이어진 첫 열을 연두색으로 감싼다.', '똑같은 그림 위에 칠하기와 기록을 따로 적었다.', '안에서 세 번 덮어도 바깥 원에는 파란색이 한 번만 들어온다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogTiles095.Run · 1080×1080 · sampled teaching poses',
                  settings='프로젝트 자동차로 달리며 가림을 보고 아래 64점 모형에서 바깥에 적은 색을 센다. 실제 기기의 전력 측정이나 특정 게임의 내부 구현을 단정하지 않는다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(95,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/095.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(95)
    evidence=read(root/cap['path'])
    prior=root/'tiles-guide-a7d5c94217436401dbfeefa5/frames.json'
    assert sha(prior)=='28b0a2de65a64f3d2809049b353b1bca428e14a6cc58d53a3403f4bb11f7aaef'

    rec=dict(n=95,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot095.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid095.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score095.TICKS[m['id']] and m['id'] in {l['id']for l in p['lines']if l['shot'].startswith('D')}},
       extra=[dict(path=f,sha256=v,title='차선과 타일 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='Unity 시연 320장 전체를 배열로 보고 아래 표기 수정 뒤 열두 곳을 다시 확인했다. 안에서 여러 번 바꾼 한 점은 바깥에 한 번만 쓴다. 중간 그림까지 남기는 조건에서는 총 128번을 쓴다.',
       previous=dict(guide=sha(prior),changes=['비교 그림에서 차가 가린 상태 표시','한 점과 구역 합계 분리','5번 삼각형과 다른 번호의 관계 추가','16점 작업 공간 크기 표시']),
       guide=dict(driver=sha(P/'grid095.py'),samples=320),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/095.json',rec);print(h)
if __name__=='__main__':lock()
