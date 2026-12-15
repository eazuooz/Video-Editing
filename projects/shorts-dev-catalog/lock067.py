import pilot067 as driver
from pilot067 import *
import narrate,grid067
import math
tested='garden067-9e94627cb7f2c05f'
pre='2023fcc60fce5bf01c5232fc82f49a81d54c5e8438fe703dc9dabc487eb4fabb'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='808be0ed706e4e2c9d175ee5c2e1611b944a1e9f9bae01f9d87ed7aa165fc471'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/067-input.json')=='a5307ba1fab0e575d01154ca74c5fa28ad090c82086c37c2a8cd88547f34e9b0'
    assert cfg['model']==sha(P/'garden067.py') and cfg['motion']==sha(P/'score067.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogGarden067.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot067.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==511 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid067.py')=='75b6b1c1e1202c201edbc8a73f6e84bf1d11bbb4cbcda15dcda387203a35f7b9'
    state=root/'garden-guide-808be0ed75b6b1c1a680e964/frames.json'
    assert sha(state)=='09443244c62c7e596b97cc94c8ad2d550231ce6f8383e4cc1038ce8c3bc64da2'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid067.py')
    assert gallery['reviewer']==sha(P/'guide067.py') and gallery['selected']==511
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==15 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from garden067 import Camera, floor
    trace=grid067.trace(W/tested)
    rows=pilot_rows()
    errors=[];seen={}
    for s,(r,) in zip(rows,trace,strict=True):
        assert (int(r['id']),int(r['tick']),int(r['view']))==(s['id'],s['tick'],s['view'])
        x,y,z=s['firefly']
        point=(s['click'],floor(s['terrain'],s['click']),0.)
        for key,scale,origin,yaw,pitch in [('main',78,351,s['yaw'],s['pitch']),('side',102,808,0,0)]:
            a,b=math.radians(yaw),math.radians(pitch)
            for name,p in {'Bug':(x,y,z),'Cursor':point,'Flower':(8,s['flower'],0),'Floor':(x,s['ground'],0),'Flat':(x,floor(s['terrain'],0)+.75,0)}.items():
                d,e,f=p[0]-4,p[1]-1.25,p[2]
                u=d*math.cos(a)-f*math.sin(a)
                v=math.sin(b)*(d*math.sin(a)+f*math.cos(a))+math.cos(b)*e
                errors.append(math.dist([540+scale*u,origin-scale*v],[float(r[key+name+c])for c in 'XY']))
        if s['method']=='follow':assert abs(y-s['ground']-.75)<1e-5
        seen[s['id'],s['tick']]=s,r
    assert max(errors)<.004 and len(errors)==len(rows)*10
    def end(i):return seen[i,score067.TICKS[i]]
    def dy(i,name='sideFloor',key='sideBug'):
        r=end(i)[1]
        return float(r[name+'Y'])-float(r[key+'Y'])
    def margin(i):return round(dy(i)/102,5)
    assert margin(5)<0 and margin(15)<0 and margin(17)==2.75
    assert dy(24,'sideFlower')==0 and dy(30,'sideFlower')==0 and margin(29)<0
    assert all(margin(i)==.75 for i in [40,41,43,47,48,52,54,55,60,61,67])
    assert end(47)[0]['firefly'][1]-end(48)[0]['firefly'][1]==2
    assert dy(54,'sideFlat')==dy(55,'sideFlat')==-204
    assert abs(dy(54,'mainFlat','mainBug'))<.001 and dy(55,'mainFlat','mainBug')< -120
    assert all(end(i)[0]['firefly']==end(52)[0]['firefly'] for i in [53,54,55,56])
    assert end(67)[0]['guide']=='split' and dy(67,'sideFlower')==0
    return dict(samples=len(rows),projectedPoints=len(errors),maxPixelError=max(errors),
        clearancesMetres={str(i):margin(i)for i in [5,15,17,24,29,30,40,41,43,47,48,52,67]},
        stepMetres=2,aboveVsTiltedPixels=[abs(dy(i,'mainFlat','mainBug')) for i in (54,55)],sidePixels=204)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(67)
    draft=P/'drafts/067-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/067-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/wvEufS_bIz0/evidence.json')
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
    assert len(occupied)==1638
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=['평지의 높이를 유지하자 반딧불이 언덕에 가려졌다. 옆에서 보니 언덕 안에 있다.', '커서가 짚는 자리에 점을 놓고, 기울어진 시선이 지면과 만나는 과정을 아래에서 따로 짚었다.', '같은 높이를 유지하면 오르막에 막히고, 내리막 끝에서는 땅에서 2.75m 떠 있다.', '누른 지점의 지면보다 75cm 높은 점을 겨냥하자 꽃 중심에 닿았다.', '수평 이동 범위를 8m로 고정해도 평지를 가리키면 언덕을 통과하지 못한다. 먼 곳을 가리키면 꽃까지 간다.', '평지가 섞인 경우 두 경로가 갈라진다. 경사가 일정하면 같은 선 위에서 두 점을 고르게 된다.', '땅에서 75cm 간격을 유지하게 바꿨다. 경사를 오르내려도 같은 간격이다.', '턱을 지나는 순간 땅이 2m 낮아진 만큼 반딧불도 내려갔다.', '땅을 따라간 반딧불은 수평으로 그린 처음 안내선보다 낮다.', '멈춘 반딧불과 수평선이 수직으로 내려다볼 때는 겹치고, 기울였을 때는 벌어진다. 옆에서는 계속 2m 차이다.', '안내선을 높이에 맞춰 내렸다. 기울어진 화면에선 턱에서 선이 꺾여 보인다.', '바로 위에서 보는 방향과 옆에서 보는 높이를 나눴다. 턱을 지나 앞으로 가는 방향을 유지한 채 꽃에 닿았다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogGarden067.Run · 1080×1080 · sampled teaching poses',
                 settings='앞거리 8m, 지면 위 75cm, 단차 2m, 위와 옆을 동시에 본 직교 카메라')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(67,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/067.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(67)
    evidence=read(root/cap['path'])
    probe=root/'garden067-5498ae48837c0155-record.json'
    assert sha(probe)=='ca179497ce28b0c3e160787e737e9d31efcc59e61a00b901dc97c932bd6595d8'
    assert read(probe)['geometry']==evidence['geometry']
    rec=dict(n=67,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot067.py'),observations=observations,measurements=metrics,
       samples={'00044.png': '언덕에 가림', '00072.png': '커서와 지면', '00110.png': '오르막', '00124.png': '내리막', '00157.png': '꽃의 중심', '00200.png': '가까운 곳', '00207.png': '먼 곳', '00240.png': '일정한 경사', '00261.png': '지면과 간격', '00308.png': '턱의 끝', '00327.png': '턱을 지난 뒤', '00365.png': '수평선', '00389.png': '바로 위', '00408.png': '기울인 시점', '00465.png': '높이에 맞춘 선', '00503.png': '위와 옆', '00510.png': '마지막 도착'},
       extra=[dict(path=f,sha256=v,title='반딧불과 꽃의 높이 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='처음 27장에서는 출발점의 반딧불과 옆모습 표시가 겹쳤다. 글자를 위로 옮기고 절벽의 양쪽 높이를 점선으로 표시했다. 같은 표본과 511장 시험을 다시 대조했다. 높이가 바뀌는 순간 위에서 본 방향은 유지되고 옆에서 보는 위치만 달라진다. 511장은 점검용 시간 표본으로 연속 동영상이 아니다.',
       previous=dict(probe=probe.name,probeSha=sha(probe)),
       guide=dict(driver=sha(P/'grid067.py'),samples=511),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/067.json',rec);print(h)
if __name__=='__main__':lock()
