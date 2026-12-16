import pilot081 as driver
from pilot081 import *
import narrate, display081 as grid081
import math
tested='clap081-52df39f3b04b2d30'
pre='09cd44bf6ac9028f5fab8bfd510afb332ebe78cea6d420f9fbddeb92b757dba6'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='b718e159244ace312dd52f4a3d12c3bc12f0f358563ec045f7160d9f861c0328'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/081-input-v2.json')=='b50297b26c1b93ef7315f9af2399b1167f066f1018a9e6d78f7f4e23d0d0ce7c'
    assert all(sha(P/k)==v for k,v in read(P/'trials/081-input-v2.json')['inputPins'].items())
    assert cfg['model']==sha(P/'beat081.py') and cfg['route']==sha(P/'snackmesh078.py') and cfg['motion']==sha(P/'score081.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogClap081.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot081.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==430 and validate(folder,cfg,rows)==raw
    assert sha(P/'display081.py')=='f31c6cefce2f05d66369f971c19a1875835fb463c3cee6bd43390c534f9a53af'
    state=root/'clap-display-b718e159f31c6cef866e1469/frames.json'
    assert sha(state)=='88cc78de1190102b4065d90e01db7c30bda528e1103e9edfaf3c5f78665147dc'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'display081.py')
    assert gallery['reviewer']==sha(P/'inspect081.py') and gallery['selected']==430
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==12 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import score081 as m
    def end(i):return m.pose(i,m.TICKS[i])['stats']
    assert end(18)[6:8]==[1.,.7]
    for i in (6,22,61,95,98):
        assert m.schedule(i)==(60,69,90,90) and end(i)[6:8]==[1.,1.]
        assert math.isclose(end(i)[10],10/7)
    assert math.isclose(end(64)[10],2.) and math.isclose(end(70)[10],30.)
    assert m.pose(72,0)['stats'][6:8]==[0.,1.]
    assert m.schedule(79)==(75,76,90,120) and m.schedule(84)==(89,89,90,120)
    assert m.schedule(86)==(89,89,120,120) and math.isclose(end(86)[10],30/31)
    assert len(m.LIVE)==12
    for i,(a,b) in m.LIVE.items():
        assert [m.time_pair(i,t) for t in range(m.TICKS[i]+1)]==list(range(a,b+1))
    data=read(root/(tested+'-record.json'))['stats']
    assert data['centres']==1260 and data['calibration']['rows']==24001
    return dict(native=data,live=sorted(m.LIVE),equalSpeed=end(18)[6:8],sameBeat=end(22)[6:8],
        half=list(m.schedule(79)),withRule=list(m.schedule(86)),speed=end(86)[10])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(81)
    draft=P/'drafts/081-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/081-input-v2.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/ok1gBwHRBbM/evidence.json')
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
        row,=[r for r in info['timing'] if r['shot']==k]
        assert (seq[0],seq[-1],len(seq))==(row['firstPts'],row['lastPts'],row['sourceFrames'])
        assert len(seq)==row['stop']-row['first']==v['frames']//2
        import timing081
        timing081.validate(seq,timing081.expand(seq))
        assert seq[0]//512==row['first']
        assert row['frames']==len(seq)*2
        assert len(coords['fullFrameHashes'])==180
        repeats=[i for i,pixel in enumerate(coords['fullFrameHashes']) if i and pixel==coords['fullFrameHashes'][i-1]]
        assert not repeats
        assert len(set(coords['fullFrameHashes']))==180-len(repeats)
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)
        assert len(set(pixels))==len(seq)
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==628 and sum(r['frames']for r in info['timing'])==1256
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[
        (3,'두 로봇의 손을 보세요.','Watch the robots’ hands.'),
        (4,'파랑이 먼저 움직이고,','Blue starts first.'),
        (5,'노랑은 늦게 출발했는데,','Yellow starts late.'),
        (6,'왜 박수는 딱 맞을까요?','Why do their claps line up?'),
        (7,'빨간 원 둘이,','Two red rings'),
        (8,'차례로 줄죠?','shrink in turn.'),
        (12,'누른 때는 달라도,','Even if we tap apart,'),
        (13,'같은 박에 닿게 해 볼게요.','let’s clap on one beat.'),
        (24,'노랑 다음에,','After yellow,'),
        (25,'초록이 미리 뜨죠?','green appears early.'),
        (28,'이 소리를 그려 볼게요.','Let’s draw the sound.'),
        (39,'일 점 일오를 나눠 보면,','Divide 1.15 by 0.5'),
        (42,'다음은 세 번째 칸 끝,','The third gap ends'),
        (45,'커서가 올라가면,','As the cursor rises,'),
        (46,'빨간 원 보이죠?','see that red circle?'),
        (65,'빨간 길 옆에,','Next to the red path,'),
        (66,'또 원이 있죠?','see another circle?'),
        (87,'빨간 길 다음엔,','After the red paths,'),
        (88,'노란 길이 나와요.','a yellow curve appears.'),
    ]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=[
        '파랑 발판이 먼저 켜지고 노랑은 뒤에 켜지지만 두 손은 함께 모인다.',
        '큰 고리가 안쪽 원에 닿을 때 왼쪽 라디오가 켜진다.',
        '두 버튼이 서로 다른 시각에 켜진 뒤 마지막에 두 로봇이 웃는다.',
        '출발 직후 두 손 사이 간격을 비교한다. 점수 표시는 없다.',
        '같은 속도에서는 파랑이 끝나도 노랑은 70%다. 아홉 장이 더 필요하다.',
        '노랑만 약 1.43배로 바꾸자 두 쌍의 손이 동시에 닿는다.',
        '직접 만든 소리의 세 봉우리와 라디오 불빛을 같은 축에 놓았다.',
        '0에서 0.5초, 0.5초에서 1초까지 두 간격이 보인다.',
        '노란 괄호가 0.5초 간격만큼 차례로 옮겨 간다.',
        '파랑은 1초에 움직이기 시작하고 노랑은 1.15초까지 기다린다.',
        '라디오를 덜어내니 1초 눈금과 그 뒤 0.05초 세 조각이 보인다.',
        '두 줄 모두 세 번째 칸 끝의 초록 표시가 1.5초에 놓인다.',
        '박을 기다리지 않고 입력이 켜지자마자 팔을 모으기 시작한다.',
        '같은 1.5초에서 거꾸로 재니 파랑은 열 조각, 노랑은 일곱 조각이다.',
        '파랑의 30장과 노랑의 21장을 긴 눈금 아래 확대해서 표시한다.',
        '같은 동작을 더 짧은 시간 안에 하도록 노랑 속도를 조정한다.',
        '노랑 출발이 1.25초여도 두 배로 움직이면 1.5초에 둘 다 닿는다.',
        '다음 박 바로 앞의 작은 틈 한 장을 아래에 확대한다.',
        '한 장에 끝나는 동작이라 활짝 벌린 자세에서 곧장 박수를 친다.',
        '같은 노랑을 두 번 놓고 직전과 한 장 뒤를 함께 보여 준다.',
        '반 박인 15장은 바로 다음 박을 유지한다.',
        '14장 쪽만 초록 30장을 붙여 끝이 1.5초에서 2초로 이동한다.',
        '1장과 31장의 출발 위치가 같다. 끝 표시만 한 박 뒤로 간다.',
        '30장을 31장에 걸쳐 보여 주자 두 팔이 모이는 중간 자세가 보인다.',
        '두 불빛은 무대 양 끝에 있고 두 곡선의 끝은 가운데에서 겹친다.',
        '파랑이 언덕을 오르기 시작한 뒤 노랑이 반대편에서 내려온다.',
        '서로 다른 두 경로를 지난 불빛이 중앙선에 겹치며 빛난다.',
        '첫 장면의 두 로봇으로 돌아와 서로 다른 입력과 같은 박수를 확인한다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogClap081.Run · 1080×1080 · sampled teaching poses',
                 settings='120 BPM, 48 kHz, 초당 60장, 1박 30장, 표본 시점 24,001개 대조')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(81,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/081.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(81)
    evidence=read(root/cap['path'])
    probe=root/'clap081-4e6620e547b18724-record.json'
    assert sha(probe)=='5916f7da49bad5dea45357019882e8a46dc59b2153c83385810d5777517e2d2c' and read(probe)['geometry']==evidence['geometry']
    import json
    prior=W/'clap081-4e6620e547b18724.jsonl'
    assert sha(prior)==read(probe)['config']['score']
    index={(m['id'],m['tick']):i for i,m in enumerate(pilot_rows())}
    current=pilot_rows()
    same=0
    for j,row in enumerate(prior.read_text().splitlines()):
        old=json.loads(row)
        pos=index[old['id'],old['tick']]
        edited=old['flags']==1 or old['view']==20
        assert (old!=current[pos])==(old['view'] in (11,23))
        assert (read(probe)['frames'][j]!=evidence['frames'][f'{pos:05}.png'])==edited
        if not edited:
            assert read(probe)['frames'][j]==evidence['frames'][f'{pos:05}.png']
            same+=1
    assert len(read(probe)["frames"])==172 and same==110
    assert sha(root/'signs-f31c6cef.jpg')=='e59cfabc64b92525fef4d118709cf4eaa74a242a4aaa9629de7b0fb7f7198811'
    metrics['identicalProbeFrames']=same
    rec=dict(n=81,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot081.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid081.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score081.TICKS[m['id']] and m['id'] in score081.ENDS},
       extra=[dict(path=f,sha256=v,title='박수 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 시험 172장을 보고 시간 눈금과 한 장 비교를 수정했다. 두 번째 시험 430장에 수식을 올리고 확대본에서 발견한 글꼴 누락 6곳을 고쳤다. 같은 원본에 다시 표시한 430장과 확대 12장을 대조했다.',
       details=dict(file='signs-f31c6cef.jpg',sha256='e59cfabc64b92525fef4d118709cf4eaa74a242a4aaa9629de7b0fb7f7198811'),
       previous=dict(probe=probe.name,probeSha=sha(probe),guide='7d27021434e758ae46e5f759c2fc59a951089d5a14405f5c0353bb7fce9a6426'),
       guide=dict(driver=sha(P/'display081.py'),samples=430),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/081.json',rec);print(h)
if __name__=='__main__':lock()
