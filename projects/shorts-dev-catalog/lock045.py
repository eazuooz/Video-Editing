import pilot045 as driver
from pilot045 import *
import narrate
import numpy as np

tested='cliff045-8e046c3181903bed'
pre='82ce560d897b1c7994d94c6d7e21898a8063b29ade56d414effee24aeff053b3'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='520082391bca8e2ad44f12e15093dbdf4675d9f56033f92c8c4515989ed075c1'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogCliff045.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot045.py') and sha(P/'score045.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==185 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    rows=list(csv.DictReader((W/tested/'trace.csv').read_text('utf-8-sig').splitlines()))
    counts=[]
    poses=pilot_rows()
    old='cliff045-4a5f6d43a6847036'
    original=read(root/(old+'.json'))
    assert sha(root/(old+'.json'))=='f9b4ad978253e1cc3aa6769f834f64cd7d3f0374ac03f682fac8a99529394044'
    first=W/old
    assert sha(first.with_suffix('.jsonl'))==original['inputs']['score']
    before=[json.loads(s) for s in first.with_suffix('.jsonl').read_text().splitlines()]
    changed=[]
    for j,(row,prev,current) in enumerate(zip(rows,before,poses,strict=True)):
        name=f'{j:05}.png'
        assert sha(first/name)==original['frames'][name]
        if prev==current:assert sha(first/name)==sha(W/tested/name)
        else:changed.append(j)
        with Image.open(W/tested/name)as im:rgb=np.asarray(im).astype(int)
        for lead in 'ab':
            x,y=[round(float(row[lead+k])) for k in 'xy']
            r,g,b=rgb[y-13:y+13,x-13:x+13].transpose(2,0,1)
            counts.append(int((((r>176)&(g>135)&(b<110))|((r<130)&(g>180)&(b>140))).sum()))
    assert min(counts)>105,min(counts)
    assert changed and set(poses[j]['id'] for j in changed)<=set(range(2,19))|{32,33,34}
    for s in poses:
        if s['view']==4:assert s['x0']==s['x1'] and s['y0']==s['y1']
    def ends(i):return [s for s in poses if s['id']==i][-1]
    assert ends(24)['bag0']==ends(25)['bag1']==3 and ends(24)['bag1']==0
    assert ends(31)['gate0']==0 and ends(31)['gate1']==10000
    assert ends(32)['x1']>ends(33)['x1']<ends(34)['x1']
    assert ends(43)['life0']==2 and ends(43)['life1']==1
    assert ends(48)['y0']<0==ends(48)['y1']
    return dict(samples=len(poses),markers=len(counts),leastMarkerPixels=min(counts),
                firstTrial=sha(root/(old+'.json')),changed=changed,unchanged=len(poses)-len(changed),
                repaired='첫 시연에서 정지하는 순간의 달리기 자세와 추격 방향이 불분명했다. 달리기를 대기 자세로 바꾸고, 아래쪽은 보석이 사라지면 왼쪽으로 쫓아갔다가 효과가 끝나면 다시 오른쪽으로 움직이게 했다.')

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(45)
    draft=P/'drafts/045-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/045-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/045-fruit-survey.json')['source']
    selection={}
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        coords=study['shots'][v['survey']]
        assert sha(win.parent/coords['review'])==coords['sheet']
        pts=coords['pts']
        assert a==pts[0]/1000 and 0<round(z*1000)-pts[-1]<=17
        assert len(pts)==len(set(coords['pixels']))==v['frames']
        assert all(y-x in (16,17) for x,y in zip(pts,pts[1:]))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=[dict(window=v['survey'],viewport=coords['viewport'],pts=pts)],observation=v['observation'],
            localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=['위에서는 보석 한 개를 챙기고 다리를 건넌다. 아래는 보석에 닿아도 발이 오른쪽 끝에 못 미쳐 떨어진다.', '발판은 같은 위치다. 아래 보석이 한 개에서 세 개로 늘고 캐릭터가 절벽 끝에 선다. 거리 표시를 겹친다.', '위는 두 번 건너고 아래는 첫 도약에 떨어지고 다음에 착지한다. 두 번 합계와 한 번만 주는 경우를 구분한다.', '접촉 직후 위 보석은 사라지고 아래는 금색으로 따라온다. 같은 추락에서 주머니가 다르다. 마지막은 두 사람 모두 오른쪽에 선다.', '옆을 스친 뒤에는 빨간 문이 남는다. 위에서 누른 아래쪽만 문이 내려가고 길이 열린다.', '아래쪽은 추격 방향이 두 번 바뀐다. 다리 실험에서는 위가 먼저 닿고, 아래가 닿을 때는 이미 다리가 사라진다. 실험용 시계를 함께 보인다.', '충전한 뒤 안전한 출발점으로 돌아온다. 장벽이 물러날 때까지 기다린 위쪽과 부딪힌 아래쪽의 자원과 체력을 나눠 표시한다.', '같은 점프에서 위쪽엔 착지 지점이 없다. 아래쪽 오른발 아래에 바닥이 밝아지고 따라오던 세 보석이 사라지는 순간 주머니에 담는다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogCliff045.Run · 1080×1080 · sampled teaching poses',settings='직교 측면 6도 · 폭 25 · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(45,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/045.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(45)
    plate=root/(tested+'.jpg')
    rec=dict(n=45,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot045.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(14, '낙하'), (23, '보석 수'), (53, '두 번째 성공'), (80, '추종'), (86, '빈손'), (113, '지름길'), (142, '3초 경계'), (163, '장벽'), (184, '안전한 착지')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='시도별 보상과 발이 닿는 위치')],
       observation='8개 실험 185장과 두 인물의 발 위치 370곳을 대조했다. 도약, 착지, 추격 방향의 화면을 대조했다. 주머니와 충전량은 편집 시 동작에 맞춘다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/045.json',rec);print(h)
if __name__=='__main__':lock()
