import pilot064 as driver
from pilot064 import *
import narrate
import numpy as np
import score064

tested='shade064-c4c8336109205eb9'
pre='4d8956263b8d9bf97e682696af5cf887dfff1d111261b041593108a3d6650d2f'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='fba1a589790e3153e98696e990d123b3849242ed2657a5eb029752bb21fd519f'
    assert cfg['model']==sha(P/'puddle064.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogShade064.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot064.py') and sha(P/'score064.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==498 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    rows=pilot_rows()
    folder=W/tested
    def frame(j):
        with Image.open(folder/f'{j:05}.png') as im:
            return np.asarray(im.convert('RGB'))
    def last(i):
        return max(j for j,s in enumerate(rows) if s['id']==i)
    left={};right={}
    for j,s in enumerate(rows):
        if s['id']!=4:continue
        a=frame(j)
        left[s['source']]=a[188:745,36:522].copy()
        right[s['source']]=a[188:745,558:1044].copy()
    def same(a,b):
        return np.array_equal(a,b)
    assert all(same(left[i],right[i]) for i in (58,59))
    assert [k for k in range(59,63) if same(left[k],left[k-1])]==[60]
    assert not any(same(right[k],right[k-1]) for k in range(59,63))
    assert all(same(left[k],right[k-1]) for k in (60,61,62))
    tri=[70,241,192]; diamond=[255,207,82]; warm=[255,132,92]
    for i in [8,13,33,36,44,48]:
        a=frame(last(i))
        top=a[270:400,831:987]
        bottom=a[687:817,831:987]
        assert np.count_nonzero(top[:,:,1]>170)>5000 and same(top,bottom)
        # Sample both the tip and shoulders. Shape as well as colour distinguishes the keys.
        for y,kind in [(337,tri),(754,tri if i==33 else diamond)]:
            assert a[y-23,735].tolist()==kind
            assert (a[y-14,754].tolist()==kind)==(kind==diamond)
    marked={1:[],3:[],5:[]}
    for j,s in enumerate(rows):
        if s['id']!=19:continue
        a=frame(j)
        from puddle064 import height
        for k,hits in marked.items():
            x=k/8
            u=540+(x-.25)*540/.456
            v=540-height(x,0,s['seconds'])*math.cos(math.radians(41))*540/.456
            rgb=a[int(v),int(u)]
            assert rgb[0]>213 and rgb[1]>155 and rgb[2]<115,(j,k,rgb)
            if a[int(v),int(u+22),2]<80:hits.append(j)
    assert max(marked[1])<min(marked[3]) and max(marked[3])<min(marked[5])
    shade=[]
    for i in [23,24]:
        a=frame(last(i))
        shade.append([int(a[540,u,1]) for u in (194,886)])
    assert shade==[[213,50],[50,213]]
    a=frame(last(59))
    assert a[752,371].tolist()==tri and a[752,372].tolist()!=tri
    assert a[892,573].tolist()==warm and a[892,574].tolist()==tri
    assert a[892,810].tolist()==tri and a[892,846].tolist()!=tri
    assert a[820,540].tolist()==diamond
    assert all(a[820,x].tolist()==[164,200,216] for x in [120,960])
    # The last white bead sits over the end of the second strip.
    x=np.where(np.min(a[891,780:900],axis=1)>250)[0]+780
    assert abs(float(x.mean())+.5-825.6)<.65
    trianglePixels=[]
    for j,s in enumerate(rows):
        if s['id'] not in (67,68):continue
        a=frame(j)
        x=747-510*s['t'] if s['id']==67 else 235+512*s['t']
        area=a[482:583,round(x)-45:round(x)+46]
        count=int(np.all(area==tri,axis=2).sum())
        assert count>1550,(j,count)
        trianglePixels.append(count)
    assert len(trianglePixels)==18
    assert frame(last(70))[751,92].tolist()==tri
    assert frame(last(71))[891,92].tolist()==warm
    return dict(left=[58,59,59,60,61],right=[58,59,60,61,62],sameResults=[8,13,33,36,44,48],
                highlighted={str(k):v for k,v in marked.items()},green=shade,barEndPx=[372,825.6],deadlinePx=[120,540,960],
                triangleCoverage=trianglePixels)


def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(64)
    draft=P/'drafts/064-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/064-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/OhJL_GBl0hM/evidence.json')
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
        assert seq==[round((a+i/60)*1000) for i in range(len(seq))]
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1770
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=['접촉 전후를 늘려 비교했다. 58과 59에서 좌우는 동일했다. 왼쪽은 59가 한 번 더 보였고 오른쪽은 60으로 넘어갔다.', '같은 잎과 물결이 그려졌다. 중간 기호만 위는 세모, 아래는 마름모다. 명령 모양은 설명용이다.', '가까운 정점부터 물결이 닿았다. 테두리가 124, 126, 128번 표본 순으로 밝아졌다. 수면을 확대한 뒤에는 가장자리에 잘리는 잎을 제외했다.', '0.5초의 같은 수면에 조명만 옮겼다. 왼쪽과 오른쪽의 녹색 값이 213, 50에서 50, 213으로 바뀌었다.', '두 중앙 처리 장치에 같은 세모를 통과시켰다. 서로 다른 명령을 쓰는 그래픽 카드에서는 아래쪽만 마름모로 바뀌었다.', '같은 육각형을 두 줄에 보냈다. 두 드라이버 뒤에는 세모와 마름모가 나오지만 두 수련 그림은 픽셀 단위로 일치했다.', '위쪽 기기에는 처음부터 세모가 들어 있고 아래쪽에는 맞는 마름모를 미리 받은 경우만 보였다. 두 곳에서 같은 꽃이 그려졌다.', '0에서 10밀리초까지의 민트색 막대는 첫 표시선 앞에 있다. 준비 18밀리초 다음에 10밀리초를 붙이자 28밀리초로 첫 선만 넘었다. 설명용 가정이다.', '왼쪽에 보관한 세모와 같은 모양을 요청한다. 위쪽의 짧은 막대를 강조했다. 수면에 가리던 세모를 앞으로 옮기고 18장 모두에서 윤곽을 확인했다.', '처음에는 저장과 요청이 같은 세모다. 요청만 마름모로 바꾸자 표시가 아래쪽의 긴 막대로 옮겨갔다. 실제 드라이버나 캐시는 건드리지 않았다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogShade064.Run · 1080×1080 · sampled teaching poses',settings='동일 물방울과 두 표시 시점, 수면 변위와 조명, 공통 입력과 두 기기, 준비와 그리기 시간, 캐시 일치')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(64,p,inventory())==info['checks']
    guide=root/'shade-guide-fba1a589218c760213946222/frames.json'
    assert sha(guide)=='5fb735b696936928d093288022e42bfe54b51940ddfdd140f00b5b201158800e'
    aux=read(guide)
    assert aux['driver']==sha(P/'grid064.py') and aux['inputs']==cap['sha256']
    assert aux['selected']==len(set(aux['sample']))==498
    assert all(sha(guide.parent/k)==pin for k,pin in aux['sheetHashes'].items())
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/064.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(64)
    plate=root/(tested+'.jpg')
    prev=root/'shade064-68478c889e62d969.json'
    first=root/'shade064-6b4b8d507957fac4.json'
    assert sha(prev)=='3f3f0bbe2f503535f9b7c5f589a123e0c0abb372f6e029775a09db82759c69af'
    assert sha(first)=='529db512d226a318156d11e3f276a7967bd5bc3be71ddd592fb58c4b35dd7ac2'
    original=read(first)
    stage=read(prev)
    revised=read(root/(tested+'.json'))
    assert original['geometry']==stage['geometry']==revised['geometry']
    assert stage['trace']==revised['trace']
    def changes(a,b):
        return [i for i,f in enumerate(b['frames']) if b['frames'][f]!=a['frames'][f]]
    changed=changes(original,stage)
    depth=changes(stage,revised)
    assert len(changed)==218 and depth==list(range(443,475))
    assert metrics['green']==[[213,50],[50,213]]
    rec=dict(n=64,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot064.py'),observations=observations,pixelChecks=metrics,
       samples={f'{j:05}.png':title for j,title in [(11,'접촉 전'),(13,'한 번 더 표시'),(15,'첫 물결'),(53,'명령과 결과'),(124,'정점'),(158,'왼쪽 빛'),(171,'오른쪽 빛'),(222,'같은 명령'),(245,'다른 명령'),(309,'중간 형태'),(345,'미리 준비'),(410,'두 시간 비교'),(465,'저장 결과 사용'),(497,'맞지 않는 결과')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='물결을 그릴 명령과 준비하는 시간')],
       observation='처음에는 물방울이 글자에 걸리고 기기별 결과 그림에 물결이 보이지 않았다. 낙하를 낮게 시작하고 두 화면에 같은 파문을 더했다. 두 번째에는 수면에 가린 세모를 발견해 표시 깊이를 보정했다. 전체 표본을 축소 대조하고 접촉, 표시선과 명령 모양을 원본 픽셀로 재확인했다.',
       previous=dict(first=first.name,firstSha=sha(first),capture=prev.name,sha256=sha(prev),changed=changed,depth=depth),
       guide=dict(file=guide.relative_to(root).as_posix(),sha256=sha(guide),samples=aux['selected']),
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/064.json',rec);print(h)
if __name__=='__main__':lock()
