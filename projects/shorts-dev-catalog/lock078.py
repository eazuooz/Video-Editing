import pilot078 as driver
from pilot078 import *
import narrate,grid078
import math
tested="sight078-09166692a4d2e119"
pre="c3e4827acec63b6d963c5a6586c64228d70c40b2336f94757b489f840075fe18"
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='81e0995e9551c87ada4f5fe3e3461225f72e986889f37562f0515db22de9466a'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/078-input-v3.json')=='f00f684966d09fc4a4edda29efc79d5ba39b40a1e578f5ab100deecdb19e291a'
    assert cfg['linearDepth']==sha(P/'Depth078.shader.txt')
    assert all(sha(P/k)==v for k,v in read(P/'trials/078-input-v3.json')['inputPins'].items())
    assert cfg['model']==sha(P/'snack078.py') and cfg['route']==sha(P/'sight078.py') and cfg['motion']==sha(P/'score078.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogSight078.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot078.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==765 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid078.py')=='50204dffdd82263d5f46abb98c43f03d8b51d251311e89a3cd2d7bcca074d963'
    state=root/'sight-guide-81e0995e50204dff57f6f28d/frames.json'
    assert sha(state)=='6609f79f384dd209dcde508016c163b0f8bffdb796f98fbe187d1fa23db80cfa'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid078.py')
    assert gallery['reviewer']==sha(P/'guide078.py') and gallery['selected']==765
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==22 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import score078 as m
    items=pilot_rows()
    source=[r for r, in grid078.trace(W/tested)]
    stats=validate_points(source,items)
    assert stats['centres']==sum(len(list(witnesses(s))) for s in items)
    end={p['id']:p for p in items if p['tick']==m.TICKS[p['id']]}
    assert set(end)==set(m.TICKS) and len(end)==72
    def data(i):return end[i]['stats']
    assert stats['centres']==2271
    assert data(5)==data(7)==data(55)
    assert data(55)[2:4]==[3.,0]
    assert data(60)[0]==2.05 and 3<data(60)[2]<3.25 and data(60)[3]==0
    assert data(65)[2:4]==[6.,1] and data(65)[6]==0
    assert data(68)==data(70) and data(74)[6]==1 and data(74)==data(84)
    sweep=[data(58)]+[r['stats']for r in items if r['id']in(59,63,73) and r['tick']>0]
    assert [r[0]for r in sweep]==[i/100 for i in range(160,311)]
    assert all(r[3]==int(r[0]>=2.15) and r[6]==int(r[0]>=2.68) for r in sweep)
    z=read(root/(tested+'-record.json'))['depth']
    assert z['heights']==list(range(160,311)) and z['targetChecks']==302
    return dict(points=stats,depth={k:v for k,v in z.items() if k!='files'},firstVisible=[2.15,2.68],frontAndTop=data(60),equalDepth=data(65))

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(78)
    draft=P/'drafts/078-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/078-input-v3.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/h_LXz6e1X2s/evidence.json')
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
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        hashes=coords['fullFrameHashes'][j:j+len(seq)]
        repeats=[q for q,h in enumerate(hashes) if q>0 and h==hashes[q-1]]
        assert len(repeats)==dict(G1=5,G2=1,G3=2,G4=6,G5=6,G6=5)[k]
        assert len(set(hashes))==len(seq)-len(repeats)
        metrics.setdefault('identicalSourceNeighbours',{})[k]=repeats
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1729 and sum(r['frames']for r in info['timing'])==1729
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[28,'창 너머 조리대가 보이죠.','We see a counter through glass.'],
      [35,'가운데 칸은 상자,','A box in the centre.'],[36,'왼쪽 칸은 바닥이죠.','Floor on the left.'],
      [38,'처음 닿는지 적어요.','to the first surface?'],[40,'가까우면 밝게,','Light for near,'],
      [47,'치즈 앞면의 노란 점이에요.','The yellow dot on the front.'],
      [61,'노란 점은 아직 안 보이죠?','The dot is still hidden.'],
      [67,'파란 점은 보일까요?','Can we see the blue dot?'],
      [72,'바닥의 점은 그늘에 남죠.','The floor dot stays in shade.'],
      [78,'식탁과 소파가 나타나죠.','a table and sofa appear.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=["위에서 본 치즈를 노란 원으로 따라갔다. 쥐의 눈으로 내려오면 아래 화면에는 상자만 남는다.","전등을 눈 자리에 놓았다. 상자에 주황색 고리가 생기고 뒤편의 치즈는 어두워진다.","쥐의 눈에서 같은 높이의 선 열일곱 개가 부채 모양으로 펼쳐진다.","가운데 선은 벽에서 멈춘다. 끝점을 연결한 테두리 안에 치즈가 들어가지 않는다.","벽을 없애고 낮은 상자를 놓아도 위에서 본 선은 그대로 치즈 위를 지나간다.","옆으로 돌려 보니 수평선은 높고 치즈는 낮다. 대각선으로 내린 시선은 앞에서 막힌다.","옆모습을 유지한 채 아래에 쥐의 시야를 붙였다. 주황색 상자가 치즈를 가린다.","눈 바로 앞 투명판을 하늘색으로 표시하고 밑에는 확대 격자로 나눴다.","중앙은 상자, 왼쪽은 상자 옆을 통과한 바닥이다. 눈에서 앞쪽으로 잰 수치를 3과 8로 표시했다.","회색으로 바뀌자 깊이 3인 상자는 밝고 같은 줄에서 깊이 8인 바닥은 어둡다.","치즈 앞면으로 다가가며 한 점을 노란 원으로 가리킨다.","점을 눈까지 점선으로 잇고 투명한 판을 통과하는 위치와 아래 지도 한 칸을 맞췄다.","눈의 위치를 0에 놓았다. 점이 6인 방향에서 깊이 3이 먼저 기록되어 있다.","눈높이가 2.05일 때 앞 모서리를 지나는 선이 상자 윗면에서 멎는 모습을 확대했다.","2.15에서 노란 점이 보이기 시작한다. 눈을 2.40까지 올렸더니 두 깊이 모두 6이다.","치즈 점 바로 밑의 파란 점은 바닥에 있다. 파란 선은 상자에서 아직 막힌다.","눈과 같은 높이의 전등으로 바꿔도 노란 점과 파란 점의 판정은 서로 다르다.","전등을 올릴 때 바닥에 드리운 그늘이 짧아진다. 2.68에서 바닥의 점이 처음 밝아진다.","실황 다음에 원래 쥐와 치즈 모형으로 돌아와 예시임을 구별했다.","같은 높이의 쥐와 전등을 교대하고 마지막에 전등을 들어 두 점까지 빛을 보낸다."]
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogSight078.Run · 1080×1080 · sampled teaching poses',
                 settings='쥐와 전등에서 본 앞쪽 깊이, 치즈와 바닥 두 점의 가림, 그림자 끝. 위의 모형과 같은 시점의 아래 화면을 비교한다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(78,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/078.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(78)
    evidence=read(root/cap['path'])
    probe=root/'sight078-51873c6a5089bb9a-record.json'
    assert sha(probe)=='07509aeedd82e514c1814007a12a8f1670e88972f6bbcac8d9988f78fb37f02d' and read(probe)['geometry']==evidence['geometry']
    index={ (m['id'],m['tick']):i for i,m in enumerate(pilot_rows()) }
    for j,m in enumerate(probe_rows()):
        key=m['id'],m['tick']
        if key in index:assert read(probe)['frames'][j]==evidence['frames'][f'{index[key]:05}.png']
    rec=dict(n=78,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot078.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid078.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score078.TICKS[m['id']] and m['id'] in score078.ENDS},
       extra=[dict(path=f,sha256=v,title='쥐와 전등의 시야 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='99장씩 두 번 시험하고 왼쪽 바닥까지의 선과 그림자가 줄어드는 위치를 바로잡았다. 수정한 표본 765장의 구도와 전환을 확인하고 근접한 아홉 지점은 375px에서 점검했다. 151가지 높이의 치즈와 바닥 판정을 대조했다. 실제 게임의 동일한 이웃 프레임 25쌍은 원속도 그대로 둔다.',
       details=dict(file='signs-50204dff.jpg',sha256='e9802dd7371f97d9e794abacb16db8d1521735c4f94c1a5585a4ce29aa1a35dd'),
       previous=dict(probe=probe.name,probeSha=sha(probe),guide='060e5bfdd7c1112e09e72c4a07770f8f95f25f132b2505f0665fc1665557d55e'),
       guide=dict(driver=sha(P/'grid078.py'),samples=765),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/078.json',rec);print(h)
if __name__=='__main__':lock()
