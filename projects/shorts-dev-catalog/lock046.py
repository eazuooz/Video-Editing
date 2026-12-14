import pilot046 as driver
from pilot046 import *
import narrate
import numpy as np

tested='weave046-c845273ebc837117'
pre='25b67b6153defa07f2c056c734d154d0aa22c805c40e960525666925ef8d81bc'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='ef4cefc97270f83e6bad94467eb3fa0da5425ff1bcde09431cf73c47844f7def'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogWeave046.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot046.py') and sha(P/'score046.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==137 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    rows=list(csv.DictReader((W/tested/'trace.csv').read_text('utf-8-sig').splitlines()))
    poses=pilot_rows()
    old=W/'weave046-f37d91d96049e591'
    assert old.with_suffix('.jsonl').read_bytes()==(W/tested).with_suffix('.jsonl').read_bytes()
    failed=0
    for row in csv.DictReader((old/'trace.csv').read_text('utf-8-sig').splitlines()):
        x,y=[round(float(row[k]))for k in 'xy']
        with Image.open(old/('%05d.png'%int(row['frame'])))as im:
            if im.getpixel((x,y))[:3]!=tuple(int(row['color'])>>k&255 for k in (16,8,0)):failed+=1
    assert failed==81
    def end(i,j=0):return [s['boards'][j]for s in poses if s['id']==i][-1]
    def changes(a,b):return [k for k,(x,y) in enumerate(zip(a['colors'],b['colors'],strict=True))if x!=y]
    assert changes(end(3),end(4))==[98]
    assert changes(end(10),end(11))==[2] and changes(end(10,1),end(11,1))==[98]
    assert changes(end(13),end(14))==[25,35] and end(13)==end(18)
    assert changes(end(27),end(28))==[10] and len(changes(end(40),end(42)))==6
    assert [end(49,k)['colors'].count(0xff942f) for k in range(5)]==[0,4,8,12,16]
    assert changes(end(53),end(54))==[98]
    return dict(samples=len(poses),markers=len(rows),before=sha(root/(old.name+'-attempt.json')),priorMismatch=failed,
                afterMismatch=0,repaired='타일과 나무 상자의 중심이 높이의 절반만큼 어긋나던 오류를 고쳤다. 같은 자세를 다시 촬영해 137장 전부에서 목표 칸 중앙의 실제 색을 대조했다.')

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(46)
    draft=P/'drafts/046-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/046-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/046-card-survey.json')['source']
    selection={}
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        coords=study['shots'][v['survey']]
        assert sha(win.parent/coords['review'])==coords['sheet']
        pts=coords['pts']
        assert a==pts[0]/15360 and z==(pts[-1]+256)/15360
        assert len(pts)==len(set(coords['pixels']))==v['frames']
        assert all(y-x==256 for x,y in zip(pts,pts[1:]))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=[dict(window=v['survey'],viewport=coords['viewport'],pts=pts)],observation=v['observation'],
            localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=['비스듬한 나무판을 돌려 여우 한 마리를 보인다. 꼬리 위 한 칸만 진해지고 카드가 작아진다.', '확대한 계단에서 위 세 번째 칸이 아래 줄과 겹친다. 그 칸을 빼면 아래 여우 꼬리의 돌기도 사라진다.', '같은 양 끝을 두고 여섯 번째 점만 내려간다. 두 칸씩 잇던 선의 중간이 한 칸과 세 칸으로 갈린다.', '첫 줄 네 칸부터 한 칸까지 차례로 짧아진다. 귀는 의도적으로 넓게 남긴다.', '눈 확대와 작은 얼굴이 함께 변한다. 어두운 칸을 밝히고 오른쪽을 어둡게 하면 시선이 그 사이를 지난다.', '위 여우가 한 칸 들릴 때 아래쪽은 발 위치가 고정된다. 가슴의 두 칸이 서로 밝기를 교환한다.', '남색 바탕에 묻힌 외곽 중 등 여섯 칸만 밝힌다. 바탕을 밝히면 같은 등이 다시 묻힌다.', '두 색으로 다섯 판을 채운다. 가운데 판의 밝은 점은 각각 네 개, 여덟 개, 열두 개다. 축소하면 경계가 부드럽다.', '작은 카드의 꼬리 돌기를 빼고 시선 이동을 반복한다. 실제 카드의 색과 형태를 함께 떠올리게 한다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogWeave046.Run · 1080×1080 · sampled teaching poses',settings='직교 카메라 · 측면 기울기 6도와 정면 · 폭 1080 · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(46,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/046.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(46)
    plate=root/(tested+'.jpg')
    rec=dict(n=46,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot046.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(0, '나무판'), (11, '꼬리'), (26, '한 칸 빼기'), (35, '꺾인 직선'), (48, '곡선'), (67, '반 칸'), (90, '호흡'), (100, '밝은 등'), (119, '두 가지 색'), (136, '작은 카드')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='칸의 위치와 밝기 변화')],
       observation='9개 실험의 137장과 타일 표적을 대조했다. 확대와 작은 그림을 같이 읽고 점의 수와 시선 이동의 방향을 확인했다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/046.json',rec);print(h)
if __name__=='__main__':lock()
