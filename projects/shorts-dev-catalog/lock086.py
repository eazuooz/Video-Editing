import pilot086 as driver
from pilot086 import *
import narrate, grid086
import math
tested='yard086-0a1f006a5a4a752c'
pre='2fd2ef85b9a6521fcc484aca5d34e3619841e3d658274402f6bd02cc0c63df1b'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='b677a3e9e4a8c2aa4a83989dcf539ac7794742bc8dc328df059b9c53676c9470'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/086-input-v3.json')=='7b548f4d9866e8a80cebb465e0c9c3dd07943e9b11b498baf42bf7c5bb45fcf0'
    assert all(sha(P/k)==v for k,v in read(P/'trials/086-input-v3.json')['inputPins'].items())
    assert cfg['model']==sha(P/'field086.py') and cfg['route']==sha(P/'cart086.py') and cfg['motion']==sha(P/'score086.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogYard086.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot086.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==345 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid086.py')=='24f8365a1c324c211974b6fc16f81922d0c307e0c94007a25a09fa50658b4fb5'
    state=root/'yard-guide-b677a3e924f8365a66ae8813/frames.json'
    assert sha(state)=='26b12525d99ea2bd552ba76c735816db812995324b428d88db8ed8d525a5915c'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid086.py')
    assert gallery['reviewer']==sha(P/'guide086.py') and gallery['selected']==345
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==10 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from field086 import experiment
    from parade086 import counts,turns
    stats=read(root/(tested+'-record.json'))['stats']
    assert stats['centres']==655 and stats['cartInstances']==1514 and stats['frames']==345
    assert stats['distanceError']<.00001 and stats['maxError']<.001
    measures=json.loads(json.dumps(experiment()))
    assert measures==read(P/'drafts/086-shot-study.json')['experiment']
    assert measures['separateVisits']==1940 and measures['visited']==109 and measures['nearVisits']==2
    assert measures['steps']==15 and measures['closedVisits']==54
    history=turns()
    assert len(history)-1==33 and counts(history)==(330,120)
    return dict(grid=measures,convoy=dict(steps=33,moves=330,waits=120),unity=stats)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(86)
    draft=P/'drafts/086-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/086-input-v3.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/O47PZbrgnTk/evidence.json')
    from motion086 import unused
    meta=read(P/'trials/086-lead-b.json')
    events=root/'motion-c325b2d5f11ad9da/study.json'
    assert sha(events)=='863c61dafdd6eba8c5a046cc5a228be629abd3f8f4584f486a97edce418b4e72'
    meta['ranges']=read(events)['ranges']
    unused(meta)
    assert sha(D/'game/O47PZbrgnTk/excerpt-first-25s.mp4')==source['sha256']=='2d3fff9fb444c00c112b2396c193e41bb508f058e8141962fd43aa4932f6e604'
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
        assert len(seq)==row['stop']-row['first']
        import timing086
        timing086.validate(seq,timing086.expand(seq))
        assert seq[0]==timing086.stamp(row['first'])
        assert row['frames']==len(timing086.expand(seq))==v['frames']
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
    assert len(occupied)==984 and sum(r['frames']for r in info['timing'])==984
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[1, '여기, 한곳으로 몰려가죠?', 'Heading to one spot?'], [2, '길도 각자 찾아야 할까요?', 'Must each find a route?'], [3, '수레 스무 대를 보내 볼게요.', 'Let’s send twenty carts.'], [9, '어디로 돌아가야 빠를까요?', 'Which way is shorter?'], [11, '창고까지 남은 건 영 칸.', 'At the barn, zero steps.'], [12, '바로 옆은 한 걸음,', 'One step next door.'], [14, '벽을 건너뛰지 않고,', 'No jumping over walls.'], [15, '문을 지나 숫자가 퍼져요.', 'Numbers spread via the gate.'], [16, '수레가 있던 칸은 십오,', 'Fifteen where we started.'], [18, '숫자가 하나 줄어드는 쪽에,', 'Point to a neighbour'], [22, '한 칸 내려가 볼까요?', 'Move down one cell.'], [23, '창고는 더 멀어졌는데,', 'Farther from the barn,'], [24, '문까지는 한 걸음 줄었죠?', 'but nearer the gate.'], [25, '모퉁이를 돌아서,', 'Turn the corner.'], [26, '숫자가 줄다가 영이 되면 끝.', 'Zero means we’re there.'], [27, '이렇게 여러 줄이 서도,', 'Even in many rows,'], [28, '모두 한 장만 보면 돼요.', 'one map can guide them.'], [31, '각자 사방으로 찾으면요?', 'If each searches alone?'], [36, '반대로 창고에서 시작하면,', 'Start at the barn instead.'], [38, '물론 움직일 때마다,', 'But with every move,'], [41, '두 기수가 갈라지죠?', 'See the riders split?'], [43, '개발팀은 뭘 재 봤을까요?', 'What did the team time?'], [46, '한 명과 이백 명을 비교하면,', 'Compare 1 with 200.'], [47, '지도 계산은 약 네 배 반,', 'Map time rose about 4.5×.'], [48, '각자 움직임을 조절하는 데는,', 'All steering combined'], [49, '다 합쳐 약 칠십 배였어요.', 'took about 70× as long.'], [51, '둘이 한 칸을 노릴 수 있죠.', 'Two may want one cell.'], [52, '파란 수레가 먼저 들어가면,', 'Blue takes the cell.'], [53, '노란 수레는 기다려요.', 'Yellow waits.'], [58, '그냥 새 칸의 화살표를 봐요.', 'Read the new cell’s arrow.'], [59, '창고까지 길이 이어져요.', 'It leads to the barn.'], [62, '다시 세니 이쪽은 길이 없죠.', 'Recount. No route here.'], [67, '지금 있는 칸과 창고까지,', 'Our cell and the barn'], [68, '두 칸만 보면 끝나요.', 'Just two to check.'], [74, '그렇다면 방향 지도 한 장을,', 'Then one map of arrows'], [75, '스무 대가 같이 쓸 수 있어요.', 'can guide all twenty.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['짐칸과 바퀴가 붙은 수레에서 시작해 스무 대의 배치를 위에서 본다.', '벽 반대편의 주황 지붕 창고를 비춘다.', '바닥에 격자가 생기고 수레 근처의 네 방향이 표시된다.', '노란 테두리를 두른 수레 바로 오른쪽을 회색 벽이 막고 있다.', '창고 지붕 아래 빈 고리를 보이다 목적지를 0으로 표시한다.', '0 옆에 1이 나타나고 그 바깥이 2로 채워진다.', '벽 오른쪽부터 채워지다가 아래쪽 문에서 왼쪽으로 넘어간다.', '수레를 치우니 노란 바닥에 15, 바로 밑 연두색 칸에 14가 읽힌다.', '작아지는 숫자 쪽을 향해 노란 화살표가 내려간다.', '다른 칸에도 화살표가 채워지지만 0인 지점은 비어 있다.', '한 칸 내려가면서 목적지와의 직선거리가 늘어난다.', '벽 밑의 입구를 향해 노란 방향 표시가 이어진다.', '입구를 건넌 수레가 오른쪽으로 들어가 위로 꺾어 창고까지 간다.', '여러 수레가 하나의 지도에서 칸에 따라 다른 방향을 읽는다.', '수레가 바뀌자 첫 번째에 색칠한 칸이 다시 칠해진다.', '겹친 칸을 중복해서 센 방문 횟수가 1,940까지 올라간다.', '목적지에서 한 번 퍼진 뒤 109칸에서 멈춘다.', '스무 대를 보내자 누적 이동 횟수가 330으로 늘어난다.', '발표 자료를 비교할 막대 세 개와 기병 수 표시를 소개한다.', '1명, 10명, 200명 순으로 숫자를 강조한다.', '파란 막대 아래 0.247, 0.376, 1.11ms가 표시된다.', '조정 시간 합계가 노란 막대로 바뀌고 0.008, 0.044, 0.561ms를 비교한다.', '서로 다른 방향의 수레가 같은 빈칸을 향해 있다.', '파란 수레가 먼저 들어갈 동안 노란 수레는 제자리에 남는다.', '같은 칸을 번갈아 차지하는 두 대와 방향 화살표를 같이 본다.', '노란 수레가 원래 줄에서 옆으로 벗어난다.', '옮겨진 위치에서 다시 읽은 화살표가 문을 거쳐 목적지에 닿는다.', '문을 막은 빨간 칸을 향한 흰 화살표를 보인 뒤 왼쪽 안내가 사라진다.', '화면에 수레 한 대만 남긴다.', '창고에 붙은 칸과 창고 칸을 세면 2에서 끝난다.', '같은 조건에서 전부 채우면 109칸으로 늘어난다.', '스무 대가 보는 목표가 창고 하나로 모인다.', '같은 너비의 수레들이 통과하는 한 칸짜리 문을 다시 보여 준다.', '각자 있는 칸의 화살표로 방향을 바꾸며 문을 통과해 창고로 간다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogYard086.Run · 1080×1080 · sampled teaching poses',
                 settings='13×9 격자에서 상하좌우 한 칸씩 이동한다. 스무 대가 같은 창고를 향할 때의 탐색과 회전, 통과 순서를 분리한다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(86,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/086.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(86)
    evidence=read(root/cap['path'])
    probe=root/'yard086-b9a43d3d4245d471-record.json'
    assert sha(probe)=='b9608fd897bbff7887329cd06c1bca9bc714b501b9fae0f08827bc683a010516'
    assert read(probe)['geometry']==evidence['geometry']
    previous=root/'yard-guide-b9608fd8094fecb866ae8813/frames.json'
    assert sha(previous)=='67b9a39ed25edb9e635d0f0100550433ea614783d326a0ce49ede8c38bc698de'
    assert read(previous)['inputs']==sha(probe)
    rec=dict(n=86,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot086.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid086.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score086.TICKS[m['id']] and m['id'] in score086.ENDS},
       extra=[dict(path=f,sha256=v,title='수레와 방향 지도 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 촬영 138장과 시험 촬영 345장을 보고 다시 촬영한 345장 중 변경된 74장과 같은 271장을 대조했다. 수레를 치워 15와 14를 읽고, 창고 지붕과 문을 막은 다음의 흰 화살표를 확인했다. 조정 시간 합계 표제도 짧게 바꿔 관련 열 장을 다시 봤다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),guide=sha(previous)),
       guide=dict(driver=sha(P/'grid086.py'),samples=345),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/086.json',rec);print(h)
if __name__=='__main__':lock()
