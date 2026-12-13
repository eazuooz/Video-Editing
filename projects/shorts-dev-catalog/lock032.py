from pilot032 import *
import numpy as np
def pixels(folder,i):
 return np.array(Image.open(folder/f'{i:05}.png').convert("RGB"),dtype=np.int16)
def counts(k,i):
 im=pixels(W/k,i)
 r,g,b=im.transpose(2,0,1)
 yes=(g>149)&(g>r*.93)&(g>b*1.2)
 yy,xx=np.where(yes)
 coords=[[int(yes[y-48:y+48,x-64:x+64].sum()) for x in (207,373,540,707,873)]for y in (329,457,587,716)]
 return [int(yes.sum()),coords]
def deviations(k,i):
 rgb=pixels(W/k,i)
 r,g,b=rgb.transpose(2,0,1)
 masks=[(r>66)&(g>150)&(g>r*1.2)&(b<158), (r>155)&(g>117)&(r>g*1.12)&(b<142)]
 scales=(1 if i==48 else .099)
 results=[]
 for u in (.2,.24,.32,.44,.64,.7,.77):
  y=round(540-(scales*(u-.5)+.019)*1080/1.57)
  vals=[]
  for off,mask in zip((-.43,.24),masks):
   origin=540+off*scales*1080/1.57
   xx=np.where(mask[y])[0]
   xx=xx[abs(xx-origin)<.33*scales*1080/1.57]
   if xx.size>0:vals.append((xx[0]+xx[-1])*.5-origin)
  if len(vals)==2:results.append(round(float(vals[1]-vals[0]),3))
 return results

import narrate
import pilot032 as driver

pre='97156c624044314de85d0cde50d8b9731b1df72fe1967a6b9d4d23b0aa1d8823'
tested='grass032-828f604f5b286248'
prior='grass032-7038eb4650025604'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='15fb3e3e38e31575006f4375f64a72ed67e7d4944fcc6275ea051b47086c5ce3'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogGrass032.cs.txt')
    assert cfg['shader']==sha(P/'Grass032.shader.txt')==sha(editor/'Grass032.shader')
    assert cfg['driver']==sha(P/'pilot032.py') and sha(P/'score032.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==167 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    before=root/(prior+'.json')
    assert sha(before)=='d553941063ab2ad26c644ca48f210ba74f505092efacad10a0f3c4fef5fdcb1c'
    assert sha(P/'drafts/032-plot-first.cs.txt')==read(before)['inputs']['source']
    assert sha(W/prior/'00135.png')==read(before)['frames']['00135.png']
    old,now=counts(prior,135),counts(tested,135)
    assert not any(v for row in old[1] for v in row)
    assert all(v>3000 for row in now[1] for v in row)
    assert sha(W/tested/'00135.png')==sha(W/tested/'00154.png')
    trace=list(csv.DictReader((W/tested/'trace.csv').read_text('utf-8-sig').splitlines()))
    assert [int(trace[i]['requests']) for i in (135,154)]==[20,1]
    near,small=deviations(tested,48),deviations(tested,64)
    assert len(near)==len(small)==7 and max(near)>10 and max(map(abs,small))<2
    assert [float(trace[i]['root']) for i in (76,81)]==[.225,0]
    assert [float(trace[i]['tip']) for i in (76,81)]==[.225,.225]
    greens=[]
    for i in (99,109,117):
        r,g,b=pixels(W/tested,i).transpose(2,0,1)
        greens.append(int(((g>140)&(g>r*1.11)&(g>b*1.25)).sum()))
    assert greens[0]>60000 and greens[1]==0 and greens[2]>60000
    assert [int(trace[i]['retained'])for i in (10,14,18,22)]==[48,40,32,20]
    return dict(checked=len(trace),pilotBefore=old,pilotAfter=now,drawRequests=[20,1],
                boxes='Bright green count per undisturbed tile centre. No GPU time estimate.',
                sameFrame=sha(W/tested/'00135.png'),greenPixels=greens,
                xSeparationPixels=dict(large=near,small=small,method='Horizontal centre offsets after base alignment at seven heights, 1080px capture'),
                trace=[trace[i] for i in (10,14,18,22,27,48,64,76,81,99,109,117,135,154)])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(32);p=read(P/'drafts/032-framing.json')
    assert sha(P/'drafts/032-framing.json')==pre
    win=root/'windows-524690c2320556f6.json';frames=read(win)
    assert sha(win)==cfg['game'] and frames['photo']==sha(win.with_suffix('.jpg')) and frames['scale']=='1/30000'
    survey=read(P/'trials/032-game-survey.json');source=survey['source']
    assert sha(D/'game'/source['id']/source['name'])==source['sha256']==frames['header']['video']
    assert survey['credit'] in p['notes']
    selection={}
    for event,(first,last) in zip(frames['items'],[(0,4.9),(460.46,466.72),(467.65,477.02)],strict=True):
        key=event['shot'];spec=p['gameCandidates'][key]
        pts=[v for v in event['pts'] if round(first*30000)<=v<round(last*30000)]
        assert pts and all(y-x==1001 for x,y in zip(pts,pts[1:])) and not event['adjacentEqual']
        selection[key]=dict(clip=source['id'],sha256=source['sha256'],start=first,end=last,
           cuts=[dict(window=key,square=event['square'],pts=pts)],observation=spec['search'],
           localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    for i,ko,en in [
        (2,'가까운 풀과 먼 풀을 보세요.','Compare the grass near and far.'),
        (3,'우리도 심어 볼까요? 맨땅에 풀이 돋았죠?','Let’s plant our own. Watch the grass sprout.'),
        (4,'이제 위에서 카메라를 내려다볼게요.','Now look down on the camera.'),
        (7,'이번엔 벽을 세워 볼게요. 열두 포기가 완전히 가려지죠?','Put up a wall. It hides twelve clumps completely.'),
        (12,'멀리 있는 잎의 굽은 모양이 보이나요?','Can you see the curve of a distant blade?'),
        (13,'풀잎의 하얀 점들을 이어서 삼각형 열한 개를 만들었어요.','The white points form eleven triangles on a blade.'),
        (14,'오른쪽은 같은 높이에 삼각형이 세 개예요.','On the right, three triangles reach the same height.'),
        (18,'이런 단계들을 레벨 오브 디테일이라고 해요.','We call these stages levels of detail.'),
        (19,'바람이 불면 어떨까요? 뿌리의 노란 표시를 보세요.','What happens in the wind? Watch the yellow root marker.'),
        (25,'빈틈을 투명하게 했더니 뒤에 있는 공이 보이죠?','Make the gaps transparent and the ball behind shows through.'),
        (28,'같은 각도에서도 다른 면이 보이죠?','Now another card is visible even at the same angle.'),
        (34,'이걸 그래픽 분야에선 인스턴싱이라고 해요.','In graphics this is called instancing.'),
        (37,'보일 풀을 고르고, 멀면 모양을 단순하게 해요.','Choose what to draw and simplify distant shapes.'),
        (38,'같은 풀은 모아서 그릴 수 있죠.','Matching clumps can be drawn together.')
    ]:
        p['lines'][i-1].update(ko=ko,en=en)
    observations=[
      '위에서 본 48개 자리 중 시야 밖 8개, 설정선 너머 8개, 벽 뒤 12개가 차례로 빠졌다. 경계에 걸친 노란 원 속 풀은 남는다.',
      '13번과 14번의 같은 높이 풀잎을 7개 높이에서 쟀다. 바닥 위치를 맞춘 두 잎 중심의 최대 가로 차이가 11.11픽셀에서 1.37픽셀로 줄었다.',
      '같은 바람으로 두 잎 끝을 0.225만큼 밀었다. 첫 뿌리는 0.225 움직이지만 높이별로 힘을 다르게 주면 노란 자리에 고정된다.',
      '한 장을 옆으로 돌리면 풀의 초록색이 사라졌다. 세 장은 같은 90도에서 초록색 71,927픽셀이 남았다. 노란 공으로 투명한 틈도 확인했다.',
      '개별 명령 20회와 인스턴싱 명령 1회의 결과가 픽셀 단위로 일치했다. 두 경우 모두 실제로 20곳에 잎이 보인다. 속도는 측정하지 않았다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogGrass032.Run · 1080×1080 · 60 fps',settings='밭과 관찰 카메라 · 잎의 분할 · 바람 · 투명 판 · 명령 수')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(32,p,inventory())==read(P/'trials/032-input.json')['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/032.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(32)
    plate=root/(tested+'.jpg')
    rec=dict(n=32,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot032.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':label for i,label in [(4,'새싹'),(10,'시야'),(18,'거리'),(22,'가림'),(27,'벽의 가장자리'),(48,'11개와 3개'),(64,'작은 풀'),(76,'뿌리 이동'),(81,'뿌리 고정'),(99,'한 장'),(109,'한 장의 옆면'),(117,'세 장의 옆면'),(135,'개별 요청'),(154,'묶음 요청')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='잔디 실험'),dict(path=win.with_suffix('.jpg').name,sha256=sha(win.with_suffix('.jpg')),title='풀밭을 달리는 실제 시점')],
       rejected=[dict(key=prior,sha256=sha(root/(prior+'.json')))],
       observation='첫 시험에서 개별 요청과 묶음의 출력은 같았지만 잎이 받침대 뒤에 숨었다. 투영과 깊이 처리를 고치고 20개 자리에서 실제 잎을 확인했다. 멀리서 보는 비교에는 주변 풀을 추가했다.',
       remaining='음성 검수와 발화 시점에 맞춘 본 촬영 및 합성이 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/032.json',rec);print(h)
if __name__=='__main__':lock()
