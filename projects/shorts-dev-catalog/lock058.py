import pilot058 as driver
from pilot058 import *
import narrate
import numpy as np
import score058

tested='signals058-09aab5c0e6fe2865'
pre='cbc9a00288d5c121ff725f15d24cadcbb6f5d6b48547d0828e615d5d969932d6'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='8cd7363a8cb146fb83a2a10d52df2ed8445ffe777ae0030822e931e9e86a8c5c'
    assert cfg['model']==sha(P/'signals058.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogSignals058.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot058.py') and sha(P/'score058.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==503 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def lamp_points(s):
    i,v=s['id'],s['view']
    if i in (37,38):
        yield 620,271,int(i==38)
    if 35<=i<=52:
        for j,light in enumerate(s['lamps'][:10 if v==6 else 5]):
            yield 540+(j%5-2)*152,450+j//5*357 if v==6 else 606,light
    if v>=8:
        for j,light in enumerate(s['lamps']):
            if i==55 and j!=2:continue
            yield 540+(j%5-2)*137,550+(j//5-2)*120,light

def measure():
    folder=W/tested
    old='signals058-a172eda4c86195aa'
    prev=read(root/(old+'.json'))
    assert sha(root/(old+'.json'))=='68999dae99e94a4047772adf2fc28ced7895650126d63386faf8a5ac49de3400'
    stats=(folder/'geometry.txt').read_text('utf8').strip()
    assert stats.startswith('7949,6526,4,')
    track=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    changes=[];count=0;colors={};cars=0;ends={}
    for j,(s,row) in enumerate(zip(pilot_rows(),track,strict=True)):
        file=f'{j:05}.png'
        assert sha(W/old/file)==prev['frames'][file]
        if sha(folder/file)!=prev['frames'][file]:changes.append(j)
        with Image.open(folder/file) as im:
            if s['id']<=34:
                p=s['travel'];k=min(4,int(p));a=s['pathA']
                lane=a[k]+(p-k)*(a[k+1]-a[k])
                x=(298+(lane+1.5)*107) if s['view']==3 else (540+(lane+1.5)*137)
                assert abs(float(row['x'])-x)<.001
                cars+=1
            for x,y,val in lamp_points(s):
                pix=im.getpixel((x,y+14))
                tag=1 if pix[0]>225 and pix[1]>185 else 0 if pix[1]>100 and pix[2]>130 else -1
                assert tag==val,(j,x,y,val,pix)
                colors[str(val)]=list(pix)
                count+=1
            if s['id'] in (59,63):
                ends[s['id']]=[k for k,w in enumerate(s['lamps'])if w==1]
    assert changes==list(range(48,53))
    assert ends[59]==ends[63]==[2,8,10,11,12,13,14,18,22]
    return dict(samples=len(track),drive=cars,points=count,colors=colors,changed=changes,arrow=ends[59],geometry=stats)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(58)
    draft=P/'drafts/058-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/058-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/g8ijyQu_6ao/evidence.json')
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
        assert 0<=seq[0]-round(a*1000)<17 and 0<round(z*1000)-seq[-1]<=17
        assert all(y-x in (16,17) for x,y in zip(seq,seq[1:]))
        assert all(abs((pts-seq[0])*60-j*1000)<500 for j,pts in enumerate(seq))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==2118
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=[
        '초록 칸에서 위로 한 줄씩 움직인 빨간 차의 아래에 누른 방향이 차례로 쌓인다. 두 번 왼쪽, 오른쪽 한 번, 왼쪽 두 번이다.',
        '도착 칸과 출발 칸만 남겼다. 다섯 칸의 기록을 공개하고 순서대로 밟자 처음보다 왼쪽으로 세 칸 옮겨진다.',
        '같은 크기 두 판에서 둘째 박자에 왼쪽 두 칸과 원래 열로 갈라졌다가 세 번째에 같은 열로 돌아온다. 두 길이 달라도 도착 칸이 같다.',
        '위에서 노란 테두리가 읽기에서 이동으로 넘어갈 때 아래 첫 칸의 왼쪽 화살표를 따라 차가 출발한다.',
        '같은 출발점과 길로 달린 뒤 전구로 바꾼다. 따로 빼낸 시험 전구가 왼쪽에서는 어둡고 오른쪽에서는 켜진다.',
        '아래 줄의 두 기호가 바뀌자 켜진 위치가 셋째에서 둘째로 옮겨간다. 양쪽 모두 빈 자리와 꺼진 불이 다르게 보인다.',
        '다음 동작은 위쪽 두 칸에서 노랑으로, 입력을 읽는 위치는 아래 다섯 칸에서 파랑으로 보인다. 준비한 규칙과 역사적 시연을 구별한다.',
        '한 전구에서 다섯 줄로 넓히고 왼쪽 위부터 한 칸씩 읽었다. 25박자가 지나면 켜진 아홉 개가 오른쪽 화살표를 이룬다.',
        '세로 다섯 칸이 한꺼번에 채워져 다섯 박자에 끝난다. 앞서 한 개씩 켠 전구와 아홉 곳의 위치가 같다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogSignals058.Run · 1080×1080 · sampled teaching poses',settings='정사영 · 독립된 네 바퀴 · 다섯 번의 이동 · 전구 5×5')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(58,p,inventory())==info['checks']
    guide=root/'signals-guide-d172e768dc310188/frames.json'
    assert sha(guide)=='488799c5e80e234f1be547f0d71c5183d6de0e8827320a5e1d89193c27dae8f6'
    aux=read(guide)
    assert aux['driver']==sha(P/'grid058.py') and aux['inputs']==cap['sha256']
    assert aux['selected']==len(set(aux['sample']))==156
    assert all(sha(guide.parent/k)==pin for k,pin in aux['sheetHashes'].items())
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/058.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(58)
    plate=root/(tested+'.jpg')
    prev=root/'signals058-a172eda4c86195aa.json'
    oldguide=root/'signals-guide-8f492fbfe3202a7f/frames.json'
    rec=dict(n=58,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot058.py'),observations=observations,pixelChecks=metrics,
       samples={f'{j:05}.png':title for j,title in [(0,'출발'),(47,'다섯 방향'),(48,'순서를 가린 질문'),(104,'재주행'),(131,'두 번째 박자'),(148,'세 번째 박자'),(169,'같은 도착'),(200,'왼쪽 입력'),(221,'차 이동'),(267,'왼쪽 규칙'),(272,'오른쪽 규칙'),(328,'두 전구 위치'),(374,'명령과 기록'),(379,'전구 한 개'),(447,'25박자'),(497,'5박자')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='입력 순서와 이동, 전구, 다섯 줄 동시 읽기')],
       observation='첫 시험에서 입력 순서를 묻는 장면에 답이 보였다. 해당 대사에서만 경로와 입력을 숨겼다. 503장 중 그 장면의 다섯 장만 달라졌다. 안내 156장을 검토하고 수정한 줄을 다시 대조했다.',
       previous=dict(capture=prev.name,sha256=sha(prev),guide=oldguide.relative_to(root).as_posix(),guideSha=sha(oldguide)),
       guide=dict(file=guide.relative_to(root).as_posix(),sha256=sha(guide),samples=aux['selected']),
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/058.json',rec);print(h)
if __name__=='__main__':lock()
