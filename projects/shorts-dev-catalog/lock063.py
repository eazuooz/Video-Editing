import pilot063 as driver
from pilot063 import *
import narrate
import numpy as np
import score063

tested='curve063-ed58e1ee145adc59'
pre='85b809bc17976d3774b4b9ba9e369fcf5c89a8a9ee27dc2f49b78a2c38515ca6'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='b1fd7a6db16effa7efb05b7e44df341d92a91146209d4936145bafbaf50f69fa'
    assert cfg['model']==sha(P/'bezier063.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogCurve063.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot063.py') and sha(P/'score063.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==551 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    from score063 import pose
    from math import comb
    folder=W/tested
    geo=(folder/'geometry.txt').read_text('utf8').strip()
    assert geo.split(',')[:4]==['7949','6526','4','183']
    rows=pilot_rows()
    ends={};checks=0;positions=0
    def check(rgb,x,y,col):
        nonlocal checks
        a,b,c=map(int,rgb[round(y),round(x),:3])
        accepts=dict(red=a>210 and b<150 and c<150,blue=a<150 and b>130 and c>210,
                     gold=a>207 and b>156 and c<145,white=min(a,b,c)>205,
                     glyph=(a,b,c)==(55,129,202),ink=a<44 and b<80 and c<100)
        assert accepts[col],(j,i,x,y,col,a,b,c)
        checks+=1
    for j,s in enumerate(rows):
        i=s['id'];t=s['f']
        ctrl=np.array(s['controls']).reshape(-1,2)
        n=len(ctrl)-1
        weighted=sum(pt*comb(n,k)*(1-t)**(n-k)*t**k for k,pt in enumerate(ctrl))
        assert np.max(np.abs(weighted-[s['x'],s['y']]))<1e-8
        if i in (5,6,7,8,29,36,41,42,44,52,64) or i>=72 or 37<=i<=38 or 53<=i<=54:
            with Image.open(folder/f'{j:05}.png') as im:rgb=np.asarray(im)
            if i<=8:check(rgb,632,536,'gold')
            elif i==64:
                check(rgb,540,540,'ink')
                if s['t']==1:check(rgb,780,540,'glyph')
            elif i>=72:
                for y,pos in zip((785,936),(s['linear'],s['curved'])):
                    check(rgb,157+49*pos,y,'white')
                    positions+=1
            elif i<60:
                check(rgb,180+90*s['x'],903-76*s['y'],'red')
                if i==29:
                    check(rgb,540,295,'gold');check(rgb,360,599,'blue');check(rgb,720,594,'blue')
        ends[i]=s
    assert [ends[29][k]for k in ('x','y')]==[4,4] and [ends[36][k]for k in ('x','y')]==[2,3]
    assert ends[41]['y']==5 and ends[45]['y']==0 and ends[60]['heading']<ends[58]['heading']
    assert (ends[74]['linear'],ends[74]['curved'])==(4,2.5)
    assert ends[77]['linear']==ends[77]['curved']==16
    return dict(projectedPixels=checks,carPositions=positions,bernsteinSamples=len(rows),geometry=geo,
                half=[4,4],quarter=[2,3],pulledMidpointY=5,quarterRace=[4,2.5],end=[16,16])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(63)
    draft=P/'drafts/063-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/063-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/stMu49nKLwY/evidence.json')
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
    assert len(occupied)==2040
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=['차를 가까이 잡고 지붕과 앞유리가 맞닿는 지점을 원으로 짚었다. 두 직선이 만나는 지점에서 방향이 꺾인다.', '슬라이더 모양을 먼저 그리고 양 끝만 남겼다. 절반에서 한 번 멈춘 뒤 처음부터 끝까지 직선을 그었다.', '가운데 점을 올려 두 선분을 만들었다. 빨간 구슬이 그 점을 직접 통과할 때 방향이 꺾인다.', '두 선분의 중간에 놓인 파란 점 둘을 이은 뒤 다시 가운데에 빨간 점을 놓았다. 왼쪽 눈금은 여덟 칸, 오른쪽은 네 칸이다.', '비율을 4분의 1로 바꾸면 빨간 점은 가로 두 칸, 세로 세 칸에 온다. 처음부터 끝까지 움직인 뒤 보조선을 걷었다.', '꼭대기를 열 칸까지 올리면 곡선 가운데는 다섯 칸이다. 세 점을 일렬로 놓자 곧아졌다.', '파란 점 셋을 이은 선 위에 민트색 점 둘이 생긴다. 마지막 한 점이 그린 곡선은 도중에 휘는 방향이 바뀐다.', '흰 점 둘은 고정해 두고 왼쪽 손잡이만 옮겼다. 노란 선이 기울자 곡선이 출발하는 방향이 바뀌었다. 차체에 다시 겹쳐서 비교했다.', '바깥과 안쪽 곡선을 따로 그리고 그 사이만 채웠다. 물방울의 오른쪽 손잡이를 끌면 오른쪽 곡선만 볼록해진다.', '시간의 4분의 1에서 흰 표식이 파랑 네 칸, 빨강 두 칸 반에 온다. 두 차의 앞끝이 같은 시각에 열여섯 번째 칸에 도착했다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogCurve063.Run · 1080×1080 · sampled teaching poses',settings='차체 윤곽, 선분을 잇는 점, 두 단계와 세 단계의 보간, 글자와 펜, 같은 길에서 다른 속도')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(63,p,inventory())==info['checks']
    guide=root/'curve-guide-b1fd7a6d2e71d9f8a7bc5500/frames.json'
    assert sha(guide)=='e6118cba572e306544269216d1033c9d6af1df9528bf1ad1b0c6e84529b1c4c8'
    aux=read(guide)
    assert aux['driver']==sha(P/'grid063.py') and aux['inputs']==cap['sha256']
    assert aux['selected']==len(set(aux['sample']))==551
    assert all(sha(guide.parent/k)==pin for k,pin in aux['sheetHashes'].items())
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/063.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(63)
    plate=root/(tested+'.jpg')
    prev=root/'curve063-0e33f8a369a3968e.json'
    assert sha(prev)=='8593cf25bbcd8f3732f9d3fadc08adfe148a62ea904923469f3cc0f3ae405654'
    original=read(prev)
    revised=read(root/(tested+'.json'))
    assert original['trace']==revised['trace'] and original['geometry']==revised['geometry']
    changed=[i for i,f in enumerate(revised['frames']) if revised['frames'][f]!=original['frames'][f]]
    assert len(changed)==78 and {s['id'] for j,s in enumerate(pilot_rows()) if j in changed}=={4,5,6,7,8,22,23,24,50,61}
    assert metrics['projectedPixels']==243 and metrics['carPositions']==84
    rec=dict(n=63,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot063.py'),observations=observations,pixelChecks=metrics,
       samples={f'{j:05}.png':title for j,title in [(35,'지붕 모서리'),(90,'직선의 절반'),(141,'직접 통과'),(204,'높이 대조'),(249,'4분의 1'),(281,'이차 곡선'),(290,'조절점'),(322,'직선'),(363,'세 단계'),(390,'삼차 곡선'),(404,'기울기'),(422,'지붕 곡선'),(449,'글자 획'),(476,'펜 손잡이'),(527,'4칸과 2.5칸'),(550,'동시 도착')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='차체 설계에서 곡선과 이동 속도까지')],
       observation='첫 시험에서 지붕 표시가 위에 떠서 차체와 맞췄다. 꺾이는 선을 남겨 두고 파란 구슬이 선 끝에서 움직이도록 고쳤다. 78장이 달라졌다. 표식과 함께 축소한 551장과 주요 장면을 확인했다.',
       previous=dict(capture=prev.name,sha256=sha(prev),changed=changed),
       guide=dict(file=guide.relative_to(root).as_posix(),sha256=sha(guide),samples=aux['selected']),
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/063.json',rec);print(h)
if __name__=='__main__':lock()
