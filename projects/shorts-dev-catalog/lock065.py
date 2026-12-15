import pilot065 as driver
from pilot065 import *
import narrate,grid065
from climb065 import lengths
tested='ladder065-bb9784ac8124257a'
pre='d3da06bfafb711b534475a1adf95f3680d20863aade185cf665f476ae645747e'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='4c6eeb929511a18e66087a56363f2ec6905dd0fe617ef865d2f69b7f9d5e4677'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/065-rig-input.json')=='99d5a8e8c7e8ced00de3dbc256ebc1a4f0a1764ae523e9b9ed4b17f493a96213'
    assert cfg['model']==sha(P/'climb065.py') and cfg['motion']==sha(P/'score065.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogLadder065.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot065.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==418 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid065.py')=='e0de9de8e4410aecdf31b61d7e6a32b060700e59ef2840a8ef64adb71dcb75ed'
    sheets={p.name:sha(p) for p in sorted(root.glob('marks-e0de9de8e4-*.jpg'))}
    assert len(sheets)==4 and all(f'marks-e0de9de8e4-{i}-{min(i+107,417)}.jpg' in sheets for i in range(0,418,108))
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    folder=W/tested
    rows=pilot_rows()
    trace=grid065.trace(folder)
    assert len(trace)==len(rows)
    lengthErr=[];wristErr=[];pixelErr=[];chainErr=[]
    for j,(s,parts) in enumerate(zip(rows,trace,strict=True)):
        assert [int(k['panel'])for k in parts]==([-1,1]if s['paired']else[0])
        for r in parts:
            p=s['second' if r['panel']=='1' else 'actor']
            def point(key):return [float(r[key+'W'+ch]) for ch in 'xyz']
            a,b,c,d,e,f=map(point,['shoulder','elbow','wrist','hip','knee','ankle'])
            for v,w,spec in zip([a,b,d,e],[b,c,e,f],lengths('R')[:4],strict=True):
                lengthErr.append(abs(math.dist(v,w)-p['size']*spec))
            wristErr.append(math.dist(c[:2],p['nearArm'][-2:]))
            chainErr.append(float(r['miss']))
            for name,v in [('wrist',c),('ankle',f),('elbow',b)]:
                diff=(float(r[name+'Y'])-float(r['targetY']))-(p['target']-v[1])*1080/float(r['width'])
                pixelErr.append(abs(diff))
            if s['view'] in (1,2,3,4,5,9,10):
                # Independently check the stationary opposite grip and foot in the exported projection.
                for name,y in [('farHand',1.10+p['gap']),('farAnkle',p['farLeg'][5])]:
                    diff=float(r[name+'Y'])-float(r['targetY'])-(p['target']-y)*1080/float(r['width'])
                    pixelErr.append(abs(diff))
    assert max(lengthErr)<.000003 and max(wristErr)<.000003 and max(chainErr)<.00001
    assert max(pixelErr)<.02,max(pixelErr)
    def snap(i,t,side=0):
        j,=[j for j,s in enumerate(rows)if s['id']==i and s['tick']==t]
        return trace[j][side]
    def final(i,side=0):return snap(i,score065.TICKS[i],side)
    def gap(r):return (float(r['gripY'])-float(r['targetY']))*float(r['width'])/1.08
    gaps=[round(gap(final(i,side)),2) for i,side in [(3,0),(3,1),(23,0),(27,0),(27,1),(43,0)]]
    assert gaps==[0,80,80,72,0,0],gaps
    def move(i,side):
        a,b=snap(i,59,side),final(i,side)
        return math.dist([float(a['wristW'+k]) for k in 'xy'],[float(b['wristW'+k])for k in 'xy'])*1000
    snapStep,blendStep=move(52,0),move(57,1)
    assert 80<snapStep<81 and 0<blendStep<1
    assert gap(final(61))>78 and abs(gap(final(63)))<.01
    assert abs(float(final(61)['ankleY'])-float(final(63)['ankleY']))<.01
    assert abs(float(final(61)['hipWy'])+.11-float(final(63)['hipWy']))<.00001
    assert float(final(46)['otherY'])<float(final(46)['elbowY'])
    landing=1000*float(final(69)['base'])-18.6
    assert abs(landing)<1 and abs(float(final(69)['wristWz'])+.3)<.0005
    return dict(maxLengthErrorMm=1000*max(lengthErr),maxChainErrorMm=1000*max(chainErr),
        maxWristErrorMm=1000*max(wristErr),maxProjectionErrorPx=max(pixelErr),gapsMm=gaps,
        lastStepMm=[snapStep,blendStep],soleDeltaMm=landing,rows=len(rows),tracks=len(chainErr))

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(65)
    draft=P/'drafts/065-rig-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/065-rig-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/amqDdlj5J1k/evidence.json')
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
    assert len(occupied)==1770
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=[
        '같은 동작을 두 사다리에서 재생했다. 왼쪽은 손이 닿고 오른쪽은 빈틈이 보인다. 두 손을 확대해 붙였다.',
        '30센티미터 간격 두 칸을 재고, 먼 쪽 손은 가운데 가로대에 남겨 가까운 손의 60센티미터 이동과 구분했다.',
        '철색, 청록색으로 외형만 바꿨다. 가로대 중심을 유지해 같은 높이에 손을 놓을 수 있다.',
        '사람은 같은 크기로 두었다. 한 칸을 34센티미터로 바꾸자 목표는 68센티미터, 손은 60센티미터, 남은 거리는 8센티미터였다.',
        '30센티미터 간격을 복원하고 왼쪽 인물과 동작만 88퍼센트로 줄이자 손이 7.2센티미터 모자랐다.',
        '34센티미터 실험으로 돌아가 멈춘 자리와 가장 가까운 가로대를 다른 색으로 짚었다.',
        '어깨와 팔꿈치를 돌려 손을 옮긴 뒤 순서를 바꿔 목표에 맞췄다. 두 뼈 길이는 유지됐다.',
        '두 원은 팔이 움직이는 평면에 그려 카메라 각도에 맞게 투영했다. 두 교차점 중 낮은 쪽이 실제 팔꿈치다. 무릎은 앞으로 접는다.',
        '60분의 1초인 마지막 한 장에서 왼쪽은 약 80.50밀리미터, 오른쪽은 0.73밀리미터 이동했다. 두 위치 모두 도착 뒤에는 고정된다.',
        '몸 크기를 76퍼센트로 줄이자 두 원이 떨어졌다. 발을 고정하고 몸을 11센티미터 올리자 교차점이 다시 생겼다.',
        '두 손이 차례로 기둥으로 옮겨간 다음 양발이 떨어지고 마지막에 바닥에 닿는다. 모드 실황과 구분해 자체 시연으로 표시했다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogLadder065.Run · 1080×1080 · sampled teaching poses',
                 settings='가로대 30/34cm, 047 여행자 관절, 가까운 손과 반대 손, 60Hz 접촉과 이동')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(65,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/065.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(65)
    evidence=read(root/cap['path'])
    first=root/'ladder065-d853476d39e7fd19-record.json'
    second=root/'ladder065-c696685152f54ce0-record.json'
    assert sha(first)=='9ffd1544fd80a7e40e8aef75d1cc561c4743c446502cd66fe7edd6c5ac5825e2'
    assert sha(second)=='dae1bd64e71c27cbb49d15dbbbb4154ffb9c317d4f7e3dabae8a2028505e07a6'
    assert read(first)['geometry']==read(second)['geometry']==evidence['geometry']
    rec=dict(n=65,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot065.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':title for j,title in [(17,'같은 동작'),(46,'두 칸'),(64,'철제'),(132,'8cm 차이'),(164,'크기 비교'),(195,'목표와 팔꿈치'),(239,'역운동학'),(269,'아래쪽 교점'),(291,'마지막 직전'),(295,'한 번에 맞춤'),(321,'미리 맞춤'),(343,'거리 부족'),(357,'몸 올리기'),(389,'기둥으로 바꾸기'),(417,'착지')]},
       extra=[dict(path=f,sha256=v,title='관절과 가로대 표식 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 28장에서는 모델 좌우 비대칭 때문에 손목과 발목 위치가 최대 9.85mm 어긋났다. 각 관절의 실제 시작점과 길이로 회전을 구하고 손가락 각도, 시선과 착지 높이를 고쳤다. 수정 28장에 이어 418장과 528개 인물 위치를 대조했다. 작은 틈과 원의 교점은 확대한 그림으로 보강했다.',
       previous=dict(first=first.name,firstSha=sha(first),corrected=second.name,correctedSha=sha(second)),
       guide=dict(driver=sha(P/'grid065.py'),samples=418),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/065.json',rec);print(h)
if __name__=='__main__':lock()
