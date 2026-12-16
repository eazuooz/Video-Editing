import pilot085 as driver
from pilot085 import *
import narrate, grid085
import math
tested='grove085-e0806079434aa016'
pre='3df9b6ef874e55e51375dc404c14a76094d97c8433a6a2630a668f171e060511'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='b90782f13c105d777229beab8b5f1ab450c0e807cc6217176ad2cfb3ca576e8b'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/085-input-v2.json')=='1ac98f41615a1bc8fcc303bf2d7e66cf34f2b907313de383d825ff133f216375'
    assert all(sha(P/k)==v for k,v in read(P/'trials/085-input-v2.json')['inputPins'].items())
    assert cfg['model']==sha(P/'orchard085.py') and cfg['route']==sha(P/'tree085.py') and cfg['motion']==sha(P/'score085.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogGrove085.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot085.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==400 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid085.py')=='9e2ef63e7cfa52289c115d851be4d8779f3c107916bd206eb770f6cc06cdcb4f'
    state=root/'grove-guide-b90782f19e2ef63e56058f30/frames.json'
    assert sha(state)=='ae456da0d36954554c947fa1f1380904cf48951364494cb0114ae3d564abf1c6'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid085.py')
    assert gallery['reviewer']==sha(P/'guide085.py') and gallery['selected']==400
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==12 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from orchard085 import experiment
    import score085 as m
    data=read(root/(tested+'-record.json'))['stats']
    assert data['centres']==742 and data['treeInstances']==11013 and data['frames']==400
    assert data['distanceError']<.00001 and data['maxError']<.001
    records=experiment()
    assert records==read(P/'drafts/085-shot-study.json')['experiment']
    assert [r['random']['conflicts']for r in records]==[56,63]
    assert [r['spaced']['conflicts']for r in records]==[0,0]
    assert [(r['total'],r['remaining']) for r in records]==[(59,0),(100,21)]
    assert len([q for q in m.FREE if m.dist(m.along(m.FREE[24],m.FREE[58],.5),q)<.76])==4
    return dict(native=data,experiment=records)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(85)
    draft=P/'drafts/085-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/085-input-v2.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/n-K89JlUang/evidence.json')
    from motion085 import unused
    unused(read(P/'trials/085-lead.json'))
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
        import timing085
        timing085.validate(seq,timing085.expand(seq))
        assert seq[0]==timing085.stamp(row['first'])
        assert row['frames']==len(timing085.expand(seq))==v['frames']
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
    assert len(occupied)==936 and sum(r['frames']for r in info['timing'])==936
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[1, '나무가 왜 한쪽에 몰릴까요?', 'Why do trees clump up?'], [2, '직접 두 숲을 만들어 보죠.', 'Let’s build two forests.'], [3, '두 땅은 넓이가 같고,', 'Both plots are the same size.'], [5, '여긴 왜 이렇게 빽빽할까요?', 'Why so dense here?'], [6, '가까이서 보니,', 'Look closer.'], [7, '한 그루 같던 게 두 그루죠?', 'One tree turns out to be two.'], [8, '나무 사이가 제각각이죠?', 'See the uneven gaps?'], [9, '아까 왼쪽 숲은,', 'In our left plot,'], [10, '심을 곳을 무작위로 뽑았어요.', 'we picked spots at random.'], [11, '바로 옆이 나와도 심었죠.', 'Even right next door.'], [12, '여긴 네 그루나 몰렸는데,', 'Four trees in this circle.'], [13, '바로 옆은 텅 비었어요.', 'Next door, none.'], [18, '그럼 우리가 만든 숲에선,', 'Back in our test,'], [19, '이 틈을 어떻게 만들까요?', 'how do we leave a gap?'], [25, '다음 밑동이 원 안이면,', 'Next centre inside the ring?'], [26, '다른 자리를 뽑아요.', 'Pick another spot.'], [27, '이렇게 최소 간격을 지키며,', 'Keep a minimum gap,'], [28, '무작위로 뽑는 방법이,', 'but pick spots at random.'], [29, '푸아송 디스크 샘플링이에요.', 'Poisson disk sampling.'], [30, '그냥 빈자리가 나올 때까지,', 'Until we hit a free spot,'], [31, '계속 던지면 될까요?', 'can we just keep trying?'], [32, '처음엔 되지만,', 'It works at first.'], [33, '나무가 늘어나면,', 'As trees fill the plot,'], [36, '매번 다 재기도 힘들죠.', 'Check every tree each time?'], [37, '다시 던지면 또 탈락.', 'Another try, another miss.'], [39, '물가까지 숲이 이어지네요.', 'Trees reach the water.'], [40, '우리도 숲을 넓혀 볼게요.', 'Let’s grow our forest too.'], [41, '목록에서 한 그루를 골라요.', 'Pick a tree from the list.'], [43, '바로 옆으로 뻗어 가려고,', 'To grow the forest nearby,'], [45, '두 원 사이를 보세요.', 'Look between the circles.'], [46, '여기서 한 곳을 뽑아요.', 'Pick a spot in that ring.'], [47, '처음 나무에선 멀지만,', 'Far from the first tree.'], [48, '옆 나무에선 어떨까요?', 'How far from the next?'], [51, '가까운 나무만 찾으려고,', 'To find only nearby trees,'], [53, '대각선을 일 미터로 잡으면,', 'Set the diagonal to one metre.'], [54, '한 칸에 두 그루는 못 심죠.', 'Two centres can’t fit inside.'], [55, '후보에서 두 칸씩만 봐도,', 'Look two cells each way.'], [56, '가까운 나무를 다 찾을 수 있죠.', 'We catch every near miss.'], [57, '세 칸 옆은 중간 두 칸만 해도,', 'Three away, the two between'], [58, '일 미터가 넘거든요.', 'span over one metre.'], [59, '이번엔 가장 가까운 나무도,', 'Now even the nearest tree'], [61, '여기에 심고,', 'Plant here.'], [62, '새 나무도 목록에 넣어요.', 'Add it to the list.'], [64, '그런데 이 나무 주변에선,', 'But around this tree,'], [65, '서른 번을 해도 안 되네요.', 'thirty tries all fail.'], [68, '저 흰 줄기가 보이시죠?', 'See the white trunk?'], [69, '우리 숲에도 나무는 남고,', 'Our trees stay put too.'], [70, '목록만 줄어들어요.', 'Only the list shrinks.'], [73, '일 미터보다 가까운 쌍을 세니,', 'Count pairs under one metre.'], [76, '강 오른쪽에 나무가 많죠?', 'Trees line the right bank.'], [77, '이번엔 섬에서 달려 볼까요?', 'How about an island race?'], [78, '물가에 백 명이 설 자리를,', 'A hundred starting spots.'], [79, '어떻게 정할까요?', 'How do we place them?'], [80, '무작위로만 뽑으면,', 'Pick at random.'], [81, '출발부터 두 자리가 겹치죠.', 'Two starts already overlap.'], [82, '같은 백 명을 띄워 놓으니,', 'Space out the same hundred.'], [86, '바꾼 건 최소 거리였죠.', 'We set a minimum distance.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['같은 넓이 두 판을 동시에 두 그루부터 59그루까지 채웠다.', '왼쪽의 겹친 수관 아래로 A와 B가 갈라져 보인다.', '밑동 바로 옆에 노란 점이 떨어지고 나무가 자란다.', '빨간 원 안 네 중심에서 오른쪽의 텅 빈 노란 원으로 옮긴다.', '비뚤어진 줄들이 위에서 봤을 때 규칙적인 격자가 된다.', '두 줄기 사이로 바닥이 열리면서 나머지 나무가 사라진다.', '기준이 되는 한 그루 밑에서 금빛 선이 뻗는다.', '줄 끝이 위에서 한 바퀴 돌고 하늘색 원을 남긴다.', '원 안의 붉은 점을 버리고 바깥 지점에 새 나무를 심는다.', '연녹색 중심들이 왼쪽부터 주변으로 퍼지고 59그루에서 멈춘다.', '나무 한 그루에서 멀리 떨어진 곳에 초록 점이 내려온다.', '같은 자리에 주위 나무가 늘면서 통과하던 점이 탈락한다.', '붉은 후보에서 24그루로 거리 선이 뻗는다.', '붉은 점이 계속 늘어도 나무는 추가되지 않는다.', '탐색을 이어갈 나무에 초록 점이 찍히고 그중 하나가 노란색이다.', '노란 나무를 가운데 두고 빨강과 하늘색 두 원을 그린다.', '두 원 사이의 노란 후보가 처음 나무와 길이 1.26m의 선으로 이어진다.', '옆 나무를 향한 짧은 선이 추가되고 후보가 붉어진다.', '확대했을 때 옆 나무에서 후보까지 0.49m로 보이고 점이 사라진다.', '노란 후보 칸 바깥으로 가로줄과 세로줄이 펼쳐진다.', '맞은편 꼭짓점에 닿을 때가 1m이고 두 점을 안으로 밀면 더 짧아진다.', '흰 원은 다섯 칸 폭 안에 들어가고 세 칸 옆까지는 중간에 두 칸이 남는다.', '후보가 옮겨가고 흰 원 밖에서 세 중심을 찾고 나무가 자란다.', '새 나무에 초록 점을 찍고 그 주위로 다음 원이 생긴다.', '다른 중심 주변으로 붉은 후보가 서른 개까지 쌓인다.', '목록이 21에서 20으로 줄 때에도 나무 24그루는 남는다.', '위에서 보니 나무 59그루의 자리는 그대로인데 초록 점만 줄어든다.', '마지막 동그라미가 사라지고 목록이 빈다.', '왼쪽 판에만 빨간 선이 56쌍까지 늘었다.', '해안의 둥근 띠 위에 하늘색 출발점 100개를 놓는다.', '겹친 두 원을 당겨 보니 흰색과 노란 중심이 0.148m 간격이다.', '간격을 둔 쪽에서 가장 가까운 두 중심도 1.001m만큼 떨어졌다.', '두 섬의 63쌍과 0쌍을 함께 본 뒤, 두 숲의 붉은 선 차이로 돌아온다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogGrove085.Run · 1080×1080 · sampled teaching poses',
                 settings='한 변 9m의 땅에 59그루, 섬 둘레에 100개를 놓고 각각 중심 사이 1m 미만인 쌍을 센다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(85,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/085.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(85)
    evidence=read(root/cap['path'])
    probe=root/'grove085-ff5d6d27e2d4fbad-record.json'
    assert sha(probe)=='f43dee2fc361332295873bc66272447a041312f3b74faf4f576f74acd2c4b5ac'
    assert read(probe)['geometry']==evidence['geometry']
    previous=root/'grove-guide-f43dee2fb2c562e956058f30/frames.json'
    assert sha(previous)=='76eddd7d92dbd24a4eb5367dc10b4d49dbeea098b7e7563c672183ea91d5214e'
    assert read(previous)['inputs']==sha(probe)
    rec=dict(n=85,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot085.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid085.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score085.TICKS[m['id']] and m['id'] in score085.ENDS},
       extra=[dict(path=f,sha256=v,title='숲과 출발점 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 촬영 160장과 시험 400장을 봤다. 줄기 밑동의 두 중심을 구분하고, 원 안 네 그루와 빈 원, 탐색 표시가 사라져도 남는 나무, 100자리에서 가장 가까운 두 중심을 비교했다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),guide=sha(previous)),
       guide=dict(driver=sha(P/'grid085.py'),samples=400),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/085.json',rec);print(h)
if __name__=='__main__':lock()
