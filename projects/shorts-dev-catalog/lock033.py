from pilot033 import *
import numpy as np
import narrate
import pilot033 as driver

pre='bb0281416f8aa2fed23af0005a16838fcc97a6b9fada568bcfe283f7a25f74aa'
tested='voxel033-023760cd70a42134'
prior='voxel033-687731c52245b868'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='50c5b8f4382a84647e1eede744eab84279930f9cfc15cd8221c71e964ab95da0'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogVoxel033.cs.txt')
    assert cfg['shader']==sha(P/'Grass032.shader.txt')==sha(editor/'Grass032.shader')
    assert cfg['driver']==sha(P/'pilot033.py') and sha(P/'score033.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==171 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    before=root/(prior+'.json')
    assert sha(before)=='0ed5a34365be5ab6604fe400115f6cab2491f4279fc84b4ddd5de002c60417f6'
    assert sha(W/(prior+'.cs.txt'))==read(before)['inputs']['source']
    assert sha(root/(tested+'-details.jpg'))=='895e213749a0d85f6644f4f9d2dccd083ee6f6024f3574c13fd29ff5c5e31485'
    for i in [4,14,27,145,152,164]:
        key=f'{i:05}.png'
        assert sha(W/prior/key)==read(before)['frames'][key]==sha(W/tested/key)
    samples={}
    for i in [30,34,39,44,79,115,117,125,145,151,152,160,164]:
        r,g,b=np.asarray(Image.open(W/tested/f'{i:05}.png'),dtype=np.int16).transpose(2,0,1)
        samples[str(i)]=[int(((g>r*1.8)&(g>130)&(b>r*1.8)&(b>130)).sum()),int(((r>g*1.7)&(r>b*1.4)&(r>110)).sum())]
    assert [samples[str(i)][1]>20000 for i in [30,34,39,44]]==[False,True,True,False]
    assert samples['151'][1]>70000 and samples['152'][0]>70000 and samples['164']==[0,0]
    assert samples['115'][0]<samples['117'][0]<samples['125'][0]
    def background(i):
        im=np.asarray(Image.open(W/tested/f'{i:05}.png'))
        return (im==im[0,0]).all(axis=2)
    assert np.array_equal(background(94),background(104))
    return dict(checked=len(pilot_rows()),pixelsCyanThenRed=samples,unchangedSilhouette=[94,104],
                unchangedPilotFrames=[4,14,27,145,152,164],oppositeView=164)
def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(33);p=read(P/'drafts/033-framing.json')
    assert sha(P/'drafts/033-framing.json')==pre
    win=root/'windows-70dfadd5d81bf39d.json';frames=read(win)
    assert sha(win)==cfg['game'] and frames['photo']==sha(win.with_suffix('.jpg')) and frames['scale']=='1/1000'
    survey=read(P/'trials/033-game-survey.json');source=survey['source']
    assert sha(D/'game'/source['id']/source['name'])==source['sha256']==frames['header']['video']
    assert survey['credit'] in p['notes']
    selection={}
    for event in frames['items']:
        key=event['shot'];spec=p['gameCandidates'][key]
        first,last=spec['sourceMs']
        pts=event['pts']
        assert pts and pts[0]>=first and pts[-1]<last and all(y-x in (16,17)for x,y in zip(pts,pts[1:]))
        selection[key]=dict(clip=source['id'],sha256=source['sha256'],start=first/1000,end=last/1000,
           cuts=[dict(window=key,square=event['square'],pts=pts)],observation=spec['observation'],
           localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    for i,ko,en in [
        (2,'저 옆면도 미리 그렸을까요?','Was that side drawn in advance?'),
        (5,'이 칸에 두께를 주고, 뒤로 층층이 쌓아 봐요.','Give each square depth and stack the layers behind it.'),
        (7,'노란 칸에는 흙이 들어 있어요. 이걸 공기로 바꾸면요?','The yellow cell holds soil. Change it to air.'),
        (8,'그 한 칸만 쏙 파이죠?','Only that spot is dug out.'),
        (11,'위에 있는 나무토막 두 개를 떼어 볼게요.','Pull apart the two wooden blocks at the top.'),
        (14,'나무는 속이 안 보이니까, 맞닿은 두 면은 아예 만들지 않아도 돼요.','The wood is opaque. We can skip both touching faces.'),
        (19,'흰 칸을 보세요. 부호가 바뀌는 변에 노란 점을 찍었어요.','Look at the outlined cell. Yellow dots mark crossings on edges where the sign changes.'),
        (20,'두 점에서 원을 살짝 스치는 빨간 선을 하나씩 그어요.','Draw one red tangent at each of those points.'),
        (21,'이 칸에선 두 선이 만나는 곳에 흰 점을 찍어요.','For this cell, put a white dot where the lines meet.'),
        (28,'가까운 칸끼리 묶으면 멀리 있는 벽까지 고칠 필요가 없어요.','Group nearby cells so a local edit can leave distant walls alone.'),
        (29,'마인테스트는 가로, 세로, 높이가 각각 열여섯 칸인 묶음으로 저장해요.','Minetest stores blocks of sixteen by sixteen by sixteen cells.'),
        (30,'우리 모형에서 경계에 붙은 노란 칸을 빼 볼게요.','Now remove the yellow cell at the boundary in our model.'),
        (31,'옆 묶음에도 초록색 옆면이 생겼죠?','See the green face on the neighboring group?'),
        (33,'마지막 문제예요. 나무토막 여덟 개를 준비했어요.','One last puzzle. Here are eight wooden cubes.'),
        (35,'붙여서 큰 정육면체를 만들면, 겉면은 스물네 개예요.','Join them in a cube and twenty-four faces are exposed.'),
        (39,'뒤에 숨은 면까지 세면, 여전히 스물네 면이에요.','Count the exposed faces around the back too. There are still twenty-four.'),
        (40,'여기서도 한 칸을 빼면요?','What happens when we remove this block?'),
        (41,'그때 옆면을 만들어도 돼요.','We can build the newly exposed faces then.')
    ]:p['lines'][i-1].update(ko=ko,en=en)
    observations=[
    '정면의 색 칸 아홉 개가 세 층으로 이어진다. 노란 칸을 비운 자리에서 기존 한 면은 사라지고 이웃 다섯 면이 생긴다.',
    '카메라를 돌려 양쪽의 빨간 면을 따로 보고 두 블록을 붙였다. 면은 12개에서 10개가 된다. 크기 비교용 상자는 아래로 분리했다.',
    '원에 걸친 한 칸에서 두 접선이 만난 흰 점을 이웃 점들과 이었다. 열두 점으로 만든 입체에서 색을 섞기 전후 외곽선이 일치한다.',
    '오른쪽 묶음의 경계에서 노란 칸을 빼고 왼쪽 묶음에 드러나는 옆면을 봤다. 저장 단위와 두 묶음을 갱신하는 실험을 구분한다.',
    '여덟 칸을 붙이며 48개에서 바깥 24개로 바뀐다. 빨간 세 면이 사라질 때 청록 세 면이 생긴다. 카메라가 반대편에 가면 세 면은 숨지만 전체 수는 같다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogVoxel033.Run · 1080×1080 · 60 fps',settings='노출 면 격자 · 단면의 두 접선 · 저장 경계 · 정반대 두 시점')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(33,p,inventory())==read(P/'trials/033-input.json')['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/033.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(33)
    plate=root/(tested+'.jpg')
    rec=dict(n=33,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot033.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':label for i,label in [(0,'평면'),(12,'세 층'),(27,'빈 칸'),(34,'오른쪽 면'),(39,'왼쪽 면'),(44,'맞닿은 면'),(67,'부호'),(74,'교점'),(79,'접선'),(84,'흰 점'),(94,'색 변경 전'),(104,'색 변경 뒤'),(115,'경계'),(117,'새 옆면'),(125,'두 묶음'),(139,'48면'),(144,'24면'),(151,'사라질 세 면'),(152,'드러난 세 면'),(164,'뒤에서 본 모형')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='블록과 원의 단면'),dict(path=win.with_suffix('.jpg').name,sha256=sha(win.with_suffix('.jpg')),title='실제 건축 장면')],
       rejected=[dict(key=prior,sha256=sha(root/(prior+'.json')))],
       observation='첫 시험의 크기 비교용 상자가 세 번째 토막처럼 보였다. 크기를 줄이고 구분선 아래로 내렸다. 부호와 접선을 굵게 바꾸고 경계선의 깊이를 두 칸에 맞췄다.',
       remaining='음성 검수, 본 촬영 및 합성이 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/033.json',rec);print(h)
if __name__=='__main__':lock()
