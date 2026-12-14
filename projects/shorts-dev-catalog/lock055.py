import pilot055 as driver
from pilot055 import *
import narrate
import numpy as np

tested='chest055-0213f10633e29a6d'
pre='5ae33f25fbb7b01d926ba3435573784cdde0b4c665091bd7732471c706ffd36d'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='a0af2dd3a96af34297a91571586f2be6071b9b031ddfcacff07bf13f1f1f5086'
    assert cfg['model']==sha(P/'easing055.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogChest055.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot055.py') and sha(P/'score055.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==319 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    from easing055 import readings
    folder=W/tested
    assert 'Treasure_Chest.fbx' in (folder/'geometry.txt').read_text('utf8')
    trace=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    rows=pilot_rows()
    def sample(index,key):
        rec=trace[index]
        x,y=(float(rec[dim+str(key)]) for dim in 'xy')
        with Image.open(folder/f'{index:05}.png') as frame:
            rgb=frame.getpixel((round(x),round(y)))[:3]
        assert max(rgb)>185 and max(rgb)-min(rgb)>43
        return [x,y,list(rgb)]
    # Use the observed cursor heights to measure progress independently of the formulas.
    checks={0:0.,4:15.625,16:100.,66:50.,92:75.,97:84.375,110:15.625,124:100.,
            162:10.3515625,167:10.3515625,182:100.,187:75.,196:93.75,215:98.4375,
            222:100.,225:75.,274:50.,313:100.,318:6.8903869}
    percents={}
    for k,expect in checks.items():
        x,y,rgb=sample(k,2)
        got=(840-y)*100/245
        assert abs(got-expect)<.001,(k,got,expect)
        percents[str(k)]=round(got,5)
    assert abs(sample(0,1)[1]-sample(0,0)[1])<.01
    assert sample(4,1)[1]-sample(4,0)[1]>18
    assert abs(sample(16,1)[1]-sample(16,0)[1])<.01
    # Find a full height, the three rebounds, and the two instants shared with the lid.
    heights=[]
    for k,expect in ((182,0),(187,.25),(196,.0625),(215,.015625)):
        ratio=(504-sample(k,0)[1])/288
        assert abs(ratio-expect)<.00001
        heights.append(round(ratio,7))
    assert abs(sample(222,1)[1]-495)<.01
    assert sample(225,0)[1]>sample(222,0)[1] and sample(225,1)[1]<sample(222,1)[1]
    assert len(rows)==len(trace)==319
    return dict(graphPercent=percents,ballFraction=heights,
                reference=readings(),samples={str(k):[sample(k,j) for j in (0,1)] for k in (0,4,16,162,222,225,318)},
                poses=len(rows),resolution=[1080,1080])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(55)
    draft=P/'drafts/055-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/055-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/Y3sQkyUiG-Q/evidence.json')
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
        assert len(seq)==len(set(seq))==v['frames']==round((z-a)*60)
        same=[[i,i-1,seq[i]]for i in range(1,len(seq)) if pixels[i]==pixels[i-1]]
        known=[[110,109,3868160],[212,211,3894272],[277,276,3910912]] if k=='G5' else []
        assert same==known==read(P/'trials/055-menu-scenes.json')['sameNeighborFramesInSource'][k]
        assert len(set(pixels))==len(seq)-len(known)
        assert seq[0]==round(a*15360)
        assert all(y-x==256 for x,y in zip(seq,seq[1:]))
        assert all(pts==seq[0]+j*256 for j,pts in enumerate(seq))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==2070
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    p['lines'][20].update(ko='오른쪽 틀을 보세요.',en='Look at the panel on the right.')
    p['lines'][21].update(ko='안쪽만 움직이죠?',en='See how only the items inside move?')
    p['lines'][24].update(ko='속도가 바뀌는 빠르기를 가속도라고 해요.',en='Acceleration tells us how fast velocity changes.')
    p['lines'][27].update(ko='첫 칸에서 십육 퍼센트쯤 열리던 게 십 퍼센트로 줄어요.',en='After the first quarter, the opening drops from about 16 percent to 10.')
    p['lines'][40].update(ko='흰 테가 사라지고 어두운 테가 보이죠?',en='The white frames disappear, then dark frames appear.')
    p['lines'][49].update(ko='첫 칸에서 두 곡선은 아직 조금 어긋나요.',en='A small gap remains at the first quarter.')
    observations=['같은 상자 두 개에서 왼쪽은 일정한 속도로 열린다. 시간의 첫 사분점에서 오른쪽은 덜 열리고 마지막 사분점에서는 더 열리지만 끝은 같다.', '네 칸마다 상자와 그래프를 붙였다. 가운데 시점에서 주황색 반동은 움직임이 다르고 나머지 세 상자는 모두 절반 열려 있다.', '주황 점이 뚜껑에 붙어 있다. 시간의 절반에 45도까지 열리고 나머지 반이 지나면서 90도가 된다. 아래 궤적은 직선이다.', '시작과 끝에 노란 가로선이 닿는다. 처음 한 칸에서 16퍼센트, 세 칸째는 84퍼센트까지 열린다.', '첫 칸에서 왼쪽 뚜껑이 조금 더 열렸다. 오른쪽의 하늘색 곡선이 초록색보다 낮고 두 값은 반올림해서 16과 10이다.', '위쪽 공이 바닥에 닿을 때 아래 빨간 점은 맨 위로 간다. 처음 튀어 오르는 높이는 4분의 1이고 다음은 처음의 16분의 1이다.', '오른쪽 공과 왼쪽 뚜껑이 함께 움직인다. 착지와 동시에 다 열리고 공이 처음 다시 올라가면 75퍼센트로 닫힌다.', '시간 절반 지점에 두 뚜껑이 같은 위치다. 보라색 곡선에 그린 흰 접선이 노란 직선보다 가파르다.', '청록 두 점의 위치가 바뀌면 곡선이 보라색에 가까워진다. 첫 칸 값을 6에서 7퍼센트까지 같은 눈금으로 확대하니 6.25와 6.89로 구분된다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogChest055.Run · 1080×1080 · sampled teaching poses',settings='정사영 · 회전각 0~90도 · 가로 시간과 세로 진행률 · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(55,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/055.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(55)
    plate=root/(tested+'.jpg')
    assert sha(root/'pilot-guide-7dd4639a0113e24d.jpg')=='0ff722ad35f0d60c06b4c9180b479f092d1ae01fa69804e720a43c477740d6b6'
    rec=dict(n=55,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot055.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(0,'두 상자 시작'),(4,'같은 시각의 뚜껑 각도'),(16,'두 상자 끝'),(55,'네 가지 움직임'),(66,'중간 각도'),(92,'등속 마지막 칸'),(97,'끝이 느린 마지막 칸'),(110,'첫 칸'),(162,'3차와 5차'),(182,'첫 착지'),(187,'첫 반동'),(196,'두 번째 반동'),(215,'세 번째 반동'),(222,'착지와 열림'),(225,'반동과 닫힘'),(274,'중앙 속도'),(313,'제어점 이동'),(318,'사분점의 차이')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='보상 상자의 각도와 공의 반동을 비교한 시험 촬영')],
       observation='Unity 상자 319장, 아홉 시연의 뚜껑과 공, 조절점과 그래프의 위치를 확인했다. 90개 표본에 설명과 눈금을 합쳐 비교했다. 심즈 4의 화면 너비와 실험의 회전각을 구분한다.',guide=dict(file="pilot-guide-7dd4639a0113e24d.jpg",sha256="0ff722ad35f0d60c06b4c9180b479f092d1ae01fa69804e720a43c477740d6b6",samples=90),
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/055.json',rec);print(h)
if __name__=='__main__':lock()
