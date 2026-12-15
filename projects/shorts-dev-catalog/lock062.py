import pilot062 as driver
from pilot062 import *
import narrate
import numpy as np
import score062

tested='route062-23ac0b35989d47a3'
pre='99fb52940bf435ad98c268df4a9763c07353011ad8b65e30dd891190e294e928'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='6c3d95a6eb861406c814a6d539a2511110191a3d5017fa523871bb1922c2c9f8'
    assert cfg['model']==sha(P/'delivery_map062.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogRoute062.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot062.py') and sha(P/'score062.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==480 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    import grid062
    from math import radians
    from delivery_map062 import row
    folder=W/tested
    geo=(folder/'geometry.txt').read_text('utf8').strip()
    assert geo.split(',')[:4]==['7949','6526','4','183']
    rows=pilot_rows()
    ends={};pixels=0
    def width(rgb, y, mint=False):
        nonlocal pixels
        r,g,b=rgb[y].T[:3]
        mask=(g>190)&(r<170) if mint else (r>190)&(b<144)&(g>160)
        xx=np.flatnonzero(mask)
        assert len(xx)>1
        pixels+=1
        return int(xx[-1]-xx[0]+1)
    for j,s in enumerate(rows):
        i=s['id']
        data={}
        if 10<=i<=12 or 48<=i<=50 or 54<=i<=59 or 62<=i<=65:
            with Image.open(folder/f'{j:05}.png') as im:
                rgb=np.asarray(im)
            if i<=12:
                a=width(rgb,285,True);z=width(rgb,660)
                assert a==z and abs(z-10-448*s['scale'])<=1.1,(j,a,z)
                data=dict(upper=a,lower=z)
            elif i<=59:
                z=width(rgb,841)
                assert abs(z+4-2*(59+157*s['near']))<=1.1
                data=dict(lower=z)
                if i>=54:
                    a=width(rgb,666)
                    assert abs(a+4-2*(59+13*s['far']))<=1.1
                    data['upper']=a
            else:
                measured=[]
                for y in (604,848):
                    if .5*s['ink']<(885-y)/568: continue
                    # Find both outside edges. The centre stripe may split the yellow region.
                    line=row(1-(885-y)/568,heading=radians(s['heading']))
                    expected=1728/line.span[0]
                    actual=width(rgb,y)
                    assert abs(actual-expected)<4.5,(j,y,actual,expected)
                    measured.append(actual)
                data=dict(scanlines=measured)
        if s['tick']==score062.TICKS[i]:
            ends[str(i)]=dict(travel=s['travel'],pitch=s['pitch'],heading=s['heading'],
                              corners=s['corners'],near=s['nearRow'],far=s['farRow'],**data)
    assert ends['10']['upper']>ends['12']['lower']
    assert (ends['59']['upper']+4)*3==ends['59']['lower']+4==432
    assert ends['62']['scanlines'][0]<ends['62']['scanlines'][1]
    assert len(ends)==64 and ends['65']['heading']<0<ends['64']['heading']
    return dict(endpoints=ends,screenWidths=pixels,geometry=geo)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(62)
    draft=P/'drafts/062-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/062-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/Lgtt_f8FsSQ/evidence.json')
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
        assert seq==list(range(round(a*15360),round(z*15360),256))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==2160
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=['우편차를 두 노란 표식 사이에 고정했다. 위에서 본 지도의 체크무늬와 중앙선이 아래로 내려가면 차가 달리는 느낌이 든다.', '민트색과 노란색 막대가 처음에는 모두 458화소, 축소 후에는 모두 278화소다. 그림 전체를 한꺼번에 줄이면 가까운 쪽 폭도 줄어든다.', '비스듬히 보며 가운데 화살표 타일을 들어 올렸다. 빈자리와 타일 사이에 노란 선이 보인다. 다시 내려놓고 같은 타일을 한 줄로 다섯 장 놓는다.', '왼쪽 아래 점을 노랗게 칠하고 두 축의 거리를 빨강과 민트로 표시했다. 네 모서리를 반 칸씩 옮겨도 간격은 같다.', '가로로 늘리고 돌린 뒤 아래 두 점을 고정하고 윗변을 밀었다. 노란 두 변은 계속 나란하다.', '지도만 돌리는 동안 차는 같은 자리에 남는다. 화면을 여섯 줄로 줄인 느린 예에서 노란 점이 왼쪽에서 오른쪽으로 움직인 다음 줄을 내린다.', '회전과 확대 뒤 원래 지도에서 우편차 앞 네 칸을 아래에 펼쳤다. 길 두 칸이 전체 폭의 절반이다.', '더 먼 줄에서 열두 칸을 골라 아래와 같은 폭에 놓았다. 구획선 포함 도로 폭은 위 144, 아래 432화소다.', '읽을 범위를 아래에서 위로 늘린다. 뒤쪽 줄까지 채우자 위가 좁은 길이 나타났다. 지도 위에서 줄의 기울기가 바뀔 때 아래 차 기준으로 길이 좌우로 바뀐다.', '노란 밑변은 그대로 두고 두 건물을 바닥으로 눕혔다. 이어 먼 풍경과 회전하는 길을 나눴다. 옆에서 보면 도로와 도시 사이가 벌어지고 도로 틈에 건물이 남는다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogRoute062.Run · 1080×1080 · sampled teaching poses',settings='지도와 차체 분리, 가로줄에 따른 읽기 범위 비교, 옆에서 본 높이 차이')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(62,p,inventory())==info['checks']
    guide=root/'route-guide-6c3d95a652e7edf377b76e72/frames.json'
    assert sha(guide)=='16edfc399234406fb685c9df702c1dfb7744c92cdf0041bab9755c9dec3b60ff'
    aux=read(guide)
    assert aux['driver']==sha(P/'grid062.py') and aux['inputs']==cap['sha256']
    assert aux['selected']==len(set(aux['sample']))==480
    assert all(sha(guide.parent/k)==pin for k,pin in aux['sheetHashes'].items())
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/062.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(62)
    plate=root/(tested+'.jpg')
    prev=root/'route062-9caa514688a4dfb2.json'
    assert sha(prev)=='539d0e3bb6ec02758b999fb839e7c4bc32a34649bf214a51517246f692863ed9'
    original=read(prev)
    revised=read(root/(tested+'.json'))
    assert original['trace']==revised['trace'] and original['geometry']==revised['geometry']
    changed=[i for i,f in enumerate(revised['frames']) if revised['frames'][f]!=original['frames'][f]]
    assert len(changed)==113 and {s['id'] for j,s in enumerate(pilot_rows()) if j in changed}=={11,12,16,17,18,19,60,61,62,63,64,65,68,69,70}
    assert metrics['screenWidths']==202
    rec=dict(n=62,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot062.py'),observations=observations,pixelChecks=metrics,
       samples={f'{j:05}.png':title for j,title in [(36,'출발선'),(67,'막대 두 개'),(81,'그림 축소'),(95,'화살표 타일'),(155,'반 칸 이동'),(183,'회전'),(192,'윗변 밀기'),(235,'차와 지도'),(263,'빛점'),(327,'네 칸'),(369,'열두 칸'),(401,'사이 채우기'),(415,'읽는 방향'),(429,'세운 건물'),(443,'바닥 그림'),(452,'위쪽 풍경'),(479,'도시 위의 도로')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='우편차 지도와 가로줄별 배경 변환')],
       observation='첫 시험에서 타일을 들어 올린 높이와 건물이 눕는 모습이 구별되지 않아 카메라와 기준선을 고쳤다. 폭 표시 위에 겹치던 체크무늬 위치를 옮기고 읽는 줄을 더 띄웠다. 전체 480장 중 113장이 바뀌었다. 수정한 화면에 표식을 얹어 다시 확인했다.',
       previous=dict(capture=prev.name,sha256=sha(prev),changed=changed),
       guide=dict(file=guide.relative_to(root).as_posix(),sha256=sha(guide),samples=aux['selected']),
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/062.json',rec);print(h)
if __name__=='__main__':lock()
