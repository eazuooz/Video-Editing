import pilot068 as driver
from pilot068 import *
import narrate,grid068
import math
tested='festival068-e409eba1d5388ae8'
pre='4a31e7ba50fd27a8359fbf5273bee7c4c63b64264e99c1e8edb0700cbf2bda93'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='47c8cf51d53c93d2f0253d76516f9c43e161196fcc6255764321fd241ad93dad'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/068-input.json')=='c1fb960a4ba7d6ef007a4a539d1e326c717c73164a8130c25c93d58c345e88fa'
    assert cfg['model']==sha(P/'festival068.py') and cfg['motion']==sha(P/'score068.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogFestival068.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot068.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==638 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid068.py')=='6ecf9a669878fa771934958b2538f11b6a28803f5e3c5b9914fe40acd3667313'
    state=root/'festival-guide-47c8cf516ecf9a66f6e8eec9/frames.json'
    assert sha(state)=='5b44bc5c4ddb2fc1c33b7db94d3d1fd9375682e62520382ab94d0fb066d122b8'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid068.py')
    assert gallery['reviewer']==sha(P/'guide068.py') and gallery['selected']==638
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==18 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import festival068 as model
    items=pilot_rows()
    trace=[r for r, in grid068.trace(W/tested)]
    stats=validate_points(trace,items)
    assert stats['positions']==len(items)*16
    finish={p['id']:p for p in items if p['tick']==score068.TICKS[p['id']]}
    assert set(finish)==set(score068.TICKS)
    def on(i):return sum(finish[i]['lit'])
    assert on(3)==0 and on(5)==8
    assert finish[9]['coords'][23]==0 and finish[12]['coords'][23]==1
    full=finish[12]['slots']
    assert full==list(range(1,17)) and finish[13]['slots'][5]==0
    assert finish[17]['slots']==full[:5]+[16]+full[6:15]+[0]
    assert finish[19]['coords'][60]==finish[13]['coords'][60]
    assert finish[22]['slots']==finish[17]['slots'][:15]+[17]
    assert finish[22]['labels'][5]==17
    assert on(28)==sum(model.independent_coins(16,0))==9
    assert finish[33]['count']==sum(model.independent_coins(4096,0))==2037
    assert on(41)==8 and sorted(finish[41]['slots'])==sorted(finish[22]['slots'])
    assert finish[43]['turns']==len(model.shuffled_slots(4096,0)[1])==4085
    # Use the trace to check actual fifth-tile travel.
    coords={s['id']:(float(r['b4X']),float(r['b4Y'])) for s,r in zip(items,trace,strict=True) if s['tick']==score068.TICKS[s['id']]}
    assert coords[54][0]>coords[53][0] and coords[54][1]<coords[53][1]
    assert coords[56][0]>coords[54][0] and coords[56][1]==coords[54][1]
    assert coords[63]==coords[53]
    for i,rc in [(53,[1,0]),(54,[0,1]),(56,[0,2]),(63,[1,0]),(66,[1,3])]:
        a,b=finish[i]['tiles'][8:10]
        assert [a,b%4]==rc
    for i in (53,54,56,59,63,66,69):
        numbers=finish[i]['tiles']
        assert sorted((r,c%4) for r,c in zip(numbers[::2],numbers[1::2]))==[divmod(k,4)for k in range(16)]
    assert model.rank_of(4,16)==7
    assert on(74)==on(76)==8 and sum(finish[74]['lit'])==8
    assert all(a+b==1 for a,b in zip(finish[74]['lit'],finish[76]['lit'],strict=True))
    assert finish[81]['count']==finish[82]['count']==2048 and not finish[81]['flip'] and finish[82]['flip']
    for n in [16,4096]:
        ranks=[model.rank_of(k,n)for k in range(n)]
        assert sorted(ranks)==list(range(n)) and all(model.original(r,n)==k for k,r in enumerate(ranks))
    return dict(samples=len(items),**stats,count16=9,count4096=2037,ranked4096=2048,exchanges=4085,
        fifthRoute=[list(v) for v in model.route(4,16)],fifthRank=7,sharedCoinAlternatives=2)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(68)
    draft=P/'drafts/068-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/068-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/BeFlaQSrAIM/evidence.json')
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
        assert seq==[round((a+i/60)*15360) for i in range(len(seq))]
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1731
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    # Distinguish a balloon name from the slot number and explain the timing example.
    for num,ko,en in [
        (13,'육 번 풍선이 빠지면,','When balloon six leaves,'),
        (20,'열다섯 개는 둘로 똑같이 못 나누죠.', 'Fifteen won’t split into two equal groups.'),
        (21,'그래서 새 풍선을 하나 받고,','So we add one more balloon,'),
        (29,'방금 앞면이 나왔다고,','Getting heads just now'),
        (30,'다음에 뒷면이 더 잘 나오진 않아요.', 'doesn’t make tails more likely next time.'),
        (38,'명단의 맨 끝에서 시작해요.','Start at the end of the list.'),
        (39,'남은 칸 중 하나를 무작위로 골라,','Pick a remaining slot at random,'),
        (42,'풍선을 사천구십육 개로 늘렸더니,','Back at 4,096 balloons,'),
        (43,'자리를 사천 번 넘게 바꿨어요.','we made over four thousand swaps.'),
        (44,'만약 흰 선 안에 계산을 못 끝내면,','If the calculation runs past the white line,'),
        (45,'다음 화면이 늦게 나오겠죠.', 'the next frame can be late.'),
        (46,'미리 섞어 두면 어떨까요?', 'What if we shuffle ahead of time?'),
        (47,'풍선이 더 오면 명단이 달라지죠.', 'New arrivals change the list.'),
        (50,'명단의 각 칸에 순위를 매겨 볼게요.', 'Let’s give each slot a rank.'),
        (64,'이런 방식을 페이스텔 구조라고 해요.', 'This is an example of a Feistel structure.'),
        (73,'명단에서 몇 번째인지만 알면 돼요.', 'All we need is its place in the list.'),
        (76,'앞면이면 앞 절반, 뒷면이면 뒤 절반이에요.', 'Heads picks the first half, tails the second.'),
        (78,'다만, 이 두 조합만 나와요.', 'Only these two groups are possible.'),
        (80,'사천구십육 개에 순위를 매기면,', 'Rank all 4,096 balloons without ties.'),
        (81,'어느 쪽이든 이천사십팔 개예요.', 'Either group has 2,048 lights.')]:
        line=p['lines'][num-1]
        assert line['id']==num and line['shot'].startswith('D')
        line.update(ko=ko,en=en)
    p['refmap']['B09']=[line.replace('여섯 번만','6번 풍선만').replace('열일곱 번을','17번을') for line in p['refmap']['B09']]
    observations=[
        '네 줄에서 처음 여덟 개가 켜져 목표를 먼저 보여 준다.',
        '풍선 하나가 사라지는 모습을 먼저 보고, 되돌려 이름표를 한 줄 명단과 맞춘다.',
        '6번을 빼고 끝에 있던 16번 이름만 빈칸으로 옮긴다. 다른 열 칸은 움직이지 않는다.',
        '원래 풍선 16번은 제자리에 있다. 17번을 추가해 명단을 16칸으로 맞춘다.',
        '독립 동전 16번 중 노란불 아홉 개가 켜진다. 마지막 앞면이 다음 결과에 영향을 주지 않는다.',
        '4,096개에 독립 동전 결과를 차례로 칠했다. 2,037개로 절반보다 11개 모자란다.',
        '끝 칸부터 남은 칸과 교환했다. 섞인 명단 앞 여덟 칸에 해당하는 풍선만 켰다.',
        '4,095회 선택 중 4,085회가 다른 칸과의 교환이다. 흰 선은 마감 예시이고 성능 측정값은 아니다.',
        '명단의 열여섯 위치를 네 줄로 접었다. 다섯째 칸은 1행 0열이다.',
        '행과 열을 맞바꾸고 첫 줄을 밀면 0행 2열이다. 끝의 13이 첫 열로 돌아온다.',
        '같은 줄 전체를 반대로 밀고 행과 열을 되돌리면 처음 순서가 된다.',
        '네 차례 뒤 다섯째 칸은 1행 3열이다. 순위 7을 포함해 앞 여덟 자리가 켜진다.',
        '실제 풍선 위치가 바뀌어도 명단의 각 칸에서 같은 순위를 계산한다.',
        '한 동전으로 두 무리 중 하나를 켰다. 한 풍선은 둘 중 한쪽에만 속하므로 확률은 반이고 가능한 조합은 두 가지뿐이다.',
        '4,096칸에 서로 다른 순위를 매긴다. 앞뒤 어느 쪽을 선택해도 2,048개가 켜진다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogFestival068.Run · 1080×1080 · sampled teaching poses',
                 settings='16개 풍선, 4행 4열 명단, 64행 64열 표시판, 직교 시점과 실제 자리별 순위')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(68,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/068.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(68)
    evidence=read(root/cap['path'])
    probe=root/'festival068-59836bc90071bced-record.json'
    early=root/'festival068-a2898b32e8bfe02c-record.json'
    assert sha(probe)=='855e79de364cb1abbff5a1f6035f84dedc8560a2e0f98c3cc998997a0d0749e1'
    assert sha(early)=='037b839c8f47c6d606d027b90d4a036420a437d7dc930d2a51b6897fcd539a3c'
    assert read(early)['geometry']==read(probe)['geometry']==evidence['geometry']
    index={ (m['id'],m['tick']):i for i,m in enumerate(pilot_rows()) }
    for j,m in enumerate(probe_rows()):
        key=m['id'],m['tick']
        if key in index:assert read(probe)['frames'][j]==evidence['frames'][f'{index[key]:05}.png']
    rec=dict(n=68,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot068.py'),observations=observations,measurements=metrics,
       samples={f'{n:05}.png':label for n,label in [(20,'목표 여덟 개'),(65,'이름표'),(84,'빈칸'),(120,'16번 이동'),(156,'17번 추가'),(203,'독립 동전'),(236,'2,037개'),(288,'섞은 뒤 앞 여덟 개'),(302,'교환 횟수'),(314,'시한 예시'),(352,'1행 0열'),(371,'맞바꿈'),(402,'첫 줄 순환'),(452,'되돌림'),(495,'네 번 적용'),(521,'순위 7까지'),(561,'위치 변경'),(587,'반대쪽 선택'),(618,'앞 절반'),(637,'뒤 절반')]},
       extra=[dict(path=f,sha256=v,title='풍선의 명단과 순위 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 시험의 주황색 타일이 다른 타일 뒤로 가려졌다. 투영 위치를 유지하고 카메라 쪽으로 띄웠다. 처음 두 줄이던 명단을 한 줄로 바꿔 네 줄 접기와 구분하고 순위에 짙은 배경을 넣었다. 두 번째 31장과 시험 표본 638장이 대상이다. 연속 본편 검사는 별도다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),earlier=sha(early)),
       guide=dict(driver=sha(P/'grid068.py'),samples=638),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/068.json',rec);print(h)
if __name__=='__main__':lock()
