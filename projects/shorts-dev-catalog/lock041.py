import pilot041 as driver
from pilot041 import *
import narrate
import numpy as np

tested='corner041-a0ea4ddc1de45ff6'
pre='5737e7ee2c600aaae99344fb6cc441b87ac7ee27e178d84ecd06809740449eb9'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='7fdaca2f063e97809dfbda573548ffd6f55e4d9dc8671eb5fa133bb527230c64'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogCorner041.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot041.py') and sha(P/'score041.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==117 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    rows=list(csv.DictReader((W/tested/'trace.csv').read_text('utf-8-sig').splitlines()))
    counts=[]
    for j,row in enumerate(rows):
        with Image.open(W/tested/f'{j:05}.png')as im:rgb=np.asarray(im).astype(int)
        for lead in ('a','b'):
            a,b=[round(float(row[lead+k])) for k in 'xy']
            r,g,v=rgb[b-16:b+16,a-16:a+16].transpose(2,0,1)
            counts.append(int(((r>170)&(g>112)&(v<103)).sum()))
    assert min(counts)>115,min(counts)
    get=lambda j:[float(rows[j][k]) for k in ('ax','ay','bx','by')]
    def delta(j):
        ax,ay,bx,by=get(j)
        return round((bx-ax)/43.2,3),round((ay+520-by)/42.963346,3)
    assert delta(8)==(0,0) and delta(28)==(-1,2.65)
    assert delta(40)==(0,0) and delta(66)==(3.4,1)
    assert delta(75)==(-1,0) and delta(83)==(2.4,3.5)
    assert delta(98)==(0,0) and delta(103)==(0,.99)
    return dict(samples=len(counts),leastGold=min(counts),corner=get(28),blocked=get(40),
                dash=get(66),wall=get(83),lift=get(103),contact=get(8))

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(41)
    draft=P/'drafts/041-study.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/041-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/041-corner-screening.json')['source']
    selection={}
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        coords=study['shots'][k]
        assert sha(root/coords['review'])==coords['sha256']
        assert sha((root/coords['review']).with_suffix('.'+k+'.jpg'))==coords['sheet']
        pts=coords['pts']
        assert a==pts[0]/1000 and 0<z*1000-pts[-1]<=17.01 and len(pts)==len(coords['pixels'])
        assert all(z<=s or a>=t for s,t in info['notReused'])
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=[dict(window=k,viewport=coords['viewport'],pts=pts)],observation=v['observation'],
            localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    observations=[
      '처음 두 점이 같은 가로 위치에서 멈춘다. 주황은 제자리로 떨어지고 하늘색은 왼쪽 한 칸을 비킨 뒤 오른다.',
      '천장을 늘리거나 왼쪽을 막으면 두 점 모두 원래 접점에서 옮겨 가지 않는다.',
      '머리 위를 막은 주황은 턱 앞에서 멈춘다. 하늘색은 한 칸 올라간 다음 턱 위로 간다.',
      '벽에서 두 칸 떨어진 주황은 아래로, 한 칸 떨어진 하늘색은 오른쪽 위로 움직인다.',
      '발판이 멈춘 뒤 두 단계째 도약한 점이 세 단계째 도약한 점보다 0.99칸 높다.',
      '한 칸 비켜 가기와 정지 직후 도약을 같은 화면 기준으로 다시 보여 준다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogCorner041.Run · 1080×1080 · sampled teaching poses',settings='직교 카메라 6도 · 한 칸 가로 43.2픽셀 · 발밑 중심 금색 점')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(41,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/041.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(41)
    plate=root/(tested+'.jpg')
    rec=dict(n=41,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot041.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(8,'천장 접촉'),(28,'한 칸 비키기'),(40,'빈칸 없음'),(66,'턱 넘기'),(83,'벽 점프'),(103,'높이'),(116,'마무리')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='모서리와 발판의 위치 대조')],
       observation='같은 기준점으로 거리와 높이를 재고 실제 촬영 이미지에서 발밑 표식을 확인했다. 몸의 범위와 시간 눈금은 후반 합성에서 붙인다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/041.json',rec);print(h)
if __name__=='__main__':lock()
