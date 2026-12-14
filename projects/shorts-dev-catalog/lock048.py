import pilot048 as driver
from pilot048 import *
import narrate
import numpy as np

tested='step048-45c105ddfc453fc3'
pre='61c1838ff35810c502f68780fceb26bd381066a97d62a54bc66e47bbb1238c7e'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='59f65094e90601e3579321beaf828665d7c357f2c48870543df7fa95da604677'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogStep048.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot048.py') and sha(P/'score048.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==171 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    import score048
    folder=W/tested
    rows=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    assert len(rows)==171 and len(pilot_rows())==len(rows)
    assert sorted({int(r['view']) for r in rows})==list(range(1,9))
    before=root/'step048-2ce983defebb9886.json'
    assert sha(before)=='17cd3b665b403a03ffa1bf5e914b1bfa7193ef64cd6235cd35d683b23ac00905'
    assert sha(before.with_suffix('.jpg'))==read(before)['sheet']
    def val(index,key='gap'):
        return float(rows[index][key])
    assert val(2)>.40 and abs(val(4))<.003
    assert abs(val(10))<.003 and val(16)>.16 and val(21)<-.15
    assert val(49)>.15 and val(62)==0
    assert .111<val(92)<.112 and val(101)==val(101,'back')==0
    assert val(110)<-.04 and val(110,'back')>.03 and val(115)==val(115,'back')==0
    assert val(131)==0 and val(131,'back')>.079
    assert val(134,'back')==0 and val(134)>.04
    assert set(range(2,13))=={int(r['passes'])for r in rows if r['id']=='44'}
    assert val(159)<.001 and val(159,'back')==0
    assert val(16)==val(160) and abs(val(165))<.003 and abs(val(170))<.003
    assert sha(folder/'00016.png')==sha(folder/'00160.png')
    geometry=(folder/'geometry.txt').read_text('utf8').split()
    assert 'Walk_A' in geometry and '2534' in geometry
    return dict(samples=len(rows),earlierCapture=sha(before),model=sha(P/'contact048.py'),
      changes='처음에는 신발 끝이 다음 단에 걸리고 뒷발이 틈을 가렸다. 실제 신발 폭에 맞춰 디딤판을 넓히고 옆에서 보며 계단과 배경을 분리했다. 보폭과 앞발의 궤적도 함께 맞췄다.',
      units='m', firstFootGap=val(16),frontThrough=val(21),revisitedGap=val(160),corrected=val(165),
      plantedTolerance=.003,minimumBindingNote='공용 메시 밑창 최저점, 발목 중심과 발끝 표본으로 측정한다. 골반과 무릎 비교 치수는 별도 두 마디 모형의 값이다.',
      shortOfTarget=val(92),pelvisDescent=1.06-score048.PLANTED,
      slope=[val(110),val(110,'back'),val(115),val(115,'back')],
      shoulderAfterPull=val(131,'back'),handAfterReturn=val(134),handAfterSix=val(159))

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(48)
    draft=P/'drafts/048-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/048-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/048-contact-study.json')['source']
    selection={}
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        coords=study['shots'][v['survey']]
        assert sha(win.parent/coords['review'])==coords['sheet']
        pts=coords['pts']
        assert a==pts[0]/1000 and round((z-a)*60)==len(pts)
        assert len(pts)==len(set(coords['pixels']))==v['frames']
        assert pts==[pts[0]+round(j*1000/60) for j in range(len(pts))]
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=[dict(window=v['survey'],viewport=coords['viewport'],pts=pts)],observation=v['observation'],
            localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=[
      '공용 캐릭터가 한 걸음을 딛는다. 앞발이 가려지지 않는 옆면에서 단을 내리면 밑창과 단 사이에 틈이 생기고 올리면 신발이 묻힌다.',
      '경사를 따라 움직이던 캡슐을 인물과 포개고 선을 내리면 두 발의 교점은 다른 높이에 생긴다.',
      '발목이 노란 원을 지나친 뒤 원 위치에 맞추도록 무릎이 접힌다.',
      '두 교점에서 카메라가 돌아가고, 두 구가 만나는 금색 원 위에서 움직인 무릎이 앞을 향한다.',
      '파란 다리를 펴도 11cm 남짓 모자라다. 골반을 내리면 아랫발이 닿으며 민트색 다리가 더 굽는다.',
      '경사에서 수평으로 놓인 신발의 뒤꿈치가 뜬다. 밑창 각도를 바꾼 다음 지지하는 발은 잡아 두고 반대 발을 들어 올린다.',
      '난간에 손을 붙이자 어깨가 옮겨진다. 어깨를 다시 붙이며 반복해 여섯 왕복 뒤 목표와 오차 1mm 미만이다.',
      '처음과 픽셀이 같은 틈에서 보정을 켜자 빨간 표시가 짧아지고 밑창이 낮은 단에 닿는다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogStep048.Run · 1080×1080 · sampled teaching poses',settings='직교 시점과 신발 확대 · 3차원 회전 · 단위 m · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(48,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/048.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(48)
    plate=root/(tested+'.jpg')
    rec=dict(n=48,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot048.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(10,'착지'),(16,'뜬 발'),(21,'파인 발'),(41,'표면 교점'),(62,'역운동학'),(71,'평면'),(79,'입체'),(92,'아래 단'),(101,'골반 조정'),(115,'경사'),(119,'걸음'),(131,'손 고정'),(159,'여섯 왕복'),(165,'같은 단') ]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='발과 관절 검수')],
       observation='여덟 실험에서 171장을 확인했다. 첫 계단으로 돌아온 화면이 처음과 일치한다. 신발의 틈과 두 마디 모형의 도달 오차를 별도로 쟀다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/048.json',rec);print(h)
if __name__=='__main__':lock()
