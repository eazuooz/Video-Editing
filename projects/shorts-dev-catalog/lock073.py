import pilot073 as driver
from pilot073 import *
import narrate,grid073
import math
tested='pennant073-42a2ff70eac4a4ef'
pre='a718434bec2ee864c9cb7c63612fed34f5979b0dd19a32917ac0acf31861ca53'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='225c79f9688190db0d083fa1f0912c7f1bd5eda79a773d78d01ea18046ba3bd9'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/073-input.json')=='2dcd24a398971f779c3cbace6a8fd9ddc298298f8ac36ada653b47157a769f2b'
    assert cfg['model']==sha(P/'pennant073.py') and cfg['motion']==sha(P/'score073.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogPennant073.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot073.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==630 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid073.py')=='9807552b5b9e604cb20c73643540bb3802462e26e5417cd1fc3850db537c2d89'
    state=root/'pennant-guide-225c79f99807552bf918ad9c/frames.json'
    assert sha(state)=='d0d28466f7f3e222b98b7688d813f1896c4130822eda9b0b28b46cd47815cffe'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid073.py')
    assert gallery['reviewer']==sha(P/'guide073.py') and gallery['selected']==630
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==18 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import score073 as m
    items=pilot_rows()
    source=[r for r, in grid073.trace(W/tested)]
    stats=validate_points(source,items)
    assert stats['centres']==sum(len(list(witnesses(s))) for s in items)
    end={p['id']:p for p in items if p['tick']==m.TICKS[p['id']]}
    assert set(end)==set(m.TICKS) and len(end)==76
    assert end[10]['step']==12 and end[15]['stats']==[1000/60,60]
    assert end[19]['stats'][-1]==28 and end[24]['stats']==[4,6,3,5]
    assert end[27]['faces']!=end[28]['faces']
    assert len(m.boundary())==10
    from pennant073 import parts
    counts=[len(p['indices'])for p in parts(m.PHASE)]
    assert counts==[36,18,18]
    def moved(i):
        start=m.pose(i,0)['faces']
        return [start[k]!=end[i]['faces'][k]for k in (0,360,540)]
    assert moved(48)==[False,True,True] and moved(57)==[False,True,False]
    assert end[55]['stats']==[12,0,1]
    assert end[66]['stats']==end[68]['stats']==[14,10,10,10,16,13,15,10,10,10,10,10,10,16]
    assert [end[k]['stats'][-1]for k in (67,68,71)]==[28,16,17] and len(m.hull())==34
    assert [end[k]['step']for k in (86,87,88)]==[6,12,12]
    return dict(points=stats,triangles=counts,sharedCrossings=len(m.boundary()),both=moved(48),one=moved(57),
                hullFaces=len(m.hull()),examplePeaksMs=[28,16,17],timingsFromProfiler=False)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(73)
    draft=P/'drafts/073-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/073-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/jVKRIy8TdK8/evidence.json')
    selection={}
    occupied=set()
    assert study['scale']==30000 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*30000)<=pts<round(z*30000)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        row,=[r for r in info['timing'] if r['shot']==k]
        assert (seq[0],seq[-1],len(seq))==(row['firstPts'],row['lastPts'],row['sourceFrames'])
        assert len(seq)==row['stop']-row['first']==v['frames']
        assert seq==[i*1001 for i in range(row['first'],row['stop'])]
        assert row['frames']==len(seq)*2
        assert len(coords['fullFrameHashes'])==180
        assert len(set(coords['fullFrameHashes']))=={'G4':170,'G6':176}.get(k,180)
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)
        assert len(set(pixels))==len(seq)
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==799 and sum(r['frames']for r in info['timing'])==1598
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[
        (7,'선이 보이는 영 점 이 초 동안,','For the 0.2 seconds the line is visible,'),
        (8,'풍차는 돌고, 천만 멈춰요.','the mill keeps turning. Only the fabric stops.'),
        (13,'그림 한 장에 주어진 시간부터 보죠.','How much time do we have for one frame?'),
        (17,'다른 일에 십 밀리초가 들어요.','Other work takes 10 milliseconds per frame.'),
        (18,'여기에 십팔 밀리초를 더 쓰면,','Spend another 18 ms on the pieces'),
        (19,'한 장에 이십팔 밀리초가 걸리죠.','and a single frame takes 28 ms.'),
        (34,'이번엔 옆에서 볼게요.','Now look from the side.'),
        (38,'여기선 시선이 모두 나란해요.','In this view all the sight lines are parallel.'),
        (49,'자른 뒤에도 변을 함께 쓴다면,','If two triangles still share an edge after the cut,'),
        (50,'한 묶음으로 합쳐요.','put them in the same group.'),
        (51,'묶음을 찾고 합치는 이 방법을,','This way to find and merge groups'),
        (60,'천이 멈추면 모양이 정해져요.','Once the fabric stops, its shape is set.'),
        (61,'첫 장에서 사 밀리초를 써요.','Use 4 ms in frame one.'),
        (65,'그다음 오 밀리초로 메시를 만들어요.','Then use 5 ms to make the meshes.'),
        (68,'이십팔 밀리초에서 십육으로 줄었죠.','The peak dropped from 28 ms to 16 ms.'),
        (71,'다섯째 장이 한도를 넘어요.','and frame five misses the budget.'),
        (79,'고무줄처럼 움푹 팬 곳을 건너뛰죠.','Like a rubber band, it skips the dents.')]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=[
        '다리 위에 기둥과 난간이 이어져 있다. 노란 선 아래 두 천 조각이 서로 떨어진다.',
        '풍차의 각도는 계속 변한다. 천은 정지하고 열두 칸이 채워진다.',
        '파란 막대 예순 개에서 노란 막대 한 개를 꺼낸다. 1,000을 60으로 나눈다.',
        '다섯째 칸은 다른 일 10에 네 가지 일 18이 더해진다. 합계 28이 빨간 선 위로 올라온다.',
        '위에 붙인 네 블록을 풀어 4, 6, 3, 5의 크기와 단계를 비교한다.',
        '옆으로 휘는 그물에서 흰 점선의 이전 끝과 주황색 현재 끝을 따로 표시한다.',
        '옆으로 돌아가서 노란 선이 깊이 방향으로 늘어나 천을 가로지르는 판이 되는 과정을 본다.',
        '삼각형이 만나는 변에 빨간 점을 찍는다. 이웃이 함께 쓰는 열 교점이 양쪽에서 이어진다.',
        '아래쪽을 같은 주황색 무리로 묶으면 왼쪽을 당겼을 때 오른쪽도 따라온다.',
        '각 변을 공유하는 삼각형을 합친다. 위 36개가 파란색, 아래 18개씩이 노란색과 초록색으로 나뉜다.',
        '아래 왼쪽에 12, 0, 1을 연결한다. 왼쪽만 옮기면 오른쪽은 제자리에 있다.',
        '첫 장에서 모양을 뜬다. 다섯째에 경계를 구하고 여섯째에 묶은 다음 일곱째에 새 메시를 만든다.',
        '최댓값이 28에서 16으로 줄어든다. 다른 일에 1밀리초 더 걸리는 예에서는 17이 되어 빨간 선을 넘는다.',
        '왼쪽은 계속 변한다. 오른쪽은 처음 모양을 유지하고 겉을 노란 선으로 감싸면 안쪽 홈을 건너뛴다.',
        '열린 틈과 막힌 틈을 나란히 표시한다. 만드는 시간과 그 뒤 움직이는 동안의 비용을 따로 보도록 한다.',
        '천의 모양이 멎은 동안 열두 칸이 차고 아래 두 조각이 떨어진다.']
    p['experiments'][6]['result']='판이 천을 가로지르는 방향을 옆에서 확인한다.'
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogPennant073.Run · 1080×1080 · sampled teaching poses',
                 settings='바람에 흔들리는 천의 시점, 분리되는 세 조각과 열두 장의 시간 배분')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(73,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/073.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(73)
    evidence=read(root/cap['path'])
    probe=root/'pennant073-d7001cf08052687e-record.json'
    assert sha(probe)=='5770116a1b460b1ace1d182a9c8d2ab5142a4d4868290f570a703265f55507b9' and read(probe)['geometry']==evidence['geometry']
    index={ (m['id'],m['tick']):i for i,m in enumerate(pilot_rows()) }
    for j,m in enumerate(probe_rows()):
        key=m['id'],m['tick']
        if key in index:assert read(probe)['frames'][j]==evidence['frames'][f'{index[key]:05}.png']
    rec=dict(n=73,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot073.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid073.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score073.TICKS[m['id']] and m['id'] in (3,5,6,9,10,15,19,22,29,32,37,42,43,48,50,53,54,57,61,66,68,70,74,79,82,88)},
       extra=[dict(path=f,sha256=v,title='다리 장식 모형 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 44장에서 지지대가 끊겨 보여 난간을 보강하고 확대 화면에서도 삼각형을 확인했다. 바뀐 44장에서 16.7 표기와 두 끝의 지시선을 수정했다. 630장에서 이동하는 막대가 글자와 닿아 자리 잡은 뒤 숫자와 항목이 나타나게 했다. 시간은 계산 예시이고 게임 내부 작동이나 실측 성능을 단정하지 않는다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),earlier=sha(root/'pennant-guide-6fcb62ae4d39120c98879b5c/frames.json'),
           comparison=sha(root/'pennant-guide-5770116a2338e793f918ad9c/frames.json'),beforeTimingFix=sha(root/'pennant-guide-225c79f92338e793f918ad9c/frames.json')),
       guide=dict(driver=sha(P/'grid073.py'),samples=630),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/073.json',rec);print(h)
if __name__=='__main__':lock()
