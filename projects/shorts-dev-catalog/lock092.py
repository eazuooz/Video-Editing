import pilot092 as driver
from pilot092 import *
import narrate, grid092
import math
tested='hearth092-aee6129c8c56250f'
pre='15fa3fe7044c23e6a0e4e9b958343293637cd1559ef0d6153a0f9e7435a79f2b'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='baeb6b2c9f3d8222d148856d3c28bc388d812982f7c686687bba33a6381fcf8f'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/092-input-v3.json')=='2bebabd9a04d8eec448a0632b0ad7a80514ee6476a2a42b0e182def45cde492d'
    assert all(sha(P/k)==v for k,v in read(P/'trials/092-input-v3.json')['inputPins'].items())
    assert cfg['model']==sha(P/'flame092.py') and cfg['route']==sha(P/'cook092.py') and cfg['motion']==sha(P/'score092.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogHearth092.cs.txt')
    assert cfg['shader']==sha(editor/'Hearth092.shader')==sha(P/'Hearth092.shader.txt')
    assert cfg['driver']==sha(P/'pilot092.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==340 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid092.py')=='1245c62c1ef117cecffd55938e5b731dbb095e350b07cec498c14b0d6df0a06d'
    state=root/'hearth-guide-baeb6b2c1245c62ce5ea8c1a/frames.json'
    assert sha(state)=='0110559d8493be6942aa33d7b65da0b7b24b5b8e0f54707d3978ef226f91d3e0'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid092.py')
    assert gallery['reviewer']==sha(P/'guide092.py') and gallery['selected']==340
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==10 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from score092 import TICKS,pose
    stats=read(root/(tested+'-record.json'))['stats']
    assert stats['checks']==2040 and stats['worst']<.0001 and stats['minMargin']>=126
    import simmer092 as sim
    t=sim.open_report()['takes']
    data=grid092.cell_values()
    paired={str(i):[data[k][i] for k in ('upright','cross')]for i in (17,42,50,55)}
    assert paired=={'17':[187,186],'42':[242,0],'50':[223,62],'55':[164,214]},paired
    assert t['gust'][22]['lamp'][0]<0 and t['gust'][50]['lamp'][0]>7
    assert t['rise'][14]['sample'][1]<t['rise'][5]['sample'][1] and t['rise'][14]['sample'][4]>t['rise'][5]['sample'][4]
    return dict(unity=stats,comparison=paired,grid=sha(sim.RAW),guideBefore='9dde4b32763ad96b0460ab6cd896c1a43fd8096473abcaf495fd2eff4fbcee3a',
        interpretation='아래 막대는 같은 시각의 격자 한 칸에 담긴 열을 공이 없을 때와 통과할 때 비교한다. 온도 단위나 게임 속 측정값이 아니다.')

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(92)
    draft=P/'drafts/092-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/092-input-v3.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/yDpw9_oe1Eg/evidence.json')
    from select092 import check_windows
    meta=read(P/'trials/092-scout.json')
    events=root/'motion-5c1e4f4ad1e60409/study.json'
    assert sha(events)=='f4a13bb3cacb739ccb11088e31ef9bd0ac112e3eede5921274b844a9a377cb5f'
    check_windows(meta,[t//1001 for v in study['shots'].values() for t in v['pts']])
    assert sha(D/'game/yDpw9_oe1Eg/game.mp4')==source['sha256']=='7fca948f2dcb234a3bc7b94bedb6f41bb3c828bed1d52cc74ecd05ceeb65ef9b'
    selection={}
    occupied=set();seen=set()
    assert study['scale']==60000 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*60000)<=pts<round(z*60000)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        row,=[r for r in info['timing'] if r['shot']==k]
        assert (seq[0],seq[-1],len(seq))==(row['firstPts'],row['lastPts'],row['sourceFrames'])
        assert len(seq)==row['stop']-row['first']
        import timing089
        timing089.validate(seq,timing089.expand(seq))
        assert seq[0]==timing089.stamp(row['first'])
        assert row['frames']==len(timing089.expand(seq))==v['frames']
        assert len(coords['fullFrameHashes'])==len(seq)
        repeats=[i for i,pixel in enumerate(coords['fullFrameHashes']) if i and pixel==coords['fullFrameHashes'][i-1]]
        assert repeats==([77,78,84] if k=='G6' else [])
        assert len(set(coords['fullFrameHashes']))==len(seq)-len(repeats)
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)-len(repeats)
        assert len(set(pixels))==len(pixels)-len(repeats)-int(k=='G4')
        assert not seen.intersection(coords['fullFrameHashes']);seen.update(coords['fullFrameHashes'])
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==894 and len(seen)==891 and sum(r['frames']for r in info['timing'])==894
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[1, '이 모닥불에 공을 넣으면요?', 'What if a ball crossed this campfire?'], [2, '비슷한 불을 만들어 봤어요.', 'I built a similar fire.'], [3, '불꽃 그림을 반복해서 틀면,', 'Loop a fire animation,'], [4, '공 뒤에선 계속 타죠.', 'and it keeps burning behind the ball.'], [5, '이번엔 초록 막대를 보세요.', 'Now watch the green bar.'], [6, '공이 닿자 열이 사라져요.', 'The heat drops as the ball arrives.'], [7, '그대로 멈춰서 옆에서 보면,', 'Freeze it and look from the side.'], [8, '왜 여기에만 틈이 생길까요?', 'Why is there a gap only here?'], [16, '작은 칸들이 생기죠.', 'That gives us tiny cells.'], [17, '한 칸만 들여다볼게요.', "Let's look inside one cell."], [20, '공기가 어디로 얼마나 빨리 가는지는,', 'For the direction and speed of air,'], [21, '화살표로 표시해요.', 'draw an arrow.'], [23, '맨 아래에 열과 연료를 넣어요.', 'Add heat and fuel at the bottom.'], [25, '아직은 바닥만 밝죠.', 'Only the bottom glows so far.'], [28, '이걸 일 초에 예순 번 해요.', 'Repeat this 60 times a second.'], [32, '곧던 끝이 휘기 시작하죠.', 'The straight tip starts to bend.'], [38, '뒤쪽 칸의 빛도 더하면,', 'Add the light from deeper cells.'], [41, '공이 있는 칸은 비워 두고,', 'Clear the cells inside the ball.'], [42, '공기는 옆으로 돌아가게 해요.', 'Let the air flow around it.'], [43, '저 칸의 열이 줄었다가,', 'Heat falls in the marked cell.'], [44, '밑에서 열이 다시 올라오면,', 'As fresh heat rises from below,'], [45, '틈이 메워지죠.', 'the gap fills in.'], [48, '불길이 가운데서 막히자,', 'With the center blocked,'], [49, '냄비 밑을 따라 퍼지죠?', 'the flame spreads along the base.'], [52, '낮은 쪽에 먼저 닿아서,', 'The flame hits the lower side first,'], [53, '양쪽 높이가 달라져요.', 'so it bends at different heights.'], [54, '모양만 바꿔도 불길이 달라지죠.', 'Change the shape and the flame responds.'], [57, '돌을 비추는 빛은 그대로죠.', 'The light on the stones stays still.'], [60, '그 점들이 균형을 이루는 곳에,', 'Where those dots balance,'], [62, '밝기를 다 더해서 세기도 정해요.', 'Their total sets the intensity.'], [63, '오른쪽으로 바람을 불면,', 'Blow air to the right.'], [68, '참고 영상에 나온 실험에선,', "In the original creator's test,"], [69, '불에만 약 이 점 사 밀리초가 들었대요.', 'Fire alone took about 2.4 ms.'], [70, '장비와 해상도에 따라 달라요.', 'It depends on hardware and resolution.'], [71, '마지막으로,', 'One last look.'], [72, '불 옆의 돌을 잘 보세요.', 'Watch the stones beside the fire.'], [74, '돌에 비친 빛도 변하죠.', 'The light on the stones changes too.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['장작 위에 밝은 줄기가 서고 아래 붉은 단면이 흔들린다.', '공이 왼쪽으로 지나가도 아래쪽 열은 원 안을 그대로 통과한다.', '공이 닿자 초록 막대만 사라지고 노란 막대는 남는다.', '공을 멈추고 시점을 옆으로 돌려 뒤쪽 공간을 보여 준다.', '왼쪽의 둥근 테두리와 불 사이에 검은 틈이 있고, 공을 넣은 쪽의 열이 비었다.', '장작은 고정된 채 붉은 띠의 굽는 방향이 바뀐다.', '불꽃 주변을 두르는 사각 상자가 나타난다.', '칸을 가르는 두 방향의 선이 차례로 나타난다.', '시점이 돌아가며 뒤쪽에도 칸이 이어진다.', '아래쪽 주황 상자 오른편 맨 윗줄에 열이 표시된다.', '하늘색 상자로 바뀌며 남은 연료가 표시된다.', '초록 상자 안의 위쪽 화살표와 하단 속도 값을 함께 읽는다.', '밝은 회색 상자 옆에 마지막 줄을 가리키는 화살표가 있다.', '아래 주황 띠 위에 열과 연료 막대가 길게 놓인다.', '노란 막대가 짧아지고 파란 막대가 길어진다.', '주황 막대가 차 있지만 위쪽 장작 위에는 낮은 띠만 남는다.', '상승 표시가 켜진 뒤 기둥이 커지기 시작한다.', '아래의 화살표를 따라 붉은 영역이 위쪽으로 번진다.', '붉은 띠와 위의 기둥이 모두 길어진다.', '거의 한 색인 빨간 기둥과 둥근 윗부분이 보인다.', '회전이 켜지면서 가는 끝부분과 화살표가 좌우로 흔들린다.', '아래 단면에서 어두운 가장자리가 사라지고 중심만 밝게 남는다.', '같은 순간 아래 한 층은 선명하게 빛나고 위의 입체 모형은 아직 어둡다.', '기둥 안쪽부터 밝아진다.', '아래 한 층이 끊길 때도 위쪽의 불은 이어진다.', '위의 공과 아래 파란 테두리가 같은 쪽에서 다가온다.', '원 테두리 안에서 주황색이 사라진다.', '화살표가 남은 열을 따라 공 가장자리로 휜다.', '공을 넣지 않은 칸의 노란 막대가 남는 동안 초록 막대가 거의 비어 있다.', '공이 왼쪽으로 빠지고 초록 막대 길이가 회복된다.', '상하로 열린 틈에 불꽃 한 줄기가 이어진다.', '넓은 회색 냄비가 장작 위에 놓인다.', '아랫면을 따라 밝은 부분이 수평으로 퍼진다.', '가장자리에 다다른 열이 냄비 옆을 감싸고 위로 솟는다.', '냄비가 놓였던 위치에 비스듬한 고기가 보인다.', '낮은 쪽부터 열이 닿고 양 끝을 지나는 높이가 다르다.', '고기 윗부분까지 열이 올라온다. 하단은 앞뒤 최고값이라 가려진 열도 보인다.', '위에는 불과 돌이 보이고 아래에는 불을 가린 채 돌 두 곳에 고리가 찍힌다.', '위에서 불이 기울 때 아래 빛의 분포는 그대로다.', '아래 불기둥을 따라 노란 점들이 생긴다.', '밝은 중앙부에서 큰 점이 보인다.', '하늘색 원이 아래쪽의 굵고 밝은 부분에 놓인다.', '하단 오른쪽에 빛의 총량이 표시된다.', '오른쪽을 향한 화살표가 나타나고 불기둥이 기운다.', '기울어진 불을 따라 아래쪽에서 빛나는 영역이 오른쪽으로 이동한다.', '하늘색 막대 전체를 한 장에 배정한다.', '하단에 초당 장수와 한 장에 쓸 수 있는 시간이 보인다.', '노란 부분이 한 장에 쓸 시간 중 일부를 차지하고 장비와 해상도를 밝힌다.', '노란 영역이 남고 아래에 이 모형의 측정값이 아니라는 문구가 나타난다.', '장작 위에 다시 곧은 기둥이 서고 돌 두 곳에 고리가 찍힌다.', '공이 오른쪽에서 들어와 중앙을 통과하면서 불이 낮아진다.', '공이 왼쪽으로 빠지고 양옆의 돌에 비친 빛이 밝아지며 기둥이 이어진다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogHearth092.Run · 1080×1080 · sampled teaching poses',
                 settings='장작과 돌이 있는 화덕 위의 불꽃과 같은 시각의 열 단면 또는 빛의 변화를 비교했다. 발헤임의 내부 구현은 추정하지 않는다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(92,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/092.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(92)
    evidence=read(root/cap['path'])
    prior=root/'hearth092-eba966c3cb028505-record.json'
    assert sha(prior)==info['contrast']['priorResult']

    rec=dict(n=92,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot092.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid092.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score092.TICKS[m['id']] and m['id'] in {l['id']for l in p['lines']if l['shot'].startswith('D')}},
       extra=[dict(path=f,sha256=v,title='화덕의 열과 빛 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='유니티 수정 촬영 340장을 10장 시트로 확인했다. 그래프와 밑글을 보완한 5장도 다시 대조했다. 상승, 공이 지나가는 칸의 열, 고기와 냄비 아래의 갈림, 두 돌의 밝기를 봤다.',
       previous=dict(capture=sha(prior),changes=info['contrast']),
       guide=dict(driver=sha(P/'grid092.py'),samples=340),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/092.json',rec);print(h)
if __name__=='__main__':lock()
