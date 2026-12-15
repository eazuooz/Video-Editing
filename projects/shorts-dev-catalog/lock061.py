import pilot061 as driver
from pilot061 import *
import narrate
import numpy as np
import score061

tested='maze061-4c53f65ca5c084e5'
pre='340e39151f5af8028f9fdefc6341bddd0da43b85d3f655e10f52aa07276333dc'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='009b09ac0b25d5023a9320e3669682299326f482c933a0ed1264f2abc4a38135'
    assert cfg['model']==sha(P/'maze061.py')
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogMaze061.cs.txt')
    assert cfg['shader']==sha(editor/'DevSpatial.shader')
    assert cfg['driver']==sha(P/'pilot061.py') and sha(P/'score061.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==569 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    from collections import Counter
    import grid061
    from maze061 import STORY,OTHER
    folder=W/tested
    geo=(folder/'geometry.txt').read_text('utf8').strip()
    assert geo.endswith('Character_1_1_1.fbx 2534 vertices Idle_A Walk_A 1.03333 0.00985')
    rows=pilot_rows()
    trace=grid061.trace(folder)
    ends={}
    pixels=0;decision=0
    for j,(s,r) in enumerate(zip(rows,trace,strict=True)):
        i=s['id']
        if s['view'] in (2,3):continue
        route=OTHER if s['view']==9 else STORY
        step=route[s['step']]
        assert s['trail']==list(step.trail) and s['seen']==list(step.visited)
        if i in (43,44,45,48,49):
            assert len(s['halls'])==5 and s['seen']==[0,1,4,7,6,3]
        if s['tick']==score061.TICKS[i]:
            ends[str(i)]=dict(steps=s['trail'],seen=s['seen'],halls=s['halls'])
        if 56<=i<=59:
            assert len(s['seen'])==9 and len(s['halls'])==8 and not s['person']
            with Image.open(folder/f'{j:05}.png')as im:
                # At the top-down stage the nine locations and their eight links form one walkable surface.
                for node in range(9):
                    x,y=[round(float(r[k+str(node)]))for k in 'xy']
                    red,g,b=im.getpixel((x,y))[:3]
                    assert g>red+55 and b>red+55,(j,node,red,g,b)
                    pixels+=1
                for h,tile in enumerate(s['halls']):
                    x=round(540+1080*(tile%7-3)/s['size'])
                    y=round(540+1080*(tile//7-3)*math.sin(math.radians(s['pitch']))/s['size'])
                    red,g,b=im.getpixel((x,y))[:3]
                    if h<s['hallCount']:assert red>180 and g>b+45,(j,tile,red,g,b)
                    else:assert g>red+55 and b>red+55,(j,tile,red,g,b)
                    pixels+=1
        if s['person']:
            assert int(r['step'])==s['step'] and len(s['trail'])>=1
            decision+=1
    assert [len(ends[str(i)]['steps'])for i in (35,43,45)]==[6,5,4]
    assert ends['35']['halls']==ends['45']['halls']==ends['50']['halls'][:5]
    assert ends['50']['steps']==[0,1,4,7,8]
    assert ends['53']['halls']==ends['59']['halls']!=ends['65']['halls']
    assert len(ends['65']['seen'])==9 and len(ends['65']['halls'])==8
    return dict(endpoints=ends,personSamples=decision,walkablePixels=pixels,geometry=geo)

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(61)
    draft=P/'drafts/061-pilot.json'
    assert sha(draft)==pre
    p=read(draft)
    info=read(P/'trials/061-input.json')
    win=root/info['sourceStudy']
    assert sha(win)==info['studySha']==cfg['game']
    study=read(win)
    source=read(D/'game/0sLNBBkcyhY/evidence.json')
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
        assert seq==list(range(round(a*15360),round(z*15360),256))
        selection[k]=dict(clip=source['id'],sha256=source['sha256'],start=a,end=z,
            cuts=cuts,observation=v['observation'],localScopeChecked=True,
            publicApproval=False,sourceAudio=False,confirmed=True)
    assert len(occupied)==2172
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    p['trialComplete']=True
    observations=[
        '이미 만든 네 번째 지점에서 왼쪽으로 가서 위로 꺾는다. 오른쪽 세 점의 색과 테두리가 바뀌면서 여섯 번째에서는 새 길이 없다는 문제가 보인다.',
        '세 줄씩 나눈 아홉 구역 가운데 두 곳이 사라진다. 남은 일곱 곳에서 방의 크기와 위치가 따로 달라지고 여섯 통로가 이어진다.',
        '노란 시작과 흰 계단을 보인 다음 문자와 물건 표식을 붙인다. 중앙을 키울 때 층 전체 연결선을 거두고 방 안의 옅은 길만 그린다.',
        '아홉 곳 사이에 벽이 올라온다. 첫 위치에서 갈 수 있는 두 방향이 한 방향으로 줄고 벽이 내려간 뒤 인물이 걷는다.',
        '왼쪽 위에서 오른쪽, 아래 두 칸, 왼쪽과 위로 이동한다. 여섯 번째는 바깥 한 쪽과 이미 방문한 세 이웃 때문에 더 갈 수 없다.',
        '이미 열린 다섯 통로를 유지하면서 여섯 번째에서 다섯 번째, 네 번째로 되짚는다. 현재 이동 중인 두 번호와 남은 경로를 따로 적었다.',
        '네 번째에서 오른쪽 벽을 허물고 위로 두 번 진행한다. 왼쪽에 뚫어 놓은 길도 남아 아홉 곳이 연결된다.',
        '방문 번호와 안내선을 걷은 뒤 바닥을 한 색으로 이어 보였다. 새로 통과한 벽 여덟 곳이 차례로 노랗게 바뀐다.',
        '같은 지점에서 출발하되 두 번째에서 다시 오른쪽으로 간다. 첫 실험과 꺾이는 곳이 달라도 여덟 통로로 아홉 곳을 연결한다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogMaze061.Run · 1080×1080 · sampled teaching poses',settings='정사영 · 한 층에서 방 하나로 접근 · 인물 이동과 통로의 독립 기록')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(61,p,inventory())==info['checks']
    guide=root/'maze-guide-009b09acc213c193a585616b/frames.json'
    assert sha(guide)=='fa0fe9ac7401b9b0cf5bb4bd4eae5de55fb89b2fda9c0df01ee9a5b1fa63ddfa'
    aux=read(guide)
    assert aux['driver']==sha(P/'grid061.py') and aux['inputs']==cap['sha256']
    assert aux['selected']==len(set(aux['sample']))==569
    assert all(sha(guide.parent/k)==pin for k,pin in aux['sheetHashes'].items())
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/061.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(61)
    plate=root/(tested+'.jpg')
    prev=root/'maze061-6a2835e42b8b1f88.json'
    oldguide=root/'maze-guide-ea59b9b954d50f63a585616b/frames.json'
    assert sha(prev)=='ea59b9b945f80ae486f47d8a66cb88e74e713de38d70f9f9c458f56dc50c3947'
    assert sha(oldguide)=='eefd9fb90e16a898fdd99a85ebf01e11093c127e12a057ce835582f91a78f128'
    original=read(prev)
    revised=read(root/(tested+'.json'))
    assert original['trace']==revised['trace'] and original['geometry']==revised['geometry']
    changed=[i for i,f in enumerate(revised['frames']) if revised['frames'][f]!=original['frames'][f]]
    assert len(changed)==63 and changed==[j for j,s in enumerate(pilot_rows()) if s['id'] in (22,56,57,58,59)]
    assert (metrics['personSamples'],metrics['walkablePixels'])==(354,782)
    rec=dict(n=61,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot061.py'),observations=observations,pixelChecks=metrics,
       samples={f'{j:05}.png':title for j,title in [(26,'남은 세 곳'),(63,'구역'),(83,'방 크기'),(122,'통로'),(148,'기호'),(186,'작은 미로'),(217,'첫 선택'),(239,'첫 벽 열기'),(318,'막다른 길'),(346,'첫 후퇴'),(376,'네 번째로'),(382,'새 길'),(434,'완성'),(452,'바닥'),(483,'통로 여덟 곳'),(524,'오른쪽 선택'),(562,'달라진 모퉁이')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='한 층과 미로 한 방, 방문했던 자리와 남은 통로')],
       observation='이전 시험 569장을 확인해 방 안에서 층 전체의 통로가 겹치는 문제와 안내선 제거 후 바닥이 나뉘어 보이는 문제를 수정했다. 위치 기록과 인물 형상은 같고 두 장면의 63장이 바뀌었다. 숫자를 키우고 돌아갈 때 어느 번호에서 어디로 움직이는지 썼다.',
       previous=dict(capture=prev.name,sha256=sha(prev),changed=changed,guide=oldguide.relative_to(root).as_posix(),guideSha=sha(oldguide)),
       guide=dict(file=guide.relative_to(root).as_posix(),sha256=sha(guide),samples=aux['selected']),
       remaining='발화와 동기화한 촬영 및 합성 검수 전',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/061.json',rec);print(h)
if __name__=='__main__':lock()
