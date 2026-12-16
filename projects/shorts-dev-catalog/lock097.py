import pilot097 as driver
from pilot097 import *
import narrate, grid097
import math
tested='camp097-008f1ec704fd25c8'
pre='eef18d33812226aa701fef2bbaa841aac088317b80d634832f7b3d81f4d3a148'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='13ae1a8f2faa0d4969cb88921904577d6b10f32c0a7b44131f921d2454c9401d'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/097-input-v1.json')=='3452560211c9e6758dff30e4f1e8d0100b201c920cfb6b64b0276d59e3073d6f'
    assert all(sha(P/k)==v for k,v in read(P/'trials/097-input-v1.json')['inputPins'].items())
    assert cfg['model']==sha(P/'crowd097.py') and cfg['route']==sha(P/'camp097.py') and cfg['motion']==sha(P/'score097.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogCamp097.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert cfg['driver']==sha(P/'pilot097.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==375 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid097.py')=='f2725d3758df8207de7d0db6ccd54c358cc6cc6b1fe60bac2ddcec606d1d98e7'
    state=root/'camp-guide-13ae1a8ff2725d372055fb5d/frames.json'
    assert sha(state)=='71ce58f5225792d2a2ca32a995e46b13189f60caa776b075b4a40e86e4d80d96'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid097.py')
    assert gallery['reviewer']==sha(P/'guide097.py') and gallery['selected']==375
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==11 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from score097 import TICKS,pose,COSTS
    stats=read(root/(tested+'-record.json'))['stats']
    assert stats['checks']==2250 and stats['worst']<.001 and stats['minMargin']>73
    def end(k):return pose(k,TICKS[k])
    assert end(7)['span']==2.4 and len(end(11)['slots'])==6
    assert [end(i)['slots'][0]['status'] for i in [16,17,19,26,27]]==[0,1,2,0,2]
    assert end(27)['slots'][0]['guest']==6 and len(end(32)['people'])==4
    assert [r['guest']for r in end(38)['slots']]==[-1,-1,0,1,-1]
    widths=[end(i)['people'][1]['x']-end(i)['people'][0]['x'] for i in [46,48]]
    assert widths==[1.2,2.15]
    assert [r['guest']for r in end(76)['slots']]==[1,0,2]
    assert [round(COSTS[key]['total'],2)for key in ['first','order','minimum']]==[16.86,15.24,14.28]
    return dict(unity=stats,assignment=COSTS,widths=widths)


def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(97)
    draft=P/'drafts/097-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/097-input-v1.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/cwQ7rPFvGYk/evidence.json')
    from isorevise097 import check_windows
    meta=read(P/'trials/097-scout-b.json')
    events=root/'motion-d9d1e2e7b9a4aab2/study.json'
    assert sha(events)=='9e7f27d754cbb3728ee2883be59870a39f7dceff7cd691a06007fdb713ec59a6'
    from isotiming097 import PTS
    indices={stamp:i for i,stamp in enumerate(PTS)}
    check_windows(meta,[indices[t] for v in study['shots'].values() for t in v['pts']])
    assert sha(D/'game/cwQ7rPFvGYk'/source['name'])==source['sha256']=='a823534f5b94f17ebfd0faff55f60fcb5878a7d9c50f434528a7de40a2e05df2'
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
        import isotiming097
        isotiming097.validate(seq,isotiming097.expand(seq))
        assert seq[0]==isotiming097.stamp(row['first'])
        assert row['frames']==len(isotiming097.expand(seq))==v['frames']
        assert len(coords['fullFrameHashes'])==len(seq)
        assert coords['pts']==seq and coords['pixels']==pixels
        unique=dict.fromkeys(p["gameCandidates"],180)
        assert len(set(coords['fullFrameHashes']))==unique[k] and len(set(pixels))==unique[k]
        assert not seen.intersection(coords['fullFrameHashes'])
        seen.update(coords['fullFrameHashes'])
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1080 and len(seen)==1080 and sum(r['frames']for r in info['timing'])==1080
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[1, '일꾼들이 여기 모이죠?', 'Workers gather here.'], [2, '왜 한 점에 안 겹칠까요?', "Why don't they pile up?"], [3, '모두 같은 점을 향하면,', 'Aim for one point.'], [4, '이렇게 길이 한데 모여요.', 'All paths meet here.'], [5, '제가 만든 모닥불로 볼게요.', "Here's my campfire."], [6, '불에 너무 가까이 서면 안 되죠?', 'Too close to the fire?'], [7, '이만큼 거리를 둬요.', 'Step back this far.'], [10, '그 위에 여섯 자리를 잡아요.', 'Mark six places.'], [12, '발밑에 원이 보이죠?', 'See the rings below?'], [13, '우리 실험에선 노란 점부터,', 'In our test, yellow'], [14, '가장 가까운 자리를 골라요.', 'picks the nearest spot.'], [15, '도착한 뒤에 표시하면요?', 'Mark it on arrival?'], [16, '그새 파란 점도 거길 고르겠죠.', 'Blue might pick it too.'], [17, '그래서 출발할 때 예약해요.', 'So reserve it first.'], [18, '테두리만 노랗죠?', 'Only the rim is yellow.'], [19, '도착하면 안까지 채워요.', 'Fill it on arrival.'], [22, '한 명 더 오면요?', 'One more visitor?'], [25, '노란 점이 떠나면,', 'Yellow leaves.'], [26, '다시 빈자리로 바꿔요.', 'Free the spot.'], [27, '이제 흰 점이 들어가죠.', 'White can move in.'], [28, '바로 옆에 건물이 있다면요?', 'A wall in the way?'], [31, '벽에 걸린 곳은 빼고 골라요.', 'Skip those two.'], [34, '앞쪽만 쓸 수 있다면,', 'If only the front works,'], [37, '노란 점이 먼저 맡았으니,', 'Yellow takes the centre.'], [38, '파란 점은 바로 옆으로 가요.', 'Blue takes the next one.'], [41, '다섯 명을 한 줄로 세워 볼게요.', 'Line up five people.'], [42, '이런 게 대형이에요.', "That's a formation."], [48, '다섯 명이 여전히 한 줄이죠.', 'Still five in one row.'], [49, '줄이 돌면 누가 어디로 가죠?', 'Who goes where?'], [53, '파란 점부터 가까운 곳으로,', 'Blue picks nearest.'], [54, '분홍은 그다음으로 가까운 곳,', 'Pink picks next.'], [55, '노랑은 남은 자리로 가요.', 'Yellow takes the last.'], [56, '다른 자리로 가는데도,', 'Different spots,'], [57, '파랑과 분홍의 길이 교차하죠?', 'but two paths cross.'], [58, '왼쪽부터 번호를 붙일게요.', 'Number from the left.'], [62, '걷는 거리도 제일 짧을까요?', 'Least walking too?'], [65, '그런데 노랑과 파랑이,', 'What if yellow and blue'], [66, '자리를 바꿔 보면요?', 'swap places?'], [67, '파랑은 더 멀리 가야 해요.', 'Blue walks farther.'], [68, '대신 노랑이 아낀 거리가,', 'But yellow saves'], [69, '그보다 더 길어요.', 'even more.'], [70, '그래서 합이 십사 미터 남짓이죠.', 'Just over 14 m in all.'], [71, '이렇게 사람마다,', 'For each person,'], [72, '세 자리까지 거리를 적어요.', 'list all three distances.'], [73, '한 줄에 하나를 고르되,', 'Pick one per row.'], [74, '같은 자리는 두 번 못 써요.', 'Use each spot once.'], [75, '그중 합이 제일 작은 짝을 찾아요.', 'Find the lowest total.'], [76, '헝가리 알고리즘이 한 방법이죠.', 'Try the Hungarian method.'], [77, '실제 화면만 보고는,', 'Footage alone'], [78, '어떤 계산을 썼는지 몰라요.', "can't tell us the rule."], [79, '우리 모닥불은 왜 안 겹쳤죠?', 'Why no pile-up here?'], [80, '모이는 곳은 하나지만,', 'One meeting place,'], [81, '멈출 자리는 따로 줬거든요.', 'but a spot for each.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['여섯 색이 불 주변 고리 쪽으로 걸어온 뒤 원 안이 채워졌다.', '세 길이 한 점에서 만난다. 셋이 합쳐지기 전까지만 다가간다.', '불을 위에서 보면 한가운데다.', '선을 늘리면 바닥의 반지름 표시가 0에서 2.4 m까지 커진다.', '한 바퀴 도는 동안 끝점이 둘레에 머문다.', '시작 한 곳에서 마지막 여섯 곳까지 흰 고리가 생긴다.', '앞뒤 두 인물은 위에서 일부 겹치지만 평면의 노란 화살표가 가장 가까운 곳을 가리킨다.', '파랑과 노랑 모두 같은 고리를 가리킨다.', '걷기 시작할 때 오른쪽 고리가 노랗게 보인다.', '발이 다가갈 때 비어 있던 노란 원 안이 끝에 채워진다.', '같은 모닥불을 각자 다른 방향에서 보고 선다.', '오른쪽 바깥에 흰 점이 따로 보인다.', '여섯 고리가 모두 찬 동안 흰 점은 화살표 옆에서 기다린다.', '오른쪽 부분만 보면 노랑이 벗어나고 고리가 비었다.', '흰 점이 이동하면서 흰 고리가 채워진다.', '나무 벽과 겹친 두 곳에 주황색 엑스 표시가 있다.', '벽을 제외한 네 곳으로만 인물이 간다.', '긴 탁자 앞쪽에 노란 가로선이 있다.', '한 줄에 다섯 고리가 탁자 앞을 따라 생긴다.', '아래 두 점부터 가운데까지 두 선이 겹쳐 향한다.', '노랑이 가운데에 도착한 다음 파랑은 오른쪽으로 비킨다.', '세 사람이 순서대로 남은 고리 위치에 등장해 채운다.', '다섯 사람이 앞으로 같은 거리만큼 간다.', '다섯 고리를 가로지르는 노란 선을 덧붙였다.', '한 줄의 점과 고리가 나란히 겹쳐진다.', '바닥에서 두 점 간 거리가 1.20 m로 보인다.', '가운데가 움직이지 않고 간격이 2.15 m까지 늘어난다.', '오른쪽 위에 둘과 밑에 한 점이 보인다.', '위쪽에 빈 고리 세 곳이 보인다.', '파란 선이 오른쪽으로 곧게 이어진다.', '분홍이 가운데로, 노랑이 왼쪽으로 차례로 이어진다.', '파랑과 분홍 선의 교차 위치에 흰 원이 생겼다. 충돌 시각을 뜻하지 않는다.', '위 세 자리와 아래 세 점에 왼쪽부터 1, 2, 3이 보인다.', '파랑에서 가운데 자리로, 분홍은 오른쪽으로 가서 교차가 사라진다.', '세 거리 중 노랑은 약 5.39 m다.', '세 직선거리의 반올림 전 합이 약 15.24 m다.', '노랑과 파랑의 목적지만 맞바뀐다.', '파랑은 1.60 m 정도 늘어난다.', '노랑은 약 2.56 m 줄어든다.', '합계가 약 14.28 m다.', '거리표에 세 행과 세 열이 있다.', '첫째 행은 가운데, 둘째는 왼쪽, 셋째는 오른쪽 칸이 채워진다.', '색과 같은 조합으로 걷고 도착하면 고리가 찬다.', '세 선이 보여도 실제 게임의 계산은 단정하지 않는다.', '처음과 같은 모닥불에 각자 남은 자리를 채우며 끝난다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        for key in ('change','result','why'):
            s[key]=s[key].replace('흰옷','흰 점').replace(' 옷',' 점')
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogCamp097.Run · 1080×1080 · sampled teaching poses',
                  settings='머리 위와 평면도에 같은 색을 표시했다. 위는 인물과 자리, 아래는 평면도 또는 세 사람의 거리표다. 실제 게임의 내부 구현은 단정하지 않는다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(97,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/097.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(97)
    evidence=read(root/cap['path'])
    prior=root/'camp-guide-13ae1a8fcda8956b2055fb5d/frames.json'
    assert sha(prior)=='8c7dec22509a119b66b42b262af3ca58893a681e2c2d070af8ab944198320d28'

    rec=dict(n=97,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot097.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid097.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score097.TICKS[m['id']] and m['id'] in {l['id']for l in p['lines']if l['shot'].startswith('D')}},
       extra=[dict(path=f,sha256=v,title='빈자리와 이동 거리 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='Unity 시험 375장을 배열로 보고 보강 후 열 지점을 다시 봤다. 선착순의 교차, 가로 순서의 해소, 두 자리 교환 전후 거리와 같은 열을 두 번 고르지 않는 표를 대조했다.',
       previous=dict(guide=sha(prior),changes=['옷 대신 실제 머리 위와 바닥에 보이는 점으로 설명','오른쪽 확대 표시','가로 기준선','번호와 거리표 위치 조정','반올림 전 합계 안내']),
       guide=dict(driver=sha(P/'grid097.py'),samples=375),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/097.json',rec);print(h)
if __name__=='__main__':lock()
