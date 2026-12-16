import pilot099 as driver
from pilot099 import *
import narrate, grid099
import math
tested='tickets099-7de1db45892dc249'
pre='7f326a5adf33e4228eab2577eee222bd60dfd395ac047b53acc96d443edd1e31'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='9391014e023bbb3354bc19c0d3208af60faec7a24e81606fc27dc7ed15a4de2c'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/099-input-v1.json')=='6d465a50f6023f69d0225a2b83b09c83e525e88687239a4cfe31c88a47bd1cd9'
    assert all(sha(P/k)==v for k,v in read(P/'trials/099-input-v1.json')['inputPins'].items())
    assert cfg['model']==sha(P/'rewards099.py') and cfg['route']==sha(P/'dock099.py') and cfg['motion']==sha(P/'score099.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogDock099.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert cfg['driver']==sha(P/'pilot099.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==355 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid099.py')=='084cbd38276947b4076ca52de07e92f8765bb0c366f5bef9c5618eead592e168'
    state=root/'dock-guide-9391014e084cbd387e176618/frames.json'
    assert sha(state)=='fb85f3bf7740c8cad03e2a86971e6fff8e28ce6cb52fbb685cc7ff90876db64c'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid099.py')
    assert gallery['reviewer']==sha(P/'guide099.py') and gallery['selected']==355
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==10 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from score099 import TICKS,pose
    from odds099 import proof
    stats=read(root/(tested+'-record.json'))['stats']
    assert stats['checks']==2130 and stats['worst']<.001 and stats['minMargin']>52 and stats['minPanelSpread']>20
    assert len(TICKS)==71 and sum(t+1 for t in TICKS.values())==2627
    tips=[pose(i,TICKS[i]) for i in (19,21,34,35,63,64)]
    assert [s['ticket']for s in tips]==[62,94,94,94,94,62]
    assert [s['pick']for s in tips]==['fish','junk','junk','treasure','junk','fish']
    metrics=json.loads(json.dumps(proof()))
    assert metrics['pairs']==dict(junk=100,fish=8925,treasure=975)
    assert metrics['weights'][-1]==[82,4,11] and metrics['quantity']==[1,1,2,3,4]
    return dict(stats=stats,independentCounts=metrics,numbered=6,maximumRegularLevel=3)


def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(99)
    draft=P/'drafts/099-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/099-input-v1.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/_S_tG_8bMTA/evidence.json')
    import timing099
    from select099 import check_windows
    assert sha(D/'game/_S_tG_8bMTA/evidence.json')=='f3171fbc5734a8e9be20dc097dc5a16569bb31d56f91315cc8320ad44461b92e'
    assert sha(D/'game/_S_tG_8bMTA'/source['name'])==source['sha256']=='532f75e3ecf1bb6f2500e4b33c3ff49b39921f18f672e3d7a85de52c0af5e00b'
    check_windows(read(P/'trials/099-scout.json'),[t//3003 for i in range(1,6) for t in study['shots'][f'G{i}']['pts']])
    selection={}
    occupied=set();seen=set()
    assert study['scale']==90000 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*90000)<=pts<round(z*90000)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        row,=[r for r in info['timing'] if r['shot']==k]
        assert (seq[0],seq[-1],len(seq))==(row['firstPts'],row['lastPts'],row['sourceFrames'])
        assert len(seq)==row['stop']-row['first']
        import timing099
        timing099.validate(seq,timing099.expand(seq))
        assert seq[0]==timing099.stamp(row['first'])
        assert row['frames']==len(timing099.expand(seq))==v['frames']
        assert len(coords['fullFrameHashes'])==len(seq)
        assert coords['pts']==seq and coords['pixels']==pixels
        unique=dict.fromkeys(p["gameCandidates"],108)
        assert len(set(coords['fullFrameHashes']))==unique[k] and len(set(pixels))==unique[k]
        assert not seen.intersection(coords['fullFrameHashes'])
        seen.update(coords['fullFrameHashes'])
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==540 and len(seen)==540 and sum(r['frames']for r in info['timing'])==1080
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[7, '뭐가 낚일지 정하려면,', 'To pick a catch,'], [8, '세 종류에 표를 나눠 줘요.', 'give each group tickets.'], [27, '세 단계까지 올리면,', 'At level three,'], [30, '한 단계마다 한 장씩 줄어서,', 'One less per level.'], [36, '잠깐, 조건을 바꿔 볼게요.', 'Change one thing.'], [38, '보물은 여전히 다섯 장인데,', 'Still five for treasure.'], [51, '표마다 뽑힐 확률은 같아요.', 'Five equally likely tickets.'], [57, '다섯으로 나누면 평균 이 점 이 개죠.', 'Divide by five. Average 2.2.'], [60, '표는 백 장, 보상은 하나예요.', '100 tickets. One reward.'], [64, '다시 넣고 또 뽑아요.', 'Replace it and draw again.'], [65, '보물, 물고기, 쓰레기 순으로,', 'Treasure, then fish, then junk.'], [71, '첫째가 보물이면 가로 다섯 줄,', 'Five winning rows.'], [72, '둘째가 보물이면 세로 다섯 줄.', 'Five winning columns.'], [73, '겹친 스물다섯 칸을 빼면,', 'Subtract 25 counted twice.'], [74, '보물은 구 점 칠오 퍼센트예요.', 'Treasure rises to 9.75%.'], [75, '낚시는 종류를, 채굴은 개수를,', 'Fishing picks type. Mining, count.'], [76, '방금은 기회를 바꾼 거예요.', 'We changed the tries.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['부두 왼쪽의 물고기 옆에서 그릇과 책이 차례로 올라온다.', '맞붙어 있던 두 돌이 벌어지고 보석 한 개가 올라온다.', '다시 진열대와 색으로 나뉜 표가 보인다.', '생선, 그릇, 책과 대응하는 색이 파랑, 주황, 노랑 순이다.', '표의 오른쪽에 열린 물과 다른 행운 없음 조건이 차례로 나온다.', '파랑이 여덟 줄과 다섯 칸이다.', '주황이 두 줄에 걸쳐 열 칸, 노랑은 마지막 다섯 칸이다.', '세 물건 아래에 표 수와 넓이를 비교할 수 있다.', '왼쪽 위부터 열 칸씩 읽으면 일곱째 줄 두 번째가 62다.', '62번 파랑에서 94번 주황으로 바뀌며 그릇이 올라간다.', '단계 표시 아래에 처음 표를 놓았다.', '파랑 한 칸, 주황 두 칸이 순서대로 줄어든다. 계산 중이라고 적었다.', '노랑 두 칸을 채운 뒤 84장, 8장, 7장이다.', '세 단계에서 파랑 82칸, 주황 4칸, 노랑 11칸이다.', '노랑은 열한 칸이고 분모 자리는 물음표다.', '한 단계의 증감과 세 단계 뒤 남은 97장을 따로 읽는다.', '11을 97로 나눈 오른쪽에 약 11.3%가 나온다.', '같은 위치에 94번을 남기고 주황을 노랑으로 바꾼다.', '처음 판에서 주황만 빼면 열 칸이 비어 있다.', '노랑은 다섯 장 그대로다. 분모가 작아지니 5%가 약 5.56%가 된다.', '정상적인 최대 단계 III의 표로 돌아온다.', '가정 V라고 적었다. 주황이 없고 노랑이 열다섯 칸이다.', '광석 한 덩이가 진열대 자리에 있다.', '철 곡괭이 등 채굴 가능한 도구와 섬세한 손길 제외를 글로 설명한다.', '돌 틈의 보석을 올리고 질문이 개수로 바뀐다.', '같은 너비의 받침이 다섯 개로 나뉜다.', '왼쪽부터 보석 개수가 하나, 하나, 둘, 셋, 넷이다.', '앞의 두 장에 숫자 1이 나란히 들어 있다.', '첫 두 칸에 노란 테두리가 남고 아래에 40%가 보인다.', '다섯 칸의 합이 11이고 이어서 평균 2.2가 보인다.', '한 개짜리 첫 칸만 강조된다.', '처음 추첨표를 다시 펼치고 보상 한 개 조건을 보인다.', '두 번 뽑는 예시에 직접 만든 규칙이라고 적었다.', '첫째 94번과 둘째 62번 모두 백 칸이 채워져 있다.', '두 번째 나온 물고기를 남긴다. 물고기 쪽에 테두리를 둔다.', '오른쪽 아래를 확대하니 주황이 가로로 열 칸, 세로로 열 칸이다.', '백 칸을 만 칸으로 나눈 결과가 1%다.', '두 노란 띠를 가로와 세로로 연결해 한 번만 뽑혀도 되는 경우를 표시했다.', '다섯 줄씩 더하면 모서리 25칸이 두 번 들어간다. 확대창에서 확인했다.', '겹친 모서리를 한 번 빼자 만 칸 중 975칸이 남는다.', '낚시, 채굴, 내 실험을 세 칸에 놓고 각각 종류, 수량, 기회를 강조한다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogDock099.Run · 1080×1080 · sampled teaching poses',
                  settings='부두 위 진열대와 같은 순서로 칸과 색을 배치했다. 표는 계산을 보이는 모형이다. 추가 행운 없이 열린 물에서 자바 1.21.4를 기준으로 했다. V단계와 재추첨은 따로 표시한 가정이다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(99,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/099.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(99)
    evidence=read(root/cap['path'])
    prior=root/'dock-guide-9391014ef431982a7e176618/frames.json'
    assert sha(prior)=='c78bfcc3e4fe57ebc54c94b0fa31c50828bd426a81a543e4c03254f9e4b3e0ad'
    rec=dict(n=99,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot099.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid099.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score099.TICKS[m['id']] and m['id'] in {l['id']for l in p['lines']if l['shot'].startswith('D')}},
       extra=[dict(path=f,sha256=v,title='낚시와 채굴의 확률 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='Unity 표본 355장과 수정 뒤 바뀐 글자, 표 번호와 교집합 확대도를 대조했다. 낚시 영상에서 실제 마법이나 희귀도를 추론하지 않는다.',
       previous=dict(guide=sha(prior),changes=['표 안의 62와 94에 번호와 행의 시작값 추가','빼기 기호 글리프 교체와 검증','주황 100칸과 교집합 25칸을 끝 20행과 20열 안에서 확대','가중치 앞에 표로 설명']),
       guide=dict(driver=sha(P/'grid099.py'),samples=355),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/099.json',rec);print(h)
if __name__=='__main__':lock()
