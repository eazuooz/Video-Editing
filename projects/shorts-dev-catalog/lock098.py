import pilot098 as driver
from pilot098 import *
import narrate, grid098
import math
tested='acoustic098-5453f7d4545ecf34'
pre='d5d70c920a992644a5bef8acfe50b6b778500ac4e6600cdcff2bea8ab6fef31e'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='9cb87aff2b6137d2a1a067370ab1330e50d76ef5de75c5dfea3755bf5e17b421'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/098-input-v3.json')=='39f165b24bda79ecba0f2973e02636892d010c487d7121bda595aa24402721ea'
    assert all(sha(P/k)==v for k,v in read(P/'trials/098-input-v3.json')['inputPins'].items())
    assert cfg['model']==sha(P/'portal098.py') and cfg['route']==sha(P/'room098.py') and cfg['motion']==sha(P/'score098.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogRoom098.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert cfg['driver']==sha(P/'pilot098.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==370 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid098.py')=='ad4fcb40ec7c94944a6f6f173ee2e287aceade21015766e72d83009f8fb5e6f4'
    state=root/'room-guide-9cb87affad4fcb4048407d32/frames.json'
    assert sha(state)=='eae6d125f68720a03bb7ce26757f85ee9252c588c58ccaf18f9bb439a8160ba1'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid098.py')
    assert gallery['reviewer']==sha(P/'guide098.py') and gallery['selected']==370
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==11 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from score098 import TICKS,pose,BODY
    from notes098 import DEMO,tail
    stats=read(root/(tested+'-record.json'))['stats']
    assert stats['checks']==2220 and stats['worst']<.001 and stats['minMargin']>115
    def end(k):return pose(k,TICKS[k])
    assert len(DEMO)==17 and sum(map(len,DEMO.values()))==19
    assert len(TICKS)==63 and sum(t+1 for t in TICKS.values())==3795
    assert [end(k)['wall'] for k in (3,4,10)]==[1,0,1]
    assert [end(k)['opening'] for k in (15,23)]==[0,1]
    a,b=end(57),end(66)
    assert a['via'] and not b['via'] and round(a['metres'],2)==5.38
    assert round(a['bearing'])==42 and round(a['bend'])==84 and round(b['bearing'])==-67
    assert end(61)['pan']>0>end(62)['pan'] and not end(63)['via']
    assert pose(69,BODY[69]+8)['via'] and not end(69)['via']
    assert all(pose(i,BODY[i]+8+55*j)['beat']==0 for i,ls in DEMO.items()for j in range(len(ls)))
    return dict(stats=stats,notes=sum(map(len,DEMO.values())),demonstrationFrames=sum(tail(i) for i in TICKS),
                plannedEventsOnly=True,angles=[end(i)['bearing'] for i in [57,60,61,62,63,66]],
                lowPassHz=[end(i)['cutoff'] for i in [57,60,61,62,63,66]],lengths=[a['metres'],b['metres']])


def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(98)
    draft=P/'drafts/098-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/098-input-v3.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/VyzlFdg5vC4/evidence.json')
    import timing098
    from roomselect098 import check_windows
    assert sha(D/'game/VyzlFdg5vC4/evidence.json')=='e4dbde7cd2cb6a6bdf50b253413efb786598eb64dd5489bbeccc948eb9bffd95'
    assert sha(D/'game/VyzlFdg5vC4'/source['name'])==source['sha256']=='e272be8069ec0d843f54ef5afb21ce4f921543e223e9a8e0b77d7e388e1f78e6'
    for suffix,shots in [('',range(1,6)),('-b',[6])]:
        check_windows(read(P/f'trials/098-scout{suffix}.json'),[t//512 for i in shots for t in study['shots'][f'G{i}']['pts']])
    selection={}
    occupied=set();seen=set()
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
        assert len(seq)==row['stop']-row['first']
        import timing098
        timing098.validate(seq,timing098.expand(seq))
        assert seq[0]==timing098.stamp(row['first'])
        assert row['frames']==len(timing098.expand(seq))==v['frames']
        assert len(coords['fullFrameHashes'])==len(seq)
        assert coords['pts']==seq and coords['pixels']==pixels
        unique=dict.fromkeys(p["gameCandidates"],96)
        assert len(set(coords['fullFrameHashes']))==unique[k] and len(set(pixels))==unique[k]
        assert not seen.intersection(coords['fullFrameHashes'])
        seen.update(coords['fullFrameHashes'])
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==576 and len(seen)==576 and sum(r['frames']for r in info['timing'])==1152
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[5,'위쪽을 정면으로 정할게요.','Up is straight ahead.'],[12,'벽은 어떻게 찾을까요?','How can we find the wall?'],[13,'두 점을 선으로 이어요.','Join the dots.'],[21,'두 소리를 비교해 보세요.','Compare the two sounds.'],[28,'같은 문도 음에 따라 달라요.','Same door, different notes.'],[31,'문 너비보다 길죠.','Longer than the door is wide.'],[42,'피아노에서 문까지,','From piano to door,'],[43,'문에서 사람까지 이어요.','then door to listener.'],[51,'두 길이를 더하면,','Add both lengths.'],[61,'문이 거의 정면에 왔죠?','Nearly straight ahead.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=["처음엔 피아노와 사람을 밝히고 문을 지나는 선은 숨겼다.","시작 표식 전에는 크기를 숨기고 첫 건반이 움직일 때 오른쪽 막대가 더 길어진다.","벽이 없어진 방에서 파란 점 위의 흰 삼각형과 위쪽 화살표를 나란히 본다.","건반과 점을 잇는 선이 4 m다.","왼쪽과 오른쪽 막대의 칸 수가 같다.","벽을 무시한 파란 선과 같은 양쪽 크기를 보인다.","건반에서 내려온 빨간 선이 벽을 만난다.","빨간 ×를 테두리로 짚는다.","양쪽이 똑같이 작아진다.","전체만 줄인 상태가 이어진다.","표식이 고음도 감소로 바뀐다.","같은 건반과 작아진 두 막대는 그대로다.","같은 건반에서 두 번 노란 원이 켜지고 고음 처리 표시만 바뀐다.","틈은 오른쪽인데 양쪽 막대는 아직 같다.","건반 중심에서 둥근 선이 커진다.","문 아래에서 노란 띠가 옆으로 번진다.","같은 문에서 긴 물결과 2.62 m 눈금을 본다.","실험의 낮은 음에서 파장이 문 너비보다 길다.","짧은 물결이 촘촘하고 눈금은 0.33 m다.","두 모형에서 낮은 쪽이 옆까지 더 밝게 보인다.","문 아래쪽 물결이 모서리를 지나 번진다.","평면도에서 한 걸음만큼 파란 점이 옮겨 간다. 같은 방 안의 여러 물결을 예로 든다.","한 방부터 스물네 방까지 계산 예시를 늘렸다.","피아노 오른쪽 아래의 통로를 가리킨다.","열린 곳만 노란 테두리다.","노랑이 건반부터 문 왼쪽 끝까지 간다.","초록이 문 끝에서 사람까지 간다.","위에서 보면 두 선이 한 번 꺾인다.","파란 점에서 문으로 되짚는 화살표다.","기준 삼각형 오른쪽에 문이 있다.","오른쪽 막대가 길어진다.","두 구간에 각각 2.69 m가 붙는다.","좌우 차이를 둔 채 양쪽이 짧아진다.","흰 연장선과 초록 선 사이가 약 84°다.","꺾임에 따라 고음을 덜기로 한 실험 조건이다.","파란 점이 움직이지만 건반은 제자리에 있다.","오른쪽에서 거의 정면을 거쳐 왼쪽으로 바뀐다.","문을 지날 때 이미 한 줄로 곧게 이어진다.","사람 왼쪽에 건반과 직선이 보인다.","문 너머의 두 선과 방 안의 한 선을 차례로 제시한다.","오른쪽 막대가 길다가 두 번째 음에서 왼쪽이 길다."]
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogRoom098.Run · 1080×1080 · sampled teaching poses',
                  settings='윗칸은 직접 만든 방, 아랫칸은 정면을 위로 고정한 도면이나 원리 비교다. 파동 예시는 느린 모형이다. 벽의 반사와 실내 잔향은 제외했다. 심즈 4의 내부 구현은 단정하지 않는다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(98,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/098.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(98)
    evidence=read(root/cap['path'])
    prior=root/'room-guide-9cb87affddfc2cb648407d32/frames.json'
    assert sha(prior)=='60c927d2639ae3f33396c97f3034c5c50ba6b0695674ffe5e7f72f71550ebb40'
    rec=dict(n=98,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot098.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid098.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score098.TICKS[m['id']] and m['id'] in {l['id']for l in p['lines']if l['shot'].startswith('D')}},
       extra=[dict(path=f,sha256=v,title='문을 통과하는 소리 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='Unity 시험 370장의 시점과 표식을 배열로 봤다. 수정 후 표시가 바뀐 77개 구간 표본을 담은 1, 5, 6, 8, 9쪽을 다시 확인했다. 화면과 예정된 소리의 대응을 검사했다. 실제 청취는 믹스 뒤에 한다.',
       previous=dict(guide=sha(prior),changes=['도입의 경로와 미리 켜진 좌우 표시를 제거','문짝을 돌리고 건반과 책장 보강','파장 단위와 거리 위치 조정','방 수가 늘어나는 원리도 추가']),
       guide=dict(driver=sha(P/'grid098.py'),samples=370),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/098.json',rec);print(h)
if __name__=='__main__':lock()
