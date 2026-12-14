import pilot051 as driver
from pilot051 import *
import narrate
import numpy as np

tested='bakery051-3008e655087f7738'
pre='5150f995bd0cfd80355f6fd01259498caf10b19d18902df83eb37f62190cac43'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='402ec1ad5edbcf99656285b81725a6cc35b2c8fcb4383f75b51472ce16bc0f5a'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogBakery051.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot051.py') and sha(P/'score051.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==227 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    import score051
    from rooms051 import reachable
    folder=W/tested
    rows=pilot_rows()
    old=root/'bakery051-4a4f36891a31c65a.json'
    assert sha(old)=='b6fc42efc2d307d139e0a7d9b88e5a6e30ae6d6881f85a21a84d86ded3794756'
    assert sha(old.with_suffix('.jpg'))==read(old)['sheet']
    def pixels(j):
        with Image.open(folder/f'{j:05}.png') as img:
            r,g,b=np.asarray(img,dtype=np.int16).transpose(2,0,1)
        return [int(((r<80)&(g>210)&(b>190)).sum()),int(((r>210)&(g<120)&(b<120)).sum())]
    before,blocked,after=[pixels(j)[0] for j in (160,167,187)]
    assert before<4000 and 25000<blocked<55000 and after>150000
    assert pixels(193)[1]>10000 and pixels(226)[1]==0
    assert read(old)['frames']['00034.png']!=sha(folder/'00034.png')
    assert 'Idle_A Walk_A' in (folder/'geometry.txt').read_text('utf-8')
    assert rows[25]['px']<4 and rows[36]['px']==7
    assert not reachable(rows[57]['masks'])[1]
    assert len(rows[57]['trail'])==16
    assert reachable(rows[90]['masks'])[1]==score051.MAIN
    assert rows[96]['mark']==0 and rows[99]['mark']==1
    assert rows[99]['crateX']==11 and rows[108]['crateX']==13
    assert rows[128]['branchCount']==3 and rows[134]['socket']==5
    assert rows[137]['masks'][1]==4 and rows[140]['attempt']==0 and rows[150]['attempt']==1
    assert (rows[150]['candidates'],rows[155]['candidates'])==(7,3)
    assert len(rows[167]['flood'])==28 and len(rows[187]['flood'])==137
    assert not rows[193]['gateOpen'] and not rows[204]['hasKey'] and rows[209]['hasKey']
    assert rows[221]['gateOpen'] and rows[226]['px']==17 and rows[226]['py']==17
    assert len({sha(folder/f'{i:05}.png') for i in range(212,219)})==7
    return dict(priorTrials=[dict(capture=old.name,sha256=sha(old))],greenArea=[before,blocked,after],
       gateRed=[pixels(193)[1],pixels(226)[1]],tiles=[28,137],keyPickup=score051.FIRST_KEY,
       keyGate=score051.GATE,gateReached=len(score051.KEY_TRIP)-1,route=score051.MAIN)


def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(51)
    draft=P/'drafts/051-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/051-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(P/'trials/051-dungeon-study.json')['source']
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
    assert len(occupied)==1590
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=[
        '같은 문턱에 빵이 놓인 원탁 방과 더 넓은 붉은 방을 교대로 맞췄다. 홀에는 세 갈래 금색 장식이 있다.',
        '왼쪽이 막힌 방 앞에서 바구니를 든 배달원이 멈춘다. 왼쪽이 열린 방으로 바꾸자 옆방까지 갔다. 두 번째 시험에서는 몸도 진행 방향을 본다.',
        '위쪽 길의 세 문을 지난 뒤 빨간 엑스에 멈췄다. 주황색 출구 쪽 길은 떨어져 있다.',
        '네 줄 중 처음 세 줄에서 세 번째, 세 번째, 첫 번째 칸을 골라 아래로 내려갔다. 마지막 줄에서 오른쪽 끝까지 이으니 방 11개가 연결됐다.',
        '일자 방 아래 벽에 금지 표시가 생겼다. 꺾인 방에선 왼쪽과 아래가 열린다. 빵 바구니가 옮겨져도 길은 같다.',
        '보라색 막다른 방 세 곳, 오른쪽 보물 상자와 문이 없는 빈칸의 점선을 나눴다.',
        '기둥이 있어 바로 아래로 갈 수 없다. 하나 되돌리고 오른쪽을 고르면 후보 셋 중 왼쪽에 문이 없는 하나가 지워진다.',
        '첫 시험에서 작았던 상자를 확대했다. 문을 막으면 28칸까지만 물든다. 같은 상자를 구석으로 옮겨 다시 검사하면 137칸이 이어진다.',
        '닫힌 문과 그 너머 열쇠를 먼저 보이고, 열쇠를 미리 들를 수 있는 방으로 옮겨 다시 시험했다. 집을 때 확대하고 문이 열리면 열쇠 표식을 지워 도착 깃발과 분리했다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogBakery051.Run · 1080×1080 · sampled teaching poses',settings='사선 정사영과 문턱 확대 · 바닥 한 칸 단위 · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(51,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/051.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(51)
    plate=root/(tested+'.jpg')
    rec=dict(n=51,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot051.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(5,'원탁'),(10,'홀'),(25,'벽 앞'),(36,'옆방'),(57,'세 문 뒤 막힘'),(90,'큰길'),(96,'아랫문이 없음'),(108,'바구니 이동'),(120,'모퉁이 통과'),(131,'보물'),(134,'비밀방 후보'),(140,'기둥'),(155,'후보 제거'),(167,'28칸'),(170,'확대한 상자'),(187,'137칸'),(193,'문 뒤의 열쇠'),(209,'열쇠 획득'),(226,'도착')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='빵집 지하와 출구를 잇는 아홉 실험')],
       observation='두 차례의 227장 시험에서 배달원 방향과 상자 확대, 자물쇠와 열쇠의 표시 위치를 고쳤다. 실제 엔터 더 건전은 여섯 구간을 원래 속도로 선별했다. 복도 규칙, 기둥과 열쇠 검사는 직접 만든 예다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/051.json',rec);print(h)
if __name__=='__main__':lock()
