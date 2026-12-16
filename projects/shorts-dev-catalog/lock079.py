import pilot079 as driver
from pilot079 import *
import narrate,grid079
import math
tested='paper079-520e739b2e26ca47'
pre='754b60b3cb4d0f798d2b550a1c78f3be4105b089a28c026fec352e10625ca8ca'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='d51dd94ccd22335738688932a121eabce1ae88ffb0402071f004e127969f224e'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/079-input-v2.json')=='9d38cdf21ada0a40bc7391169c858c8044f351d4194bf2d798915c9eac2675e2'
    assert all(sha(P/k)==v for k,v in read(P/'trials/079-input-v2.json')['inputPins'].items())
    assert cfg['model']==sha(P/'paper079.py') and cfg['route']==sha(P/'snackmesh078.py') and cfg['motion']==sha(P/'score079.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogPaper079.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot079.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==495 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid079.py')=='17b2911d7b7138f10d77de00d117d90e9b0001498d06b373c5babe5eeade305d'
    state=root/'paper-guide-d51dd94c17b2911d6f5e8975/frames.json'
    assert sha(state)=='eb2d8098d69f0995bbdf8e5a8e752a6bdb7e2cab7261e10692d8d21267c072c7'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid079.py')
    assert gallery['reviewer']==sha(P/'guide079.py') and gallery['selected']==495
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==14 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import score079 as m
    items=pilot_rows()
    source=[r for r, in grid079.trace(W/tested)]
    stats=validate_points(source,items)
    assert stats['centres']==sum(len(list(witnesses(s))) for s in items)
    end={p['id']:p for p in items if p['tick']==m.TICKS[p['id']]}
    assert set(end)==set(m.TICKS) and len(end)==99
    def data(i):return end[i]['stats']
    assert stats['centres']==1593
    assert data(21)==[1024] and 0.492<data(25)[1]<.494
    assert data(29)[1]==1 and len(set(data(36)[1:]))==1
    assert data(38)[-1]>data(38)[-2] and len(set(data(39)[1:]))==1
    assert data(43)[1]==data(42)[1] and data(43)[2]>data(42)[2]
    assert end[48]['quantity']==45 and end[50]['quantity']==2475
    assert end[53]['marks']==end[54]['marks'] and end[55]['step']==63
    assert data(75)==[5.840625]
    assert [round(k) for k in data(79)]==[6,36,54] and [round(k) for k in data(81)]==[7,36,55]
    assert data(90)==[60] and data(92)[0]<.01
    assert data(101)[:2]==[325,39] and data(101)[3:5]==[2372,54]
    assert round(data(101)[2],2)==.73 and round(data(101)[5],2)==6.72
    return dict(points=stats,sampleTable=data(25),count=end[50]['quantity'],one=data(79),
                copies=data(81),fraction=data(92)[0],maxima=data(101),
                evidence=sha(P/'trials/079-measure.json'))

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(79)
    draft=P/'drafts/079-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/079-input-v2.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/OMgQXnziN-U/evidence.json')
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
        assert len(seq)==row['stop']-row['first']==v['frames']
        assert seq==[i*256 for i in range(row['first'],row['stop'])]
        assert row['frames']==len(seq)
        assert len(coords['fullFrameHashes'])==360
        repeats=[i for i,pixel in enumerate(coords['fullFrameHashes']) if i and pixel==coords['fullFrameHashes'][i-1]]
        assert not repeats
        assert len(set(coords['fullFrameHashes']))==360-len(repeats)
        j=row['sourceOffset']
        assert coords['pts'][j:j+len(seq)]==seq
        assert len(set(coords['fullFrameHashes'][j:j+len(seq)]))==len(seq)
        assert len(set(pixels))==len(seq)
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1616 and sum(r['frames']for r in info['timing'])==1616
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[7, '표를 찾는 데도,', 'Even a table lookup'], [8, '시간이 들잖아요.', 'takes time.'], [19, '이 위치, 어떻게 구할까요?', 'How can we get that position?'], [20, '첫째, 원 한 바퀴를,', 'First, split a turn'], [26, '둘째는 직접 계산이에요.', 'Second, compute it directly.'], [27, '각도의 사인을 구하죠.', 'Take the sine of the angle.'], [28, '맨 위에서 오른쪽으로 재면,', 'Measure clockwise from the top.'], [29, '이 값이 가로 위치예요.', 'For radius one, that gives us x.'], [35, '세 줄로 놓고 보면,', 'Line up all three rows.'], [55, '화면 예순네 장을 계산해,', 'Time 64 frames.'], [61, '표가 책상에 있으면,', 'If the table is on your desk,'], [65, '컴퓨터도 자주 쓸 값을,', 'A computer keeps useful data'], [72, '읽는 순서도 섞었죠.', 'Shuffle the order of the copies.'], [80, '이번엔 표를 흩어 볼게요.', 'Now scatter the copies.'], [81, '표가 약 칠 마이크로초네요.', 'The table takes about 7 µs.'], [85, '표의 두 기록은 겹치기도 해요.', 'The table timings overlap.'], [90, '한 장에 약 만 칠천 마이크로초.', 'we have about 17,000 µs each.'], [95, '반짝하고 지나가죠?', 'The flash lasts an instant.'], [96, '짧은 효과라도 오차는 어떨까요?', 'How far off can a brief effect be?'], [99, '사인과 가장 멀어진 순간,', 'At the widest gap from sine,'], [108, '더 정확해야 한다면,', 'Need more precision?']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['노란 종이를 크게 잡아 깃발 사이에서 흔들고 네 번째 대사 뒤에는 지나간 자리를 찍었다.', '카드를 찾아가는 노란색과 선을 따라 움직이는 흰 점이 함께 보인다.', '분홍 막대 끝에서 아래로 내린 선은 같은 가로 위치에 닿는다.', '회전 속도를 유지하면서 파란 점 간격이 오른쪽 끝에서 줄고 가운데서 넓어진다.', '여덟 구간을 잘게 나눈 다음 1024칸 중 실제 82~86번을 숫자로 보여 준다.', '84번 칸을 고르면 아래에 첫 위치 0.493이 표시된다.', '반지름이 1일 때 위에서 시작한 막대가 오른쪽으로 90도 돌면 가로 위치가 1이다.', '왼쪽의 세 점을 포물선으로 잇고 오른쪽 아래로 뒤집은 곡선을 붙였다.', '같은 세로선에서 출발한 세 종이 중 아래 분홍색이 오른쪽으로 앞선다.', '90도에서 세 점이 일치하고 그 직후에는 다시 간격이 벌어진다.', '첫 칸을 확대했다. 파란 종이가 오른쪽으로 갈 동안 노란 종이가 처음 자리에 남는다.', '첫 줄 앞부분을 크게 보여 주고 45장씩 55줄로 채운다.', '일정한 줄이 흩어져 움직인다. 같은 각도 묶음을 두 번 적용했을 때 투영 위치가 일치했다.', '가로 위치를 계산하는 64개의 화면이 한 칸씩 채워진다. 그리기 비용은 뺐다.', '책상 위의 카드가 책장으로 갔다가 다시 돌아온다.', '가까운 칸에 둔 카드와 멀리서 가져오는 카드를 나눠 보였다. 접근 시간의 비유다.', '다섯 종이가 한 표에 이어졌다가 하나씩 나눠 가진다. 읽는 순서를 바꾸자 끝 두 줄이 교차한다.', '실제 기록 31개의 순서를 정렬한 뒤 16번째 기둥이 노랗게 표시된다.', '색 막대의 오른쪽 끝을 가리지 않고 5.84, 36.34, 53.88을 썼다.', '여러 벌에서 7.26인 표가 가장 짧게 나왔다. 참고작의 반대 결과를 아래쪽에 따로 밝혔다.', '양쪽 기록의 겹치는 구간을 흰 선 두 개로 표시했다.', '한 화면 한 칸씩 60칸을 채운다. 1초를 나누면 한 화면에 약 16667마이크로초다.', '앞쪽 1%를 확대한 아래 막대 안에 사인 계산 시간 약 55마이크로초가 들어온다.', '가운데의 양옆 120픽셀에 눈금을 찍고 양쪽 끝까지 움직인다.', '최대 오차의 두 순간을 따로 확대했다. 윗줄은 한 칸 미만이고 아래쪽은 일곱 칸에 가깝다.', '두 깃발과 색종이로 돌아와 이번에 가장 짧은 시간과 1픽셀 미만 오차를 함께 보였다.', '직접 계산한 사인의 시간과 오차를 보이며 정밀도가 더 중요할 때로 선택 기준을 넓힌다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogPaper079.Run · 1080×1080 · sampled teaching poses',
                 settings='회전 점, 같은 위상, 첫 칸의 확대, 표 한 벌과 여러 벌, 31회 중간값과 각 방식의 최대 오차')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(79,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/079.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(79)
    evidence=read(root/cap['path'])
    probe=root/'paper079-c11f383310cbfa1c-record.json'
    assert sha(probe)=='40e71c2dfc07648a935c3aa5aa61daf2c0874abe61944ca71874277d66350598' and read(probe)['geometry']==evidence['geometry']
    import json
    prior=W/'paper079-c11f383310cbfa1c.jsonl'
    assert sha(prior)==read(probe)['config']['score']
    index={(m['id'],m['tick']):i for i,m in enumerate(pilot_rows())}
    current=pilot_rows()
    same=0
    for j,row in enumerate(prior.read_text().splitlines()):
        old=json.loads(row)
        pos=index[old['id'],old['tick']]
        if old==current[pos]:
            assert read(probe)['frames'][j]==evidence['frames'][f'{pos:05}.png']
            same+=1
    assert same>145
    assert sha(root/'signs-17b2911d.jpg')=='459de8a034930430bdfc4f10eda9867d65b971a16f6e56206fe1b9b3c0551698'
    metrics['identicalProbeFrames']=same
    rec=dict(n=79,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot079.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid079.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score079.TICKS[m['id']] and m['id'] in score079.ENDS},
       extra=[dict(path=f,sha256=v,title='가로 위치 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 시험 198장에서 막대 길이가 글자에 가리는 지점과 너무 작은 첫 줄을 확인했다. 폭과 눈금 방향을 고치고 첫 다섯 장을 확대했다. 495장의 수정 표본과 큰 화면 12개에서 누락된 기호를 찾아 글자를 수정했다. 바뀐 다섯 표본 시트와 큰 화면 12개를 다시 확인했다.',
       details=dict(file='signs-17b2911d.jpg',sha256='459de8a034930430bdfc4f10eda9867d65b971a16f6e56206fe1b9b3c0551698'),
       previous=dict(probe=probe.name,probeSha=sha(probe),guide='0f3ade20a1be69833c2a06c62a373bc0e39e464d620aa95a31123113f05df4cc'),
       guide=dict(driver=sha(P/'grid079.py'),samples=495),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/079.json',rec);print(h)
if __name__=='__main__':lock()
