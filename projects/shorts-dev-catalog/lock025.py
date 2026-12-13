"""Bind the accepted fitting-room trial and independent gameplay ranges to narration."""
import csv
from decisions import *
import pilot025 as driver
import score025
import narrate

root=Q/'025'
pre='a1ddafd0ebc7458522a6c19825702b514999e6ed482aaa3754f7d1d9fc177798'
tested='fit025-b490b67afa2d7557'
observations=[
 '운동화로 앉으면 엉덩이 아래가 좌판 높이 43.21cm에 맞는다. 발목을 그대로 두고 굽을 바꾸면 앞코와 뒤축이 바닥보다 8cm 낮다.',
 '몸을 올리면 좌판과 8cm가 빈다. 108cm에 있던 손도 116cm로 올라간다. 팔을 구부리면 손만 108cm로 돌아온다.',
 '왼쪽 인물만 8cm 올렸다. 손 앞면 판정점이 같은 위치에서 8cm 벌어져 반경 3cm인 두 원이 더는 겹치지 않는다. 실제 게임 판정은 알 수 없다.',
 '정강이를 42cm에서 34cm로 바꾸니 서 있을 때 무릎은 49cm, 앉을 때 엉덩이 기준점도 49cm로 돌아온다. 손이 손잡이에 맞는다.',
 '걸음 한 주기 중 네 자세를 비교했다. 지지하는 한 발만 확대하면 앞코가 1.77cm 모자란다. 발끝을 먼저 맞추고 무릎을 굽혀 보행 구간을 확인했다. 너무 긴 보폭에서는 1.64cm 모자라고 보폭을 줄이면 닿는다.'
]


def once(f,x):
    if not f.exists():store(f,x)
    assert read(f)==x
    return dict(path=f.name,sha256=sha(f))


def trial():
    probe=W/'fit025-5c796b75a1b4af24'
    assert sha(probe/'bones.csv')=='41a5a0815f2e04e2b7c8b760b748b38020c1261473937aacd91162da9e040a08'
    assert sha(probe/'rest.csv')=='1239fd44a5f8645add6216e460aced43f2413141a4390fcede4e009491b7c175'
    assert sha(probe/'chair.csv')=='624e7116c652b238d66cb6ec8d24d88068a53e26620bc1889977586af948a3dd'
    old=root/'fit025-55a8284d7948ce73.json'
    assert sha(old)=='403735c0890be3be82470e750daa6759fe48e6663d7cf9952c855b77ac0c5617'
    f=root/(tested+'.json')
    assert sha(f)=='6e9abc7aff8764ee44227bd0346898b26a92c6006a87f2d6efc4fdb54a73c43d'
    r=read(f)
    folder=W/tested
    cfg=r['config']
    assert cfg['plan']==pre and cfg['kind']=='pilot'
    assert cfg['source']==sha(P/'CatalogFitting025.cs.txt')==sha(driver.editor/driver.file)
    assert sha(P/'pilot025.py')==cfg['driver'] and sha(P/'score025.py')=='ed1eef19d6527b6a941611ac853d4b5721b7eafbaba6b75fcfec2da7f51bb2ab'
    assert sha(folder.with_suffix('.jsonl'))==cfg['score'] and sha(folder/'trace.csv')==r['trace']
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==score025.samples()
    assert len(r['images'])==34 and all(sha(folder/k)==v for k,v in r['images'].items())
    assert sha(f.with_suffix('.png'))==r['plate']
    rows=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    assert len(rows)==34 and abs(r['seatCm']-43.20544)<.001
    def near(i,**measurements):
        for k,v in measurements.items():
            assert abs(float(rows[i][k])-v)<.002,(i,k,v,rows[i][k])
    near(0,hip=93,knee=49,ankle=7)
    near(2,hip=49,sole=0)
    near(4,sole=-8)
    near(5,sole=0)
    near(7,hip=57)
    for i,h in [(8,108),(9,116),(10,108),(21,108)]:
        near(i,handX=29,handY=h,handZ=-17)
    near(11,hip=57)
    for i in (13,14,15):
        px=1080/score025.samples()[i]['size']
        near(i,handX=0,handY=134 if i==13 else 142,handZ=-17,otherX=540,otherY=float(rows[i]['palmY'])+(0 if i==13 else 8*px))
    near(17,hip=93,knee=49,ankle=15)
    near(18,knee=49,ankle=7)
    near(19,knee=49,ankle=15)
    near(20,hip=49,sole=0)
    assert len(set(rows[i]['forefoot'] for i in range(22,26)))==4
    near(26,forefoot=19,sole=0)
    near(27,forefoot=17.23369,sole=0)
    for i in (28,29,30,31,33):near(i,forefoot=19,sole=0)
    near(32,miss=1.63893,sole=1.41999)
    assert all(float(row['miss'])==0 for i,row in enumerate(rows) if i!=32)
    assets={v['path']:v['sha256'] for v in read(P/'trials/025-contact-model.json')['assets'].values()}
    assets[str((R/unity/driver.atlas).relative_to(R).as_posix())]=cfg['atlas']
    assert all(sha(R/k)==v for k,v in assets.items())
    proof=dict(inputs=dict(cfg,assets=assets),capture=folder.as_posix(),frames=r['images'],raw=sha(f),
        trace=r['trace'],prior=sha(old),plate=r['plate'],probe=sha(probe/'bones.csv'),samplesOnly=True)
    return once(root/'unity025-contacts-v2.json',proof),cfg


def lock():
    cap,cfg=trial()
    plan=planpath(25)
    draft=P/'drafts/025-preflight.json'
    if not draft.exists():
        assert sha(plan)==pre
        with draft.open('xb')as f:f.write(plan.read_bytes())
    assert sha(draft)==pre
    p=read(draft)
    p.update(status='locked',priorPlanSha=pre,gameShots={},title='심즈 4에서 구두를 신기면 키도 커져야 할까?')
    assert sha(P/'trials/025-game.json')=='5314fd6ea9602b18e473b75402010571d0e307f8f789000a183283effadf1222'
    g=read(P/'trials/025-game.json')['windows']
    win=root/g['file']
    assert sha(win)==g['sha256'] and sha(win.with_suffix('.jpg'))==g['photo']
    for c,item in zip(p['gameCandidates'].values(),read(win)['items'],strict=True):
        assert c==p['gameCandidates'][item['shot']] and item['square']==c['crop']
        pts=item['pts']
        assert item['rangeMs']==[round(c[t]*1000) for t in ('start','end')]
        assert len(pts)==round((c['end']-c['start'])*60)
        assert all(b-a==256 for a,b in zip(pts,pts[1:]))
        assert c['start']*15360<=pts[0]<pts[-1]<c['end']*15360
        p['gameShots'][item['shot']]=dict(c,localScopeChecked=True,ptsSha=g['sha256'])
    p['gameShots']['G1']['observation']=p['gameShots']['G1']['observation'].replace('사용 후보로 정했다','선택했다')
    p['notes'][-1]='Hypnotic Sims의 사용자 제작 콘텐츠 포함 화면에서 신발을 고를 때와 같은 차림으로 움직일 때만 무음으로 쓴다. 중간 착장과 끝 카드는 제외한다.'
    edits={
        14:('왼쪽만 구두를 신었더니, 같은 순간에 두 손이 팔 센티미터나 벌어졌죠.', 'Raise only the left character. At the same instant, the hands are eight centimeters apart.'),
        15:('손마다 작은 원을 그려 볼게요. 두 원이 겹쳐야 성공인데, 지금은 빗나가죠.', 'Give each hand a circle. A clap counts only if the circles overlap. Now they miss.'),
        22:('발이 기울면 발목에서 발끝까지, 바닥을 따라 잰 거리가 짧아지죠.', 'Tilt the foot and the horizontal distance from ankle to toe shrinks.'),
        23:('그래서 발목을 같은 자리에 두면 발끝이 표시보다 뒤에 닿아요.', 'Keep the ankle over the same spot and the toe lands short of the mark.')
    }
    for n,(ko,en) in edits.items():p['lines'][n-1].update(ko=ko,en=en)
    p['experiments'][2].update(change='왼쪽 인물만 올리고 두 손 앞면의 접촉점을 따라 반경 3cm 원을 표시한다. 고정된 기준점과 비교한다.',
        needs='손 앞면 기준점 두 곳과 높이 차를 동시에 확인한다. 자체 접촉 시험이라고 표시한다.')
    proof={}
    for exp,obs in zip(p['experiments'],observations,strict=True):
        exp.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogFitting025.Run · 1080×1080 · 60 fps',settings='cm · 동일한 옆면 카메라로 전후 비교')
        proof[exp['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    check(25,p,inventory())
    assert sha(plan)==pre or read(plan)==p
    if read(plan)!=p:store(plan,p)
    rec=dict(planSha=sha(plan),originalPilotPlan=pre,experiments=proof)
    pilot=once(root/'pilot.json',rec)
    _,verified=narrate.locked(25)
    plate=root/(tested+'.png')
    doc=dict(n=25,plan=pre,lockedPlan=verified,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],
        runner=sha(P/'pilot025.py'),observations=observations,
        samples={'00004.png':'바닥 단면','00007.png':'뜬 좌판','00010.png':'손만 맞추기','00015.png':'손 높이 차이','00020.png':'다시 앉기','00028.png':'발끝 고정','00032.png':'긴 걸음의 한계'},
        extra=[dict(path=plate.name,sha256=sha(plate),title='Unity 두 번째 시험 34장'),dict(path=win.with_suffix('.jpg').name,sha256=g['photo'],title='실제 게임 두 구간')],
        observation='첫 촬영에서는 허벅지가 옷을 뚫었고 손이 깊게 포개졌다. 옷과 다리의 폭을 맞추고 접촉점을 손 앞면으로 옮겼다. 첫 시험에서 0.02cm 뜨던 발끝은 무릎에 굽힐 여유를 둬서 바로잡았다.',
        remaining='촬영 시험 표본이다. 편집본의 발화 동기, 소리와 자막 검수는 별도 기록으로 남긴다.',
        locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/025.json',doc)
    print(verified)


if __name__=='__main__':lock()
