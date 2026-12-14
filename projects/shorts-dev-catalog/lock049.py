import pilot049 as driver
from pilot049 import *
import narrate
import numpy as np

tested='sight049-c5bba2187c678a86'
pre='b0097445151b5b33ec2b86846335b302da7ffadd5c96c8da19fc3ab188e88118'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='12f65aa32716280304da82fda6e7201a30e9d6c8712ef8ceab78b97b0a4a921a'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogSight049.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot049.py') and sha(P/'score049.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==148 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    import score049
    folder=W/tested
    rows=pilot_rows()
    assert len(rows)==148
    previous=root/'sight049-07de8ba7577d0e4b.json'
    assert sha(previous)=='929f4d7ca3eb0454d815563ccc9ac650a5f877de5cdac44bb7c58184642add6c'
    assert sha(previous.with_suffix('.jpg'))==read(previous)['sheet']
    def mask(k):
        with Image.open(folder/f'{k:05}.png') as img:
            red,green,blue=np.asarray(img,dtype=np.int16).transpose(2,0,1)
        return ((red>165)&(green<120)&(blue<120),
                (blue>175)&(blue-red>90)&(green>80),
                (green>155)&(blue>120)&(red<135))
    def counts(k):
        return [int(m.sum())for m in mask(k)]
    first,last=counts(0),counts(143)
    assert first[0]==last[1]==0 and first[1]>500 and last[0]>500
    yy,xx=np.nonzero(mask(25)[2])
    ring=[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]
    assert 100<ring[1]<ring[3]<900 and ring[2]-ring[0]>590
    assert rows[37]['rays']==8 and rows[38]['rays']==2
    assert [rows[k]['clock'] for k in (46,47,50,51,57,58)]==[59,60,30,0,59,60]
    assert counts(47)[2]>counts(51)[2]+1000
    h=[]
    for k in [84,96]:
        heights=mask(k)[2][560:860].sum(axis=0)
        # Read the middle and far left bars, avoiding the narrow gaps between them.
        h.append([int(heights[235:254].max()),int(heights[532:549].max())])
    assert .67<h[0][0]/h[0][1]<.75 and h[1][0]==h[1][1]>110
    assert rows[104]['valid'] and not rows[116]['valid']
    assert rows[117]['visibleCount']==1 and rows[129]['visibleCount']==0 and rows[142]['visibleCount']==1
    return dict(before=sha(previous),fieldBounds=ring,blueFirstAndRedLast=[first,last],
                timerLitAndBlocked=[counts(47)[2],counts(51)[2]],wallHeights=h,
                hiddenInterval=[k for k in range(97) if not score049.pose(46,k)['visibleCount']])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(49)
    draft=P/'drafts/049-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/049-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/049-sight-study.json')['source']
    selection={}
    occupied=set()
    exclude=read(P/'trials/049-sight-study.json')['exclude033']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        assert all(a>=y or z<=x for x,y in exclude)
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            assert sha(win.parent/coords['detail'])==coords['detailSha']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*1000)<=pts<round(z*1000)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        assert len(seq)==len(set(pixels))==v['frames']==round((z-a)*60)
        assert seq[0]==round(a*1000)
        assert all(y-x in (16,17) for x,y in zip(seq,seq[1:]))
        assert all(abs((pts-seq[0])*60-j*1000)<=40 for j,pts in enumerate(seq))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==771
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=[
      '첫 시점에서 파란 점만 보인다. 탑뷰로 전환하면 기둥 바로 뒤 빨간 점도 보인다.',
      '빨간 선은 기둥 앞면에 멈추고 파란 선은 그 왼쪽을 지나간다.',
      '잘렸던 거리 원을 모두 담았다. 여덟 점 중 거리로 다섯, 각도로 둘이 남고 두 선을 그려도 파란 점만 보인다. 원 둘레 가까이 있는 오른쪽 흰 점은 중심이 바깥이다.',
      '고리가 반쯤 찼을 때 판을 넣으면 꺼진다. 다시 보인 뒤 60틱에 민트색으로 켜진다.',
      '왼쪽 짧은 선과 오른쪽 긴 선의 순서가 아래 화면의 긴 노란 막대와 짧은 민트색 막대에 대응한다.',
      '양옆이 낮은 막대들이 정면 거리로 보정한 뒤 한 줄로 맞는다.',
      '한 면에서는 세 점이 일정하게 올라간다. 높은 꼭짓점과 양끝을 잇는 붉은 선 사이에 틈이 생긴다.',
      '시점을 오른쪽으로 옮기면 한동안 두 점이 다 가려지고 나중에 빨간 점만 남는다. 처음과 끝의 눈높이 화면도 확인했다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogSight049.Run · 1080×1080 · sampled teaching poses',settings='눈높이 90도와 내려다본 시점 · 화면 열 33개와 천장 단면 · 단위 m · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(49,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/049.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(49)
    plate=root/(tested+'.jpg')
    rec=dict(n=49,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot049.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(0,'파란 점'),(13,'기둥 옆'),(25,'거리 원'),(37,'여덟 선'),(38,'두 선'),(47,'점등'),(51,'가림'),(81,'깊이'),(84,'선 길이'),(96,'정면 거리'),(104,'한 면'),(116,'모서리'),(129,'둘 다 가림'),(143,'빨간 점')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='시점과 교점 비교')],
       observation='시연 여덟 개에서 시험 촬영 148장을 확인했다. 원의 경계와 시간 초기화, 벽 양끝이 휘는 반례를 대조했다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/049.json',rec);print(h)
if __name__=='__main__':lock()
