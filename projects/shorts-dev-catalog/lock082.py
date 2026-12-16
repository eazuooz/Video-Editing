import pilot082 as driver
from pilot082 import *
import narrate, display082 as grid082
import math
tested='herd082-bc22706855b5324c'
pre='3f79a5bdcb3fee9cf2a01e93f68f6683777e5c3b8aefc4c85b3bd41a8aba027a'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='bd802679b25cb2e745d37390838ce2c024c92e2e8498833e24bdd3831bbaaa4e'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/082-input-v2.json')=='96a203b080d3321bc871b6f754e5712641069735936b661aabee605a8507aa32'
    assert all(sha(P/k)==v for k,v in read(P/'trials/082-input-v2.json')['inputPins'].items())
    assert cfg['model']==sha(P/'herd082.py') and cfg['route']==sha(P/'flockrig082.py') and cfg['motion']==sha(P/'score082.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogHerd082.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot082.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==330 and validate(folder,cfg,rows)==raw
    assert sha(P/'display082.py')=='ac3a2e65eb48cf92a65fc88379f0439326937eeba9ef5564a5fb8672f2c4123e'
    state=root/'herd-display-bd802679ac3a2e6538f11292/frames.json'
    assert sha(state)=='5a198cdb778f1946a663ad3735ba67d6eb771e010775cac4a231f73e45f86e43'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'display082.py')
    assert gallery['reviewer']==sha(P/'inspect082.py') and gallery['selected']==330
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==10 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import score082 as m
    def end(i):
        return m.pose(i,m.TICKS[i])
    counts={str(i):[end(i)['wet'],end(i)['detour']] for i in (34,38,52,57,60,62,65,66)}
    assert list(counts.values())==[[0,0],[8,12],[12,12],[6,6],[0,0],[0,8],[0,4],[0,0]]
    data=read(root/(tested+'-record.json'))['stats']
    assert data['centres']==2955 and data['visibleBodies']==2700
    assert end(72)['flock'][9*7]==3.24 and end(72)['wet']==end(72)['detour']==0
    return dict(native=data,wetAndDetouring=counts,heroX=3.24)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(82)
    draft=P/'drafts/082-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/082-input-v2.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/HTg-_96ItMw/evidence.json')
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
        import timing082
        timing082.validate(seq,timing082.expand(seq))
        assert seq[0]//256==row['first']
        assert row['frames']==len(seq)
        assert len(coords['fullFrameHashes'])==180
        repeats=[i for i,pixel in enumerate(coords['fullFrameHashes']) if i and pixel==coords['fullFrameHashes'][i-1]]
        assert not repeats
        assert len(set(coords['fullFrameHashes']))==180-len(repeats)
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)
        # The GameCube recording contains six native identical square crops.
        # The wide RGB hashes are distinct and every presentation time is retained.
        repeated=[q+j for q in range(1,len(pixels)) if pixels[q]==pixels[q-1]]
        assert repeated=={'G1':[169],'G4':[76,78],'G5':[35,43,115]}.get(k,[])
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==944 and sum(r['frames']for r in info['timing'])==944
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[
        (6,'우리가 만든 양 떼로,','With our own flock,'),
        (7,'한번 실험해 볼게요.',"let's test another way."),
        (10,'가운뎃줄 맨 오른쪽을 보세요.','Far right of the middle row.'),
        (38,'고리가 물 위에 떠요.','The ring is over water.'),
        (41,'바로 가면 안 될까요?', 'Can it go straight there?'),
        (57,'한 줄에 양 끝만,','Just the two ends per row.'),
        (62,'고리가 먼저 땅에 닿아도,','Even with rings on grass,'),
        (63,'양은 아직 모여 있죠?','the sheep are still close.'),
        (68,'처음 그 양을 보세요.','Watch that first sheep.'),
        (69,'몸은 안쪽으로 돌아가도,','The sheep turns inwards,'),
        (70,'고리는 계속 따라가죠?','but its ring keeps going.'),
        (71,'그래서 오른쪽 두 칸 옆으로,','So it gets back to its spot,'),
        (72,'다시 돌아올 수 있어요.','two spaces to the right.')]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=[
        '앞쪽부터 폭을 좁히며 나무다리 쪽으로 꺾는다.',
        '뒤에서 양마다 그어진 짧은 선을 함께 본다.',
        '시점이 올라가며 다섯 마리씩 세 줄이 보인다.',
        '점에서 두 칸 오른쪽 끝 양에 고리와 표식이 붙는다.',
        '멀리서 다리 건너에 깃발이 보인다.',
        '양이 사라질 때에도 노란 기준점은 남는다.',
        '노란 선을 따라 점 하나가 깃발 쪽으로 간다.',
        '걸을 수 있는 바닥만 삼각형으로 이어진다.',
        '다리를 따라 시야가 움직일 때 맞은편 둑에 이어진 변이 보인다.',
        '노란 점과 그 오른쪽 빈 고리가 출발 자국에서 같은 만큼 이동한다.',
        '열다섯 고리가 함께 움직이고 양을 보이면 자리가 겹친다.',
        '같은 두 칸을 유지할 때 오른쪽 고리가 다리 밖으로 나간다.',
        '가운데는 다리 위, 오른쪽은 물 위에 있다. 빈 고리가 주황으로 바뀐다.',
        '양쪽 잔디를 잇는 직선의 중간이 물을 지나며 색이 달라진다.',
        '낮은 옆모습에서 네 발을 교대로 옮긴다. 물에 닿기 전 길을 꺾는다.',
        '먼저 앞줄의 양이 모인다. 뒤쪽으로 차례로 좁아진다.',
        '한 줄만 보면 가운데의 초록 점과 네 마리의 노란 점이 보인다.',
        '세 줄 위에 네 마리씩 노란 점이 열두 개다.',
        '다리 폭을 바꾸면 가운데 세 열이 직진해 노란 점 여섯 개가 남는다.',
        '다섯 칸이 다 들어가는 너비에서 모든 점이 초록이다.',
        '물 위 자리는 0인데 아직 제자리로 돌아가는 양은 여덟 마리다.',
        '다리에서 나온 뒤 여덟, 넷, 영으로 줄어든다.',
        '가운뎃줄 한 마리의 우회선과 빈 고리를 동시에 본다.',
        '다시 열다섯 마리 중 오른쪽 끝을 찾아 가운데와 두 칸 차이를 확인한다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogHerd082.Run · 1080×1080 · sampled teaching poses',
                 settings='다리 폭 2.96, 5.16, 7.28미터. 양 15마리, 초당 60장')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(82,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/082.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(82)
    evidence=read(root/cap['path'])
    probe=root/'herd082-d43a7849c018b453-record.json'
    assert sha(probe)=='9128eb9ca43606ba50023a6043f13f67774452de91abe9486957624f5bc6e113'
    assert read(probe)['geometry']==evidence['geometry']
    previous=read(root/'herd-guide-bd80267917b0328f4312c334/frames.json')
    final=read(root/'herd-display-bd802679ac3a2e6538f11292/frames.json')
    assert [k for k,v in previous['sheetHashes'].items()if v!=final['sheetHashes'][k]]==['01.jpg','05.jpg','07.jpg']
    assert sha(root/'signs-ac3a2e65.jpg')=='4fac5ad6faf252e3d3206e6f8a4ef22a803681f2f3540fad473d161dd962789a'
    rec=dict(n=82,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot082.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid082.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score082.TICKS[m['id']] and m['id'] in score082.ENDS},
       extra=[dict(path=f,sha256=v,title='양 떼 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='시험 촬영 132장 뒤 카메라와 표식을 조절하고 330장을 봤다. 물 표식 위치와 양끝 설명, 가운데 점을 고친 세 장의 비교표와 확대 표본 12장을 대조했다.',
       details=dict(file='signs-ac3a2e65.jpg',sha256='4fac5ad6faf252e3d3206e6f8a4ef22a803681f2f3540fad473d161dd962789a'),
       previous=dict(probe=probe.name,probeSha=sha(probe),guide='01932cf242ce90d28d21554c3bb1d0485d4638802c546637bc521c355cdb099c'),
       guide=dict(driver=sha(P/'display082.py'),samples=330),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/082.json',rec);print(h)
if __name__=='__main__':lock()
