import pilot072 as driver
from pilot072 import *
import narrate,grid072
import math
tested='courier072-e25acc1a10c9290d'
pre='09e64cfb96332b6c7d94d2cfc2f3f135e5e98672297729f15bf3a166fd4ae6c7'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='b54fda540d068ee23dbd09e11c771a813d9da24bd04f06b1c3276e3b7972c775'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/072-input.json')=='1bb021e266285cc90fc5c7101dd7fe92513902c88beb40ae4bd5d91e7e2e4bdb'
    assert cfg['model']==sha(P/'courier072.py') and cfg['motion']==sha(P/'score072.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogCourier072.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot072.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==688 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid072.py')=='9989cc0c6dada117b36f75aeb9732ca958e44a88fdb308f126eafd61fe795e2b'
    state=root/'courier-guide-b54fda549989cc0c155412bc/frames.json'
    assert sha(state)=='70814f5d11deafc5c57f019b337135db7a6d9fb821fd63643abe95ac4acf7e92'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid072.py')
    assert gallery['reviewer']==sha(P/'guide072.py') and gallery['selected']==688
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==20 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import score072 as m
    items=pilot_rows()
    source=[r for r, in grid072.trace(W/tested)]
    stats=validate_points(source,items)
    assert stats['centres']==sum(len(s['things'])//9 for s in items)
    end={p['id']:p for p in items if p['tick']==m.TICKS[p['id']]}
    assert set(end)==set(m.TICKS)
    assert end[6]['stats'][1]==2 and end[8]['stats'][:2]==[0,0]
    assert end[12]['step']==7 and end[18]['stats']==[-1,20,1]
    assert end[20]['stats']==[20,9,0] and end[23]['stats']==end[25]['stats']==[54,20,1]
    assert m.PATHS[0]==m.PATHS[2] and m.PATHS[0]!=m.PATHS[1]
    assert [end[i]['stats'] for i in (28,31,33)]==[[6,1],[6,1],[9,2]]
    assert not end[31]['flags'] and end[33]['flags']
    assert end[39]['step']==3
    assert end[41]['stats']==[11,6,2,1] and end[43]['stats']==[10000,2719,0,0]
    counts=[end[i]['step'] for i in (49,50,51,53,54,55,56)]
    assert counts==[4,8,6,10,11,12,12]
    assert [end[i]['stats'] for i in (57,58,59,64,66)]==[[1,1,0],[0,0,1],[1,1,1],[1,1,3],[1,0,1]]
    assert end[69]['stats']==[74,100,26,100] and end[74]['stats']==[2,10,18,90,72,90,8,10]
    assert end[77]['flags']==0 and end[78]['flags']==end[80]['flags']==1
    return dict(points=stats,seed=7,route=m.PATHS[0],sharedExtra=m.PATHS[1],separate=m.PATHS[2],
                gateCounts=[1,2],observed=2719,loads=counts,refund=end[64]['stats'],fixed=end[66]['stats'],
                cohort=end[74]['stats'],unlocked=end[80]['flags'])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(72)
    draft=P/'drafts/072-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/072-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/cHKJCAOHFuo/evidence.json')
    selection={}
    occupied=set()
    assert study['scale']==29937 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*29937)<=pts<round(z*29937)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        row,=[r for r in info['timing'] if r['shot']==k]
        assert (seq[0],seq[-1],len(seq))==(row['firstPts'],row['lastPts'],row['sourceFrames'])
        assert len(seq)==row['stop']-row['first']==v['frames']
        assert seq==[i*1000 for i in range(row['first'],row['stop'])]
        assert row['frames']==round(len(seq)*60000/29937)
        assert len(set(coords['fullFrameHashes']))==len(coords['fullFrameHashes'])==180
        assert len(set(pixels))>=len(seq)-6
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==904 and sum(r['frames']for r in info['timing'])==1814
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[
        (10,'그런데 길이 끊긴 판을 다시 보려면요?', 'How can we replay a map with a dead end?'),
        (11,'시드라는 출발 번호를 써요.', 'Give the draw a starting number, called a seed.'),
        (12,'이번에 쓴 칠 번을 다시 넣으면,', 'Enter the same seed, seven, again'),
        (13,'번호표도 같은 순서로 나와요.', 'and the tickets come out in the same order.'),
        (19,'카드가 이십 번을 먼저 가져가면,', 'If the card takes number 20 first,'),
        (29,'도착점부터 거꾸로 색칠해 봐요.', 'Work backward from the finish.'),
        (41,'금색이 나온 묶음은 하나죠.', 'That still counts as just one offer with gold.'),
        (42,'세 장씩 만 번 뽑아 봤더니,', 'I tried ten thousand offers of three cards.'),
        (43,'이천칠백십구 번 나왔어요.', 'Gold appeared in 2,719 of them.'),
        (62,'카드를 자동으로 쓰는 봇에게 맡겨 봤어요.', 'I let a bot play the cards.'),
        (71,'그런데 숙련자가 주로 골랐네요.', 'But experienced players chose it far more often.'),
        (78,'도장 카드는 다음 판부터 나올 수 있어요.', 'the stamp joins the pool for future runs.'),
        (79,'이번엔 손수레에 도장까지 써 보고 싶죠?', 'Now you want to try the cart and stamp together.'),
        (80,'그래서 새 길로 다시 떠나는 거예요.', 'That is a reason to set out on a new route.')]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=[
        '언덕 사이 깃발을 향해 수레가 왼쪽 길로 출발한다. 짐 두 개를 실은 뒤 빈 수레로 출발점에 돌아온다.',
        '갈림길의 두 후보와 뽑기 시작 번호 7의 관계를 보인다.',
        '앞 번호가 20이면 직진한다. 카드가 20을 먼저 가져가자 길은 9를 받아 왼쪽으로 간다.',
        '카드 줄에서 54가 나와도 길은 20을 쓴다. 같은 조건의 두 번 모두 수레가 직진한다.',
        '옆으로 한 칸만 갈 수 있다. 왼쪽 칸의 다음 경로는 두 칸 떨어져 있다.',
        '도착점부터 역순으로 확인한다. 첫 갈림길에서 도착할 수 있는 선택이 하나뿐이다. 재생성한 지도에서는 두 갈래 모두 이어진다.',
        '열 장에서 금색 한 장을 꺼내 되돌리고 세 장을 뽑는다.',
        '11번째 세 장 중 두 장이 금색이다. 당첨 묶음 하나로 센다. 만 번 중 2,719번 금색이 나왔다.',
        '짐 두 개에 표 네 장으로 시작한다. 손수레만 있으면 여덟 장이고 도장만 있으면 여섯 장이다.',
        '둘을 합치면 새 짐에도 도장을 찍을 수 있다. 두 장 더 붙어 열두 장이 된다.',
        '이동 카드를 쓰면 연료가 사라지고 표가 생긴다. 휴식으로 처음 카드와 연료가 돌아온다.',
        '봇이 같은 짝을 세 번 사용한다. 휴식에서 연료를 돌려주지 않자 첫 휴식 다음에 이동할 수 없다.',
        '가상 기록의 전체 승률은 74%와 26%다. 실력을 나눠 보면 초보는 양쪽 모두 20%, 숙련자는 양쪽 모두 80%다.',
        '짐을 싣고 도착한 수레가 빈손으로 돌아온다. 새 카드를 남긴 채 다시 왼쪽으로 출발한다.']

    p['experiments'][1].update(needs='같은 지도와 시드 7의 뽑기 기록 두 줄',why='Unity에서 계산한 같은 좌표에 두 경로를 나란히 표시한다. Unreal에서도 가능하지만 기존 카메라의 투영 좌표를 재사용할 수 있다.')
    p['experiments'][2]['why']='Unity에 추첨 순서에 따른 색과 숫자 상태를 기록한다. Unreal 물리 이동은 여기서 비교한 번호 소비와 관련이 없다.'
    p['experiments'][6]['change']='열 종류의 카드 중 금색 하나를 꺼내 되돌리고 세 번 추첨한다.'
    p['experiments'][7].update(result='금색이 하나 이상 있는 묶음은 10,000회 중 2,719회다.',why='Unity에서 매 단계 집계한 정수를 기둥과 숫자에 같이 쓴다. Unreal에 같은 표를 옮겨서 얻는 이점이 작다.')
    p['experiments'][11]['change']='봇은 같은 입력을 반복한다. 연료와 카드, 표의 변화를 확인한 뒤 휴식할 때 연료만 돌려주지 않는다.'
    p['experiments'][12]['why']='Unity에서 승수와 판수의 비에 맞게 가로 막대를 늘린다. Unreal에서 새로 카메라를 설치하지 않아도 실력별 비교가 가능하다.'
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogCourier072.Run · 1080×1080 · sampled teaching poses',
                 settings='산길 수레, 카드, 보상표, 연료와 갈림길별 중심 좌표 및 동작 순서')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(72,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/072.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(72)
    evidence=read(root/cap['path'])
    probe=root/'courier072-00f5042c51d73d8d-record.json'
    assert sha(probe)=='7df41b94f18cbacd4d2c65ccafce3687dc0e8e849a10d3ef2e56c1cf3a40b908' and read(probe)['geometry']==evidence['geometry']
    index={ (m['id'],m['tick']):i for i,m in enumerate(pilot_rows()) }
    for j,m in enumerate(probe_rows()):
        key=m['id'],m['tick']
        if key in index:assert read(probe)['frames'][j]==evidence['frames'][f'{index[key]:05}.png']
    rec=dict(n=72,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot072.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid072.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score072.TICKS[m['id']] and m['id'] in (3,5,7,9,13,18,20,23,28,31,33,38,41,43,49,50,51,53,56,59,64,66,70,74,78,80)},
       extra=[dict(path=f,sha256=v,title='산길 배달 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 36장과 시연 688장에서 갈림길, 뽑기, 보상, 실력별 비율을 대조했다. 금색 묶음 표시를 올려 막대와 분리했다. 첫 후보의 색이 흐려 화살표를 덧그렸다. 수레는 번호표를 한 줄로 쓸 때만 카드 때문에 왼쪽으로 간다. 실황의 선택과 자체 배달 게임의 수치를 구분한다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),earlier=sha(root/'courier-guide-b54fda54540fe20c155412bc/frames.json')),
       guide=dict(driver=sha(P/'grid072.py'),samples=688),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/072.json',rec);print(h)
if __name__=='__main__':lock()
