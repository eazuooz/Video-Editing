import pilot053 as driver
from pilot053 import *
import narrate
import numpy as np

tested='tickets053-ade8682d75d311ba'
pre='b33d2cb14ae15c6af80682425eaa2300be2a49b9592ad46669bbdf268531f15d'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=="c8792b2dac8aada19043bd973b86b22353696fef48ebb4d33f02dc1717a7478e"
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogTickets053.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot053.py') and sha(P/'score053.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==298 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    from tickets053 import experiment
    folder=W/tested
    prev=root/'tickets053-da1cf9f8612ad16c.json'
    a=read(P/'trials/053-framing.json')
    assert a['firstCapture']==sha(prev) and sha(prev.with_suffix('.jpg'))==read(prev)['sheet']
    assert sha(P/'trials/053-input.json')==a['initial']
    for name,value in read(P/'trials/053-input.json')['inputPins'].items():
        if sha(P/name)!=value:assert sha(root/('prior-'+value[:16]+'-'+name))==value
    assert 'BoxWooden_1_A.fbx' in (folder/'geometry.txt').read_text('utf8')
    rows=pilot_rows()
    assert [rows[i]['miss'] for i in (33,38,57,77,82,152)]==[2,3,8,3,0,6]
    assert [rows[i]['left'] for i in (97,102,107,112,119,127,220,225,234)]==[4,3,2,1,0,4,16,12,9]
    assert rows[77]['win']==1 and rows[77]['chance']==1 and rows[82]['chance']==.25
    assert rows[184]['win']==1 and rows[190]['win']==0
    assert rows[162]['chance']==rows[190]['chance']==rows[215]['chance']
    assert rows[177]['chance']==3*rows[162]['chance']
    stats=experiment()
    with Image.open(folder/'00264.png')as img:
        px=np.asarray(img)
        widths=[int((px[y]==col).all(-1).sum()) for y,col in [(324,[246,101,96]),(413,[64,172,255])]]
    for w,key in zip(widths,('constant','increasing'),strict=True):
        assert abs(w-533*stats[key]['afterEight']/.12)<1
    assert rows[287]['lines']==1 and rows[297]['chance']==4
    for k in (57,152,264):
        assert sha(folder/f'{k:05}.png')!=read(prev)['frames'][f'{k:05}.png']
    return dict(priorTrials=[dict(capture=prev.name,sha256=sha(prev))],stats=stats,zoomWidths=widths,scale=.12,
                zoomTrack=533,firstWinMarbles=[4,3],remaining=9,missesBetweenBags=6)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(53)
    draft=P/'drafts/053-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/053-framing.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/QA1nTTxS46w/evidence.json')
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
    assert len(occupied)==2610
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    p['lines'][1].update(ko='세 장을 내니 더미에서 세 장이 빠졌죠.',en='Three played, three taken from the pile to refill the hand.')
    p['lines'][11].update(ko='별을 받으면 아래 쌓인 표시도 지워요.',en='The marks below clear when you get a star.')
    p['lines'][14].update(ko='여기 숫자 칠이 두 장 보이죠?',en='See the two sevens here?')
    p['lines'][18].update(ko='이번엔 뽑은 꽝을 아래에 남겨 둬요.',en='This time we leave each blank out below the tray.')
    observations=[
        '빈 표를 꺼낸 뒤 같은 칸으로 돌려보내고 네 장을 섞어도 금색 별은 한 장이다.',
        '꺼낸 표 아래에 있는 구슬을 더 내려서 가리지 않는다. 두 개, 세 개에 이어 여덟 개가 빨갛게 변한다.',
        '세 개가 빨개진 뒤 네 번째 표에 별이 보이고 구슬이 금색으로 바뀐다. 다음 차례에 기록을 비운다.',
        '밑에 남겨 둔 표는 다시 뽑지 않는다. 상자 안에는 네 장, 세 장, 두 장, 마지막 한 장만 남는다.',
        '마지막 별을 빈 표 옆에 둔 뒤 빈 상자가 보인다. 새 표 네 장을 모아 섞는다.',
        '민트와 금색 테두리로 두 묶음을 구분했다. 별은 양쪽 끝, 가운데에는 꽝 여섯 장과 빨간 구슬 여섯 개가 있다.',
        '구슬은 처음 두 번 금색 범위 밖이다. 금색이 8.47%에서 16.95%와 25.42%로 늘어난다.',
        '구슬이 금색에 닿고 별이 나타난다. 처음 폭으로 줄인 뒤 25%에서 시작해 올리면 어떻게 되는지 보여 준다.',
        '빨강은 고정하고 파랑의 첫 너비만 줄여 보정할 여지를 남긴다.',
        '구슬 열여섯 개 중 처음 네 개가 빠지고 두 번째에 세 개가 더 빠진다. 왼쪽에 아홉 개가 남는다.',
        '아홉 번째 이후가 작아 합계를 같은 폭으로 확대했다. 12%를 533픽셀로 놓으니 빨강은 445, 파랑은 62픽셀이다.',
        '세 번째와 네 번째 파랑을 밝히고, 막대가 사라진 뒤 조건부 확률 그래프에서 파란 선만 올라간다.',
        '빨강의 두 번째 막대를 가리킨 뒤 전체로 돌아간다. 평균을 나타내는 두 띠의 끝점이 같다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogTickets053.Run · 1080×1080 · sampled teaching poses',settings='정사영 · 네 장과 열여섯 구슬 · 첫 성공 분포와 회차별 확률은 서로 다른 축 · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(53,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/053.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(53)
    plate=root/(tested+'.jpg')
    rec=dict(n=53,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot053.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':name for i,name in [(1,'표 뽑기'),(14,'같은 네 장'),(57,'여덟 번 실패'),(77,'넷째 보장'),(82,'기록 초기화'),(112,'남은 별'),(119,'소진'),(127,'보충'),(152,'묶음의 경계'),(177,'세 배'),(184,'당첨'),(190,'초기화'),(215,'첫 확률 조정'),(225,'첫 성공 네 개'),(234,'둘째 성공 세 개'),(254,'첫 성공 분포'),(264,'여덟 번 연속 실패'),(269,'가운데 집중'),(287,'조건부 확률'),(297,'평균 비교')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='별 하나를 뽑기까지 걸리는 횟수와 다음 기회')],
       observation='두 차례 298장씩 확인했다. 실패 구슬과 표를 띄우고 두 상자의 테두리와 여덟 번 실패한 비율을 비교하는 확대 막대를 보강했다. 게임 영상에서는 남은 카드 수만 읽었다.',
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/053.json',rec);print(h)
if __name__=='__main__':lock()
