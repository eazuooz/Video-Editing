import pilot056 as driver
from pilot056 import *
import narrate
import numpy as np

tested='apex056-8c1522492dc76c0b'
pre='3dbb8108d30aa095cc8a2cb960660611459edfa69621f8fc8b8d318029703fab'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='a3a4139ced5b94f0151132136f03dd4bbeaa591a31e991850372805f0b50f083'
    assert cfg['model']==sha(P/'airtime056.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogApex056.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot056.py') and sha(P/'score056.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==377 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    folder=W/tested
    assert 'Jump_A_InAir' in (folder/'geometry.txt').read_text('utf8')
    trace=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    assert len(trace)==377
    heights={0:[0],11:[100],17:[0],64:[75,0],77:[0,0],106:[39.16,44],119:[95.16,144],
        139:[125],150:[75],190:[100,125],209:[0,75],223:[0,0],236:[0,0],257:[0],265:[0],
        289:[50],303:[50],312:[0],317:[50],340:[75],353:[290/3],370:[50],376:[50]}
    arrows=[];points={}
    for j,expected in heights.items():
        rec=trace[j]
        feet=[]
        with Image.open(folder/f'{j:05}.png') as frame:
            pixels=np.asarray(frame,dtype=int)
        for k,h in enumerate(expected):
            x,y=(float(rec[a+str(k)]) for a in 'xy')
            rgb=pixels[round(y),round(x),:3].tolist()
            cm=(840-y)/(2.7*math.cos(math.radians(10)))
            assert abs(cm-h)<.001 and max(rgb)-min(rgb)>64,(j,cm,rgb)
            feet.append(dict(x=x,y=y,color=rgb,heightCm=round(cm,3),speed=float(rec['v'+str(k)])))
            if j in (223,236):
                ground=pixels[888,round(x),:3]
                assert (ground[1]>172 and ground[0]<48)==(k==1)
                assert abs((x-270*(.6+2*k))/2.7-[50,75][k])<.001
        if j in (257,265):
            bar=pixels[:,334]
            axis=np.where((bar[:,0]>180)&(bar[:,0]-bar[:,2]>60))[0]
            assert len(axis)>200
            arrows.append(int(axis[-1]-axis[0]))
        points[str(j)]=feet
    assert abs(arrows[0]-2*arrows[1])<=2
    assert [item['speed'] for item in points['106']]==[3.12,4]
    assert points['139'][0]['color'][0]>points['150'][0]['color'][0]+60
    return dict(poses=len(trace),resolution=[1080,1080],samples=points,arrowPixels=arrows,
                greenTargetCm=[60,80],landingCm=[50,75])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(56)
    draft=P/'drafts/056-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/056-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/c3IbaEYVUbY/evidence.json')
    selection={}
    occupied=set()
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
        assert len(seq)==len(set(seq))==v['frames']==round((z-a)*60)
        assert len(set(pixels))==len(seq)
        assert seq[0]==round(a*1000) and 0<round(z*1000)-seq[-1]<=17
        assert all(y-x in (16,17) for x,y in zip(seq,seq[1:]))
        assert all(abs((pts-seq[0])*60-j*1000)<=20 for j,pts in enumerate(seq))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1764
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=['발밑 점이 0초 바닥에서 0.5초 높이 1m에 도달한 뒤 1초에 다시 바닥에 닿는다. 양쪽에 같은 간격으로 점이 남는다.', '동시에 올라간 두 사람이 내려올 때 주황색이 먼저 착지한다. 그 순간 왼쪽 발의 높이가 75cm 남는다.', '0.11초에 오른쪽이 초속 4m, 왼쪽은 3.12m다. 첫 속도를 잠깐 유지한 오른쪽은 144cm까지 올라간다.', '꼭대기 125cm 앞뒤에서만 발밑 점과 궤적이 노랗다. 수직 속력이 초속 2m인 경계는 하늘색이다.', '각자 꼭대기에서 오른쪽으로 움직인다. 왼쪽 점은 50cm에서 멈추고 오른쪽 점은 0.25초 더 가서 75cm, 초록 칸 안에 들어온다.', '바닥을 고정한 채 화살표가 초속 4m에서 2m로 짧아진다. 화살표와 점의 위치는 분리했다.', '보라색 점이 0.25초와 0.5초에 모두 50cm다. 다음 계산에서 속도가 음수가 되고 0.75초에 바닥에 닿는다.', '0.5초를 두 번, 네 번, 서른 번으로 나누면 높이가 50cm, 75cm, 약 96.7cm로 흰 기준점에 가까워진다.', '속도가 바뀐 다음에 위치를 구한다. 두 번째 계산을 마친 점에서 화면에 그릴 수 있다. 사이의 움직임은 과정을 펼쳐 보인 것이다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogApex056.Run · 1080×1080 · sampled teaching poses',settings='정사영 · 경사 10도 · 발밑 기준점 · 1m당 가로 270픽셀 · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(56,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/056.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(56)
    plate=root/(tested+'.jpg')
    guide=root/'apex-guide-e76713342b72a241/frames.json'
    assert sha(guide)=='26b91c0969410f2abe0a351d56eac8addac408db6602de69901bbfc217f9a0a6'
    aux=read(guide)
    assert aux['driver']==sha(P/'grid056.py') and aux['inputs']==cap['sha256']
    assert aux['selected']==len(set(aux['sample']))==147
    assert all(sha(guide.parent/k)==pin for k,pin in aux['sheetHashes'].items())
    rec=dict(n=56,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot056.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(0,'발밑 기준'),(11,'정점'),(17,'착지'),(64,'낙하 차이'),(106,'버튼을 누른 시간'),(119,'높이 차이'),(139,'중력 절반'),(150,'경계'),(190,'각자 정점'),(209,'왼쪽 착지'),(223,'오른쪽 착지'),(257,'초기 속도'),(265,'새 속도'),(289,'첫 점'),(303,'두 번째 점'),(312,'내려가기'),(317,'2회'),(340,'4회'),(353,'30회'),(376,'두 번째 점 그리기')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='아홉 점프 실험에서 발밑 점과 중력 변화 비교')],
       observation='옷 색을 서 있는 자세 기준으로 고정해 얼굴과 다리를 구분했다. 계산식의 빠진 기호를 복구했다. 147장에 설명과 눈금을 입혀 비교했다. 낙하 중력 네 배와 이동 거리 수치는 별도 모형의 값이다.',
       previous=dict(capture='apex056-1a0aa2a67ed9227b.json',sha256='3410a8b58b1278d1bf32143a96a1f452cf4e91c2d29e79b7e8a794bd65b6c29a',
          guide='apex-guide-bb2714355ca1bdbe/frames.json',guideSha='e40d0f4235675fa90b9130dae11b31a3e20140b4f01c209a80280953d2760561'),
       guide=dict(file=guide.relative_to(root).as_posix(),sha256=sha(guide),samples=aux['selected']),
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/056.json',rec);print(h)
if __name__=='__main__':lock()
