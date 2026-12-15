import pilot066 as driver
from pilot066 import *
import narrate,grid066
import math
tested='bakery066-afcb9f947d949a83'
pre='9dde7654ac31ac1dec21201e5b9fde69cd1d14dbf7b587d8a7f0ec901d9d2eee'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='f1c0851ffb55ab96f375eaebcbfb671f37df7126dae724d3b039a9fcb36bda5e'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/066-input.json')=='436c0c10b8f50ecbf97db63e257d4402b9d8f6f47809afa87619d5c686028717'
    assert cfg['model']==sha(P/'bakery066.py') and cfg['motion']==sha(P/'score066.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogBakery066.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot066.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==399 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid066.py')=='54a7516f173ecb46eb9780cb3fa72cb78d1b167699d4455818e9fd42782205ae'
    state=root/'bakery-guide-f1c0851f54a7516ff8dd4da9/frames.json'
    assert sha(state)=='6e0ef7ba69936004d193e971261d91071c20534315212f6daecb4156b4db5889'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid066.py')
    assert gallery['reviewer']==sha(P/'guide066.py') and gallery['selected']==399
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==12 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    folder=W/tested
    trace=grid066.trace(folder)
    rows=pilot_rows()
    errors=[];seen={}
    for s,(r,) in zip(rows,trace,strict=True):
        assert (int(r['id']),int(r['tick']),r['camera'])==(s['id'],s['tick'],s['camera'])
        assert abs(float(r['fov'])-s['fov'])<.0001
        def loc(name):
            return [float(r[name+a])for a in 'XY']
        def point(p,angle=70):
            x,y,z=p
            factor=540/(z*math.tan(math.radians(angle/2)))
            return [540+x*factor,540-(y-1.56)*factor]
        x,y,z=s['body']
        if s['view']==8:x+=.163
        if r['camera']=='eye':
            errors.extend([math.dist(point(s['hand'],s['fov']),loc('bun')),
                math.dist(point((x-.41*(2-z),y-.18*(2-z),2)),loc('wall'))])
        if r['camera']=='counter' and s['view']==3:
            errors.append(math.dist(point((-x,y,1.8-z)),loc('bun')))
        if s['extra']:
            assert math.dist(loc('wall'),loc('other'))>95
        if s['camera']=='studio':
            assert loc('bun')[0]<300<700<loc('other')[0]
            assert abs(loc('bun')[1]-loc('other')[1])<.003
        seen[s['id'],s['tick']]=s,r
    assert max(errors)<.005,max(errors)
    def end(i):return seen[i,score066.TICKS[i]]
    def y(i,p):return float(end(i)[1][p+'Y'])
    assert y(3,'wall')==float(trace[0][0]['wallY']) and y(3,'bun')<float(trace[0][0]['bunY'])-300
    assert y(24,'wall')<y(25,'wall')==y(27,'wall') and y(25,'bun')>y(27,'bun')
    assert len({(r['wallX'],r['wallY'])for s,(r,)in zip(rows,trace)if s['view']==7})==1
    w=[round(grid066.width(end(i)[0])/9.02,2)for i in [36,38]]
    assert 28<w[0]<30 and 14<w[1]<16
    assert end(52)[0]['overlap'] and not end(53)[0]['overlap'] and y(52,'wall')==y(55,'wall')
    assert y(62,'wall')>y(64,'wall') and y(62,'bun')>y(64,'bun')
    assert all(s['hand']==s['body'] for s in rows if s['view']==11)
    return dict(samples=len(rows),projectedPoints=len(errors),maxPixelError=max(errors),
        projectedCentralDiameterPercent=w,wallFixedOverFov=True,finalLiftMatched=True)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(66)
    draft=P/'drafts/066-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/066-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/8Hj5lBrMTtM/evidence.json')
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
        assert len(seq)==len(set(seq))==v['frames']==round((z-a)*60)
        assert len(set(pixels))==len(seq)
        assert seq==[round((a+i/60)*15360) for i in range(len(seq))]
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1620
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=[
        '제 팔을 올려도 벽에 비친 빵은 움직이지 않았다. 두 자리를 다른 색으로 둘렀다.',
        '눈과 빵 사이의 앞뒤 간격을 56.5cm에서 31cm로 좁혔다. 빵에 가려진 벽이 늘었다.',
        '손님 쪽에서 보니 당겨진 빵과 점원의 얼굴이 겹쳤다.',
        '같은 리그의 전신과 팔만 나란히 놓았다. 빵은 두 화면에서 같은 높이로 움직였다.',
        '두 팔을 함께 들고 다시 내린 다음 화면용 팔만 들었다. 전신의 그림자는 낮은 곳에 남았다.',
        '내 눈에 보이는 팔을 강조한 뒤 뷰모델이라는 이름을 붙였다.',
        '벽은 70도에 두고 팔만 55도에서 90도로 바꿨다. 빵 가운데를 지나는 가로 지름의 투영 폭은 화면의 약 29%에서 15%로 줄었다.',
        '옆 시점으로 돌아 빛이 가려진 곳을 짚었다. 별도 팔에도 그림자를 켜니 벽에 빵 두 개가 보였다.',
        '내 시점에서 전신의 손을 치웠다. 빵이 한 개로 줄었는데 벽에는 전신의 머리까지 남았다.',
        '손님 쪽에서 전신과 그 손 위의 낮은 빵이 보인다. 따로 그린 팔은 보이지 않는다.',
        '두 손에 같은 신호를 보냈다. 내 눈과 손님 쪽 화면에서 크기는 달라도 빵을 올린 자세가 맞았다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogBakery066.Run · 1080×1080 · sampled teaching poses',
                 settings='두 팔과 전신 리그, 평행광의 벽 투영, 눈과 손님 시점, 독립 시야각 55~90도')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(66,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/066.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(66)
    evidence=read(root/cap['path'])
    first=root/'bakery066-cee8312fded3bf2b-attempt.json'
    second=root/'bakery066-e385f92104aca84e-record.json'
    assert sha(first)=='cf0a2ac6c82f3d0b72cd96a21b41b4458011fdb78e34765f3a905739db1dd0d4' and sha(second)=='142d5f9def66e9b1a92ce80608d19b87d6e13d8710f1ac4cf75bfe2eddd94a39'
    assert read(second)['geometry']==evidence['geometry']
    rec=dict(n=66,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot066.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':title for j,title in [(14,'엇갈림'),(58,'당긴 빵'),(84,'반대편'),(131,'두 팔'),(145,'같이 올림'),(171,'멈춘 그림자'),(182,'뷰모델'),(208,'55도'),(238,'90도'),(268,'빛의 방향'),(295,'두 그림자'),(306,'겹친 손'),(329,'숨긴 뒤'),(340,'손님 쪽'),(380,'같은 박자'),(391,'전신'),(398,'함께 올린 빵')]},
       extra=[dict(path=f,sha256=v,title='팔과 그림자 표식 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 26장에서는 두 그림자가 겹치고 옆 시점의 빛 표시가 화면 밖에 있었다. 벽에 드리운 두 실루엣을 가로로 분리하고 카메라를 옮겼다. 검사 좌표계의 세로축도 고쳤다. 수정 26장과 399장 시험에서 손목과 빵, 벽에 비친 위치를 다시 대조했다.',
       previous=dict(first=first.name,firstSha=sha(first),corrected=second.name,correctedSha=sha(second)),
       guide=dict(driver=sha(P/'grid066.py'),samples=399),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/066.json',rec);print(h)
if __name__=='__main__':lock()
