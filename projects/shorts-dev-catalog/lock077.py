import pilot077 as driver
from pilot077 import *
import narrate,grid077
import math
tested='mane077-dc736d06007a5605'
pre='6b28c938effaef5a2d1914e4341fcc67e350ae68e756ecf30d0af6d2abde49c5'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='e07c4d6a92b7ec5488d4930c6561781e85f821a325d85b6dad48f32f22886905'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/077-input-v2.json')=='e31df79a9ae5e54dbe540db34441ca26f39394f710052a90ac30e26e782b6576'
    assert cfg['model']==sha(P/'mane077.py') and cfg['route']==sha(P/'neck077.py') and cfg['motion']==sha(P/'score077.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogMane077.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot077.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==625 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid077.py')=='17df1f109b93a86c365d484cc24fed3484b5a92d1c4fb9d7727744d695d5a398'
    state=root/'mane-guide-e07c4d6a17df1f10108f12e2/frames.json'
    assert sha(state)=='2ca0337dbcea7831b05c071fc35745d8ca6972fad285ab7d732d63ee411b7dd5'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid077.py')
    assert gallery['reviewer']==sha(P/'guide077.py') and gallery['selected']==625
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==18 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import score077 as m
    items=pilot_rows()
    source=[r for r, in grid077.trace(W/tested)]
    stats=validate_points(source,items)
    assert stats['centres']==sum(len(list(witnesses(s))) for s in items)
    end={p['id']:p for p in items if p['tick']==m.TICKS[p['id']]}
    assert set(end)==set(m.TICKS) and len(end)==77
    def data(i):return end[i]['stats']
    assert stats['centres']==2438
    assert data(4)[3:6]==data(5)[3:6] and data(4)[2]==31
    travel=math.dist(data(4)[6:],m.pose(5,17)['stats'][6:])
    assert travel>.038 and data(6)==data(89)
    assert data(11)[:2]==[7,0] and data(12)[:2]==[7,6]
    assert data(17)[0]==0 and data(19)[0]>.2
    assert data(24)[1:4]==data(26)[1:4] and data(24)[4:]!=data(26)[4:]
    assert data(28)==[7,4] and data(29)==[13,3] and data(30)==[-1,100]
    assert data(42)[1]>data(44)[1] and data(50)[:2]==[53,47]
    assert data(54)==data(55) and data(58)[1]>1.028 and data(59)[1]==1
    assert data(61)==[100,600] and data(68)==[10,60]
    assert data(75)==[100,10,600,60]
    assert data(82)==[56,560000] and data(83)==[60] and round(data(86)[2]*100)==23
    for row in (r for r in items if r['id']==71):
        assert row['stats'][:2]==[40,44] and row['stats'][2]==row['stats'][3]
    return dict(points=stats,afterStop=travel,binding=data(26)[1:4],freeRootDistance=data(19)[0],
               beforeAndAfterClustering=[data(i)[1] for i in (42,44)],colours=data(50)[:2],gap=[data(i)[1]for i in (58,59)],
               allAndGuides=data(75),referenceStrands=data(82)[1],referenceTime=data(86))

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(77)
    draft=P/'drafts/077-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/077-input-v2.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/CJXTrMxduSY/evidence.json')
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
        assert len(seq)==row['stop']-row['first']==v['frames']
        assert seq==[i*256 for i in range(row['first'],row['stop'])]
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
    assert len(occupied)==1703 and sum(r['frames']for r in info['timing'])==1703
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[1, '위쳐 쓰리, 말의 갈기를 보세요.', 'The Witcher 3. See the mane?'], [3, '이 모형에 백 가닥을 심었어요.', 'Our model has 100 hairs.'], [6, '따로 계산한 건 열 가닥뿐이에요.', 'Only ten get physics.'], [14, '그 주변만 휘죠.', 'Only that part bends.'], [24, '뿌리의 위치를 비율로 기억해요.', 'Store three weights.'], [36, '부위마다 털의 결이 달라요.', 'Direction varies by area.'], [45, '색은 어디서 가져올까요?', 'Where does colour come from?'], [51, '나무다리로 방향을 틀면,', 'Turning onto the bridge,'], [54, '갈기 전체를 목에 고정하면,', 'Pin the whole mane.'], [61, '여섯 구간씩 한 번 돌면 육백 번이죠.', 'Six each. 600 per pass.'], [70, '같은 쪽에서 가까운 가이드를 찾아요.', 'Find one nearby on that side.'], [79, '참고작에선 프래그마타의 머리카락도 예로 들죠.', 'The source cites Pragmata.'], [81, '참고작을 만든 분의 피시에서는,', 'On the creator’s own PC,'], [86, '한 장의 약 이십삼 퍼센트죠.', 'About 23% of that budget.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['갈색 말에서 목으로 다가간다. 원으로 표시한 두 점 중 뿌리가 멈춰도 끝은 이전 자리를 지나간다.', '나머지 털을 지워 한 가닥만 남긴다. 민트색 뿌리에서 노란 선이 이어진다.', '점 일곱 개를 차례로 찍고 여섯 구간으로 이은 뒤 가운데 빨간 점만 오른쪽으로 옮긴다.', '목은 파란 점과 함께 돌아가지만 뿌리가 공간에 고정돼 두 점 사이에 빨간 선이 생긴다.', '목덜미를 확대해 삼각형 그물에서 뿌리가 놓인 노란 면을 짚는다.', '빨강과 민트, 노랑 세 점의 비율을 약 29, 52, 19%로 유지한 채 흰 점이 따라간다.', '넓은 면 네 점과 좁은 면 세 점을 표시한 다음 백 곳에 뿌리를 채운다.', '세운 선을 뿌리부터 늘린다. 모든 털을 같은 방향으로 뻗었더니 솔처럼 보인다.', '몸통의 노란 털과 다리의 파란 털은 아래로 뻗는다. 갈기는 목의 양옆으로 늘어진다.', '표시한 양 끝의 간격을 처음의 약 37%로 줄인다. 민트색 뿌리는 움직이지 않는다.', '백 개의 흰 점 아래에 노란색과 갈색 무늬를 넣는다. 노란 영역의 한 점을 표시한다.', '한 올을 노랗게 바꾼다. 말 모형을 감춰도 갈기에 노랑 53가닥과 갈색 47가닥의 무늬가 남는다.', '목을 돌리고 멈추자 붙어 있는 노란 끝도 즉시 멈춘다.', '끝이 멈춘 순간을 빨강으로 표시한다. 실제 간격을 따로 뽑아 첫 간격이 102.9%에서 100%로 줄어드는 모습을 보인다.', '한 가닥에서 여섯 구간을 세고 가닥을 추가하면서 한 차례에 육백 번으로 늘어난다.', '기준 열 가닥을 구분한다. 다섯 가닥씩 양쪽만 보정하면 같은 한 차례에 예순 번이다.', '노란 털과 민트색 가이드 한 쌍에서 두 끝의 이동량은 같지만 원래 모양이 다르다.', '열 가닥만 노랗게 강조하고 나머지 아흔 가닥도 모두 움직인다.', '실황 뒤에 설정과 예시를 구분한 자체 모형을 붙였다. 참고작 수치는 한 칸에 만 가닥씩 여덟 칸 일곱 줄이다.', '예순 장을 나열하고 한 장에 쓸 수 있는 시간과 그중 털을 그리는 시간을 막대로 비교한다.', '처음과 같은 말로 돌아온다. 움직이는 백 가닥 위에 열 가닥을 민트색으로 구분한다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogMane077.Run · 1080×1080 · sampled teaching poses',
                 settings='목 표면의 삼각형과 뿌리의 위치, 털의 모양과 색, 기준 가닥과 나머지의 움직임, 한 장에 쓸 수 있는 시간')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(77,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/077.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(77)
    evidence=read(root/cap['path'])
    probe=root/'mane077-84b7866f1511764e-record.json'
    assert sha(probe)=='89107aa9fcb7f33073965a7d2d63db9f432e98e1d76ab0e8b50a346a8dd17299' and read(probe)['geometry']==evidence['geometry']
    index={ (m['id'],m['tick']):i for i,m in enumerate(pilot_rows()) }
    for j,m in enumerate(probe_rows()):
        key=m['id'],m['tick']
        if key in index:assert read(probe)['frames'][j]==evidence['frames'][f'{index[key]:05}.png']
    rec=dict(n=77,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot077.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid077.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score077.TICKS[m['id']] and m['id'] in score077.ENDS},
       extra=[dict(path=f,sha256=v,title='갈기와 가이드 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 시험 109장을 보고 겹친 안내선을 나눴다. 갈색을 가리키는 글자를 고치고 목이 멈춘 순간의 끝과 두 끝의 거리, 줄어드는 첫 구간을 수치와 함께 표시했다. 수정한 시연 표본 625장을 보고 아홉 장을 더 크게 확인했다. 위쳐 3은 실제 움직임의 예시다. 백 가닥은 자체 모형이고 56만 가닥과 3.8밀리초는 참고작의 환경이다.',
       details=dict(file='signs-17df1f10.jpg',sha256='813d9d1892fe23ad9b3482fb960f42b3b6e42ede92b84cc51d97d10ac7e21c61'),
       previous=dict(probe=probe.name,probeSha=sha(probe),guide='cce50c533f2b37b71dbed33eeea4d91709f8dce6fc4d39feb56cd43e9a41124d'),
       guide=dict(driver=sha(P/'grid077.py'),samples=625),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/077.json',rec);print(h)
if __name__=='__main__':lock()
