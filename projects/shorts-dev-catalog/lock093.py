import pilot093 as driver
from pilot093 import *
import narrate, grid093
import math
tested='chime093-5b84c9f6aeb47bcf'
pre='76898d7186f9455fea7f2a49aafe90c52c1978305d38e78e2169b7d39f5d41f7'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='0652d3425cb82f86c9d6a3dc9a11f86576f758dd8b5d19c9f1745e0b3111a553'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/093-input-v1.json')=='dc72cadb7e1d6a25ba46c144c9a76fcaad70ad1075f454fa5ab9b9d60fbcf3bf'
    assert all(sha(P/k)==v for k,v in read(P/'trials/093-input-v1.json')['inputPins'].items())
    assert cfg['model']==sha(P/'pulse093.py') and cfg['route']==sha(P/'stage093.py') and cfg['motion']==sha(P/'score093.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogChime093.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert cfg['driver']==sha(P/'pilot093.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==305 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid093.py')=='694d21dbbf2dc2d2fec5102aa757fdacc0b977af7d7046eb467344eef6805177'
    state=root/'chime-guide-0652d342694d21dbf427b982/frames.json'
    assert sha(state)=='d77c3852d091aae920cad025c7cb95a63946018fb2fe8985b44b0d9c97a9ff89'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid093.py')
    assert gallery['reviewer']==sha(P/'guide093.py') and gallery['selected']==305
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==9 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from score093 import TICKS,pose
    stats=read(root/(tested+'-record.json'))['stats']
    from pulse093 import study,hits
    from grid093 import clock_reading
    assert stats['checks']==1830 and stats['worst']<.001 and stats['minMargin']>95
    moments=study()
    assert moments['sampled']==[] and moments['crossed']==[2]
    assert hits([100,150,200])==[1]
    def end(k):return pose(k,TICKS[k])
    assert len(end(17)['trail'])==9 and len(end(19)['trail'])==41
    assert end(17)['count']==end(19)['count']==1
    assert all(end(k)['count']==0 for k in (29,30,31,32))
    assert [end(k)['count']for k in (40,42,43,48,51,63,64,67)]==[1,1,1,0,1,0,0,1]
    assert pose(63,TICKS[63]-1)['count']==1 and pose(64,0)['count']==0
    assert clock_reading(end(59))=='180 + 30 = 210밀리초' and end(59)['offset']==60
    return dict(unity=stats,clock=clock_reading(end(59)),timing=moments,conclusion='두 꼬리에 점수 한 번씩, 경계에서는 앞 구간만 인정한다. 예상과 확정은 시각 기준을 맞춰 비교했다.')

















def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(93)
    draft=P/'drafts/093-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/093-input-v1.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/stMu49nKLwY/evidence.json')
    from select093 import check_windows
    meta=read(P/'trials/093-scout.json')
    events=root/'motion-74bfdc320458be0e/study.json'
    assert sha(events)=='433fcdf5a5ac14b8ae5d5b94e06dc8074187b6e276cf556317709eecc9fb0afc'
    check_windows(meta,[t//256 for v in study['shots'].values() for t in v['pts']])
    assert sha(D/'game/stMu49nKLwY'/source['name'])==source['sha256']=='0747e33ea2e23459a100400b7bdb6ff6109f0a6c00b4b20bf8a2d199e25604fe'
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
        import timing093
        timing093.validate(seq,timing093.expand(seq))
        assert seq[0]==timing093.stamp(row['first'])
        assert row['frames']==len(timing093.expand(seq))==v['frames']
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
    assert len(occupied)==1116 and sum(r['frames']for r in info['timing'])==1116
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[3, '가운데를 지날 때 불이 켜져요.', 'The middle key lights up.'], [5, '점수는 그대로 일 점이에요.', 'Still just one point.'], [7, '두 줄 다 같은 곳을 지났죠?', 'Both passed the middle.'], [8, '빛이 보일 때마다 점수를 주면,', 'If light meant a point,'], [9, '한 박자에 두 점이 될 수도 있어요.', 'one beat could score twice.'], [13, '노란 꼬리는 방금 지나온 길이에요.', 'Yellow shows the recent path.'], [14, '오 밀리초마다 점의 위치를 적고,', 'Log a spot every 5 ms.'], [15, '적어 둔 점들을 이어요.', 'Connect those spots.'], [16, '지난 사십 밀리초만 남기면,', 'Keep the last 40 ms.'], [17, '꼬리가 짧죠?', 'See the short tail?'], [18, '이백 밀리초로 늘리면,', 'Keep 200 ms instead.'], [22, '정한 속도에 흐른 시간을 곱해요.', 'Distance is speed times time.'], [31, '두 자리를 번갈아 볼게요.', 'Look at the two positions.'], [32, '가운데만 보면 놓치겠죠?', 'The middle looks empty.'], [37, '사이에 박자가 있는지 찾아요.', 'Find the beat in between.'], [39, '백에서 이백까지 확인하니까,', 'Check from 100 to 200.'], [40, '지나간 박자를 한 번 셀 수 있죠.', 'We count the beat once.'], [41, '백오십에서 딱 끊어 보면요?', 'What if we end at 150?'], [42, '앞 구간은 끝까지 세고,', 'Count the first interval’s end.'], [43, '다음 구간은 첫 순간을 빼요.', 'Skip the next start.'], [45, '백팔십에 누르면 삼십 밀리초 늦어요.', 'At 180, we’re 30 ms late.'], [48, '끝보다 십 밀리초 늦어요.', 'That’s 10 ms outside.'], [49, '누른 때는 백팔십 그대로예요.', 'Keep the press at 180.'], [51, '백구십까지니까 들어오죠.', 'Now 180 is inside.'], [52, '점 크기는 똑같죠?', 'Same dot size, right?'], [54, '둘이 합주하는데 시계가 다르면요?', 'What if two clocks disagree?'], [56, '같은 순간에 다른 시계는,', 'At the same moment,'], [57, '삼십 밀리초 앞선다고 해 보죠.', 'the shared clock is 30 ms ahead.'], [60, '기준 박자는 백오십이니까,', 'The shared beat is at 150.'], [62, '사십 밀리초를 넘어서 실패예요.', 'That exceeds the 40 ms limit.'], [66, '긴 꼬리로 돌아와도,', 'Back to the long trail.'], [67, '한 박자를 딱 한 번만 세면 돼요.', 'One beat still scores once.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['점이 건반 다섯 개의 왼쪽에서 출발하고 무대 양끝에 스피커가 남는다.', '점이 가운데에 들어올 때 건반이 내려가고 위쪽 램프에 민트색 불이 켜진다.', '점이 오른쪽으로 움직이고 위에 일 점이 남는다.', '다시 출발한다. 위의 노란 선이 점 바로 뒤까지만 남는다.', '점 두 개의 끝이 나란한데 하늘색이 훨씬 길다. 점수는 하나다.', '같은 긴 자취에 두 표식이 뜨지만 위쪽 점수는 하나다.', '현재 위치 문구와 화살표가 하얀 고리를 따라간다.', '왼쪽의 노란 원과 오른쪽의 흰 원이 선의 양 끝을 잡는다.', '작은 점들이 한 줄로 이어지고 기록 수가 늘어난다.', '아홉 개 위치만 남아 길이가 짧다.', '왼쪽 끝이 뒤로 늘어나며 기록 수가 마흔하나까지 올라간다.', '왼쪽의 세로선과 출발점이 겹친다.', '고리가 떠난 길이를 아래 화살표가 재고 있다.', '아래쪽 하늘색은 위쪽 노란 길이의 두 배에 도달한다.', '속도를 돌리면 화살표가 왼쪽 기준에서 일정하게 늘어난다.', '가운데 한 칸을 사이에 두고 하단의 원 위치가 건너뛴다.', '건반 왼쪽에 있는 점과 시간자 왼쪽 고리가 맞는다.', '두 번째 점은 오른쪽으로 와 있다.', '두 원이 가운데의 사각형에 닿지 않는다.', '두 점의 사이를 연결한 녹색 선이 기준선을 지난다.', '100에 둘레가 생긴다.', '200으로 둘레가 이동한다.', '노란 150이 두 숫자 중앙에 나타난다.', '확인 구간 끝에서 일 점이 되고 무대가 밝아진다.', '노란 점이 두 구간의 경계선에 놓인다.', '다시 보기로 100에서 시작한다. 150에 이르면 점수가 오른다.', '시작점의 빈 동그라미를 떠나도 일 점을 유지한다.', '중심선에서 오른쪽 입력까지 화살표가 이어진다.', '범위 끝은 130과 170이다. 흰 점은 170 오른쪽이다.', '입력 아래 판정이 붉은 원이고 점수가 영이다.', '같은 흰 점이 180에 남는다.', '민트색 막대가 늘어나며 양끝 수치가 110과 190으로 바뀐다.', '같은 시각이 원 안에 들어와 점수가 하나다.', '키의 너비나 원의 지름은 넓어지지 않는다.', '나란한 두 점 가운데 아래쪽만 민트색 선 위에 있다.', '먼저 예상 일 점이 켜진다.', '차이를 반영하기 전에는 두 점이 같은 곳에 있다.', '누른 자리는 그대로이고 아래쪽만 210까지 움직인다.', '공통 점과 기준 박자의 간격이 60으로 보인다.', '아래 점이 막대 끝을 넘어 빨갛게 남는다.', '처음에 예상 일 점을 보인 뒤 확정 영 점으로 바뀐다.', '처음과 같은 두 줄의 빛이 왼쪽에서 시작한다.', '가운데를 지나도 위쪽 숫자는 하나에서 멈춘다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogChime093.Run · 1080×1080 · sampled teaching poses',
                  settings='같은 건반을 무대와 위쪽 눈금으로 비교한다. 오스의 내부 채점이나 통신 방식을 추정하지 않는다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(93,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/093.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(93)
    evidence=read(root/cap['path'])
    prior=root/'chime-guide-0652d342d272ad42f427b982/frames.json'
    assert sha(prior)=='d7a919c7fda209517ed5c57fa465b8052c9c987596b9cd3b4176c92b2f7c98d4'

    rec=dict(n=93,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot093.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid093.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score093.TICKS[m['id']] and m['id'] in {l['id']for l in p['lines']if l['shot'].startswith('D')}},
       extra=[dict(path=f,sha256=v,title='잔상과 박자 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='305개 시점, 9장 시트에서 점과 긴 꼬리, 가운데 건반, 박자표, 서로 다른 시각의 점수를 대조했다. 표식을 다듬은 뒤 100·150·200, 180+30과 박자 차이 60을 재확인했다.',
       previous=dict(guide=sha(prior),changes=['구간을 되감는 표식','보정 전 안내','뺄셈 기호를 읽는 문장으로 변경','시계 차이와 박자 차이를 따로 계산']),
       guide=dict(driver=sha(P/'grid093.py'),samples=305),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/093.json',rec);print(h)
if __name__=='__main__':lock()
