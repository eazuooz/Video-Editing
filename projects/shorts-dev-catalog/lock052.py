import pilot052 as driver
from pilot052 import *
import narrate
import numpy as np

tested='race052-e118f6fed04aafd9'
pre='480bc1ee2aaa9bb0439007c97f0fb9ca57fa5416a67042cda00b3edfbfd50fcd'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='a27f3315e34f476b3269d138b4492854c6a9840639f78cbf86737fba42317a71'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogRace052.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot052.py') and sha(P/'score052.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==238 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def pixels(folder,j):
 with Image.open(folder/f'{j:05}.png') as img:
    r,g,b=np.asarray(img,dtype=np.int16).transpose(2,0,1)
 return [int(((r<95)&(g>192)&(b>155)&(b<215)).sum()),int(((r>190)&(g<120)&(b<120)).sum()),int(((r<100)&(g>170)&(b>230)).sum()),int(((r>185)&(g>142)&(b<95)).sum())]

def measure():
    folder=W/tested
    rows=pilot_rows()
    old=root/'race052-0b732c8bea5e79c6.json'
    assert sha(old)=='1c92a416a8aa4e3da94b454a4c11e0308e2f5169e898e8db7317d86d362ea309'
    assert sha(old.with_suffix('.jpg'))==read(old)['sheet']
    assert 'Idle_A Runing_A 0.80000 Jump_B_Full' in (folder/'geometry.txt').read_text('utf8')
    area=[pixels(folder,j)[1] for j in (7,10,12)]
    assert area[0]>290000 and 150000<area[1]<170000 and area[2]==0
    assert [(rows[k]['left'],rows[k]['right'])for k in (24,30,48)]==[(50,60),(0,20),(20,22)]
    assert pixels(folder,99)[2]>2*pixels(W/old.stem,99)[2]
    assert all(pixels(folder,k)[3]>3000 for k in (99,145,179,217))
    gaps=[rows[j]['progress'] for j in [104,120,126,131,145,151]]
    assert gaps==[6,4,2,2,0,-3]
    assert [r['boost']for r in rows[125:127]]==[True,False]
    assert rows[178]['commands']==2 and not rows[178]['ready']
    assert all(rows[j]['blocked']==2 for j in (179,192,232))
    assert rows[217]['cleared']==2 and rows[217]['py']==0
    assert rows[192]['clock']-rows[232]['clock']==30
    assert len({sha(folder/f'{i:05}.png')for i in range(198,218)})==20
    return dict(priorTrials=[dict(capture=old.name,sha256=sha(old))],redArea=area,
                bluePixelsBeforeAfter=[pixels(f,99)[2]for f in (W/old.stem,folder)],
                gaps=gaps,blockedAt=[105,105,75],wideSecondClear=135,wideLanding=171)


def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(52)
    draft=P/'drafts/052-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/052-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/052-hades-study.json')['source']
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
    assert len(occupied)==2250
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=[
        '실험 막대를 2칸에서 100칸으로 채운다. 쉰 칸씩 줄이니 열 줄, 다섯 줄, 빈 판으로 바뀐다.',
        '금색 테두리 쪽에서 민트색으로 한 줄을 더 남긴다. 두 차례 빼자 왼쪽은 비고 오른쪽에 스무 칸이 남는다.',
        '양쪽의 기준을 20%와 22%로 바꾼다. 오른쪽 세 번째 줄에 남은 두 칸에 금색 원이 나타난다.',
        '오른쪽으로 달린다. 빈 트랙을 보인 뒤 두 장애물을 붙여 놓으니 두 번째에 걸린다. 장애물을 하나씩 늘렸다 줄인다.',
        '파란 옷과 노란 옷으로 구분했다. 나란한 트랙에서 출발선이 지나가도 위의 여섯 눈금은 유지된다.',
        '노랑 옆의 둥근 아이템이 화살표로 바뀐다. 여섯 눈금에서 네 눈금과 두 눈금 순으로 좁혀지고 가속이 끝나면 두 눈금을 유지한다.',
        '같은 위치를 지날 때 흰 눈금이 하나가 된다. 계속 가속해서 노랑이 앞서고 세 눈금으로 바뀐다.',
        '세 칸 간격에서는 재점프 대기 막대가 다 차기 전에 다음 입력이 들어온다. 첫 장애물은 넘고 다음에는 엑스가 나온다.',
        '두 번째도 걸린 뒤 다섯 칸으로 옮겼다. 대기 막대가 먼저 차고 다음 점프 뒤 착지한다. 두 곳 모두 체크가 남는다.',
        '간격을 세 칸으로 돌리고 출발선만 옮겼다. 두 번째 장애물에 걸리는 시각이 105프레임에서 75프레임으로 바뀔 뿐이다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogRace052.Run · 1080×1080 · sampled teaching poses',settings='정사영 · 실험 60 Hz · 같은 속도와 입력 조건 · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(52,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/052.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(52)
    plate=root/(tested+'.jpg')
    rec=dict(n=52,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot052.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(7,'백 칸'),(10,'쉰 칸'),(12,'빈 판'),(24,'한 줄 차이'),(30,'스무 칸'),(48,'두 칸 차이'),(75,'연속 장애물'),(99,'여섯 눈금'),(120,'네 눈금'),(126,'두 눈금'),(145,'나란히'),(151,'추월'),(174,'공중 동작'),(179,'첫 실패'),(192,'다음 실패'),(197,'다섯 칸 간격'),(205,'첫 장애물 통과'),(217,'두 번 성공'),(222,'출발선 이동'),(232,'다시 실패')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='체력과 간격, 다시 도전할 위치를 나눠 본 열 실험')],
       observation='두 차례 각각 238장씩 촬영했다. 두 선수가 같은 옷처럼 보여 상의를 나누고 좌석을 어둡게 했다. 재점프 시간과 장애물 거리 눈금을 떨어뜨렸다. 실제 하데스의 여섯 장면은 갓 모드 선택을 증명하지 않는다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/052.json',rec);print(h)
if __name__=='__main__':lock()
