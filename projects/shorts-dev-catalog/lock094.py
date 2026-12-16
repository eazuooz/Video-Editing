import pilot094 as driver
from pilot094 import *
import narrate, grid094
import math
tested='pantry094-450966e1105b2f5f'
pre='a3d8cb0f942cd488584548a45df50b16604c60a936798f661f31580efa5e2d18'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='32015d6c5ec243049d67a28094835f31d7a2bd6593f1b600a30c1b96cacc350b'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/094-input-v2.json')=='914dbb764fb80dd127ffa260c89a8f0028b0b23bfc070048d1567d1a90805128'
    assert all(sha(P/k)==v for k,v in read(P/'trials/094-input-v2.json')['inputPins'].items())
    assert cfg['model']==sha(P/'slots094.py') and cfg['route']==sha(P/'kitchen094.py') and cfg['motion']==sha(P/'score094.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogPantry094.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert cfg['driver']==sha(P/'pilot094.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==290 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid094.py')=='d4d76140e540cbff08e66d21c8561a717dc484ab993406c200b10698cc3d7549'
    state=root/'pantry-guide-32015d6cd4d76140f08a2800/frames.json'
    assert sha(state)=='7d1581561de9de27b36be703573f9788b1f521a57cf9b2c64f09223aef83aa71'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid094.py')
    assert gallery['reviewer']==sha(P/'guide094.py') and gallery['selected']==290
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==9 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from score094 import TICKS,pose
    stats=read(root/(tested+'-record.json'))['stats']
    assert stats['checks']==1740 and stats['worst']<.001 and stats['minMargin']>70
    def end(k):return pose(k,TICKS[k])
    assert end(14)['spot']==[1,0] and math.dist(end(17)['spot'],[2,1])<.001
    assert end(25)['door']==1 and math.dist(end(25)['hand'],end(25)['bread'])>.34
    assert end(26)['hand']==end(26)['bread'] and end(26)['door']==0
    assert [end(k)['food']for k in (24,25,26,27,36,37,38)]==[0,0,0,1,1,1,0]
    assert end(38)['bread']==end(37)['bread']!=end(36)['bread']
    assert end(51)['blocked'] and not end(52)['blocked']
    assert [end(k)['energy'] for k in (41,42,51,52,53,54)]==[0,2,0,0,0,2]
    return dict(unity=stats,old=end(14)['spot'],new=end(17)['spot'],
        board=end(36)['bread'],plate=end(37)['bread'],rest=end(54)['energy'])


def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(94)
    draft=P/'drafts/094-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/094-input-v2.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/waRf3Xnc0Ys/evidence.json')
    from select094 import check_windows
    meta=read(P/'trials/094-scout.json')
    events=root/'motion-ae00681a6c7550dc/study.json'
    assert sha(events)=='2db64a9a9183427e61de7bb1b052b4e257f8349a368a6b970c7f825aa8976410'
    check_windows(meta,[t//512 for v in study['shots'].values() for t in v['pts']])
    assert sha(D/'game/waRf3Xnc0Ys'/source['name'])==source['sha256']=='4e12773858f2b9a4f0ffec6b5bee063e9da4aa2c06139c34708dc1b7cb1e757e'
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
        import timing094
        timing094.validate(seq,timing094.expand(seq))
        assert seq[0]==timing094.stamp(row['first'])
        assert row['frames']==len(timing094.expand(seq))==v['frames']
        assert len(coords['fullFrameHashes'])==len(seq)
        assert coords['pts']==seq and coords['pixels']==pixels
        unique=dict(G1=59,G2=60,G3=63,G4=61,G5=64,G6=62)
        assert len(set(coords['fullFrameHashes']))==len(set(pixels))==unique[k]
        assert not seen.intersection(coords['fullFrameHashes'])
        seen.update(coords['fullFrameHashes'])
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==429 and len(seen)==369 and sum(r['frames']for r in info['timing'])==858
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[2, '처음 보는 냉장고인데,', 'Even with a new fridge,'], [5, '가운데를 목표로 삼으면,', 'Aim for its center,'], [13, '그런데 바닥에만 표시한 뒤,', 'Mark only the floor.'], [15, '표시는 문 옆에 남겠죠.', 'The mark is now on the side.'], [16, '반대로 문에 표시를 붙이면,', 'Attach it to the fridge,'], [22, '문을 열고 손을 뻗죠.', 'Open the door and reach in.'], [24, '아직 손도 안 닿았는데,', 'Before even touching it,'], [25, '빵을 세면 이상하죠?', 'why count a slice?'], [28, '마지막 줄은 이렇게 쓰죠.', 'That fills the last line.'], [30, '조리대 쪽지는 다르게 써요.', 'Change the counter note.'], [31, '조리대 앞에 서라고요.', 'Stand by the counter.'], [38, '손에 든 빵은 이제 없죠.', 'Now the hand is empty.'], [43, '주민은 뭘 새로 배웠을까요?', 'What did the resident learn?'], [46, '이 순서는 바뀌지 않았죠.', 'Same three steps.'], [47, '다만 앉는 동작 자체는,', 'The sitting motion itself'], [48, '미리 만들어 둬야 해요.', 'has to exist first.'], [50, '저 자리를 쓰지 못하니,', 'That spot is taken,'], [51, '앉지도, 쉬지도 못하죠.', 'so no seat and no rest.'], [56, '냉장고와 조리대와 의자,', 'Fridge, counter, stool.'], [63, '그래서 주민은 순서만 읽고,', 'So keep the steps the same.'], [64, '쓰는 법은 가구에 붙여요.', 'Let each object explain how.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['초록 옷 주민이 오른쪽에서 걸어와 노란 원 위에 선다.', '붉은 선의 끝은 냉장고 안이다. 발은 문 앞에 남는다.', '가까이 본 문과 발 사이에는 중심까지 갈 공간이 없다.', '아래쪽 냉장고 쪽지에 세 줄이 생긴다.', '문 앞, 꺼내기, 빵 한 개를 차례로 밝힌다.', '문 앞 바닥에 발 모양 두 개가 찍힌다.', '노란 화살표의 머리가 문을 향한다.', '냉장고만 돌리면 발이 빨갛게 남고 새 자리는 오른쪽에 보인다.', '발과 문이 서로 다른 방향을 향한다.', '다시 시작하면 발과 화살표가 함께 90도 돈다.', '초록 주민에서 문 앞 칸까지 선이 이어진다.', '선이 짧아지고 발이 박스에 멈춘다. 몸은 문을 향한다.', '둘째 줄을 밝히고 손이 손잡이로 간다.', '문이 왼쪽으로 열려 안쪽 선반이 보인다.', '손이 빵에 닿기 전이다. 실제 0과 너무 일찍 센 1을 비교한다.', '빵이 손으로 옮겨지고 문이 닫힌다.', '닫힌 문 앞에서 한 개로 바뀐다.', '아래쪽 세 번째 줄이 민트색이 된다.', '조리대 쪽지와 그 앞의 노란 발이 나타난다.', '제자리에서 왼쪽으로 몸을 돌린다.', '왼쪽으로 걸어가 조리대 앞 칸에 선다.', '손이 위쪽으로 움직이고 빵이 도마로 향한다.', '모자 옆으로 빵이 보이며 도마에 닿는다.', '노란 원이 오른쪽 접시까지 이동한다.', '손이 돌아와도 원은 접시에 남는다.', '왼쪽 의자가 생기며 의자 옆에 자리를 표시한다.', '발이 조리대를 떠나 노란 칸에 닿은 뒤 주민이 앉는다.', '앉은 뒤 두 칸이 밝아진다.', '의자를 그대로 두고 공통 세 줄을 읽는다.', '서 있는 자리와 앉는 동작, 결과의 줄을 구분한다.', '같은 세 줄이 다시 보인다.', '서 있던 주민이 무릎을 접어 의자에 앉는다.', '조건을 바꿔 파란 주민이 먼저 선다.', '초록 주민은 그 앞에 멈추고 기운이 비어 있다.', '파란 주민이 오른쪽으로 나간 뒤 자리가 노란색으로 돌아온다.', '초록 주민이 빈자리까지 가서 돌아앉는다.', '앉은 뒤 기운이 0에서 2로 바뀐다.', '아래 세 이름과 위 세 물건을 연결한다.', '세 물건의 사용법은 각각 다르다.', '주민 쪽 목록에 세 가지 이름을 하나씩 더한다.', '새 의자가 생기자 네 번째 이름이 붙는다.', '물건 이름에서 자리, 동작, 결과로 돌아온다.', '가구 세 곳의 사용법과 걸어오는 주민을 같이 보여 준다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogPantry094.Run · 1080×1080 · sampled teaching poses',
                  settings='윗칸은 주민의 손과 발, 아래는 물건에 붙인 쪽지와 자리를 보여 준다. 심즈 2의 내부 구현을 단정하지 않는다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(94,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/094.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(94)
    evidence=read(root/cap['path'])
    prior=root/'pantry-guide-708ade2a6cac749ef08a2800/frames.json'
    assert sha(prior)=='50189eebecfde3d8547495ba5634f2b77952a18b16c291268e72ce2172b99597'

    rec=dict(n=94,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot094.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid094.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score094.TICKS[m['id']] and m['id'] in {l['id']for l in p['lines']if l['shot'].startswith('D')}},
       extra=[dict(path=f,sha256=v,title='부엌과 가구 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='두 번의 시험 촬영에서 각각 290개 시점을 살폈다. 냉장고에서 꺼낸 빵이 도마와 접시를 거친다. 먼저 온 주민이 있을 땐 기운이 그대로다.',
       previous=dict(guide=sha(prior),changes=['손이 닿기 전의 간격 확대','도마 위의 빵을 가리지 않도록 카메라 이동','의자 표식과 글자 분리','사용법 요약의 중복 쪽지 제거']),
       guide=dict(driver=sha(P/'grid094.py'),samples=290),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/094.json',rec);print(h)
if __name__=='__main__':lock()
