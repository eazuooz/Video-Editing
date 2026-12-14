import pilot050 as driver
from pilot050 import *
import narrate
import numpy as np

tested='paint050-0c9e00fbee5a8d06'
pre='684a53a841e08b28e7dc98657b2e5954fb04206bb92e09e28b075cef07676b07'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='74c06095229c3d5ead8c93c441bd6e5be57ddd8499983b8191f017ab7faf8bca'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogPaint050.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot050.py') and sha(P/'score050.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==145 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    import score050
    folder=W/tested
    rows=pilot_rows()
    revisions=[]
    for stem,expected in [('paint050-d6bdffb2b3424b62','e093e6abd91a363a1d3e40e28e1b34b2cdd191fe32ae433bbb663a5b60960187'),
                          ('paint050-82cb356756c33ce2','c8545292176622407e2b453b705442bb04fae075e787cb7918d2caf350052f08')]:
        old=root/(stem+'.json')
        assert sha(old)==expected and sha(old.with_suffix('.jpg'))==read(old)['sheet']
        revisions.append(dict(capture=old.name,sha256=expected))
    def pixels(k):
        with Image.open(folder/f'{k:05}.png') as img:
            r,g,b=np.asarray(img,dtype=np.int16).transpose(2,0,1)
        painted=(r==26)&(g==157)&(b==188)
        return [int(painted[460:620,506:574].sum()),int(painted[674:836,616:680].sum())]
    samples={str(i):pixels(i) for i in [4,7,76,84,97,139,144]}
    assert samples['4']==samples['139'] and samples['144']==samples['76']
    assert samples['4'][0]==0 and samples['4'][1]>6000
    assert samples['144'][1]==0 and samples['144'][0]>6000
    assert samples['84'][0]>4750 and samples['97']==samples['7']==[0,0]
    assert (folder/'00004.png').read_bytes()==(folder/'00139.png').read_bytes()
    assert (folder/'00076.png').read_bytes()==(folder/'00144.png').read_bytes()
    assert 'Idle_A Walk_A' in (folder/'geometry.txt').read_text('utf-8')
    trace=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    dx=[float(trace[i]['x1'])-float(trace[i]['x0']) for i in (48,60)]
    assert dx==[54,108]
    assert [(rows[i]['blocked'],rows[i]['stain']) for i in (90,101,114)]==[(True,1),(True,0),(False,1)]
    assert [rows[i]['stain']for i in (121,134)]==[0,1]
    assert rows[121]['travel']>1.2>rows[134]['travel']
    assert len({sha(folder/f'{i:05}.png') for i in range(123,131)})==8
    return dict(priorTrials=revisions,selectedAndWrongPatchPixels=samples,projectionPixels=dx,
        travelM=[rows[i]['travel'] for i in (121,134)],shelfHandRelative=[rows[i]['hand'] for i in (101,114)],
        reusedFraming=[[4,139],[76,144]])


def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(50)
    draft=P/'drafts/050-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/050-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/050-paint-study.json')['source']
    selection={}
    occupied=set()
    assert study['scale']==15360 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            assert sha(win.parent/coords['detail'])==coords['detailSha']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*15360)<=pts<round(z*15360)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        assert len(seq)==len(set(pixels))==v['frames']==round((z-a)*60)
        assert seq[0]==round(a*15360)
        assert all(y-x==256 for x,y in zip(seq,seq[1:]))
        assert all(pts==seq[0]+j*256 for j,pts in enumerate(seq))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1170
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=['화면 가운데 노란 테두리 오른쪽 아래에 색이 묻었다. 원래 벽으로 되돌려 가운데 점을 확인했다.', '옆에서는 눈과 손 높이를 네 눈금으로, 위에서는 좌우 차이를 두 눈금으로 보였다. 두 선의 끝이 다르다.', '2 m 앞의 벽을 한 미터 당겼더니 같은 칸 간격의 가로 투영이 54에서 108픽셀로 커졌다.', '롤러를 선택한 칸으로 기울여 테두리 안에 색을 입혔다.', '선반을 무시한 잘못된 예다. 앞에서는 벽에 색이 묻고 옆에서 보면 롤러가 선반을 통과한다.', '막히는 경우에는 테두리만 남았다. 손을 30 cm 올려 끝이 지나가자 그제야 가운데 칸에 색이 묻었다.', '2 m 앞에서는 모자라던 롤러가 한 걸음 다가가면 닿았다. 인물이 움직일 때와 멈췄을 때의 자세를 구분했다.', '처음과 같은 화면에서 아래 오른쪽에 묻은 색과 가운데에 정확히 칠한 결과를 비교했다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogPaint050.Run · 1080×1080 · sampled teaching poses',settings='눈높이 90도와 측면·위쪽에서 비교 · 단위 m · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(50,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/050.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(50)
    plate=root/(tested+'.jpg')
    rec=dict(n=50,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot050.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(4,'오른쪽 아래'),(23,'눈과 손의 높이'),(28,'위에서 본 간격'),(48,'벽 2 m'),(60,'벽 1 m'),(76,'고른 칸에 색칠'),(90,'선반을 통과하는 오류'),(101,'가로막힌 붓'),(114,'손을 올린 결과'),(121,'거리 부족'),(134,'다가온 결과'),(139,'평행'),(144,'가운데 정렬')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='선택, 막힘, 도달 거리 비교')],
       observation='여덟 시연의 수정 시험 145장과 이전 시험을 대조했다. 벽까지의 거리와 화면 간격, 선반 가림과 붓이 닿는 범위를 따로 확인했다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/050.json',rec);print(h)
if __name__=='__main__':lock()
