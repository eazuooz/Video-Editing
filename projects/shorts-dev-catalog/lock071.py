import pilot071 as driver
from pilot071 import *
import narrate,grid071
import math
tested='parcels071-feb3b20e25fba1e4'
pre='b1a8f37775f906935ac7cf26523ff9e3fbeb4f823c198d1606303575d9190ead'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    folder=W/tested
    record=root/(tested+'-record.json')
    assert sha(record)=='e1931648d5a7c5b0c9bcf7e6de3ec7dbd2d3dbd1e6a772caceb4b533e5a9ffc0'
    raw=read(record)
    cfg=raw['config']
    assert sha(P/'trials/071-input-v2.json')=='8dc006468f7d5bb0ad04b3418592041498706f74de4f5ffcad4e19c337ca7f56'
    assert cfg['model']==sha(P/'parcels071.py') and cfg['motion']==sha(P/'score071.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogWarehouse071.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot071.py') and all(sha(R/name)==pin for name,pin in cfg['assets'].items())
    rows=pilot_rows()
    assert [json.loads(x)for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==590 and validate(folder,cfg,rows)==raw
    assert sha(P/'grid071.py')=='bfae05f3a4740ad8e58d5b02fd07f5b36d473cdff2463660c3b7f0fab823eb28'
    state=root/'parcels-guide-e1931648bfae05f3df2a3fcf/frames.json'
    assert sha(state)=='da8d5d40f4ddf65f54cbe9d357f181cdce68e07777f1637e61e90e0ee811970c'
    gallery=read(state)
    assert gallery['inputs']==sha(record) and gallery['driver']==sha(P/'grid071.py')
    assert gallery['reviewer']==sha(P/'guide071.py') and gallery['selected']==590
    sheets={(state.parent/k).relative_to(root).as_posix():v for k,v in gallery['sheetHashes'].items()}
    assert len(sheets)==17 and all(sha(root/k)==v for k,v in sheets.items())
    frames={f'{i:05}.png':v for i,v in enumerate(raw['frames'])}
    return once(root/(tested+'.json'),dict(inputs=cfg,frames=frames,capture=folder.as_posix(),trace=raw['trace'],
        geometry=raw['geometry'],sheets=sheets,report=sha(record),scoreSource=cfg['motion'],humanApproved=False)),cfg

def measure():
    import score071 as m
    items=pilot_rows()
    source=[r for r, in grid071.trace(W/tested)]
    stats=validate_points(source,items)
    assert stats['centres']==sum(len(s['boxes'])//9+len(s['balls'])//5 for s in items)
    end={p['id']:p for p in items if p['tick']==m.TICKS[p['id']]}
    assert set(end)==set(m.TICKS)
    assert end[3]['boxes']==end[5]['boxes'] and end[3]['pitch']==90 and end[5]['pitch']==17
    assert abs(end[5]['amount']-.69)<1e-6
    assert [end[i]['step'] for i in (8,9,10,32,47)]==[11,21,66,8,2]
    assert m.HIT==[(4,5),(5,6)]
    widths=[round((end[i]['spans'][1]-end[i]['spans'][0])*100) for i in (18,19,23)]
    assert widths==[160,165,74]
    assert abs(end[29]['amount']-.76)<1e-6
    left,right=m.strip()
    assert m.broad(left,right) and not m.narrow(left,right)
    assert all(not m.narrow(m.slip(t/60),obj) for t in range(61) for obj in (left,right))
    a,b,c,d=end[42]['marks']
    assert 0.0576<a-d<.0577 and max(abs(u-.60)for u in (b-a,d-c))<1e-6
    assert round(end[46]['amount']*100)==27
    assert not end[52]['marks'] and [round(end[i]['marks'][-1]*100) for i in (54,56,59,61)]==[0,5,0,5]
    assert end[61]['marks'][6:9]==[1.,0.,0.]
    assert end[67]['flags']==1 and end[71]['flags']==0 and end[71]['lines'][:6]==end[68]['lines'][:6]
    assert end[76]['step']==0 and end[77]['step']==end[80]['step']==1
    assert abs(end[77]['amount'])<1e-6
    return dict(points=stats,counts=[66,8,2],touching=[[5,6],[6,7]],widthCm=widths,
                gapM=a-d,paperM=m.slip(0).depth,contactDepthM=end[61]['marks'][9],stopZ=end[77]['boxes'][-7])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(71)
    draft=P/'drafts/071-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/071-input-v2.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/PHFFu4cJWVc/evidence.json')
    selection={}
    occupied=set()
    assert study['scale']==1000 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*1000)<=pts<round(z*1000)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        row,=[r for r in info['timing'] if r['shot']==k]
        assert (seq[0],seq[-1],len(seq))==(row['firstPts'],row['lastPts'],row['frames'])
        assert len(seq)==row['stop']-row['first']==v['frames']==len(set(pixels))
        assert all(abs(pts*60-index*1001)<60 for index,pts in enumerate(seq,row['first']))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==1674
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    revisions=[
        (1,'로켓 리그에서,','In Rocket League,'),
        (2,'차가 공에 닿았을까요?', 'did the car touch the ball?'),
        (4,'카메라를 옆으로 내리면,','Now lower the camera.'),
        (5,'두 상자 사이에 틈이 보이죠.', 'See the gap between the crates?'),
        (8,'첫 번째는 나머지 열한 개와,','Check the first crate against eleven others,'),
        (9,'두 번째는 열 개만 비교해요.', 'then check the second against just ten.'),
        (11,'상자가 쉰 개면 천이백스물다섯 쌍이에요.', 'Fifty crates would give us 1,225 pairs.'),
        (12,'저 멀리 달리는 차까지,','What about that car in the distance?'),
        (13,'자세히 살펴봐야 할까요?', 'Do we need to check it in detail?'),
        (19,'안에 있는 짐만 돌려 볼게요.', 'Turn the crate inside the outline.'),
        (20,'바깥 선은 같이 돌지 않아요.', 'The outline doesn’t turn with it.'),
        (22,'짐의 끝만 따라가죠.', 'but slide to follow the outer edges.'),
        (25,'화면에서 폭이 달라져요.', 'its apparent width changes.'),
        (38,'얇은 판이 그 사이를 지나가요.', 'but a thin panel slides between the crates.'),
        (39,'두 짐의 긴 면에 직각으로,', 'At right angles to the long sides,'),
        (40,'자를 비스듬히 놓아 볼게요.', 'place a ruler across the gap.'),
        (41,'두 짐의 폭을 자에 칠하면,', 'Mark both widths on the ruler.'),
        (45,'줄눈과 나란한 두 짐은 앞뒤와 좌우,','For these aligned boxes, check both floor axes'),
        (46,'높이까지 겹쳐야 닿아요.', 'and check their heights for overlap too.'),
        (48,'벽을 따라가던 공이 차에 닿으면,', 'If the ball by the wall touches the car,'),
        (51,'한쪽은 반지름이 삼십 센티미터,', 'One radius is 30 centimeters.'),
        (52,'다른 쪽은 이십 센티미터예요.', 'The other is 20 centimeters.'),
        (53,'두 중심이 오십 센티미터 떨어지면,', 'When the centers are 50 centimeters apart,'),
        (56,'두 중심 사이가 사십오 센티미터면,', 'Now the centers are 45 centimeters apart.'),
        (57,'오 센티미터만큼 겹친 거죠.', 'That’s a 5-centimeter overlap.'),
        (58,'두 중심을 잇는 방향으로,', 'Along the line between the centers,'),
        (59,'그만큼 벌리면 다시 딱 닿아요.', 'move one ball back 5 cm to restore contact.'),
        (60,'어디서 닿고 어느 쪽으로,', 'Where do they meet? Which way should they move?'),
        (61,'얼마나 겹쳤는지 알아내는 단계,', 'How deep is the overlap?'),
        (62,'이게 내로우 페이즈예요.', 'That’s what the narrow phase can tell us.'),
        (79,'바깥 상자로는 후보만 찾고,', 'Use the outer box to find candidates.'),
        (80,'길을 막을지는 안쪽 모양으로 정해요.', 'The inner shapes decide what blocks the way.')]
    for num,ko,en in revisions:
        line=p['lines'][num-1]
        assert line['id']==num
        line.update(ko=ko,en=en)
    observations=[
        '지게차 위 상자와 바닥 상자는 위에서 겹쳐 보인다. 옆에서 두 짐 사이 높이 차 69 cm를 확인한다.',
        '첫 상자에서 11개, 둘째에서 10개 선을 잇고 마지막까지 중복 없이 66쌍을 센다.',
        '상자의 좌우와 앞뒤부터 표시하고 높이까지 더해 감싼다.',
        '안쪽 짐이 0도, 45도, 90도로 돌면 바깥 너비는 약 160, 165, 74 cm이고 바닥 축에 평행한 방향은 유지한다.',
        '두 짐의 안쪽 끝을 연장한다. 가로 방향으로 76 cm 떨어져서 다른 두 방향의 관계와 무관하게 탈락한다.',
        '12개 짐을 바깥 상자로 비교해 66쌍을 8쌍으로 줄인다. 10번과 11번을 강조한다.',
        '겹치는 바깥 선을 지우면 10번과 11번 사이로 두께 1.4 cm인 흰 판이 지나간다.',
        '긴 면에 수직인 자에 두 짐의 폭 60 cm씩을 옮긴다. 칠하지 않은 구간이 약 5.8 cm다.',
        '6번과 7번은 가로로 27 cm가 겹친다. 앞뒤, 높이도 겹친다. 전체 8쌍 중 5번과 6번, 6번과 7번만 남는다.',
        '반지름 30 cm와 20 cm인 두 공의 중심이 50 cm 떨어져 한 점에서 접한다.',
        '중심 사이 거리를 45 cm로 줄인다. 주황색 공을 5 cm만큼 되돌린다.',
        '위치와 방향, 얼마나 파고들었는지를 같은 공에서 다시 짚는다.',
        '통째로 막은 창고에서 두 점을 잇는다. 벽만 남기면 선 가운데가 입구의 빈 곳을 지난다.',
        '공과 상자와 캡슐을 비교한다. 세 벽에 각각 상자를 대자 짐이 안쪽 벽까지 움직인다.']

    p['experiments'][0]['result']='위에서 두 짐이 겹쳐 보여도 옆에서 보면 위아래 틈이 남는다.'
    p['experiments'][6].update(change='45도 돌아간 두 상자 사이로 얇은 판을 밀어 넣는다.',needs='같은 각도, 얇은 판, 윤곽과 틈의 단면',why='Unity에서 판이 움직이는 내내 양쪽 간격을 측정한다. Unreal의 동적 천 대신 휘지 않는 틈 게이지가 적합하다.')
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogWarehouse071.Run · 1080×1080 · sampled teaching poses',
                 settings='창고와 지게차, 회전 상자와 두 공, 직교 카메라, 중심 좌표와 폭 및 간격 추적')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(71,p,inventory())==info['checks']
    assert sha(path)==pre or read(path)==p
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/071.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(71)
    evidence=read(root/cap['path'])
    probe=root/'parcels071-dbf7eed8820d9aa8-record.json'
    assert sha(probe)=='04775af12707f7551bba8a96525c3b9669bb53369949ab75c0a27dc3e68af50e' and read(probe)['geometry']==evidence['geometry']
    index={ (m['id'],m['tick']):i for i,m in enumerate(pilot_rows()) }
    for j,m in enumerate(probe_rows()):
        key=m['id'],m['tick']
        if key in index:assert read(probe)['frames'][j]==evidence['frames'][f'{index[key]:05}.png']
    rec=dict(n=71,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot071.py'),observations=observations,measurements=metrics,
       samples={f'{j:05}.png':grid071.titles[m['id']] for j,m in enumerate(pilot_rows()) if m['tick']==score071.TICKS[m['id']] and m['id'] in (3,5,7,9,14,15,20,23,32,34,38,42,44,45,50,52,55,61,66,71,76,78,80)},
       extra=[dict(path=f,sha256=v,title='창고에서 찾은 접촉 조건 '+str(i))for i,(f,v)in enumerate(evidence['sheets'].items(),1)],
       observation='첫 시험 32장에서 두 상자 사이로 판이 지나갈 때 굵은 테두리가 틈을 덮었다. 위에서 수직으로 보고 선을 지운 두 번째 시험 32장, 시연 표본 590장을 대조했다. 바닥에 놓인 상자는 점선으로, 남은 후보는 굵은 선으로, 겹친 폭은 빗금으로 구별했다. 판의 두께는 1.4 cm이며 틈은 약 5.8 cm다. 실제 게임 내부 판정 방식은 단정하지 않는다.',
       previous=dict(probe=probe.name,probeSha=sha(probe),earlier=sha(root/'parcels071-8a0966b4089ca458-record.json')),
       guide=dict(driver=sha(P/'grid071.py'),samples=590),remaining='음성, 동기화, 본촬영과 편집 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/071.json',rec);print(h)
if __name__=='__main__':lock()
