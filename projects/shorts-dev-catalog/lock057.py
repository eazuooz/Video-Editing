import pilot057 as driver
from pilot057 import *
import narrate
import numpy as np
import score057

tested='coast057-714c78f8bc217b5e'
pre='eaa282e2d7c5c603fa75912195baa8f1bb6a7f6ce13eb835eea97da4e1b5b7a0'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='e2b3e6bbc7baff0ee3bd9e829595942d0c5c6a2a352e602c575056d0009ff4bb'
    assert cfg['model']==sha(P/'slope057.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogCoast057.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot057.py') and sha(P/'score057.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==401 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    folder=W/tested
    assert 'Grass_A_1' in (folder/'geometry.txt').read_text('utf8')
    track=list(csv.DictReader((folder/'trace.csv').read_text('utf-8-sig').splitlines()))
    previous=W/'coast057-f29fc5d607652bd3'
    old=list(csv.DictReader((previous/'trace.csv').read_text('utf-8-sig').splitlines()))
    assert len(track)==len(old)==401
    oldMax=max(float(t['y']) for t in old)
    newMax=max(float(t['y']) for t in track)
    assert oldMax>948 and newMax<948
    assert all(sha(previous/f'{i:05}.png')==sha(folder/f'{i:05}.png')
               for i,row in enumerate(track) if int(row['view']) not in (1,7))
    rows=pilot_rows()
    geo=score057.geometry()
    # The two visible water lines must match all crossings, including close pairs.
    pairs={}
    for j,tag,y in ((382,'rough',378),(395,'hills',717)):
        assert int(track[j]['tick'])==72
        with Image.open(folder/f'{j:05}.png') as f:img=np.asarray(f,dtype=int)
        xs=[]
        for x in geo[tag+'Cuts']:
            at=round(125+830*x/72)
            patch=img[y-10:y+10,at-3:at+4,:3]
            gold=(patch[:,:,0]>154)&(patch[:,:,1]>108)&(patch[:,:,2]<115)
            assert gold.sum()>=18,(j,x,at,int(gold.sum()))
            xs.append(at)
        pairs[tag]=xs
    assert len(pairs['rough'])==37 and len(pairs['hills'])==5
    assert [int(track[j]['countA'])for j in (370,376,382)]==[0,17,37]
    assert [int(track[j]['countB'])for j in (383,389,395)]==[0,2,5]
    assert rows[212]['left']['value']==.25
    assert rows[229]['left']['weights'][0]==.103515625
    assert float(track[229]['x'])==434
    assert rows[270]['left']['plain']==2 and rows[275]['right']['plain']==-1
    assert rows[302]['left']['value']==rows[302]['right']['value']==.25
    return dict(poses=len(track),resolution=[1080,1080],oldMarkerMaxY=oldMax,newMarkerMaxY=newMax,
                crossingsAtPixels=pairs,reading=rows[212]['left'],quarter=rows[229]['left'],
                leftCell=rows[302]['left'],rightCell=rows[302]['right'])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(57)
    draft=P/'drafts/057-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/057-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/yDpw9_oe1Eg/evidence.json')
    selection={}
    occupied=set()
    assert study['scale']==60000 and study['source']==source['sha256']
    for k,v in p['gameCandidates'].items():
        a,z=v['rangeSeconds']
        cuts=[];seq=[];pixels=[]
        for key in v['survey']:
            coords=study['shots'][key]
            assert sha(win.parent/coords['review'])==coords['sheet']
            pairs=[(pts,digest)for pts,digest in zip(coords['pts'],coords['pixels'],strict=True)
                   if round(a*60000)<=pts<round(z*60000)]
            stamps=[x for x,dig in pairs]
            assert stamps and not occupied.intersection(stamps)
            occupied.update(stamps)
            seq.extend(stamps)
            pixels.extend(dig for x,dig in pairs)
            cuts.append(dict(window=key,viewport=coords['viewport'],pts=stamps))
        assert len(seq)==len(set(seq))==v['frames']==round((z-a)*60)
        assert [i for i,val in enumerate(pixels) if val in pixels[:i]]=={'G3':[154,194],'G6':[185,273]}.get(k,[])
        assert seq[0]==round(a*60000) and 0<round(z*60000)-seq[-1]==1001
        assert all(y-x==1001 for x,y in zip(seq,seq[1:]))
        assert all(abs((pts-seq[0])-j*1000)<500 for j,pts in enumerate(seq))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==2047
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=[
        '흑백 그림을 기울이면 앞줄의 파랑과 주황이 바로 이웃인데도 높이 차이가 크게 난다.',
        '6×6칸의 화살표를 고정한 뒤 파랑과 주황 두 칸이 모서리의 화살표 두 개를 같이 쓴다.',
        '노란 화살표를 한 칸만큼 늘려 길이를 확인한다. 왼쪽 위에서 가운데까지 파란 화살표 중 수평 거리는 0.5다.',
        '같은 점이 오른쪽 아래 꼭짓점에서는 왼쪽에 있다. 가로 방향을 주황색으로 짚은 뒤 −0.5를 보인다.',
        '윗줄 두 수와 아랫줄 두 수를 따로 강조했다. 0.5와 0을 반씩 섞어 0.25를 얻는다. 가로 1/4칸일 때 오른쪽이 10.4%다.',
        '공유 경계에서 단순히 더하면 2와 −1로 갈린다. 바깥쪽의 비중을 0으로 두면 같은 두 방향만 남아 두 칸 모두 0.25다.',
        '왼쪽부터 계산한 색을 펼쳤다. 처음과 같은 73×73점에서 낮은 파란 곳과 높은 곳이 띠를 이룬다.',
        '같은 행의 수면을 가로지르는 노란 표시를 맨 위 37곳, 아래 5곳에서 확인했다. 같은 높이 범위로 만든 자체 사례다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogCoast057.Run · 1080×1080 · sampled teaching poses',settings='정사영 · 두 칸의 공통 변 · 지형 73×73 · 18번째 줄 · 1080×1080')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(57,p,inventory())==info['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/057.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(57)
    plate=root/(tested+'.jpg')
    guide=root/'coast-guide-cd376a927355a51a/frames.json'
    assert sha(guide)=='c5991a5d205b5ea4364881e14a301ba9310bc5267afdfccfc55876d58e8a1464'
    aux=read(guide)
    assert aux['driver']==sha(P/'grid057.py') and aux['inputs']==cap['sha256']
    assert aux['selected']==len(set(aux['sample']))==147
    assert all(sha(guide.parent/k)==pin for k,pin in aux['sheetHashes'].items())
    rec=dict(n=57,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot057.py'),observations=observations,pixelChecks=metrics,
       samples={f'{j:05}.png':title for j,title in [(0,'밝기'),(24,'들어올린 앞줄'),(31,'이웃한 두 높이'),(86,'공유하는 두 곳'),(121,'기준 길이'),(134,'반 칸'),(169,'반대 부호'),(212,'가운데'),(229,'가로로 한 칸의 4분의 1'),(270,'왼쪽 합'),(275,'오른쪽 합'),(302,'같은 결과'),(314,'색칠'),(347,'두 지형'),(382,'37회'),(395,'5회')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='기준 방향과 높이, 경계와 물가의 비교')],
       observation='처음 시험에서 지형을 기울일 때 파란 점이 아래쪽으로 밀렸다. 앞뒤 폭을 고정해 다시 촬영했다. 부호가 먼저 공개되지 않도록 늦추고 섞을 두 값에 테두리를 둘렀다. 147곳의 안내를 수정 전후로 비교했다.',
       previous=dict(attempt='coast057-f29fc5d607652bd3-attempt.json',sha256='14cee27a571c4b8666ca8a253a54c78e09973fb2c0d8f17924321013ce0e98ea',
          guide='coast-guide-0fe571a470ab8ec3/frames.json',guideSha='e84db4d380dbe078c49d0c35b150189813a46b6a484b319899d45ea75001f9be'),
       guide=dict(file=guide.relative_to(root).as_posix(),sha256=sha(guide),samples=aux['selected']),
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/057.json',rec);print(h)
if __name__=='__main__':lock()
