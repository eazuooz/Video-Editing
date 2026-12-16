import pilot096 as driver
from pilot096 import *
import narrate, grid096
import math
tested='cart096-d1ec95c3efc5219f'
pre='825367e42487f8abe206d894e9bf44825d89dae4cd092d2d42111b4878d87e4c'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='7e732fe39ae7bfe88cf0969ebd9241dfbb324a32277a71082d3e19231d06102d'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/096-input-v1.json')=='0fc70477bcc84d0d9ea35dd2930270ec42645476ff64d7d99ed0adefa36976bd'
    assert all(sha(P/k)==v for k,v in read(P/'trials/096-input-v1.json')['inputPins'].items())
    assert cfg['model']==sha(P/'rail096.py') and cfg['route']==sha(P/'wagon096.py') and cfg['motion']==sha(P/'score096.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogCart096.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert cfg['driver']==sha(P/'pilot096.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==350 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid096.py')=='7d4f2b026af0c43c77b88ea15fbc1223b3577c3378a0c7c6880e82e5e36ebc27'
    state=root/'cart-guide-7e732fe37d4f2b02ae7b0f6e/frames.json'
    assert sha(state)=='308ffd95bb1b27aa1157216d55fad4188528a6a57448c72c3ddda911554d302f'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid096.py')
    assert gallery['reviewer']==sha(P/'guide096.py') and gallery['selected']==350
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==10 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    from score096 import TICKS,pose
    stats=read(root/(tested+'-record.json'))['stats']
    assert stats['checks']==2100 and stats['worst']<.001 and stats['minMargin']>62
    def end(k):return pose(k,TICKS[k])
    assert end(2)['angle']==end(3)['angle'] and end(2)['travel']<end(3)['travel']
    assert end(6)['x']==end(6)['other']
    assert abs(end(27)['angle']-2*math.pi)<1e-7
    assert end(41)['front']>end(41)['head'] and end(54)['rear']==0
    assert end(57)['lift']>.4 and end(57)['travel']==0
    assert end(63)['x']==end(63)['other']
    x=end(67)
    assert x['travel']==4 and x['other']+1.92==2 and x['force']==100
    return dict(unity=stats,travel=end(3)['travel'],circumference=end(27)['travel'],
        gap=end(57)['lift'],twoSeconds=[x['travel'],x['other']+1.92])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(96)
    draft=P/'drafts/096-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/096-input-v1.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/MKi0sz3Nso4/evidence.json')
    from select096 import check_windows
    meta=read(P/'trials/096-scout.json')
    events=root/'motion-7be6c7764c8a23d0/study.json'
    assert sha(events)=='f98ea6be426deb04d82bc33d9e757ea5594aef5f6b693abaebaa5153e93d892e'
    check_windows(meta,[t//1001 for v in study['shots'].values() for t in v['pts']])
    assert sha(D/'game/MKi0sz3Nso4'/source['name'])==source['sha256']=='c3fd5099da27009bb53a6b3a544db30913ab329094e37188fbd327abd8fd80ea'
    selection={}
    occupied=set();seen=set()
    assert study['scale']==30000 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*30000)<=pts<round(z*30000)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        row,=[r for r in info['timing'] if r['shot']==k]
        assert (seq[0],seq[-1],len(seq))==(row['firstPts'],row['lastPts'],row['sourceFrames'])
        assert len(seq)==row['stop']-row['first']
        import timing096
        timing096.validate(seq,timing096.expand(seq))
        assert seq[0]==timing096.stamp(row['first'])
        assert row['frames']==len(timing096.expand(seq))==v['frames']
        assert len(coords['fullFrameHashes'])==len(seq)
        assert coords['pts']==seq and coords['pixels']==pixels
        unique=dict(G1=84,G2=84,G3=96,G4=95,G5=83,G6=84)
        assert len(set(coords['fullFrameHashes']))==unique[k] and len(set(pixels))==unique[k]-(k=='G6')
        assert not seen.intersection(coords['fullFrameHashes'])
        seen.update(coords['fullFrameHashes'])
        assert sha((root/info['closeups']).parent/(k+'.jpg'))==row['panel']
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==528 and len(seen)==526 and sum(r['frames']for r in info['timing'])==1056
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[[1, '기둥이 뒤로 휙휙 지나가죠?', 'See the pillars rush past?'], [2, '이제 바퀴만 멈춰 볼게요.', 'Now freeze just the wheels.'], [3, '어떻게 계속 가는 걸까요?', 'Why does it keep moving?'], [4, '제가 만든 수레로 볼게요.', 'Watch my two carts.'], [5, '아래쪽 바퀴를 숨겨도,', 'Hide the lower cart’s wheels.'], [6, '노란 선에 같이 도착하죠.', 'Both reach the line together.'], [7, '침목이 발밑으로 지나가죠?', 'Watch the ties sweep past.'], [8, '길부터 정했기 때문이에요.', 'I gave them a path first.'], [10, '그 점에 수레를 붙인 거예요.', 'The cart follows that dot.'], [14, '앞뒤에 선을 하나씩 내려요.', 'Cast one at each end.'], [15, '앞만 높으면 수레가 기울죠.', 'Higher in front? It tilts.'], [18, '옆에선 금방 지나가잖아요.', 'It flashes by from the side.'], [19, '위에선 수레가 옆으로 미끄러지죠?', 'See it skid around the bend?'], [20, '앞을 돌리는 걸 빼먹었네요.', 'It forgot to turn.'], [21, '길을 따라 앞도 돌려 줄게요.', 'Point it along the path.'], [22, '이제 바퀴도 돌려야겠죠?', 'What about the wheels?'], [23, '미끄러지지 않는다면,', 'With no slipping,'], [24, '간 거리만큼 돌면 돼요.', 'spin to match the distance.'], [26, '둘레가 이 미터쯤이니까,', 'It’s about 2 m around.'], [27, '그만큼 가면 한 바퀴죠.', 'Go that far for one turn.'], [28, '뒤 칸도 같은 선로를 따라가죠?', 'The next car follows, too.'], [29, '굽은 길에 점을 세 개 찍고,', 'Set three points on a bend.'], [30, '꺾인 곳을 부드럽게 이어요.', 'Smooth out the sharp corner.'], [31, '이런 곡선을 스플라인이라고 해요.', 'This curve is a spline.'], [32, '뒤 칸은 같은 길 위에,', 'Place the next cart'], [33, '일정한 간격을 두고 놓아요.', 'a fixed distance back.'], [35, '새로 생긴 턱을 무시해 버려요.', 'and it ignores a new bump.'], [37, '닿은 높이로 바로 올리면요?', 'Lift it straight to the hit?'], [38, '짐까지 덜컥 들리잖아요.', 'The load jolts up too.'], [40, '사이에 스프링을 끼워요.', 'Add springs under the load.'], [43, '나무가 뒤로 휙 지나가죠?', 'The trees flash past.'], [44, '수레는 턱을 금방 넘지만,', 'The cart clears the bump,'], [45, '짐은 계속 출렁이죠.', 'but the load still bobs.'], [46, '스프링이 짐을 되돌릴 때,', 'As the spring pulls it back,'], [47, '반대로 힘을 줘서 진동을 줄여요.', 'oppose motion to damp it.'], [50, '바퀴가 수레를 민다면요?', 'What if the wheels drive it?'], [55, '바퀴가 땅에 닿는지도 봐요.', 'Does each wheel touch?'], [60, '평지에서 이 힘만 비교할게요.', 'Isolate that push on level ground.'], [61, '같은 곳에서 출발하는데,', 'Start them at the same spot.'], [62, '아래에만 짐을 실었어요.', 'Load only the bottom one.'], [63, '속도를 정하면 나란히 가죠.', 'Set equal speeds. They tie.'], [66, '둘 다 멈춘 상태에서 다시,', 'Again, both start at rest.'], [67, '이 초 동안 밀어 볼게요.', 'Push for two seconds.'], [68, '빈 수레는 사 미터를 갔는데,', 'The empty cart goes 4 m.'], [69, '질량이 두 배면 절반만 가죠.', 'Double the mass, go half as far.'], [70, '기차가 가고 길만 남았죠?', 'Only the track is left.'], [74, '힘과 질량으로 거리를 구해요.', 'Use force and mass to get distance.'], [76, '바퀴가 도는 모습만 멈췄죠.', 'Only the wheel animation.']]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=['위에서 표시한 앞바퀴가 더 돌지 않아도 아래 수레가 오른쪽으로 움직인다.', '두 화면의 수레가 같이 움직이고 아래 바퀴 그림만 중간에 사라진다.', '위아래의 중심선이 나란히 금색 도착점에 닿는다.', '아래 침목 가운데 민트색 선이 왼쪽부터 늘어난다.', '아래 점이 오른쪽으로 이동하고 위에는 같은 길을 지나는 짐수레가 보인다.', '앞쪽만 바닥이 올라오며 바퀴 아래의 노란 점이 위로 간다.', '오른쪽 선 끝이 내려와 턱에 닿으면 흰색에서 노랑으로 변한다.', '앞뒤 두 점이 다른 높이로 보이고 적재함 오른쪽이 올라온다.', '양쪽 바닥이 같이 올라가도 짐은 기울지 않는다.', '곡선의 가운데로 내려갈 때 수레 앞은 오른쪽으로 고정된다.', '수레가 가운데를 통과하면서 화살표가 아래, 오른쪽, 위 순서로 향한다.', '아래 확대한 앞바퀴에서 노란 점은 위쪽에 머문다.', '흰 점부터 그린 선이 길어지면서 앞바퀴의 노란 점이 회전한다.', '노란 점이 오른쪽을 거쳐 아래로 가며 약 1 m가 표시된다.', '표시가 2.01 m에 닿을 때 점은 다시 꼭대기에 놓인다.', '가운데 낮은 점과 양쪽 높은 점 사이가 직선으로 연결된다.', '아래 그림에서 같은 점을 이은 선의 가운데 꺾임이 부드러워진다.', '앞뒤가 서로 다른 각도로 꺾이며 같은 굽이를 차례로 지난다.', '민트색 선은 수평으로 남고 새로 솟은 턱과 겹친다.', '원 안에서 앞바퀴의 아랫부분이 턱 속으로 들어간다.', '앞쪽 바퀴를 들어 올리면서 적재함과 상자가 바로 기울어진다.', '앞바퀴가 오르며 노란 스프링 길이가 짧아진다.', '짐받이와 축 사이에 양쪽 노란 스프링이 보인다.', '앞축에 표시한 원이 올라간 뒤 흰 원과 적재함이 올라간다.', '턱이 왼쪽으로 지나간 뒤에도 주황 점이 위아래로 움직인다.', '주황 점이 기준선 쪽에 가까워지며 진동 폭이 작아진다.', '위에서 본 수레의 출발점 뒤로 노란 선이 길어진다.', '정지한 수레에 오른쪽으로 향하는 민트 화살표가 보인다.', '앞뒤 두 바퀴를 각각 원으로 표시하고 오른쪽만 더 높아진다.', '앞바퀴가 올라간 동안 뒷바퀴는 평지 위에 남아 있다.', '아래 확대 장면에서 민트색 세로선이 닿는 바닥이 보인다.', '지지대에 뜬 수레의 바퀴가 돌고 바닥과 바퀴 사이 주황색 틈이 보인다.', '바닥을 가리키는 왼쪽 화살표 뒤로 바퀴 쪽 오른쪽 화살표가 나타난다.', '평평한 바닥 위에서 오른쪽을 향하는 화살표만 남는다.', '같은 위치에 놓은 두 수레 중 아래에만 상자와 통이 실렸다.', '노란 세로선이 나란한 채 같은 거리 4 m를 이동한다.', '두 수레가 멈춰 있다가 시작하고 같은 힘을 받는 동안 위쪽이 더 앞선다.', '윗수레가 4 m 지점에 닿을 때 아랫수레는 2 m 지점에 있다.', '초시계가 0에서 2까지 가는 동안 양쪽 거리 차이가 벌어진다.', '상단과 하단의 4 m와 2 m 표기가 남고 중심선은 두 눈금 차이다.', '오른쪽으로 수레가 떠나고 두 화면에서 트인 선로가 보인다.', '화물의 유무에 따라 아래쪽 중심선이 느리게 진행한다.', '앞바퀴의 점은 맨 위에 고정되고 수레 본체만 오른쪽으로 이동한다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogCart096.Run · 1080×1080 · sampled teaching poses',
                  settings='별도 수레의 위치와 회전, 접지, 짐을 측정한다. 위아래 대조 시 같은 배율을 쓰고, 확대 화면은 점과 선으로 표시한다. 원작의 내부 구현을 가정하지 않는다.')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(96,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/096.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(96)
    evidence=read(root/cap['path'])
    prior=root/'cart-guide-7e732fe3c353db2eae7b0f6e/frames.json'
    assert sha(prior)=='86d1a5e0ca54c662ff358f6497b53c0fa596f22743a4b9b79a2ce413b43ffb11'

    rec=dict(n=96,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot096.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid096.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score096.TICKS[m['id']] and m['id'] in {l['id']for l in p['lines']if l['shot'].startswith('D')}},
       extra=[dict(path=f,sha256=v,title='수레와 접지 실험 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='Unity 시연 350장을 배열로 보고 보강한 화면에서 열두 지점을 다시 비교했다. 같은 속도에서는 같이 가고 수평으로 같은 힘만 주면 두 배 질량의 수레는 절반만 간다.',
       previous=dict(guide=sha(prior),changes=['노란 방향 화살표 대비','직선과 곡선 위의 안내선','뒤 스프링의 변위 그래프','앞바퀴 확대 제목']),
       guide=dict(driver=sha(P/'grid096.py'),samples=350),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/096.json',rec);print(h)
if __name__=='__main__':lock()
