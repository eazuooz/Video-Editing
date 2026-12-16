import pilot087 as driver
from pilot087 import *
import narrate, grid087
import math
tested='corner087-6b467ac8c9f8ec23'
pre='f971e3ca7cd0faafdc51c858786cd7ff7bca314547381950215cb37a2052dbe7'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='b842bb81e6cda14db8af9103e218328bd09c4a681847d450ac59043d08f178ec'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/087-input-v2.json')=='e029db6c80dd0698c62ed2ca1cab503dcbf6120544fcd2e19ec5b7e2605c0c1a'
    assert all(sha(P/k)==v for k,v in read(P/'trials/087-input-v2.json')['inputPins'].items())
    assert cfg['model']==sha(P/'corner087.py') and cfg['route']==sha(P/'snackmesh078.py') and cfg['motion']==sha(P/'score087.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogCorner087.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot087.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==395 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid087.py')=='7f7068a076d3c8521bb32b00ee6c95a2b65614d797b54046c260ae42e2f05800'
    state=root/'corner-guide-b842bb817f7068a07c6e750f/frames.json'
    assert sha(state)=='07f18107de0053324b9201aa28ed4568efe108be7f4d9c4573b20ae7ecbd95a8'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid087.py')
    assert gallery['reviewer']==sha(P/'guide087.py') and gallery['selected']==395
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==11 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from corner087 import experiment,Photo
    stats=read(root/(tested+'-record.json'))['stats']
    assert stats['centres']==stats['verifiedPixels']==1580 and stats['frames']==395
    assert stats['lensesVisible']==440 and stats['maxError']<.001
    measures=experiment()
    assert measures==read(P/'drafts/087-shot-study.json')['experiment']
    short=Photo(incoming=1,back=1).photo(14,5)
    assert short['accepted'] and short['age']==3 and short['record']==12
    return dict(clock=measures,fast=short,unity=stats)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(87)
    draft=P/'drafts/087-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/087-input-v2.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/OMgQXnziN-U/evidence.json')
    from select087 import check_windows
    meta=read(P/'trials/087-scout.json')
    events=root/'motion-d1bce29de59da65a/study.json'
    assert sha(events)=='d8690a65f77f67389262895e18d009e8fbc2520115945fd7cff18e6522c82662'
    check_windows(meta,[t//256 for v in study['shots'].values() for t in v['pts']])
    assert sha(D/'game/OMgQXnziN-U/game.mp4')==source['sha256']=='5499193904a0d7c611e63be233760db908098dbd1eabd128e861441dd19e602d'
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
        assert len(seq)==row['stop']-row['first']
        import timing087
        timing087.validate(seq,timing087.expand(seq))
        assert seq[0]==timing087.stamp(row['first'])
        assert row['frames']==len(timing087.expand(seq))==v['frames']
        assert len(coords['fullFrameHashes'])==len(seq)
        repeats=[i for i,pixel in enumerate(coords['fullFrameHashes']) if i and pixel==coords['fullFrameHashes'][i-1]]
        assert not repeats
        assert len(set(coords['fullFrameHashes']))==len(seq)-len(repeats)
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)
        assert [idx for idx in range(1,len(pixels)) if pixels[idx]==pixels[idx-1]]==([64] if k=='G2' else [])
        assert len(set(pixels))==len(pixels)-int(k=='G2')
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==984 and sum(r['frames']for r in info['timing'])==984
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[1, '발판 틈으로 제가 보이죠?', 'You see me through the gap.'], [2, '저도 여러분을 봤을까요?', 'Can I see you too?'], [3, '사진 술래잡기로 알아보죠.', "Let's try photo tag."], [6, '렌즈 가운데 흰 점을 보세요.', 'Watch the white dot on each lens.'], [8, '노랑이의 흰 점이 보여요.', "Yellow's dot comes into view."], [10, '아직 흰 점이 안 보여요.', 'The dot is still hidden.'], [11, '같은 틈인데 왜 다르죠?', "Why? It's the same gap."], [16, '그런데 온라인 게임에선,', 'In online games,'], [17, '서로 다른 순간을 볼 수 있어요.', 'each screen can show a different time.'], [18, '파랑이가 키를 누르면,', 'Blue presses a key.'], [19, '내 화면엔 미리 그려 줘요.', 'Blue sees the predicted move.'], [20, '노랑이는 소식을 기다리죠.', 'Yellow waits for the update.'], [21, '처음 본 순간을 영으로 놓고,', 'Set the first glimpse to zero.'], [23, '일 초에 육십 장으로 볼게요.', 'Sixty frames per second here.'], [24, '이 실험에선 파랑이 입력이,', "In our test, Blue's input"], [30, '두 칸, 세 칸, 한 칸,', 'Two ticks, three, then one.'], [34, '핑은 신호가 서버까지 갔다,', 'Ping is the time to the server'], [39, '오는 길은 한 칸이죠.', 'One tick on the way back.'], [45, '피커스 어드밴티지라고 해요.', "that's peeker’s advantage."], [46, '먼저 가면 늘 유리할까요?', 'Always better to go first?'], [49, '시계가 열둘을 가리킬 때,', 'When the clock hits twelve,'], [53, '열여섯에 사진을 찍어요.', 'Take a photo at sixteen.'], [54, '여섯 칸 늦게 보니까,', 'The view is six ticks late.'], [55, '열에서 본 모습이 남죠.', 'It captures the pose at ten.'], [56, '숨었는데 찍혔죠?', 'Caught after hiding?'], [62, '사진에 담긴 건,', 'The photo shows'], [63, '파랑이의 시각으로 열이에요.', 'Blue at tick ten.'], [64, '서버까지 두 칸 걸렸으니,', 'It took two ticks to arrive.'], [65, '열둘에 이 자리를 기록했죠.', 'The server logged it at twelve.'], [66, '열아홉보다 일곱 칸 전이에요.', 'Seven ticks before nineteen.'], [68, '흰 점이 보여요.', 'The white dot is visible.'], [70, '이렇게 옛 기록으로 판정하는 게,', 'Judging from past positions'], [71, '지연 보상의 한 예예요.', 'is one form of lag compensation.'], [79, '아까 왕복 두 칸일 땐,', 'With a two-tick round trip,'], [80, '표시 한 칸까지 셋이면 돼요.', "add one for display. That's three."], [82, '일곱 칸까지 허용하면,', 'If we allow seven,'], [83, '노랑이 사진도 인정되지만,', "Yellow's photo counts too."], [84, '아까 먼저 봤던 파랑이는,', 'But Blue, who saw first,'], [85, '숨고 나서도 찍히는 거예요.', 'gets caught after hiding.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['파랑이 머리가 위쪽으로 올라갈 때 왼쪽에서 노랑이의 흰 점이 먼저 열린다.', '위에서 본 파랑이는 움직이고 오른쪽 노랑이는 서 있다.', '벽 끝에서 흰 점이 열린 순간을 두 화살표가 짚는다.', '오른쪽은 같은 순간에 흰 점이 보이지 않는다.', '한 시각으로 고정하면 두 점을 이은 선이 벽에 걸린다.', '벽을 벗어나자 두 화면에 보임 표시가 함께 뜬다.', '오른쪽이 가려진 동안 왼쪽 점이 열린다.', '내 입력으로 파랑이가 이동한 뒤에도 오른쪽은 가려져 있다.', '0으로 맞춘 다음 60개 칸 중 하나만 노랗다.', '2에서 첫 두 칸에 색이 들어온다.', '5에서 세 번째부터 다섯 번째까지 초록빛으로 채워진다.', '6에서 마지막 칸과 노랑이 시점이 열린다.', '여섯 칸이 세 색으로 채워진다.', '60칸 중 여섯 칸을 표시한다.', '노랑이에서 서버로, 다시 반대로 움직이는 두 화살표가 있다.', '세 줄 가운데 왕복 6칸이 강조되고 결과는 여섯 장이다.', '왕복 2칸 줄로 강조가 옮겨지고 편도는 1칸이다.', '첫 줄은 4장에서 보이고 마지막 줄은 9장째가 지난 뒤 열린다.', '파랑이 쪽에서만 흰 점이 보인다.', '6에서 오른쪽까지 열린다.', '파랑이가 끝까지 갔다가 되돌아온다.', '시계 12부터 파랑이 화면의 점이 사라진다.', '화면 시각이 6에서 9까지 바뀌는 동안 오른쪽의 흰 점은 남아 있다.', '시계 16에서 번쩍이는 테두리와 16 - 6 = 10이 나온다.', '사진이 고정되고 표시한 시각이 16에서 19까지 옮겨 간다.', '19에서 서버가 본 위치는 가려졌다.', '오른쪽 사진에서만 흰 점이 보인다.', '10에 전달 두 칸을 더한 식이 보인다.', '왼쪽에 적용한 기록이 19에서 12로 바뀌자 사진과 같아진다.', '두 위치의 렌즈가 같은 자리에 보이고 사진을 인정한다.', '두 렌즈와 19 - 7 = 12를 같은 화면에 둔다.', '가장 오래된 시각을 14로 옮기면 왼쪽 렌즈가 사라진다.', '19에서 다섯을 뺀 자리에 14가 강조된다.', '사진 쪽 점만 남아서 탈락한다.', '시각 15에서 3칸 전인 12를 확인할 수 있다.', '한도 7에서 다시 12가 강조되고 왼쪽에 흰 점이 들어온다.', '양쪽 점이 열렸다가 돌아가면서 왼쪽 점만 먼저 사라진다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogCorner087.Run · 1080×1080 · sampled teaching poses',
                 settings='공원 벽과 두 렌즈 중심, 60Hz 시계와 사진 전송을 비교한다. 화면 속 발췌는 현상 설명용이다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(87,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/087.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(87)
    evidence=read(root/cap['path'])
    probe=root/'corner087-b57eeb78ad7c8675-record.json'
    assert sha(probe)=='5dd7e2c3c2ee3d044540dd54940f528c9edbb464fca27ad307902a961d668bf9'
    assert read(probe)['geometry']==evidence['geometry']
    previous=root/'corner-guide-b842bb811a53c9067c6e750f/frames.json'
    assert sha(previous)=='5e78e0f5e83a1dc534e50ba9a55ca0fd354dcc9d858573dcd1b09c5a9d6124b9'
    assert read(previous)['inputs']==evidence['report']
    checked=P/'trials/087-guide-readback.json'
    assert sha(checked)=='52f95491f6d360ef0d1ffa7bc4dfabaea16da7b892ff1fc54e2068038ae07adb'
    assert sha(root/'changed-bars-v2.jpg')==read(checked)['review']
    rec=dict(n=87,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot087.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid087.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score087.TICKS[m['id']] and m['id'] in score087.ENDS},
       extra=[dict(path=f,sha256=v,title='모퉁이 사진 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 회의 395장 중 끝 장면 37장을 표본으로 확인하고 렌즈를 키워 다시 찍었다. 두 번째 395장의 중심 1580곳을 대조하고 시계와 시점 표식을 담은 시트 11장을 봤다. 뺄셈 부호와 시각 설명을 고쳐 299장에 들어가는 39개 모양을 다시 대조했다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),guide=sha(previous)),
       guide=dict(driver=sha(P/'grid087.py'),samples=395),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/087.json',rec);print(h)
if __name__=='__main__':lock()
