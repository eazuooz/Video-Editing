import pilot054 as driver
from pilot054 import *
import narrate
import numpy as np

tested='light054-1302bcc4e793aebb'
pre='bfa17f75522d281b898a410309ee193ce884809af4dd52fe6d98bada0b04704c'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='a40d78e4d93745aa3ceccf09b797328d5135e7773f1d275c8cb542071a2e1696'
    assert cfg['layer']==sha(editor/'Light054.shader')==sha(P/'Light054.shader.txt')
    assert cfg['model']==sha(P/'blend054.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogLight054.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot054.py') and sha(P/'score054.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==292 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    import score054
    folder=W/tested
    assert 'Paper_Lamp_1 Asia.fbx' in (folder/'geometry.txt').read_text('utf8')
    trace=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    rows=pilot_rows()
    def pixel(k,j):
        x,y=(round(float(trace[k][dim+str(j)])) for dim in 'xy')
        with Image.open(folder/f'{k:05}.png') as frame:
            return list(frame.getpixel((x,y))[:3])
    # Fixed expectations in percent, independent of the animated keyframes.
    ends={12:[100,0,0],21:[100,100,0],30:[100,100,100],53:[20,40,60],
          58:[20,30,40],67:[60,60,60],157:[100,100,100],166:[0,100,100],
          184:[0,0,0],198:[45,45,45],268:[90,90,90],282:[40,40,40],291:[65,65,65]}
    for k,channels in ends.items():
        assert all(abs(g-2.55*v)<=2 for g,v in zip(pixel(k,0),channels,strict=True))
    pairs={89:[60,100],115:[100,65],135:[100,100],147:[100,100],
           221:[45,10],246:[100,90],258:[100,94]}
    for k,pair in pairs.items():
        for j,value in enumerate(pair):
            assert all(abs(component-2.55*value)<=2 for component in pixel(k,j))
    rim=[pixel(k,3)[0] for k in range(135,153)]
    assert abs(rim[0]-230)<=1 and abs(rim[-1]-23)<=1 and all(a>=b for a,b in zip(rim,rim[1:]))
    assert all(pixel(k,0)==pixel(k,1)==[255]*3 for k in range(135,153))
    return dict(rgb={str(k):pixel(k,0) for k in ends},pairs={str(k):[pixel(k,0),pixel(k,1)] for k in pairs},
                rim=rim,centerKeptWhite=True,poses=len(rows),shaderMode='linear, ARGB32',toleranceBytes=2)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(54)
    draft=P/'drafts/054-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/054-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/2VuB7n_XWBU/evidence.json')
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
    assert len(occupied)==2685
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    p['lines'][10].update(ko='초록은 삼십에 삼십, 파랑은 사십에 이십을 더해요.',en='Green adds thirty to thirty. Blue adds twenty to forty.')
    p['lines'][18].update(ko='벽과 불빛의 차이가 십밖에 안 남죠.',en='Only ten points separate the spot from the wall.')
    p['lines'][35].update(ko='이렇게 색의 값을 곱하는 걸 곱하기 블렌딩이라고 해요.',en='Scaling each channel this way is called multiply blending.')
    p['lines'][43].update(ko='똑같이 반을 줄여도 어두운 쪽은 덜 티 나죠.',en='The same halving is harder to see on the darker side here.')
    observations=[
        '왼쪽 빨간 원에 오른쪽 초록 원이 겹쳐 노랑이 되고 아래 파랑이 닿자 중앙이 하얗게 바뀐다.',
        '작은 파란 정사각형이 커지고 오른쪽 빨강, 초록, 파랑 막대가 차례로 눈금 두 칸, 네 칸, 여섯 칸까지 자란다.',
        '어두운 칸의 빨강, 초록, 파랑이 두 칸, 세 칸, 네 칸에서 모두 여섯 칸이 된다. 가운데 회색 원이 주변보다 밝다.',
        '같은 등을 두고 오른쪽 벽만 밝힌다. 왼쪽에는 회색 원이 잘 보이지만 오른쪽의 흰 원은 벽에 묻힌다.',
        '두 벽 모두 90에서 시작한다. 왼쪽은 100을 유지하고 오른쪽 원은 벽보다 진한 회색 65가 된다.',
        '오른쪽 테두리만 어두워진다. 양쪽 가운데 픽셀은 처음과 끝 모두 흰색이다.',
        '흰색에 청록, 자홍이 겹친 곳은 파랗다. 노랑이 들어오면서 중앙 세 겹 부분이 검정이 된다.',
        '밝은 바탕 위에 원이 드러난다. 중앙이 90의 절반인 45로 바뀐다.',
        '밝은 곳에서 45, 어두운 곳에서 10이 줄어든다. 오른쪽의 원은 테두리가 희미하다.',
        '두 막대에 같은 열 칸을 사용한다. 왼쪽은 끝까지 차 있고 오른쪽은 네 칸만 더 차서 원이 벽보다 약간 더 밝아진다.',
        '손잡이가 왼쪽 끝에서 오른쪽 끝으로 갈 때 원이 없다가 진해진다. 다시 가운데로 돌아왔을 때 65의 회색이다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogLight054.Run · 1080×1080 · sampled teaching poses',settings='정사영 · 선형 0~100 · ARGB32 · 실제 셰이더로 채널별 합성 · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(54,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/054.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(54)
    plate=root/(tested+'.jpg')
    rec=dict(n=54,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot054.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(12,'빨간빛'),(21,'두 빛'),(30,'흰빛'),(53,'RGB 세 칸'),(58,'벽 색'),(67,'각각 60'),(89,'벽의 차이'),(115,'반투명 비교'),(135,'테두리 전'),(147,'테두리 후'),(166,'빨강 차단'),(178,'파랑만 통과'),(184,'세 색 차단'),(198,'90의 절반'),(221,'같은 비율'),(246,'빈칸'),(258,'네 칸'),(268,'벽'),(282,'앞 색'),(291,'절반')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='벽 밝기와 색을 바꿔 가며 등불을 비교한 시험 화면')],
       observation='종이등 시연 292장과 각 위치의 값을 확인했다. 가운데를 건드리지 않는 테두리를 추가하고, 양쪽 막대를 같은 열 칸으로 확대했다. 실황에서 관찰한 모양과 통제한 실험을 구별한다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/054.json',rec);print(h)
if __name__=='__main__':lock()
