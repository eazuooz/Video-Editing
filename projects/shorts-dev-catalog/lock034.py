from pilot034 import *
import numpy as np
import narrate
import pilot034 as driver

pre='dfec7fb333fe4a14dbe81c7897290e7fce59ac82a6b89d06509090f21f328d79'
tested='sound034-d405539ffb0b105c'
prior='sound034-5dd4d19b3b4242ec'
def once(path,obj):
    if not path.exists():store(path,obj)
    assert read(path)==obj
    return dict(path=path.name,sha256=sha(path))

def trial():
    f=root/(tested+'.json');r=read(f);cfg=r['inputs']
    assert sha(f)=='97d8a718053b8c736898c43a7e600b8cb26cf09b40c4e40459537c8bd920a543'
    assert cfg['plan']==pre and cfg['source']==sha(editor/driver.file)==sha(P/'CatalogSound034.cs.txt')
    assert cfg['shader']==sha(P/'Grass032.shader.txt')==sha(editor/'Grass032.shader')
    assert cfg['driver']==sha(P/'pilot034.py') and sha(P/'score034.py')==r['scoreSource']
    assert sha(f.with_suffix('.jpg'))==r['sheet']
    rows=pilot_rows();folder=W/tested
    assert [json.loads(x) for x in folder.with_suffix('.jsonl').read_text().splitlines()]==rows
    assert len(rows)==217 and inspect_capture(folder,cfg,rows)==r['frames']
    assert sha(folder/'trace.csv')==r['trace'] and sha(folder/'geometry.txt')==r['geometry']
    assert all(sha(R/name)==value for name,value in cfg['assets'].items())
    return dict(path=f.name,sha256=sha(f)),cfg

def measure():
    before=root/(prior+'.json')
    assert sha(before)=='efa39a48e51473ea75d41d806576f4e1d84827f77f916020a87287c66a6e4a5c'
    assert sha(W/(prior+'.cs.txt'))==read(before)['inputs']['source']
    import score034 as motion
    for i in [80,89,101,109,119,124]:
        key=f'{i:05}.png'
        assert sha(W/prior/key)==read(before)['frames'][key]==sha(W/tested/key)
    def pixels(i):
        return np.asarray(Image.open(W/tested/f'{i:05}.png'),dtype=np.int16)
    def centre(i):
        r,g,b=pixels(i).transpose(2,0,1)
        y,x=np.nonzero((r>140)&(g<106)&(b<105)&(r>1.7*g))
        assert len(x)>3000
        return [round(float(x.mean()),2),round(float(y.mean()),2)]
    car=[centre(i)[0] for i in [155,159,160,164,165,169]]
    assert car[1]-car[0]>120 and car[2]==car[3] and car[4]-car[5]>120
    foot=[centre(i)[1] for i in (205,130)]
    assert foot[1]-foot[0]>20
    changed=[int(np.count_nonzero(np.any(pixels(i)!=pixels(j),axis=2)))for i,j in [(179,184),(189,194),(199,204)]]
    assert min(changed)>14000
    assert all(np.array_equal(pixels(170+j),pixels(195+j)) for j in range(5))
    return dict(checked=len(pilot_rows()),carCentre=car,bootHeightPixels=foot,comparisons=changed,acoustics=motion.verify()['checks'])

def lock():
    cap,cfg=trial()
    metrics=measure()
    path=planpath(34);p=read(P/'drafts/034-sound.json')
    assert sha(P/'drafts/034-sound.json')==pre
    win=root/'windows-6d0d357415a80866.json';frames=read(win)
    assert sha(win)==cfg['game'] and frames['photo']==sha(win.with_suffix('.jpg')) and frames['scale']=='1/15360'
    survey=read(P/'trials/034-game-survey.json');source=survey['source']
    assert sha(D/'game'/source['id']/source['name'])==source['sha256']==frames['header']['video']
    assert survey['credit'] in p['notes']
    selection={}
    for event in frames['items']:
        key=event['shot'];spec=p['gameCandidates'][key]
        first,last=spec['sourceMs']
        pts=event['pts']
        assert pts and pts[0]*1000>=first*15360 and pts[-1]*1000<last*15360 and all(y-x==512 for x,y in zip(pts,pts[1:]))
        selection[key]=dict(clip=source['id'],sha256=source['sha256'],start=first/1000,end=last/1000,
           cuts=[dict(window=key,square=event['square'],pts=pts)],observation=spec['observation'],
           localScopeChecked=True,publicApproval=False,sourceAudio=False,confirmed=True)
    p.pop('gameCandidates')
    p.update(status='locked',priorPlanSha=pre,gameShots=selection)
    observations=[
      '고정된 신발과 헤드폰 사이에 파동을 두었다. 비교음이 나기 전 구두가 들리고 첫 접촉 때 노란 원이 생긴다. 실제 두 대역의 세기는 편집에서 표시한다.',
      '차의 이동 방향은 화살표로 구분한다. 오른쪽 청자 방향의 원 간격은 접근 때 좁고 이탈 때 넓다. 움직임을 확대한 도식과 합성음의 수치를 구별한다.',
      '짧은 직선과 벽을 거치는 두 구간을 따로 관찰했다. 같은 위치에 흡음재를 붙여 반사음을 줄인다. 마지막 실내 실험의 위치와 구도도 동일하다.',
      '발과 헤드폰은 고정하고 벽을 세웠다. 실선은 벽에서 끊기고 반대쪽의 점선은 약해진 소리를 나타낸다.']
    proof={}
    for s,obs in zip(p['experiments'],observations,strict=True):
        s.update(pilot=obs,engineVersion=cfg['engine']['version'],recording='CatalogSound034.Run · 1080×1080 · 60 fps',settings='발 구름 · 같은 발생음 · 반사와 흡음 · 가림')
        proof[s['shot']]=dict(engine='Unity',matchesExplanation=True,observation=obs,capture=cap,diagnostics=cap)
    assert check(34,p,inventory())==read(P/'trials/034-input.json')['checks']
    if sha(path)==pre:
        assert not (root/'pilot.json').exists() and not (P/'trials/034.json').exists()
        store(path,p)
    assert read(path)==p
    pilot=once(root/'pilot.json',dict(planSha=sha(path),originalPilotPlan=pre,experiments=proof))
    _,h=narrate.locked(34)
    plate=root/(tested+'.jpg')
    rec=dict(n=34,plan=pre,lockedPlan=h,proof=cap['path'],sha256=cap['sha256'],pilotSha=pilot['sha256'],events=sha(win),
       runner=sha(P/'pilot034.py'),observations=observations,pixelChecks=metrics,
       samples={f'{i:05}.png':label for i,label in [(205,'발을 들 때'),(130,'내려놓을 때'),(132,'파동'),(155,'다가오기 전'),(159,'접근'),(162,'정지'),(169,'이탈'),(84,'직접음'),(87,'벽에서 반사'),(89,'반사음 도착'),(179,'단단한 벽'),(184,'흡음재'),(189,'열린 공간'),(194,'가림'),(197,'마지막 복도'),(202,'마지막 옥상')]},
       extra=[dict(path=plate.name,sha256=sha(plate),title='소리 실험 네 가지'),dict(path=win.with_suffix('.jpg').name,sha256=sha(win.with_suffix('.jpg')),title='옥상과 복도')],
       rejected=[dict(key=prior,sha256=sha(root/(prior+'.json')))],
       observation='처음에는 실험 소리가 날 때 발이 바닥에 붙어 있었다. 앞 여백에서 신발을 들어 올린 뒤 접촉을 표시한다. 자동차 바퀴와 화살표도 분리했다.',
       remaining='음성 검수, 본 촬영 및 합성이 남아 있다.',locked=True,localOnly=True,fullFilm=False,realTimePlayback=False,humanApproved=False)
    once(P/'trials/034.json',rec);print(h)
if __name__=='__main__':lock()
