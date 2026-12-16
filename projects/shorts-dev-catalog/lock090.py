import pilot090 as driver
from pilot090 import *
import narrate, grid090
import math
tested='wind090-b08dc5875f0fa7f3'
pre='029328d45a3c53246d00cd63739fd1dc13edcbd37454891740ee16cb5f786eed'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='403a9fb3ec42eebbf7c5e74dc822146ddf0500db977adfaf943140dbf2440ec4'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/090-input-v2.json')=='1668be9181e45e94947c5a12b1cf59338a36e635bb4c75a8dae19b2332cccb15'
    assert all(sha(P/k)==v for k,v in read(P/'trials/090-input-v2.json')['inputPins'].items())
    assert cfg['model']==sha(P/'wind090.py') and cfg['route']==sha(P/'farm090.py') and cfg['motion']==sha(P/'score090.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogWind090.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert cfg['driver']==sha(P/'pilot090.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==380 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid090.py')=='3c6efdf7a2004087aec251f1b86fb7c3f383290edaa2be37b1f00a93d8959b10'
    state=root/'wind-guide-403a9fb33c6efdf7ca2acc5a/frames.json'
    assert sha(state)=='741e13ccd5cd1eab56f12518cd3604af092debaf07eb51ea120a6674af2fa7a9'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid090.py')
    assert gallery['reviewer']==sha(P/'guide090.py') and gallery['selected']==380
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==11 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from score090 import TICKS,pose
    stats=read(root/(tested+'-record.json'))['stats']
    assert stats['checks']==2280 and stats['worst']<.001 and stats['minMargin']>84
    assert stats['minPanelSpread']>19
    from wind090 import SHADE, CLEAR, FAN, wind_shadow
    assert math.dist(SHADE,FAN)==math.dist(CLEAR,FAN)==4
    assert wind_shadow(SHADE) and not wind_shadow(CLEAR)
    a,b=pose(52,TICKS[52]),pose(64,TICKS[64])
    assert a['ypush']==a['bpush']==b['ypush']>b['bpush']==0
    return dict(unity=stats,distances=[4,4],radius=5,
        interpretation='거리와 가림을 분리했다. 벽을 돌아오는 길은 설계자가 저장한 방향에 따라 달라진다.')








def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(90)
    draft=P/'drafts/090-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/090-input-v2.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/lQ3JmyMwB6c/evidence.json')
    from select090 import check_windows
    meta=read(P/'trials/090-scout.json')
    events=root/'motion-528f3d90265b248c/study.json'
    assert sha(events)=='8648804fd99ad9da0701b2e21eb47bb59f793e7bcd2ec630abdba852c4573fad'
    check_windows(meta,[t//256 for v in study['shots'].values() for t in v['pts']])
    assert sha(D/'game/lQ3JmyMwB6c/game.mp4')==source['sha256']=='b726778a2f04e203820d37c851c91b0e2ef097c15b73c5d3e32f1e5f0d89ce65'
    selection={}
    occupied=set();seen=set()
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
        assert len(seq)==row['stop']-row['first']
        import timing090
        timing090.validate(seq,timing090.expand(seq))
        assert seq[0]==timing090.stamp(row['first'])
        assert row['frames']==len(timing090.expand(seq))==v['frames']
        assert len(coords['fullFrameHashes'])==len(seq)
        repeats=[i for i,pixel in enumerate(coords['fullFrameHashes']) if i and pixel==coords['fullFrameHashes'][i-1]]
        assert not repeats
        assert len(set(coords['fullFrameHashes']))==len(seq)-len(repeats)
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)
        assert len(set(pixels))==len(pixels)
        assert not seen.intersection(coords['fullFrameHashes']);seen.update(coords['fullFrameHashes'])
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==984 and sum(r['frames']for r in info['timing'])==984
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[2, '우리도 이런 들판을 만들다가,', 'While making a field like this,'], [10, '파란 잎을 보세요.', 'Watch the blue leaf.'], [15, '그럼 이삭은 어느 쪽으로,', 'Which way will this stalk bend,'], [18, '뾰족한 쪽이 방향,', 'The tip shows direction.'], [21, '잎은 지금 있는 곳에서', 'Each leaf reads the wind'], [22, '바람의 값을 읽어요.', 'at its own position.'], [26, '밀을 한 줄로 심고,', 'Plant a row of wheat.'], [32, '어느 쪽이 먼저인지 헷갈리죠?', 'Where did it start?'], [35, '양 끝의 거리는 사 미터예요.', 'The ends are four metres apart.'], [36, '이 휨이 초속 사 미터로 가면,', 'At four metres a second,'], [37, '끝은 일 초 뒤에 휘죠.', 'the last bends a second later.'], [38, '밀이 옆으로 걸어간 걸까요?', 'Did the wheat walk sideways?'], [39, '뿌리는 그대로, 순서만 달라요.', 'Only the timing changed.'], [43, '반지름은 오 미터죠.', 'The radius is five metres.'], [46, '둘 다 사 미터 떨어져 있어요.', 'are both four metres away.'], [52, '벽을 검사하지 않은 거죠.', 'but never checked for a wall.'], [53, '집 뒤엔 뭐가 있을까요?', 'What’s behind the house?'], [54, '송풍기에서 바라보면,', 'Look from the fan.'], [66, '바람을 끌 수만 있어요.', 'It can only switch wind off.'], [74, '바닥을 작은 칸으로 나누고,', 'Divide the ground into cells.'], [77, '가까운 화살표 네 개를 섞고,', 'Blend four nearby arrows,'], [82, '아래 잎은 벽을 돌아가죠.', 'Below, leaves curl around.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['나란한 밀의 이삭이 오른쪽으로 같이 기울었다가 왼쪽으로 돌아온다.', '벽이 올라간 뒤에도 노란 뿌리와 파란 뿌리 위 이삭이 동시에 움직인다.', '옆 화면에서는 벽이 잎을 가리지만 아래 평면에서는 세 출발점이 보인다.', '세 위치에서 오른쪽을 향한 화살표가 보인다.', '잎 세 개가 동시에 오른쪽으로 움직여 빈 원이 남는다.', '낮은 시야에서 파란 잎 왼쪽에 벽이 보인다.', '하얀 원은 벽 오른쪽에 남고 파란 잎이 더 오른쪽으로 이동한다.', '파란 잎 앞에만 화살표가 생긴다.', '밀 끝의 노란 점과 화살표가 좌우로 바뀐다.', '위쪽 시점의 민트 화살표가 한쪽으로 돌아간다.', '같은 방향에서 길이가 늘어나며 위쪽의 이삭이 더 휜다.', '노란 잎의 위치만 달라져도 같은 방향이 표시된다.', '벽 뒤쪽과 앞쪽에 같은 길이로 화살표가 나타난다.', '다섯 줄기 아래에 파란 원이 남는다.', '밑동과 중간과 끝에 찍힌 점 중 노란 점이 제일 멀리 움직인다.', '다섯 개의 불이 동시에 켜지고 밀도 함께 일어난다.', '오른쪽에서 두 번째 밀이 맨 먼저 기운다.', '같은 순서로 불이 여기저기서 켜진다.', '왼쪽에서 오른쪽으로 기울기가 넘어간다.', '첫 이삭과 끝 이삭 사이 눈금이 네 칸이다.', '시간 표시와 함께 끝 이삭은 처음보다 1초 뒤부터 휜다.', '흰 눈금과 파란 원이 움직이지 않는다.', '관목 사이 송풍기의 날개가 회전한다.', '민트 원이 커지고 다섯 번째 점에 닿는다.', '흰 잎은 원 밖에서 그대로 있다.', '파란 선과 노란 선 모두 송풍기와 잎 사이에 세 개의 중간 점이 있다.', '두 잎이 같은 방향으로 밀리고 두 원이 남는다.', '돌벽이 파란 선 위로 올라온다.', '파란 선이 가려져도 두 원에서 같은 거리를 이동한다.', '송풍기 높이에서 벽 왼쪽에 노란 잎만 보인다.', '아래 평면의 파란 잎 위치가 위에서는 벽으로 가려진다.', '아래 시점에서 파란 선은 벽을 만나고 노란 선은 벽 끝을 비껴간다.', '벽 끝 두 점을 지난 선이 화면 오른편으로 뻗는다.', '어두운 색이 벽 뒤쪽에 펼쳐진다.', '직선으로 그은 파란 표시가 벽 앞에서 끝난다.', '원 안에서 파란 잎은 어두운 부분에 속한다.', '파란 잎은 처음 원에 있고 노란 잎만 이동한다.', '벽 앞에는 화살표, 뒤에는 멈춘 잎이 남는다.', '앞쪽에서 차례로 다른 방향의 화살표들이 보인다.', '두 잎이 위아래로 갈라지며 벽 양 끝 바깥에 닿는다.', '벽을 지난 두 잎이 화면 안쪽으로 좁혀 온다.', '한 번에 전체 경로를 따라간다. 위아래의 원이 벽 양 끝을 지나간다.', '뒤쪽에 추가로 출발한 여러 잎과 가운데 멈추는 잎이 있다.', '가까운 화살표 네 개를 아래쪽에 확대했다.', '왼쪽과 오른쪽 화살표의 방향이 다르다.', '네 원 사이에서 각 화살표와 다른 민트색 방향이 나타나고 다음 칸으로 넘어간다.', '벽을 위로 옮기면 노란 길과 벽이 만나는 위치에 빨간 점이 켜진다.', '벽이 원위치로 돌아오고 위는 바람 그림자, 아래는 방향 지도로 나뉜다.', '위의 파란 잎은 그대로 있고 아래의 두 잎은 벽 끝을 돌아간다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogWind090.Run · 1080×1080 · sampled teaching poses',
                  settings='옆이나 송풍기 시점과 같은 시각의 위쪽 카메라를 함께 촬영했다. 위쳐 3의 바람 구현을 추정하지 않는다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(90,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/090.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(90)
    evidence=read(root/cap['path'])
    prior=root/'wind090-e278b06ba9458f97-record.json'
    assert sha(prior)=='401b76e690bc94c5125d7600aef19b18221a23f6305d33228a8015e6b607036f'

    rec=dict(n=90,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot090.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid090.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score090.TICKS[m['id']] and m['id'] in {l['id']for l in p['lines']if l['shot'].startswith('D')}},
       extra=[dict(path=f,sha256=v,title='바람과 풀 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='빈 화면이 나온 첫 시도는 폐기하고 두 번째 시험의 380개 표본과 11장 시트를 대조했다. 뿌리, 이삭, 두 잎과 각 위치의 화살표, 벽을 옮긴 뒤 지도와 어긋난 위치를 확인했다.',
       previous=dict(capture=sha(prior),changes=info['changes']),
       guide=dict(driver=sha(P/'grid090.py'),samples=380),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/090.json',rec);print(h)
if __name__=='__main__':lock()
